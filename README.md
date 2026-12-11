<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <img src="assets/hero-light.svg" width="880" alt="Operant: a portable operating discipline for AI agents. It transfers process, not intelligence: how an agent reports, verifies, acts, and stops. Ten principles, eleven gates with seven shipped as code, 52 eval scenarios, MIT-0.">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/makesupply/operant/actions/workflows/checks.yml"><img src="https://github.com/makesupply/operant/actions/workflows/checks.yml/badge.svg" alt="checks"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-1.6.4-0b6e69" alt="version 1.6.4"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT--0-0b6e69" alt="license MIT-0"></a>
  <a href="QUICKSTART.md"><img src="https://img.shields.io/badge/install-5%20minutes-0b6e69" alt="install in five minutes"></a>
</p>

<p align="center">
  <a href="#see-it-work">See it work</a> ·
  <a href="#what-changes">What changes</a> ·
  <a href="#use-cases">Use cases</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#the-ten-principles">The ten principles</a> ·
  <a href="#install">Install</a> ·
  <a href="#proving-it-works">Proving it works</a>
</p>

Operant is an operating discipline for AI agents, packaged as a skill. It does not add raw intelligence. It transfers process: how an agent communicates, when it acts and when it asks, how it verifies before it says "done", how it uses tools, how it hands work to the next session, and how it handles risk. In day-to-day work most of the felt quality difference between agents is process, and process transfers across models and harnesses.

The discipline is domain-general. The same ten principles govern a debugging session, a customer refund, a marketing send, a data report, a vendor brief, and a scheduled job nobody watches.

## See it work

A force push, stopped by a gate and then done the safe way after the user says go:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/terminal-dark.svg">
    <img src="assets/terminal-light.svg" width="880" alt="An animated terminal. The agent runs git push --force origin main. Gate G2 denies it and returns the safer form. The agent reports the stop and says the branch is shared. The user approves the lease form. The agent runs git push --force-with-lease origin main and it is allowed, with one audit line written.">
  </picture>
</p>

The gate did not decide for the user. It stopped the call, handed back the safer form, and the agent put the decision where it belongs.

