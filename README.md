# Terminal Suggestions for Rex

I liked how VS Code shows suggestions as you type in the terminal, so I built something similar for Rex. Type `git ch` and you'll see commands like `checkout` and `cherry-pick`, along with the arguments they take.

![Typing git ch in Rex with checkout highlighted in the suggestions](docs/popover.png)

Use **↑** and **↓** to highlight a suggestion. Press **Enter** to insert it. You can keep editing or press **Enter** with the list closed to run the command. **Tab** also inserts a suggestion, and **Esc** closes the list and keeps what you've typed. To clear the screen, type `cle`, highlight `clear`, and press **Enter** once.

It picks up aliases from your zsh profile too. If you have `alias gst='git status'`, typing `gst` shows `git status` on the right. Press **Enter** to run the highlighted alias immediately, or **Tab** to fill it in and keep editing.

Inside a Git repo, type `git checkout` followed by a space to see your branches. To browse folders, type `cd` followed by a space. Press **Enter** on a folder to add it to the path and see its subfolders. When you reach the folder you want, press **Esc** if the list is open, then **Enter** to run `cd`.

## Install

You'll need Rex, zsh, Node.js 22, npm, and `patch` on macOS or Linux. From the plugin directory, install the dependencies and build the plugin.

```sh
npm ci
npm run build
```

Next, link the plugin into your Rex config directory. If you use a custom `REX_CONFIG`, the link belongs next to that file.

```sh
rex_dir="${XDG_CONFIG_HOME:-$HOME/.config}/rex"
if [ -n "${REX_CONFIG:-}" ]; then
    rex_dir=$(dirname "$REX_CONFIG")
fi
mkdir -p "$rex_dir"
if [ ! -e "$rex_dir/terminal_suggestions" ]; then
    ln -s "$PWD" "$rex_dir/terminal_suggestions"
fi
```

Load the plugin from Rex's `init.lua`.

```lua
require("terminal_suggestions.plugin")
```

Run `rex config check && rex config reload`, then choose **Terminal Suggestions: New Tab** from the command palette. You can also open one from the shell with `rex do terminal_suggestions_new_tab`. For remote Rex sessions, build and link the plugin on the host that runs the shell.

### Use it in every new tab on macOS

If you usually open tabs with **⌘T** or the **+** button, you can have them start with suggestions already on. Run this from the plugin directory and paste the output into **Settings → Terminal → Shell → Startup Command** in Rex.

```sh
printf '"%s/dist/node" "%s/dist/terminal.mjs"\n' "$PWD" "$PWD"
```

Open a new local tab and try `git ch`.

## How it works

The Lua action opens a tab in your current directory. It starts your interactive zsh with temporary startup files for that tab. The renderer draws the list above the prompt when there's room, or below it near the top of the terminal. When you dismiss the list, the text underneath reappears.

The suggestions come from Microsoft's inshellisense. During the build, `popup/inshellisense.patch` adds argument hints and fuzzy matching for subcommands and options to a temporary copy. [Upstream source](https://github.com/microsoft/inshellisense/tree/eede835d71e8b3e218d20501016b36db18dc238a) · [Upstream license](popup/INSHELLISENSE-LICENSE)

If you want to change how the popover looks, start with `popup/panel.ts`. Run `npm run build` after your edits and open a fresh suggestion tab to try them.

## Uninstall

If you changed **Startup Command**, clear it or put your previous command back. Remove the plugin's `require` line and any shortcut you added from `init.lua`, run `rex config reload`, then remove the `terminal_suggestions` symlink from your Rex config directory.

[MIT license](LICENSE)
