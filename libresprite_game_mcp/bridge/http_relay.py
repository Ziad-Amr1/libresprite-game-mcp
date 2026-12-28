"""
Authenticated loopback HTTP relay between the MCP server and LibreSprite.
Commands are correlated by ID and each pending command owns its own event.
"""
from __future__ import annotations

import hmac
import ipaddress
import json
import queue
import threading
import time
import uuid
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional
from urllib.parse import parse_qs, urlsplit

from libresprite_game_mcp.config import DEFAULT_PORT, get_relay_token

MAX_REQUEST_BYTES = 32 * 1024 * 1024


@dataclass
class _PendingCommand:
    event: threading.Event = field(default_factory=threading.Event)
    response: Optional[Dict[str, Any]] = None


class RelayState:
    def __init__(self) -> None:
        self.lock = threading.RLock()
        self.connected = False
        self.last_ping = 0.0
        self.client_info: Dict[str, Any] = {}
        self._queue: "queue.Queue[Dict[str, Any]]" = queue.Queue()
        self._commands: Dict[str, _PendingCommand] = {}

    def is_alive(self, timeout_sec: float = 4.0) -> bool:
        with self.lock:
            return self.connected and (time.monotonic() - self.last_ping < timeout_sec)

    def mark_connected(self, client_info: Optional[Dict[str, Any]] = None) -> None:
        with self.lock:
            self.connected = True
            self.last_ping = time.monotonic()
            self.client_info = dict(client_info) if isinstance(client_info, dict) else {}

    def _discard_queued_command(self, command_id: str) -> None:
        """Remove a timed-out command without disturbing the order of live work."""
        retained = []
        while True:
            try:
                queued = self._queue.get_nowait()
            except queue.Empty:
                break
            if queued.get("id") != command_id:
                retained.append(queued)
        for queued in retained:
            self._queue.put(queued)

    def queue_command(self, cmd_data: Dict[str, Any], timeout: float = 10.0) -> Dict[str, Any]:
        """Queue a command and wait only for the response carrying its ID."""
        if not self.is_alive():
            return {"status": "error", "error": "LibreSprite is not connected. Open LibreSprite and run 'libresprite_mcp_bridge.js'."}
        if timeout <= 0:
            return {"status": "error", "error": "Command timeout must be positive."}

        command_id = uuid.uuid4().hex
        pending = _PendingCommand()
        command = dict(cmd_data)
        command["id"] = command_id
        with self.lock:
            if not (self.connected and time.monotonic() - self.last_ping < 4.0):
                return {"status": "error", "error": "LibreSprite connection was lost."}
            self._commands[command_id] = pending
            self._queue.put(command)

        if not pending.event.wait(timeout=timeout):
            with self.lock:
                if not pending.event.is_set():
                    self._commands.pop(command_id, None)
                    self._discard_queued_command(command_id)
                    return {"status": "error", "error": f"Command timed out after {timeout:g}s.", "command_id": command_id}

        with self.lock:
            self._commands.pop(command_id, None)
            response = pending.response
        return response or {"status": "error", "error": "Bridge returned an empty response.", "command_id": command_id}

    def pop_pending_command(self) -> Optional[Dict[str, Any]]:
        """Return the next non-expired command, skipping stale queue entries."""
        while True:
            try:
                command = self._queue.get_nowait()
            except queue.Empty:
                return None
            with self.lock:
                if command.get("id") in self._commands:
                    return command

    def set_command_response(self, response: Dict[str, Any]) -> bool:
        """Deliver a result to the matching waiter; ignore unknown and late IDs."""
        command_id = response.get("id")
        if not isinstance(command_id, str):
            return False
        with self.lock:
            pending = self._commands.get(command_id)
            if pending is None or pending.event.is_set():
                return False
            pending.response = dict(response)
            pending.event.set()
            self.last_ping = time.monotonic()
            return True

    def snapshot(self) -> Dict[str, Any]:
        with self.lock:
            alive = self.connected and (time.monotonic() - self.last_ping < 4.0)
            return {
                "connected": alive,
                "client_info": dict(self.client_info) if alive else {},
                "last_ping_ago": time.monotonic() - self.last_ping if self.last_ping else None,
            }


state = RelayState()


