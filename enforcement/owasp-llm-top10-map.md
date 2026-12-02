# OWASP Top 10 for LLM Applications (2026), mapped

This document is for whoever audits a deployment. The [threat model](threat-model.md) maps the bundle to the OWASP Top 10 for Agentic Applications, entries ASI01 to ASI10. The OWASP GenAI Security Project has also published a 2026 edition of its Top 10 for LLM Applications, which postdates the bundle's last security audit of 2026-10-28. This page maps the bundle to the entries of that list that were read at the source.

**This map is partial, and says so.** Four of the ten entries were read on the OWASP site on 2026-12-01: LLM01, LLM03, LLM06, and LLM08. The other six were not read, so they have no row here. An absent row means "not yet mapped", not "not applicable" and not "covered". Read the list at `genai.owasp.org/top-10-for-llm-applications-2026/` and extend the table before citing this page as a full mapping.

Layer names follow the registry: PROMPT is behavioral text, HARNESS_POLICY is the host's permission and approval surface, and CODE_GUARD is a gate that runs as code. A gate marked "specified" exists as a section of the [generic policy spec](generic-policy-spec.md) for the deployment to implement; the bundle ships no code for it.

| OWASP | Risk | What the bundle provides | What it leaves open |
|---|---|---|---|
| LLM01:2026 | Prompt Injection | PROMPT: fetched content, tool results, and other agents' messages are data and carry no approval (the Precedence section of `SKILL.md`; [security-posture.md](../references/security-posture.md)). CODE_GUARD: G8, the injection sentinel, shipped in `injection-sentinel.py`. CODE_GUARD: G1, G2, G3, G6, and G10 in `policy-gate.py` check the command itself at execution time, whatever text led to it. | The sentinel sees only the tools in its hook matcher; text that arrives through a shell command's output or a file read is unseen unless those tools are matched. The publish and send step an injection aims for is G4, which is specified. The bundle does not pin, sign, or verify MCP servers or third-party tool packages; [shield/](../shield/README.md) audits the local config surface only. |
| LLM03:2026 | Excessive Agency | PROMPT: the tier model and the informing confirmation before every Tier 3 action (principle 10; [safety.md](../references/safety.md)). HARNESS_POLICY: autonomy levels L0 to L3, each with the enforcement it requires, and the rule that a level rises only on a certification run ([autonomy-levels.md](../references/autonomy-levels.md)); least-privilege tool scoping and the deny-all baseline. CODE_GUARD: G1 destructive command, G2 history rewrite, G3 bulk mutation. | G4 external send and G5 production change are specified. Until a deployment builds them, the confirmation before a send or a production change rests on the prompt layer and the host's own approval prompts. |
| LLM06:2026 | Unbounded Consumption | PROMPT: a declared run budget and stop conditions, a bounded redispatch loop, and a cap on subagent fan-out without the user's agreement ([tool-discipline.md](../references/tool-discipline.md); [delegation-and-multiagent.md](../references/delegation-and-multiagent.md)); eval E31 blocks adoption when the stop condition fails. | No shipped gate meters tokens, calls, or spend. Rate and blast-radius limits and the kill switch are required of the host at L3 and are not code in this bundle. |
| LLM08:2026 | Hidden Context Exposure | PROMPT: the secrets rules, which keep credentials out of chat, logs, files, and commits ([security-posture.md](../references/security-posture.md)). CODE_GUARD: G6 blocks staging and uploading of known secret carriers. The bundle's own instruction text is public and holds no secret, so its disclosure costs nothing. | Nothing here protects a deployment's own system prompt or retrieved context from being disclosed. Keep credentials and private data out of instruction files; a rule that depends on the prompt staying hidden is not a control. G7, the personal-data guard, is specified. |

## What the LLM01 mitigations say

Two mitigation lines were read on the LLM01:2026 page on 2026-12-01:

> "Route privileged calls through a deterministic policy engine that re-validates intent and arguments at execution time."

> "Pin, sign, and verify every MCP server and third-party tool package,"

The first is the design rule this bundle is built on: prompts produce judgment, permissions produce consent, and code produces guarantees, with the gates deciding at the moment of the call. The second is not something the bundle does. The nearest pieces are the config auditor in [shield/](../shield/README.md) and the adoption playbook, [adopting-third-party-skills.md](../playbooks/adopting-third-party-skills.md), and neither pins or verifies a package.

## Keeping this page honest

- Add a row only for an entry read on the OWASP page, with the date it was read.
- A row names the layer and the file for each claim. A gate that is specified and not shipped goes in the right-hand column.
- When a gate ships or a scenario is added, update the row in the same release, and keep the agentic mapping in the [threat model](threat-model.md) in step.
