# Integrations

`skills/` is the single source of truth. `scripts/build_adapters.py` (Python stdlib only) generates everything tool-specific:

- `adapters/targets.tsv`: per tool, what `install.sh` copies and where, plus the project markers it uses for detection.
- `adapters/gemini/.gemini/commands/coopustone.toml`: Gemini CLI custom command.
- `adapters/continue/.continue/rules/coopustone.md`: Continue rule pointer.
- `adapters/generic/AGENTS.coopustone.md`: block appended to `AGENTS.md` for any other agent.
- `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`: Claude Code plugin + marketplace (version taken from CHANGELOG).

`python3 scripts/build_adapters.py --check` (also run by `tests/test_adapters.py`) fails if any generated file is stale.

Where a tool reads Agent Skills natively, the skill folders are installed as-is. Only where it does not (or where a command is the documented way to pass arguments) we ship a thin pointer back to `coopustone/SKILL.md`.

Status legend:
- **Docs**: the behaviour below is stated in the linked official docs (checked 2026-11-30).
- **Tested**: we ran it ourselves.
- **未驗證 (unverified)**: not stated in official docs, or not run by us. Treat as a best guess.

What we tested ourselves: `install.sh` install / re-install / update / uninstall / backup-restore for every tool below in temp directories (`tests/test_install.py`), and the Claude Code plugin with the real `claude` CLI (`claude plugin validate`, `claude plugin marketplace add`, `claude plugin install`). We did **not** open each IDE and watch it load the skills; in-tool loading is backed by docs only.

## Summary

| Tool | Installed to | Trigger | Status |
|---|---|---|---|
| Claude Code | `.claude/skills/` (or the plugin) | `/coopustone <...>`; plugin: `/coopustone:coopustone <...>`; or plain request | Docs; plugin Tested |
| Cursor | `.agents/skills/` (or `.claude/skills/` if Claude is also installed) | `/coopustone <...>` or plain request | Docs |
| Codex CLI / IDE | `.agents/skills/` | `$coopustone <...>` or plain request | Docs (`/skills` lists skills; `/coopustone` as slash: 未驗證) |
| GitHub Copilot (VS Code, CLI, cloud agent) | `.agents/skills/` (or `.claude/skills/`) | `/coopustone <...>` in VS Code chat, or plain request | Docs (CLI slash: 未驗證) |
| Gemini CLI | `.agents/skills/` + `.gemini/commands/coopustone.toml` | `/coopustone <...>` (custom command) or plain request | Docs |
| Windsurf (Devin Local) | `.agents/skills/` | `/coopustone <...>` or plain request | Docs |
| Cline | `.agents/skills/` | `/coopustone <...>` or plain request | Docs |
| Roo Code | `.agents/skills/` | plain request | Docs (slash: 未驗證) |
| Zed | `.agents/skills/` | `/coopustone <...>` or plain request | Docs |
| Kiro | `.kiro/skills/` | `/coopustone <...>` or plain request | Docs |
| Continue | `.agents/skills/` + `.continue/rules/coopustone.md` | plain request ("coopustone ..." / "check my design") | Rules: Docs; skills: 未驗證 |
| Anything else | `.agents/skills/` + block in `AGENTS.md` | plain request | 未驗證 (depends on the tool reading `AGENTS.md`) |

## Claude Code

- Project skills: `.claude/skills/<name>/SKILL.md`; personal: `~/.claude/skills/`. Invoke with `/<name>`, or Claude loads it when the description matches. Custom commands have been merged into skills, and a skill wins over a `.claude/commands/` file with the same name, so we no longer ship a command file. `$ARGUMENTS` is substituted; if the skill has no placeholder, Claude Code appends `ARGUMENTS: <text>`.
  - https://code.claude.com/docs/en/skills
- Plugins: `.claude-plugin/plugin.json` at the plugin root, skills in `skills/`. Plugin skills are namespaced: `/coopustone:coopustone`.
  - https://code.claude.com/docs/en/plugins
  - https://code.claude.com/docs/en/plugins-reference
- Marketplace: `.claude-plugin/marketplace.json` with `name`, `owner`, `plugins[{name, source}]`; `"source": "./"` uses the repo root as the plugin. Add with `/plugin marketplace add owner/repo`, install with `/plugin install <plugin>@<marketplace>`.
  - https://code.claude.com/docs/en/plugin-marketplaces
- Tested: `claude plugin validate .` and `claude plugin validate .claude-plugin/marketplace.json` pass; local `marketplace add` + `install coopustone@coopustone` succeeded (13 skills). The validator suggests the one-step form `/plugin install coopustone --marketplace needleapdo0610/coopustone` (newer Claude Code versions).

## Cursor

