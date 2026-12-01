# Adaptation: Cursor, Devin Desktop, Copilot, Antigravity, and Other IDE Agents

These tools changed shape during 2026. Most of them now read Agent Skills directories natively, most have a hook system, and several have subagents. The rules file is no longer the only way in. Three port strategies, in the order to try them:

- **Skills (first choice where the tool reads them)**: install the bundle as a skill with `npx skills add <owner>/<repo>`, or copy it into a skills directory the tool reads. The table below says which directories each tool loads. The agent then pulls chapters on demand, as it does in Claude Code.
- **Simple rules file**: put the self-contained [dist/single-file.md](../dist/single-file.md) in the rules location and stop. No repo docs, no routing, done in two minutes. This is what [QUICKSTART.md](../QUICKSTART.md) prescribes for a tool with no skills support, and it is the right always-on companion to a skills install.
- **Full rules port (detailed below)**: SKILL.md becomes the rules file, the bundle lands in `docs/operant/`, and the routing table points at it. Worth it when the tool reads workspace files reliably and has no skills support.

A skills install or a rules file carries the prose and none of the gates. The gate scripts in `enforcement/` are wired through each tool's own hook system, and those systems differ; see "Hooks by tool" below.

## Rules files and skills directories by tool

Checked against each vendor's documentation on 2026-12-01. Where a tool reads `AGENTS.md`, that file is the cheapest cross-tool home for the constitution: one file, every agent.

| Tool | Always-on rules file | Scoped rules | Reads `AGENTS.md` | Skills directories it loads |
|---|---|---|---|---|
| Cursor (its documentation now carries the Grok Build name; paths are unchanged) | `.cursor/rules/*.mdc` with `alwaysApply: true`; global "User Rules" under Customize, Rules | `.mdc` with `globs` or a `description` the agent matches | Yes, root and subdirectories | `.agents/skills/`, `.cursor/skills/`, and for compatibility `.claude/skills/` and `.codex/skills/` |
| Devin Desktop (formerly Windsurf) | `.devin/global_rules.md`, or `.devin/rules/*.md` with `trigger: always_on`; the same two under `~/.devin/` for every project; legacy `.windsurf/rules/*.md`, `.windsurf/global_rules.md` and `.windsurfrules` are imported by default | `trigger: glob` with `globs`; `model_decision`; `manual` | Yes, the project-root file is always on | `.devin/skills/`, `.agents/skills/`, `.windsurf/skills/`, `.kiro/skills/` |
| GitHub Copilot | `.github/copilot-instructions.md` | `.github/instructions/*.instructions.md` with an `applyTo` glob in frontmatter | Yes. Copilot CLI also reads `CLAUDE.md` and `GEMINI.md`, combines what applies, and defines no precedence between the files, so they must not conflict | `.github/skills/`, `.claude/skills/`, `.agents/skills/` |
| Antigravity (replaced Gemini CLI) | `AGENTS.md` or `GEMINI.md` at each directory level up to the repository root; `.agents/rules/*.md`; global files under `~/.gemini/` | by directory | Yes | `~/.agents/skills/` |
| Cline | `.clinerules/` (or `.cline/rules/`) folder; global rules under the Cline Rules directory | per-file inside the folder | Yes, workspace root and `~/.agents/AGENTS.md` | `.cline/skills/`, `.clinerules/skills/`, `.claude/skills/`; a global skill wins over a project skill of the same name |
| Kiro | `.kiro/steering/*.md` with `inclusion: always` (default); global `~/.kiro/steering/` | `inclusion: fileMatch` with `fileMatchPattern`; `manual`; `auto` | Yes, always included | `.kiro/skills/`, and `.agents/skills/` from Kiro CLI 3.7.1 |
| Any tool that reads it | `AGENTS.md` at the repository root | nested `AGENTS.md` in subdirectories | the convention itself | |

Five cautions.

- **Windsurf is gone as a product name.** Cascade was removed in Devin Desktop 3.9.19 on 2026-09-08, and Devin Local is the only agent there. The vendor's current pages state no character limit for a rule file; earlier versions of this guide cited 12,000 and 6,000 characters, which could not be confirmed on 2026-12-01. Keep rules short, and prefer the one-page edition if a file is cut off.
- **Gemini CLI was replaced by Antigravity CLI** on 2026-06-18 for unpaid-tier and Google One users, per the Gemini CLI documentation. Antigravity cuts off any single rule file over 24,000 bytes, so both compiled editions fit.
- **Roo Code is archived.** Its repository became read-only on 2026-05-15. Its rules lived in `.roo/rules/`, not in Cline's folders. Do not plan a new deployment on it.
- **Kiro custom agents do not load steering files automatically.** List the steering file in the custom agent's `resources`, or put the constitution in `AGENTS.md`, which Kiro always includes.
- **Copilot is changing underneath.** The VS Code Local harness is scheduled for removal in February 2027. In a managed organization, the `strictPluginOnlyCustomization` setting blocks standalone skills, custom agents, hooks and MCP servers from user and project sources; the rules-file route survives it, and the skills and hooks routes do not.

## Hooks by tool

The gate scripts read a JSON event on stdin and answer with an exit code or JSON, which is the Claude Code contract ([../enforcement/claude-code-hooks.md](../enforcement/claude-code-hooks.md)). Each tool below has its own config file, its own deny shape, and its own answer to "what happens when the hook fails". Read the vendor's hook page before wiring a gate, and test a deny end to end; a gate that the tool ignores is worse than no gate, because it looks like a defense.

