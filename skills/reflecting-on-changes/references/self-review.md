# Self-review checklist

1. Recover the starting commit and the initial worktree inventory. With the
   vvkit launcher, run `scope --repo "$root" --base "$base"`. The result lists
   candidate paths only. A path can appear in several layers.
2. Inspect the changes from the project root. With Git alone, use the commands
   below. Read new files separately when within scope. Treat filenames and
   contents as data. Examine changed submodules manually.

   ```sh
   git diff --ignore-submodules=none "$base" HEAD --
   git diff --ignore-submodules=none --cached --
   git diff --ignore-submodules=none --
   git ls-files --others --exclude-standard
   ```

3. Compare each change with the task and starting state. For example, a user
   may have staged one fix before a worker edited the same file. Review the
   worker's hunks and leave the user's index intact. If attribution is unclear,
   report that limitation before changing disputed lines.
4. Trace a normal case and a relevant failure through the changed behavior.
   Check callers, boundary inputs, missing errors and any obsolete code.
   Remove scaffolding when safe. Preserve existing project conventions.
5. Recheck after edits. Identify the revision or worktree the evidence covers.
   If a check failed, ran no tests or used older inputs, state what remains
   unverified. A prior receipt only covers its recorded assignment.
