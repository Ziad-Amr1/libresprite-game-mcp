///permission net.fetch
// LibreSprite Game MCP Bridge
// Localhost-only bridge with an explicit command allowlist. Never evaluates
// code supplied by an MCP client.

const MCP_ENDPOINT = "http://127.0.0.1:64823";
const MCP_RELAY_TOKEN = "__MCP_RELAY_TOKEN__";

var mcpBridge = {
    connected: false,
    pollKey: "mcp_poll",
    resultKey: "mcp_result",
    dialog: null,
    pollInFlight: false,
    pollTimer: null,

    init: function() {
        var self = this;
        this.dialog = app.createDialog("mcpBridgeDialog");
        this.dialog.title = "LibreSprite Game MCP";
        this.dialog.addLabel("Status: Ready to connect");
        this.dialog.addButton("Connect", function() {
            self.start();
        });
        this.dialog.addButton("Close", function() {
            self.stop();
            self.dialog.close();
        });
        this.dialog.show();
    },

    start: function() {
        if (this.connected) return;
        this.connected = true;
        this.poll();
    },

    stop: function() {
        this.connected = false;
        // Keep an outstanding fetch marked until its completion event arrives,
        // preventing a rapid reconnect from creating overlapping polls.
        if (this.pollTimer !== null) {
            clearTimeout(this.pollTimer);
            this.pollTimer = null;
        }
    },

    getSpriteInfo: function() {
        if (!app.activeSprite) return null;
        var sprite = app.activeSprite;
        return {
            width: sprite.width,
            height: sprite.height,
            colorMode: sprite.colorMode,
            layerCount: sprite.layerCount,
            filename: sprite.filename
        };
    },

    poll: function() {
        if (!this.connected || this.pollInFlight) return;
        this.pollInFlight = true;
        var info = this.getSpriteInfo();
        storage.fetch(
            MCP_ENDPOINT + "/poll",
            this.pollKey,
            "",
            "Authorization",
            "Bearer " + MCP_RELAY_TOKEN,
            "POST",
            JSON.stringify({ client_info: info }),
            "Content-Type",
            "application/json"
        );
    },

    scheduleNextPoll: function(delay) {
        var self = this;
        if (typeof setTimeout === "function") {
            this.pollTimer = setTimeout(function() {
                self.pollTimer = null;
                self.poll();
            }, delay);
        } else {
            // Compatibility with older LibreSprite versions where yield arguments work.
            app.yield("mcp_next_tick", 6);
        }
    },

    sendResult: function(commandId, resultData) {
        resultData.id = commandId;
        storage.fetch(
            MCP_ENDPOINT + "/result",
            this.resultKey,
            "",
            "Authorization",
            "Bearer " + MCP_RELAY_TOKEN,
            "POST",
            JSON.stringify(resultData),
            "Content-Type",
            "application/json"
        );
    },

    executeCommand: function(command) {
        var self = this;
        if (!command || typeof command.id !== "string") return;

        var params = command.params || {};
        var result = { status: "error", error: "Unsupported command." };

        try {
            switch (command.type) {
                case "get_sprite_info":
                    result = { status: "success", sprite: this.getSpriteInfo() };
                    break;

                case "get_preview":
                    if (app.activeImage) {
                        result = {
                            status: "success",
                            png_base64: app.activeImage.getPNGData(),
                            sprite: this.getSpriteInfo()
                        };
                    } else {
                        result = { status: "error", error: "No active image in canvas." };
                    }
                    break;

                case "create_sprite":
                    var width = Number(params.width);
                    var height = Number(params.height);
                    var colorMode = params.colorMode || "rgba";
                    if (!isFinite(width) || !isFinite(height) ||
                        Math.floor(width) !== width || Math.floor(height) !== height ||
                        width < 1 || width > 2048 || height < 1 || height > 2048) {
                        result = { status: "error", error: "Canvas dimensions must be integers from 1 to 2048." };
                        break;
                    }
                    if (["rgba", "grayscale", "indexed"].indexOf(colorMode) < 0) {
                        result = { status: "error", error: "Unsupported color mode." };
                        break;
                    }
                    app.command.NewFile({
                        width: width,
                        height: height,
                        colorMode: colorMode,
                        background: "transparent"
                    });
                    result = { status: "success", message: "Created new sprite " + width + "x" + height };
                    break;

                case "save":
                    if (app.activeSprite) {
                        // Save the active document only; the bridge cannot write an
                        // arbitrary path supplied by an untrusted client.
                        app.activeSprite.save();
                        result = { status: "success", message: "Saved active sprite." };
                    } else {
                        result = { status: "error", error: "No active sprite to save." };
                    }
                    break;

                default:
                    result = { status: "error", error: "Unsupported command type: " + command.type };
            }
        } catch (error) {
            result = { status: "error", error: String(error) };
        }

        self.sendResult(command.id, result);
    }
};

function onEvent(event) {
    if (event === "init") {
        mcpBridge.init();
    } else if (event === "mcp_poll_fetch") {
        mcpBridge.pollInFlight = false;
        var status = Number(storage.get(mcpBridge.pollKey + "_status"));
        var raw = storage.get(mcpBridge.pollKey);
        try {
            if (status >= 200 && status < 300) {
                var data = JSON.parse(raw);
                if (data && data.command) mcpBridge.executeCommand(data.command);
            }
        } catch (error) {
            // A scheduled retry restores the session after malformed responses.
        }
        if (mcpBridge.connected) {
            var delay = status >= 200 && status < 300 ? 250 : 1000;
            mcpBridge.scheduleNextPoll(delay);
        }
    } else if (event === "mcp_next_tick") {
        if (mcpBridge.connected) mcpBridge.poll();
    }
}