class RelayRequestHandler(BaseHTTPRequestHandler):
    """Authenticated JSON API restricted to local clients and installed bridge."""

    def log_message(self, format: str, *args: Any) -> None:
        return

    @staticmethod
    def _is_allowed_origin(origin: Optional[str]) -> bool:
        if origin in (None, ""):
            return True
        if origin == "null":
            # Opaque origins are only accepted with the unguessable relay token.
            return True
        try:
            parsed = urlsplit(origin)
            return (
                parsed.scheme == "http"
                and parsed.hostname in {"127.0.0.1", "localhost"}
                and parsed.username is None
                and parsed.password is None
            )
        except ValueError:
            return False

    def _is_loopback_client(self) -> bool:
        try:
            local = ipaddress.ip_address(self.client_address[0]).is_loopback
        except ValueError:
            return False
        return local and self._is_allowed_origin(self.headers.get("Origin"))

    def _has_valid_token(self) -> bool:
        authorization = self.headers.get("Authorization", "")
        if authorization.startswith("Bearer "):
            supplied = authorization[7:].strip()
        else:
            # Keep accepting query tokens for already-installed older bridge scripts.
            supplied = parse_qs(urlsplit(self.path).query).get("token", [""])[0]
        expected = global_relay.token or ""
        return bool(expected) and hmac.compare_digest(supplied, expected)

    def _send_json(self, data: Dict[str, Any], status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        origin = self.headers.get("Origin")
        if origin == "null" and self._has_valid_token():
            self.send_header("Access-Control-Allow-Origin", "null")
            self.send_header("Vary", "Origin")
        elif origin and origin != "null" and self._is_allowed_origin(origin):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> Optional[Dict[str, Any]]:
        raw_length = self.headers.get("Content-Length", "0")
        try:
            content_length = int(raw_length)
        except (TypeError, ValueError):
            self._send_json({"status": "error", "error": "Invalid Content-Length."}, 400)
            return None
        if content_length < 0 or content_length > MAX_REQUEST_BYTES:
            self._send_json({"status": "error", "error": "Request body is too large or invalid."}, 413)
            return None
        try:
            raw = self.rfile.read(content_length) if content_length else b"{}"
            body = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json({"status": "error", "error": "Request body must be valid UTF-8 JSON."}, 400)
            return None
        if not isinstance(body, dict):
            self._send_json({"status": "error", "error": "JSON request body must be an object."}, 400)
            return None
        return body

    def _reject_unauthorized(self) -> bool:
        if not self._is_loopback_client():
            self._send_json({"status": "error", "error": "Local clients and localhost origins only."}, 403)
            return True
        if not self._has_valid_token():
            self._send_json({"status": "error", "error": "Missing or invalid relay token."}, 401)
            return True
        return False

    def do_OPTIONS(self) -> None:
        if self._reject_unauthorized():
            return
        self.send_response(204)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        origin = self.headers.get("Origin")
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("Connection", "close")
        self.end_headers()

    def do_GET(self) -> None:
        if self._reject_unauthorized():
            return
        if urlsplit(self.path).path in ("/status", "/health"):
            self._send_json(state.snapshot())
        else:
            self._send_json({"status": "error", "error": "Not found."}, 404)

    def do_POST(self) -> None:
        if self._reject_unauthorized():
            return
        path = urlsplit(self.path).path
        body = self._read_json()
        if body is None:
            return
        if path == "/poll":
            state.mark_connected(body.get("client_info"))
            self._send_json({"command": state.pop_pending_command()})
        elif path == "/result":
            accepted = state.set_command_response(body)
            self._send_json(
                {"status": "received" if accepted else "ignored", "accepted": accepted},
                200 if accepted else 202,
            )
        else:
            self._send_json({"status": "error", "error": "Unknown endpoint."}, 404)


class RelayServer:
    def __init__(self, port: int = DEFAULT_PORT, token: Optional[str] = None) -> None:
        self.port = port
        self.token = token
        self.server: Optional[ThreadingHTTPServer] = None
        self.thread: Optional[threading.Thread] = None

    def start(self) -> None:
        if self.server is not None:
            return
        try:
            server = ThreadingHTTPServer(("127.0.0.1", self.port), RelayRequestHandler)
        except OSError as exc:
            raise RuntimeError(f"Could not start LibreSprite relay on 127.0.0.1:{self.port}: {exc}") from exc
        server.daemon_threads = True
        self.server = server
        self.thread = threading.Thread(target=server.serve_forever, name="libresprite-mcp-relay", daemon=True)
        self.thread.start()

    def stop(self) -> None:
        server = self.server
        if server is None:
            return
        self.server = None
        server.shutdown()
        server.server_close()
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2.0)
        self.thread = None


global_relay = RelayServer()
_relay_start_lock = threading.Lock()


def ensure_relay_running(port: int = DEFAULT_PORT) -> None:
    """Start the relay and rotate it if the persisted bridge token changed."""
    global global_relay
    with _relay_start_lock:
        token = get_relay_token()
        if global_relay.server is not None and global_relay.token == token:
            return
        if global_relay.server is not None:
            global_relay.stop()
        global_relay = RelayServer(port=port, token=token)
        global_relay.start()