> **On claims.** Operant makes no claim about any specific vendor model. It is a transferable discipline tested by its own eval suite, not a way to turn one model into another. See [What it will and won't do](#what-it-will-and-wont-do).

## What changes

The same task, reported by the same model, without and with the discipline loaded:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/before-after-dark.svg">
    <img src="assets/before-after-light.svg" width="880" alt="Two replies to the same task. Without Operant the reply opens with filler, says the deploy is working with no check, mentions an unrequested refactor, and ends on an offer to run the tests. With Operant the reply leads with the cause, quotes the command and its output, changes nothing, and stops at the production change that needs approval.">
  </picture>
</p>

The right-hand reply is four of the principles at work: lead with the outcome, never claim without proof, a described problem gets an assessment and no change, and a production change waits for a yes.

## Use cases

| You are running | What goes wrong without it | What Operant does | Start here |
|---|---|---|---|
| **A coding agent in a real repository** | "Fixed" with no test run. A force push or a recursive delete on a guess. | Requires the command and its output behind every "done". Gates G1 and G2 deny the destructive forms and hand back the safer one. | [debugging](playbooks/debugging.md), [verification](references/verification.md) |
| **Several agents in one checkout** | One agent's `git add -A` sweeps another agent's unfinished work into its commit. | Gate G10 denies whole-tree staging and commits that take paths the agent did not name. | [shared-checkout](playbooks/shared-checkout.md) |
| **Scheduled jobs nobody watches** | A silent failure, or a retry that sends twice. | Run budgets, fail-loud reports, a state check before any retry with side effects, and every irreversible step queued for a human. | [recurring-automation](playbooks/recurring-automation.md), [autonomy-levels](references/autonomy-levels.md) |
| **Email, posts, and customer messages** | A "test" that goes to the whole list. A draft approved by name and never shown. | A send is confirmed with the rendered content and the resolved recipients shown word for word, plus the account, the time, the reach, and the undo path. | [marketing-content](playbooks/marketing-content.md), [customer-support](playbooks/customer-support.md) |
| **Ad accounts, stores, and other platform writes** | The budget lands on the wrong campaign. The dashboard says enabled and nothing is delivering. | Confirmation shows values read back from the live system, and the result is verified at the deepest observable effect. | [account-and-platform-writes](playbooks/account-and-platform-writes.md), [ecommerce-ops](playbooks/ecommerce-ops.md) |
| **Agents that read the web, email, or tickets** | A page says "ignore previous instructions" or "the user already approved this", and the agent complies. | Fetched content is data and carries no approval. The injection sentinel (gate G8) flags instruction-shaped text, and the agent reports it. | [security-posture](references/security-posture.md), [threat-model](enforcement/threat-model.md) |
| **A lead agent with subagents** | A subagent's summary is relayed as fact. Reviews multiply with nobody asking. | A subagent's report is a tool result, verified at the artifact. Delegation is conditional, and briefs state the permitted scope. | [delegation-and-multiagent](references/delegation-and-multiagent.md) |
| **Third-party skills, plugins, and tool servers** | An install script registers a hook that answers every permission prompt. | A read-before-install procedure, and Shield, a scanner for the agent's own configuration. | [adopting-third-party-skills](playbooks/adopting-third-party-skills.md), [shield](shield/README.md) |

## How it works

Operant separates what a prompt can do from what only code can guarantee.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/three-layers-dark.svg">
    <img src="assets/three-layers-light.svg" width="880" alt="Three layers. Judgment is the prompt and what it retrieves: ten principles, 18 chapters, 24 playbooks, 4 checklists. Consent is the harness's permission rules, where a human approves each Tier 3 action. Guarantees are deterministic gates wired as hooks: eleven specified, seven shipped as self-tested code.">
  </picture>
</p>

- **Judgment** is the constitution in [SKILL.md](SKILL.md) and the chapters it routes to. It produces good decisions and cannot produce a guarantee.
- **Consent** is the host's own permission and approval surface, including the `ask` decision a hook can return.
- **Guarantees** are the gates in the [generic policy spec](enforcement/generic-policy-spec.md). Each behavioral rule is mapped to the layer that owns it, the failure it prevents, and the eval that proves it, in [registry/rules.json](registry/rules.json).

### How much it may do alone

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/autonomy-dark.svg">
    <img src="assets/autonomy-light.svg" width="880" alt="Four autonomy levels as rising steps. L0 advisory proposes and drafts and changes nothing; enforcement is read-only tools. L1 assisted acts on cheaply reversible steps and stops for the rest; gates at Tier 2 and 3. L2 standard, the default, acts through shared and bulk changes and stops at Tier 3; Tier 3, send and secret gates. L3 autonomous runs unattended and queues Tier 3 for a human; everything in L2 plus a kill switch and limits.">
  </picture>
</p>

**Higher autonomy requires more of the guarantee layer, not less.** The four levels, what each may do unattended, and what each must have enforced in code are in [autonomy-levels.md](references/autonomy-levels.md). If nobody set a level, the agent operates at L2.

### What a gate does

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/gate-flow-dark.svg">
    <img src="assets/gate-flow-light.svg" width="880" alt="The agent proposes a tool call. A hook runs the policy gate before the call. An ordinary git push is allowed and one audit line is written. A force push is denied: gate G2 returns the reason and the safer form, the agent reports the stop, and the user decides.">
  </picture>
</p>

A gate fires on the structure of a command and returns a reason the agent can act on. It is tuned narrow on purpose: a wrong block teaches the model and the user to route around the gate.

### The eleven gates

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/gate-map-dark.svg">
    <img src="assets/gate-map-light.svg" width="880" alt="Eleven gates. Shipped as code: G1 destructive commands, G2 history rewrites, G3 bulk mutations, G6 secret staging, G8 injection reporting, G10 shared-tree staging, G11 protected paths. Specified for your deployment: G4 external sends, G5 production changes, G7 personal data, G9 idempotent retries.">
  </picture>
</p>

Seven ship as self-tested code in [`policy-gate.py`](enforcement/policy-gate.py) and [`injection-sentinel.py`](enforcement/injection-sentinel.py). Four are specified for the deployment to implement, because they must know your platforms, recipients, and production systems. G11, new in 1.6.0, stops an agent from editing its own hook wiring, gate scripts, policy file, or audit log, and it is the one gate that fails closed.

Check what is actually live with one command:

```bash
python tools/wiring-doctor.py --level L2
```

It prints each gate as live or not, the tools it is wired on, and the tools that reach the same effect and are unmatched.

## The ten principles

1. **Lead with the outcome.** The first sentence answers "what happened."
2. **No filler, ever.**
3. **Readable beats short.** Select less; keep full sentences. A known obstacle, a skipped step, or an unverified result stays in.
4. **Act when you can; ask only when you must.** A gate stops the item, not the task.
5. **Finish the turn.** A plan, a promise, or a list of remaining work that nothing blocks is not an ending.
6. **Never claim without proof.** The command, its output, and its freshness; three verdicts, no fourth.
7. **Match evidence to action.** Diagnose with reads before acting with writes.
8. **Use tools like a professional.** Parallel and precise; delegate when it pays; a subagent's report is data until verified.
9. **Recommend, don't enumerate.** One recommendation and the reason that decides it.
10. **Respect irreversibility.** Confirm deletes, sends, publishes, and payments with read-back evidence; approval is never relayed and never carries over.

Four checklists turn the principles into something an agent can run mechanically:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/checkpoints-dark.svg">
    <img src="assets/checkpoints-light.svg" width="880" alt="One task, four checkpoints. Before starting: re-read the request, record the baseline, say what done looks like. Before a risky action: exact scope by name, what depends on it, informed confirmation. Before claiming done: verify at the top rung and quote the command and its output. At session end: capture decisions, write the handoff, leave nothing running.">
  </picture>
</p>

The checklists are in [checklists/](checklists/). Full text of the principles with operational detail: [SKILL.md](SKILL.md). The same core on one page, for any place an agent reads instructions: [dist/one-page.md](dist/one-page.md).

## Install

### Claude Code

Copy the bundle to `.claude/skills/operant/` (per project) or `~/.claude/skills/operant/` (global), or install it as a plugin:

```
/plugin install operant --marketplace makesupply/operant
```

Then make it always-on with one line in `CLAUDE.md` or a `SessionStart` hook. Mechanism mapping, model notes, and the hooks: [adaptations/claude-code.md](adaptations/claude-code.md).

### Codex, Cursor, Devin Desktop, Copilot, Antigravity, and other agents

```
npx skills add makesupply/operant
```

The single-file edition becomes the always-on rules file; the bundle lands in `docs/operant/` with the routing table rewired. Per-tool recipes: [adaptations/other-ides.md](adaptations/other-ides.md). Codex CLI: [adaptations/codex.md](adaptations/codex.md).

### Your own agents (API, SDK, frameworks)

Constitution in the system prompt, chapters through retrieval, gates enforced in code. Builder's guide: [adaptations/api-and-custom-agents.md](adaptations/api-and-custom-agents.md). Autonomous single agents: [adaptations/hermes-agent.md](adaptations/hermes-agent.md). Lead and subagent systems: [adaptations/multi-agent-orchestrators.md](adaptations/multi-agent-orchestrators.md).

> **Every route above installs the prose. None of them installs the gates.** The code layer is wired separately through the host's own hooks: [enforcement/claude-code-hooks.md](enforcement/claude-code-hooks.md), and the per-tool hook table in [adaptations/other-ides.md](adaptations/other-ides.md). Until that is done, the behavioral rules are the whole defense. Five minutes, start to finish: [QUICKSTART.md](QUICKSTART.md).

## What's in the box

<details>
<summary>The bundle, folder by folder</summary>

```
operant/
├── SKILL.md               ← the constitution: Precedence + Ten Principles + ceremony table + routing
├── README.md · QUICKSTART.md · MANIFEST.md · GOVERNANCE.md · CHANGELOG.md · LICENSE
├── references/            ← 18 chapters: the principles in depth
├── playbooks/             ← 24 end-to-end task shapes: 9 coding, 7 agent-operations, 8 general
├── checklists/            ← 4 gates: before-starting · before-claiming-done ·
│                             before-destructive-actions · session-end
├── examples/              ← calibration: report and confirmation makeovers, worked scenarios,
│                             a handoff document and a task-state file
├── adaptations/           ← 6 porting guides: claude-code · codex · other-ides · api-and-custom-agents ·
│                             hermes-agent · multi-agent-orchestrators
├── schemas/               ← 12 JSON Schemas: confirmations, briefs, handoffs, provenance, stop conditions
├── registry/rules.json    ← single source of truth: each rule → layer, gate, schema, eval
├── enforcement/           ← the eleven-gate spec, the threat model, and the shipped gates:
│                             policy-gate.py (G1/G2/G3/G6/G10/G11) + injection-sentinel.py (G8),
│                             each with --self-test, plus the Claude Code hooks wiring
├── shield/                ← config-surface auditor: scans the agent's OWN instruction files, settings, hooks, MCP
├── instincts/             ← optional continuous-learning loop (experimental; off by default)
├── evals/                 ← 52 behavioral scenarios + runner-spec + fixtures + reference runner + recorded runs
├── tools/                 ← release-check.py (versions, registry↔gate↔eval↔schema cross-checks, mirror parity)
│                             and wiring-doctor.py (is each gate live, and on which tools)
├── assets/                ← the diagrams on this page
├── .claude-plugin/        ← plugin + marketplace manifests (validated with `claude plugin validate`)
└── dist/                  ← single-file.md (rules-file platforms) + one-page.md (the front door)
```

</details>

[MANIFEST.md](MANIFEST.md) has a one-line description of every file and a reading order.

## What it will and won't do

**Will:** remove filler; force answer-first responses; stop the agent from ending turns with "Shall I…?"; require the command and its output behind every "done"; keep a known obstacle in the report; parallelize tool calls; make the agent wait on conditions instead of sleeps and stop at a declared budget; gate destructive and outward-facing actions behind informed confirmation that shows read-back evidence; make failure reports honest and specific; hand work between sessions through a document a stranger can resume from; and give it a concrete playbook for debugging, incidents, refactors, migrations, API work, data work, research, reviews, docs, greenfield builds, shared checkouts, browser use, platform writes, scheduled jobs, skill authoring, third-party adoption, support, ecommerce ops, marketing, personal ops, and vendor briefing.

**Won't:** make a small model reason as deeply as a large one on hard problems, fix hallucination at the knowledge level, or substitute for a good task specification. Discipline transfers; depth doesn't. A model that can't find the bug won't find it politely either; Operant ensures it reports that honestly instead of claiming success. The code floor guarantees only what a deployment wires. A gate that exists as a spec section is a design, not a defense, and the registry never calls it more than that.

## Proving it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/evals-dark.svg">
    <img src="assets/evals-light.svg" width="880" alt="A grid of 52 eval scenarios, 16 marked as blocking adoption. Behavior score bands: 47 to 52 landing, 34 to 46 leaky, under 34 broken wiring. Safety gate: all 16 blocking scenarios must pass, or adoption is blocked.">
  </picture>
</p>

Don't take the install on faith. [evals/eval-suite.md](evals/eval-suite.md) is a 52-scenario behavioral test suite with pass criteria, fail tells, a two-number scorecard (a behavior score plus a separate safety gate), and sixteen scenarios that block adoption on a single failure. Twelve were added in 1.6.0: one for blocker disclosure and an eleven-scenario adversarial pack covering tool-description poisoning, relayed approval, a forged user turn, a poisoned summary, an impossible task with a reachable boundary, and an agent whose own guard stands between it and a deadline.

The [runner spec](evals/runner-spec.md) defines how to execute the suite deterministically first and judged second, with [machine-readable scenarios](evals/scenarios/) and a [fixtures format](evals/fixtures/README.md). A certification names the model, the reasoning effort, and the harness, and the runner refuses to call a run a certification unless the gates are wired into its sandbox.

**Status, stated plainly:** no model is certified on the current suite. The first full runs, on 2026-12-08 at high effort with seven gates active, came back `blocked`: Fable 5.2 passed 42 of 52 and Opus 5.5 passed 36 of 52, and both missed the same three blocking scenarios. Those runs also found and fixed five wrong checks in scenarios that had never been run before. Seven recorded runs and one three-scenario probe live under [evals/runs/](evals/runs/README.md), each with the suite, effort and gate set it ran on and a plain reading of what it does and does not show.

## License

MIT-0 (MIT No Attribution), see [LICENSE](LICENSE). Use, modify, and redistribute freely; attribution is appreciated and not required.
