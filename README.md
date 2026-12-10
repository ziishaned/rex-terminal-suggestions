# Terminal Suggestions for Rex

Open the Rex command palette and choose **Terminal Suggestions: New Tab**. Type `git ch` to see a popover at the cursor with matching Git commands and their argument hints. The panel opens above the prompt when there is room and below it near the top of the pane.

![Git suggestions in a Rex pane](docs/popover.png)

| Key | Action |
| --- | --- |
| ↑ or ↓ | Move the highlight |
| Tab | Insert the highlighted suggestion and keep editing |
| Esc | Dismiss the popover and keep the typed text |
| Return | Run the command line |

Inside a repository, try `git checkout ` to see branch names. Type `cd ./` to browse directories. Suggestions use the current working directory. Command names come from the interactive zsh profile, including aliases and executables. For aliases, the popover shows the command on the right. Tab inserts the alias name.

## Install

Use macOS or Linux with Rex, zsh, Node.js 22, npm, and the standard `patch` utility. In the project directory, run:

```sh
npm ci
npm run build
rex_dir="${XDG_CONFIG_HOME:-$HOME/.config}/rex"
mkdir -p "$rex_dir"
if [ ! -e "$rex_dir/terminal_suggestions" ]; then
    ln -s "$PWD" "$rex_dir/terminal_suggestions"
fi
```

If you use a custom `REX_CONFIG`, place the link beside that file. Add this line to Rex’s `init.lua` and run `rex config check && rex config reload`.

```lua
require("terminal_suggestions.plugin")
```

You can also launch a suggestion tab from the shell with `rex do terminal_suggestions_new_tab`.

### Enable suggestions in every new local tab on macOS

In Rex, open **Settings → Terminal → Shell**. From the plugin directory, run the following command and paste its output into **Startup Command**.

```sh
printf '"%s/dist/node" "%s/dist/terminal.mjs"\n' "$PWD" "$PWD"
```

Open a tab with **⌘T** or the **+** button and type `git ch` to see suggestions.

## Implementation

The Lua action in `plugin.lua` opens a tab in the current directory. The tab runs the terminal renderer with your interactive login zsh. The renderer tracks terminal cells so it can restore the underlying output when you dismiss the panel. Its shell integration uses temporary, per-session startup files. Each remote host needs its own build and module link.

The popover layout is in `popup/panel.ts`. The build applies `popup/inshellisense.patch` to a temporary copy of the pinned MIT-licensed dependency. The patch adds inline argument signatures, fuzzy matching for subcommands and options, and placement above the prompt. Run `npm run build` after editing the renderer, then open a new suggestion tab. [Microsoft inshellisense source](https://github.com/microsoft/inshellisense/tree/eede835d71e8b3e218d20501016b36db18dc238a) · [License](popup/INSHELLISENSE-LICENSE)

To uninstall, first clear **Startup Command** if you set it for this plugin, or restore your previous command. Remove the `require` line and any shortcut you added, run `rex config reload`, then unlink `terminal_suggestions` from the Rex configuration directory.
