-- Load with require("terminal_suggestions.plugin") in Rex's init.lua.
local terminal = "com.superlogical.terminal"

-- Resolve the plugin on the host that runs the pane. A remote session can
-- have a different home directory from the machine that loaded this action.
local launch = [[
if [ -n "${REX_CONFIG:-}" ]; then
    rex_dir=$(dirname "$REX_CONFIG")
else
    rex_dir="${XDG_CONFIG_HOME:-$HOME/.config}/rex"
fi
plugin="$rex_dir/terminal_suggestions"
if [ ! -r "$plugin/dist/terminal.mjs" ]; then
    printf 'Build Terminal Suggestions in %s with npm ci and npm run build.\n' "$plugin" >&2
    exit 1
fi
if [ -x "$plugin/dist/node" ]; then
    exec "$plugin/dist/node" "$plugin/dist/terminal.mjs"
fi
exec node "$plugin/dist/terminal.mjs"
]]

rex.action {
    name = "terminal_suggestions_new_tab",
    title = "Terminal Suggestions: New Tab",
    run = function(ctx)
        local options = {
            shell = "none",
            command = { "/bin/sh", "-c", launch },
        }
        if ctx.block_id then
            local process = rex.block.call(terminal, "process", { block_id = ctx.block_id })
            if process and process.foreground then
                options.cwd = process.foreground.cwd
            end
            if not options.cwd then
                local location = rex.block.call(terminal, "pwd", { block_id = ctx.block_id })
                local cwd = location and location.pwd
                if cwd and cwd:sub(1, 7) == "file://" then
                    cwd = cwd:match("^file://[^/]*(/.*)$")
                    if cwd then
                        cwd = cwd:gsub("%%(%x%x)", function(byte)
                            return string.char(tonumber(byte, 16))
                        end)
                    end
                end
                if cwd and cwd:sub(1, 1) == "/" then options.cwd = cwd end
            end
        end
        return rex.session.new_window {
            layout = rex.layout.block { flavor = terminal .. ".shell", options = options },
        }
    end,
}
