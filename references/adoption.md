# Adopt SDD in a project

## Create the planning structure

Copy [the planning skeleton](../assets/templates/planning/) to the project's `.planning/` directory. Fill project `intent.md` and `constitution.md`. Copy `milestones/_template/intent.md`, `design.md` and `spec.md` to `milestones/M0/`. Copy `index.md` into `M0/bolts/000-index.md` and `bolt.md` into `M0/bolts/m0-001-task-name.md`. Replace `{{Mn}}` with M0 and `{{mn}}` with m0, set the title and scope, and repeat for later milestones. Allocate new bolt numbers within each milestone.

```text
.planning/
  intent.md
  constitution.md
  milestones/
    M0/
      intent.md
      design.md
      spec.md
      bolts/
        000-index.md
        m0-001-task-name.md
    M1/
      intent.md
      design.md
      spec.md
      bolts/
        000-index.md
        m1-001-task-name.md
    _template/
      bolt.md
      design.md
      index.md
      intent.md
      spec.md
```

M0 establishes the project foundation. Later milestones describe their own outcomes. The design file captures architecture and its decisions. Include all specification sections shown in the template. Each milestone owns its bolts and index. Use existing test, issue, review and release tooling alongside these records. Merge the [contributor guidance](../assets/templates/AGENTS.md) into the project's contributor instructions. Optional [decision](../assets/templates/adr.md), [eval](../assets/templates/evals.md) and [release](../assets/templates/release.md) records can be linked where useful.

## Expose one skill to both tools

Keep one canonical `spec-driven-development/` directory. Put a copy or link to the whole directory at `.agents/skills/spec-driven-development/` for Codex and `.claude/skills/spec-driven-development/` for Claude Code. Use copies on platforms where directory links are unavailable and refresh both from the same source. Invoke with `$spec-driven-development` in Codex or `/spec-driven-development` in Claude Code. For project-wide instructions, Codex uses `AGENTS.md`. For Claude Code, merge the same guidance into `CLAUDE.md` or import it with `@AGENTS.md`. [Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Claude Code skills](https://code.claude.com/docs/en/skills) · [Claude Code memory](https://code.claude.com/docs/en/memory)

## Enable the session hooks where supported

The optional hooks read a short JSON configuration and add its paths to assistant context at session startup or resume. They exit quietly if the project has no SDD configuration. The sample shell commands target POSIX shells. On other platforms, use the platform's command syntax and retain the same Python arguments.

1. Put the [hook configuration template](../assets/hooks/spec-driven-development.json) at `.spec-driven-development.json` in the adopting project and set its paths.
2. Merge the event entries from [Claude settings](../assets/hooks/claude-settings.json) into `.claude/settings.json` and from [Codex hooks](../assets/hooks/codex-hooks.json) into `.codex/hooks.json`. Keep existing hook entries. The commands assume the skill is installed in the locations above.
3. Start or resume a session from the project and use the client's hook review/trust mechanism where required. The Codex CLI exposes `/hooks` for review. [Claude Code hooks](https://code.claude.com/docs/en/hooks) · [Codex hooks](https://learn.chatgpt.com/docs/hooks)

## Validate milestone records

The hooks and checker use Python 3.9+ and its standard library. Run from the project root, substituting the installed script path as needed.

```sh
python3 .agents/skills/spec-driven-development/scripts/main.py check .planning/milestones/M0
python3 .agents/skills/spec-driven-development/scripts/main.py check .planning/milestones/M0 --stage verify
```

The plan stage checks document and work status values, the project and milestone files, specification sections, criterion IDs, bolt filenames and metadata, index consistency, checkbox structure and criterion coverage. Each acceptance criterion needs a `- Verification:` description. Add an Evidence metadata bullet containing a Markdown link to a project-relative file under a criterion when a result is available. The verify stage requires those linked files to exist and all bolts to be complete. It checks checked completion items and unresolved remaining work. Execute the actual project tests and review evidence as part of the release process.

Use `--root` when running outside the project or choosing a boundary inside a larger repository. Keep evidence paths project-relative with forward slashes. For a non-Git project, start Codex at the project root when using the sample hook. Existing directories with `tasks.md` and `trace.json` remain readable by the legacy checker. New planning uses the structure above.

See [workflow status values](workflow.md#status-values) for the allowed values for each file type. Set the initial status when copying a template and update it as work or review progresses.
