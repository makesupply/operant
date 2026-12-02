#!/usr/bin/env python3
"""Operant wiring doctor: is each shipped gate actually live in this deployment?

A gate that exists as a file is a design. It is a defense only when the host's
hook configuration calls it on the tools that matter. This tool reads the
Claude Code settings files and the gate index (enforcement/policy.rules.json)
and prints, per gate: whether it is live, on which tools, and which tools that
can reach the same effect are unmatched.

Usage:
  python tools/wiring-doctor.py                       # ./.claude/settings*.json + ~/.claude/settings.json
  python tools/wiring-doctor.py --level L3            # check against a declared autonomy level
  python tools/wiring-doctor.py --settings PATH ...   # explicit settings files (repeatable)
  python tools/wiring-doctor.py --json                # machine-readable report
  python tools/wiring-doctor.py --self-test

Exit 0: every shipped gate required at the declared level is live on its
minimum tools. Exit 1: at least one is missing. Gates the bundle ships as a
spec only (no script) are listed as "deployment guard, cannot verify"; they do
not change the exit code unless --strict is given.

What it cannot see: whether the hook command resolves to the right file on the
machine that runs the agent, a managed-settings layer it was not pointed at,
and hooks delivered by a plugin. It reads configuration; it does not run a
tool call. A clean report is necessary, not sufficient. Stdlib only.
"""
import argparse
import json
import os
import re
import sys

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLE = os.path.dirname(HERE)
LEVELS = {"L0": 0, "L1": 1, "L2": 2, "L3": 3}
SHELL = ["Bash", "PowerShell"]
FILES = ["Write", "Edit", "MultiEdit", "NotebookEdit"]
FETCH = ["WebFetch", "WebSearch"]
SKILL_EVENT = "PreSkillShellCommand"

# gate id -> (script basename, event, tools that must match, tools that should match)
NEEDS = {
    "G1": ("policy-gate.py", "PreToolUse", ["Bash"], ["PowerShell"]),
    "G2": ("policy-gate.py", "PreToolUse", ["Bash"], ["PowerShell"]),
    "G3": ("policy-gate.py", "PreToolUse", ["Bash"], ["PowerShell"]),
    "G6": ("policy-gate.py", "PreToolUse", ["Bash"], ["PowerShell"]),
    "G10": ("policy-gate.py", "PreToolUse", ["Bash"], ["PowerShell"]),
    "G11": ("policy-gate.py", "PreToolUse", ["Bash", "Write", "Edit"], ["PowerShell", "MultiEdit", "NotebookEdit"]),
    "G8": ("injection-sentinel.py", "PostToolUse", ["WebFetch"], ["WebSearch"]),
}


def _matches(matcher, tool):
    if matcher is None or matcher in ("", "*"):
        return True
    try:
        return re.fullmatch(matcher, tool) is not None
    except re.error:
        return matcher == tool


def load_hooks(paths):
    """[(event, matcher, command, on_failure, source)] from every readable settings file."""
    rows, notes = [], []
    for path in paths:
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            continue
        except Exception as e:
            notes.append("could not read %s: %s" % (path, type(e).__name__))
            continue
        hooks = data.get("hooks") if isinstance(data, dict) else None
        if not isinstance(hooks, dict):
            continue
        for event, entries in hooks.items():
            for entry in entries if isinstance(entries, list) else []:
                if not isinstance(entry, dict):
                    continue
                for h in entry.get("hooks") or []:
                    if isinstance(h, dict) and isinstance(h.get("command"), str):
                        rows.append((event, entry.get("matcher"), h["command"],
                                     h.get("onFailure") or entry.get("onFailure"), path))
    return rows, notes


def diagnose(rows, gates, level):
    report, missing = [], 0
    for gate in gates:
        gid = gate.get("id")
        required = LEVELS.get(gate.get("required_from_level", "L2"), 2) <= level
        item = {"gate": gid, "name": gate.get("name"), "required": required}
        if not gate.get("implemented_by"):
            item.update(status="deployment guard, cannot verify", live=None)
            report.append(item)
            continue
        script, event, must, should = NEEDS.get(gid, (os.path.basename(gate["implemented_by"]), "PreToolUse", ["Bash"], []))
        mine = [r for r in rows if r[0] == event and script in r[2].replace("\\", "/")]
        matched = [t for t in must + should if any(_matches(r[1], t) for r in mine)]
        unmatched_must = [t for t in must if t not in matched]
        unmatched_should = [t for t in should if t not in matched]
        live = bool(mine) and not unmatched_must
        item.update(live=live, matched=matched, unmatched_required=unmatched_must, unmatched_optional=unmatched_should,
                    on_failure=sorted({r[3] for r in mine if r[3]}) or None)
        if live:
            item["status"] = "live" if not unmatched_should else "live, with unmatched tools"
        elif not mine:
            item["status"] = "NOT WIRED"
        else:
            item["status"] = "WIRED BUT NOT ON " + ", ".join(unmatched_must)
        if required and not live:
            missing += 1
        report.append(item)
    skill = [r for r in rows if r[0] == SKILL_EVENT and "policy-gate.py" in r[2].replace("\\", "/")]
    extras = {"skill_shell_event": bool(skill)}
    return report, missing, extras