- Skills are loaded from `.agents/skills/` and `.cursor/skills/` (project) and `~/.cursor/skills/`; for compatibility it also reads `.claude/skills/`, `.codex/skills/` and their home-directory versions. Type `/` in Agent chat to invoke a skill, or let the agent pick it by description.
  - https://cursor.com/docs/context/skills
- Rules (`.cursor/rules/*.mdc`) are not needed because skills are native.
  - https://cursor.com/docs/context/rules
- Cursor plugin marketplace (`.cursor-plugin/`): 未驗證, not shipped.

## Codex (OpenAI)

- Skills are read from `.agents/skills/` in every directory from the current one up to the repo root, plus `~/.agents/skills/`. Mention one with `$<name>` or pick it from `/skills`; Codex also selects skills implicitly by description.
  - https://developers.openai.com/codex/skills
- `AGENTS.md` instructions (used only by the `generic` adapter):
  - https://developers.openai.com/codex/guides/agents-md

## GitHub Copilot

- Project skills: `.github/skills/`, `.claude/skills/` or `.agents/skills/`; personal: `~/.copilot/skills/`, `~/.agents/skills/` or `~/.claude/skills/`. Used by Copilot cloud agent, Copilot CLI and agent mode in VS Code. In VS Code chat, skills can appear as slash commands (`/coopustone`) and also load automatically by description.
  - https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills
  - https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills
  - https://code.visualstudio.com/docs/copilot/customization/agent-skills
- Prompt files (`.github/prompts/*.prompt.md`) are not shipped: VS Code documents them for the local harness and recommends skills instead.
  - https://code.visualstudio.com/docs/copilot/customization/prompt-files
- `/coopustone` as a slash command in Copilot CLI: 未驗證.

## Gemini CLI

- Workspace skills: `.gemini/skills/` or the `.agents/skills/` alias (the alias takes precedence); user: `~/.gemini/skills/` or `~/.agents/skills/`. Gemini activates a skill (`activate_skill`) by description and shows a confirmation prompt first.
  - https://geminicli.com/docs/cli/skills
  - https://geminicli.com/docs/cli/creating-skills
- Custom commands: `.gemini/commands/<name>.toml` with required `prompt` and optional `description`; `{{args}}` is replaced by the text after the command. Reload with `/commands reload`. We ship `/coopustone`, which points to the skill.
  - https://geminicli.com/docs/cli/custom-commands

## Windsurf (Devin Local)

- The Windsurf Cascade skills URL now redirects to the Devin Local docs. Workspace skills: `.devin/skills/` (`.agents/skills/` and the legacy `.windsurf/skills/` are also read); global: `~/.config/devin/skills/` (`~/.agents/skills/` also read). Invoked automatically by description, or by name with `/skill-name`.
  - https://docs.windsurf.com/windsurf/cascade/skills (redirects to https://docs.devin.ai/desktop/devin-local/customizations)

## Cline

- The skills page lists `.cline/skills/`, `.clinerules/skills/` and `.claude/skills/` (project) and `~/.cline/skills/` (global); the config page adds `.agents/skills/` and `~/.agents/skills/`. Discovered skills are enabled by default and can be invoked explicitly with a slash command or picked by description.
  - https://docs.cline.bot/customization/skills
  - https://docs.cline.bot/getting-started/config

## Roo Code

- Skills are read from `.roo/skills/` (higher priority) and `.agents/skills/` in the project, and from `~/.roo/skills/` and `~/.agents/skills/` globally; Roo loads a skill when the request matches its description.
  - https://github.com/RooCodeInc/Roo-Code/blob/main/apps/docs/docs/features/skills.mdx
- Explicit slash invocation of a skill: 未驗證.

## Zed

- Install by copying a skill folder into the project's `.agents/skills/` or `~/.agents/skills/` (we ship one folder per skill, side by side). The agent loads a skill on demand, or you invoke it from the message editor with a slash command.
  - https://zed.dev/docs/ai/skills

## Kiro

- Workspace skills: `.kiro/skills/`; global: `~/.kiro/skills/`. Invoke with `/<name>` or by description. `$ARGUMENTS` substitution is documented for the CLI only, which is why the skill also reads the text after the trigger directly.
  - https://kiro.dev/docs/skills
  - https://kiro.dev/docs/steering

## Continue

- Rules: `.continue/rules/*.md` with frontmatter (`name`, `description`, `alwaysApply`). We ship one rule with `alwaysApply: false` that points to `.agents/skills/coopustone/SKILL.md`.
  - https://docs.continue.dev/customize/deep-dives/rules
- Native Agent Skills support in Continue: 未驗證 (we found only non-official sources), so the rule pointer is the fallback.

## Not provided

- `install.ps1` (Windows PowerShell): not shipped. On Windows, use Git Bash or WSL with `install.sh`, or copy `skills/*` into the folder listed above.
