import { Shell } from "../utils/shell.js";
import { escapePath } from "./utils.js";

export function withBranchDeleteCompletions(git: Fig.Subcommand, cwd: string): Fig.Subcommand {
  const branches: Fig.Generator = {
    // A slash is part of the branch name, even if a directory has the same name.
    getQueryTerm: token => token,
    custom: async (tokens, execute) => {
      const remote = tokens.includes("-r") || tokens.includes("--remotes");
      const { stdout, status } = await execute({
        command: "git",
        cwd,
        args: [
          "--no-optional-locks", "for-each-ref",
          // Omit symbolic refs and branches checked out in any worktree.
          "--format=%(if)%(symref)%(worktreepath)%(then)%(else)%(refname:lstrip=2)%(end)",
          remote ? "refs/remotes/" : "refs/heads/",
        ],
      });
      if (status !== 0) return [];
      return stdout.split("\n").filter(Boolean).map(name => ({
        name,
        insertValue: escapePath(name, Shell.Zsh) + " ",
      }));
    },
  };

  return {
    ...git,
    subcommands: git.subcommands?.map(command => {
      if (command.name !== "branch") return command;
      return {
        ...command,
        options: command.options?.map(option => {
          const names = Array.isArray(option.name) ? option.name : [option.name];
          if (!names.includes("-d") && !names.includes("-D")) return option;
          return { ...option, args: { ...option.args, isVariadic: true, generators: branches } };
        }),
      };
    }),
  };
}