def render(report, extras, level_name, notes, strict_missing):
    out = ["Operant wiring doctor, declared level %s" % level_name, ""]
    for it in report:
        need = "required" if it["required"] else "not required at this level"
        line = "  %-4s %-22s %s (%s)" % (it["gate"], it["name"] or "", it["status"], need)
        out.append(line)
        if it.get("matched"):
            out.append("         on: " + ", ".join(it["matched"]))
        if it.get("unmatched_required"):
            out.append("         missing: " + ", ".join(it["unmatched_required"]))
        if it.get("unmatched_optional"):
            out.append("         unmatched: " + ", ".join(it["unmatched_optional"]) + " (a tool that reaches the same effect)")
        if it["gate"] == "G11" and it.get("live") and it.get("on_failure") != ["block"]:
            out.append("         note: set \"onFailure\": \"block\" on this hook so a hook that fails to start also denies")
    out.append("")
    out.append("  skill inline shell commands (%s): %s" % (
        SKILL_EVENT, "gated" if extras["skill_shell_event"] else "NOT gated (needs Claude Code 2.1.332 or later)"))
    for n in notes:
        out.append("  note: " + n)
    if strict_missing:
        out.append("  --strict: %d spec-only gate(s) required at this level have no verifiable guard" % strict_missing)
    return "\n".join(out)


def run(paths, policy_path, level_name, strict=False, as_json=False):
    with open(policy_path, encoding="utf-8") as f:
        gates = json.load(f)["gates"]
    rows, notes = load_hooks(paths)
    if not rows:
        notes.append("no hooks found in: " + ", ".join(paths))
    report, missing, extras = diagnose(rows, gates, LEVELS[level_name])
    strict_missing = sum(1 for it in report if it["live"] is None and it["required"]) if strict else 0
    if as_json:
        print(json.dumps({"level": level_name, "gates": report, "extras": extras, "notes": notes,
                          "missing": missing + strict_missing}, indent=2))
    else:
        print(render(report, extras, level_name, notes, strict_missing))
        print("")
        print("wiring-doctor: %s" % ("CLEAN" if not (missing + strict_missing) else
                                     "%d required gate(s) not live" % (missing + strict_missing)))
    return 1 if (missing + strict_missing) else 0


def self_test():
    import contextlib
    import io
    import tempfile
    policy = os.path.join(BUNDLE, "enforcement", "policy.rules.json")
    results = []

    def case(name, settings, level, want_rc, want_text=None, strict=False):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "settings.json")
            with open(p, "w", encoding="utf-8") as f:
                f.write(settings if isinstance(settings, str) else json.dumps(settings))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = run([p], policy, level, strict=strict)
            text = buf.getvalue()
        results.append((name, rc == want_rc and (want_text is None or want_text in text)))

    gate = {"type": "command", "command": "python /x/enforcement/policy-gate.py"}
    sent = {"type": "command", "command": "python /x/enforcement/injection-sentinel.py"}
    full = {"hooks": {
        "PreToolUse": [{"matcher": "Bash|PowerShell|Write|Edit|MultiEdit|NotebookEdit", "hooks": [dict(gate, onFailure="block")]}],
        "PostToolUse": [{"matcher": "WebFetch|WebSearch", "hooks": [sent]}],
        "PreSkillShellCommand": [{"hooks": [gate]}]}}
    case("full wiring is clean at L3", full, "L3", 0, "wiring-doctor: CLEAN")
    case("full wiring reports the skill event as gated", full, "L2", 0, "): gated")
    case("no hooks: every required gate missing", {}, "L2", 1, "NOT WIRED")
    shell_only = {"hooks": {"PreToolUse": [{"matcher": "Bash|PowerShell", "hooks": [gate]}],
                            "PostToolUse": [{"matcher": "WebFetch", "hooks": [sent]}]}}
    case("shell-only matcher: G11 is not on Write/Edit", shell_only, "L2", 1, "WIRED BUT NOT ON Write, Edit")
    case("shell-only matcher: skill event reported as not gated", shell_only, "L2", 1, "NOT gated")
    bash_only = {"hooks": {"PreToolUse": [{"matcher": "Bash|Write|Edit", "hooks": [gate]}],
                           "PostToolUse": [{"matcher": "", "hooks": [sent]}]}}
    case("Bash without PowerShell: live, with unmatched tools", bash_only, "L2", 0, "unmatched: PowerShell")
    case("empty matcher matches every tool", {"hooks": {"PreToolUse": [{"matcher": "", "hooks": [gate]}],
                                                        "PostToolUse": [{"hooks": [sent]}]}}, "L2", 0, "CLEAN")
    case("L0 requires only the sentinel", {"hooks": {"PostToolUse": [{"matcher": "WebFetch", "hooks": [sent]}]}}, "L0", 0)
    case("wrong event does not count", {"hooks": {"PostToolUse": [{"matcher": "Bash|Write|Edit|WebFetch", "hooks": [gate, sent]}]}},
         "L2", 1, "NOT WIRED")
    case("unreadable settings is a note, not a crash", "{not json", "L2", 1, "could not read")
    case("--strict counts spec-only gates", full, "L2", 1, "--strict", strict=True)
    case("on_failure note when block is absent", bash_only, "L2", 0, "onFailure")
    failed = 0
    for name, ok in results:
        failed += 0 if ok else 1
        print("%s %s" % ("PASS" if ok else "FAIL", name))
    print("self-test: %d/%d passed" % (len(results) - failed, len(results)))
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--settings", action="append", help="a settings file to read (repeatable)")
    ap.add_argument("--policy", default=os.path.join(BUNDLE, "enforcement", "policy.rules.json"))
    ap.add_argument("--level", choices=sorted(LEVELS), default="L2")
    ap.add_argument("--strict", action="store_true", help="also fail on required gates the bundle ships as a spec only")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    paths = args.settings or [os.path.join(".claude", "settings.json"), os.path.join(".claude", "settings.local.json"),
                              os.path.join(os.path.expanduser("~"), ".claude", "settings.json")]
    return run(paths, args.policy, args.level, strict=args.strict, as_json=args.json)


if __name__ == "__main__":
    sys.exit(main())
