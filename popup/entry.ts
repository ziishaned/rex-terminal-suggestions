import { appendFile } from "node:fs/promises";
import path from "node:path";
import { Command } from "commander";
import { render } from "./ui/ui-root.js";
import { setupZshDotfiles, Shell, zdotdir } from "./utils/shell.js";

await setupZshDotfiles();
// One empty field separates command names from literal alias name/value pairs.
await appendFile(path.join(zdotdir, ".zshrc"), [
  "",
  "() {",
  '  builtin print -rN -- "${(@k)commands}" "${(@k)builtins}" "${(@k)functions}" "" "${(@kv)aliases}" >| "$1.tmp" &&',
  '    command mv -f -- "$1.tmp" "$1"',
  '} "${${(%):-%x}:h}/commands"',
  "",
].join("\n"));
await render(new Command(), Shell.Zsh, false, true);