| Tool | Hook config | Can a hook ask the human? | When the hook fails |
|---|---|---|---|
| Cursor | `.cursor/hooks.json`; exit 2 denies | `ask` is accepted by the schema and not enforced before a tool call | proceeds, unless `failClosed: true` |
| Devin Desktop | `.devin/hooks.v1.json`; answers `approve` or `block` | no | proceeds, unless `fail_closed: true` |
| GitHub Copilot | `.github/hooks/*.json`; default timeout 30 seconds | the cloud agent treats `ask` as a deny, because nobody is there to answer | check the vendor page |
| Antigravity | `.agents/hooks.json` | no | any non-zero exit is logged and ignored, so exit 2 does not deny |
| Kiro | `.kiro/hooks/*.json`; a pre-tool hook can allow, ask, or deny | yes | check the vendor page |
| Cline | plugin callbacks in its SDK, not shell hooks | no | the gate scripts do not port; the vendor calls its plugin isolation crash isolation, not a security boundary |
| Codex CLI | `.codex/hooks.json`; see [codex.md](codex.md) | no | see [codex.md](codex.md) |

Where a hook cannot hand the decision to a human, the confirmation rides the denial reason: the gate denies with the informing text, the user approves in chat, and the agent proposes the call again.

## Cursor

**Project Rules** (`.cursor/rules/`, versioned with the repo):

```
.cursor/rules/operant.mdc        SKILL.md content, with MDC frontmatter
docs/operant/                    the full bundle (references/, playbooks/, checklists/, examples/)
```

In `operant.mdc`, set the rule to always-apply:

```
---
description: Operant operating discipline
alwaysApply: true
---
<paste SKILL.md body here>
```

Then rewrite SKILL.md's routing table to point at `docs/operant/...` paths and add one line: "When a situation matches a chapter in the routing table, read that file before proceeding." Cursor's agent can read workspace files, so the progressive-disclosure design survives intact. A plain `.md` file in `.cursor/rules/` is ignored; the extension must be `.mdc`.

Glob-scoped rules replicate playbook routing mechanically. Split hot playbooks into their own `.mdc` files with `globs` frontmatter, for example `globs: ["**/*.test.*"]` for the testing rules and `**/migrations/**` for the migration playbook, so they load only when matching files are touched. The always-on budget then stays at the constitution.

For global application, paste the single-file edition into User Rules (Customize, Rules). It applies to all projects. The bundle's files are not guaranteed to exist in every project, so a self-contained rule is the right shape there; a global rule may still tell the agent to read `docs/operant/` when present.

Because Cursor loads `.claude/skills/` for compatibility, a project that already carries the bundle for Claude Code needs no second copy: add the always-on rule and the skill is found.

## Devin Desktop

Put the SKILL.md body in `.devin/global_rules.md`, or in a file under `.devin/rules/` with `trigger: always_on`, with the bundle in `docs/operant/` and the routing table pointed at those paths. A project that still has `.windsurf/rules/` keeps working, because the legacy files are imported by default. If a rule file is cut off, keep the Ten Principles and the routing table and drop the session-shape and calibration prose, because the chapters cover them.

One behavior to plan for: local sessions run in a background process and survive closing the client. A closed window is not a stopped agent. Stop the session itself before assuming nothing is running.

## GitHub Copilot (agent mode)

`.github/copilot-instructions.md` is the auto-loaded location. Use the single-file edition there, or the SKILL.md body plus `docs/operant/` for the full port. Path-specific files under `.github/instructions/` with an `applyTo` glob give Copilot the same scoped routing Cursor gets from `globs`. Treat the instructions file as size-constrained; long instruction files get diluted in practice even without a published hard limit. If you must cut, keep all ten principles (trimmed to their bold first sentences if needed), then the routing table, then everything else.

Copilot CLI combines every instruction file that applies and sets no order between them, so put the constitution in one of them only.

## Generic recipe for anything with a rules file

1. **Core into the rules file**: SKILL.md body into whatever auto-loads (`AGENTS.md`, `.rules`, a system-prompt field).
2. **Bundle into repo docs**: the full tree at a stable path (`docs/operant/` by convention), or into a skills directory the tool reads.
3. **Rewire the routing table** to those paths, with the one-line consultation instruction.
4. **Verify the wiring**: fresh session, ask "what operating discipline are you under?", then watch one real task for the two easiest tells: does it lead with the outcome, and does it stop asking permission for reversible work?

## What still degrades outside Claude Code

Be honest about the port's limits so you can compensate:

- **Gates are not installed by any of these routes.** Until a gate is wired through the tool's own hooks and a deny has been tested, the behavioral rules are the whole defense. The [safety.md](../references/safety.md) tiers compensate behaviorally: the agent asks in chat before Tier 3 actions even when the tool would not force it.
- **Subagents vary.** Cursor, Copilot, Kiro, Antigravity and Codex have their own. Where a tool has none, [delegation-and-multiagent.md](../references/delegation-and-multiagent.md) mostly does not apply, and the context-management chapter matters more, because without delegation a sweep floods the main context.
- **Permission defaults vary, and some start permissive.** Cline's command line starts one-shot runs (a prompt argument or piped input) in its auto-approving mode from CLI 3.0.75. Check each tool's starting mode before running it unattended, and use its own guardrail settings as backup.
- **Rules-size ceilings**: when truncation looms, cut in this order: examples, then playbooks, then references, then the routing table, and never the Ten Principles.

## Team rollout note

Committing the rules file and `docs/operant/` to the repo applies the discipline to every teammate's agent automatically. That is a feature and a courtesy issue: mention it in the PR description. Teammates should know their agent's behavior is about to change, and the bundle's README gives them the why.
