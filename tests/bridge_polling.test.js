import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";

const bridgeSource = fs.readFileSync(
  new URL("../libresprite_game_mcp/bridge/libresprite_mcp_bridge.js", import.meta.url),
  "utf8",
);

function makeHarness(modern) {
  const fetches = [];
  const timers = [];
  const yields = [];
  const values = new Map();
  const dialog = { addLabel() {}, addButton() {}, show() {}, close() {} };
  const app = {
    activeSprite: { width: 16, height: 16, colorMode: "rgba", layerCount: 1, filename: "test.ase" },
    createDialog() { return dialog; },
    yield(event, cycles) { yields.push({ event, cycles }); },
  };
  const storage = { fetch(...args) { fetches.push(args); }, get(key) { return values.get(key) ?? ""; } };
  const context = { app, storage, clearTimeout() {}, JSON, Number, String, isFinite };
  if (modern) {
    context.setTimeout = (callback, delay) => { timers.push({ callback, delay }); return timers.length; };
  }
  vm.createContext(context);
  vm.runInContext(bridgeSource, context, { filename: "libresprite_mcp_bridge.js" });
  return { context, fetches, timers, yields, values };
}

test("LibreSprite 1.3 setTimeout polling stays single-flight and retries", () => {
  const h = makeHarness(true);
  h.context.onEvent("init");
  h.context.mcpBridge.start();
  assert.equal(h.fetches.length, 1);
  h.context.mcpBridge.poll();
  assert.equal(h.fetches.length, 1);
  h.values.set("mcp_poll_status", "200");
  h.values.set("mcp_poll", JSON.stringify({ command: null }));
  h.context.onEvent("mcp_poll_fetch");
  assert.equal(h.timers.length, 1);
  assert.equal(h.timers[0].delay, 250);
  h.timers.shift().callback();
  assert.equal(h.fetches.length, 2);
  h.context.mcpBridge.stop();
  assert.equal(h.context.mcpBridge.connected, false);
});

test("LibreSprite 1.2 app.yield event fallback continues polling", () => {
  const h = makeHarness(false);
  h.context.onEvent("init");
  h.context.mcpBridge.start();
  assert.equal(h.fetches.length, 1);
  h.values.set("mcp_poll_status", "200");
  h.values.set("mcp_poll", JSON.stringify({ command: null }));
  h.context.onEvent("mcp_poll_fetch");
  assert.deepEqual(h.yields, [{ event: "mcp_next_tick", cycles: 6 }]);
  h.context.onEvent("mcp_next_tick");
  assert.equal(h.fetches.length, 2);
});

test("reconnect does not overlap an outstanding request", () => {
  const h = makeHarness(true);
  h.context.onEvent("init");
  h.context.mcpBridge.start();
  h.context.mcpBridge.stop();
  h.context.mcpBridge.start();
  assert.equal(h.fetches.length, 1);
  h.values.set("mcp_poll_status", "503");
  h.values.set("mcp_poll", "");
  h.context.onEvent("mcp_poll_fetch");
  assert.equal(h.timers.length, 1);
  assert.equal(h.timers[0].delay, 1000);
});
