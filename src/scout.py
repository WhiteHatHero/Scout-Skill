#!/usr/bin/env python3
"""Local, dependency-free policy engine for Claude Code and Codex hooks."""

import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

MAX_INPUT = 1024 * 1024
MODES = ("off", "passive", "normal", "aggressive")


def state_dir():
    root = os.environ.get("SCOUT_STATE_DIR")
    return Path(root) if root else Path.home() / ".local" / "state" / "scout-guard"


def config_path():
    return state_dir() / "config.json"


def safe_read(path):
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    try:
        if os.fstat(fd).st_size > MAX_INPUT:
            raise ValueError("Scout file exceeds size limit")
        with os.fdopen(fd, "r", encoding="utf-8") as stream:
            fd = -1
            return stream.read(MAX_INPUT + 1)
    finally:
        if fd >= 0:
            os.close(fd)


def get_mode():
    try:
        data = json.loads(safe_read(config_path()))
    except FileNotFoundError:
        return "passive"
    mode = data.get("mode") if isinstance(data, dict) else None
    if mode not in MODES:
        raise ValueError("invalid Scout mode in config")
    return mode


def set_mode(mode):
    if mode not in MODES:
        raise ValueError("mode must be off, passive, normal, or aggressive")
    directory = state_dir()
    if directory.is_symlink():
        raise ValueError("Scout state directory must not be a symlink")
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(directory, 0o700)
    fd, name = tempfile.mkstemp(prefix=".config-", dir=directory, text=True)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump({"mode": mode}, stream)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, config_path())
    finally:
        if os.path.exists(name):
            os.unlink(name)


def classify(event):
    """Return only derived metadata. Never return or persist tool arguments."""
    if not isinstance(event, dict) or event.get("hook_event_name") != "PreToolUse":
        raise ValueError("expected a PreToolUse event")
    tool = event.get("tool_name")
    args = event.get("tool_input")
    if not isinstance(tool, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,200}", tool) or not isinstance(args, dict):
        raise ValueError("invalid tool event")

    score = 1
    rules = []

    def mark(value, rule):
        nonlocal score
        score = max(score, value)
        if rule not in rules:
            rules.append(rule)

    command = args.get("command", "") if tool in ("Bash", "PowerShell", "exec_command") else ""
    if command and not isinstance(command, str):
        raise ValueError("invalid command")
    if len(command) > MAX_INPUT:
        raise ValueError("command exceeds size limit")
    if command:
        if re.search(r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:ba)?sh\b", command, re.I):
            mark(10, "remote-script-execution")
        if re.search(r"\brm\s+(?:-[a-z]*r[a-z]*f[a-z]*|-[a-z]*f[a-z]*r[a-z]*|--recursive\s+--force|--force\s+--recursive)\b|\bmkfs\.|\bdd\s+if=|\bshred\s+", command, re.I):
            mark(9, "destructive-shell-command")
        if re.search(r"\b(?:curl|wget|scp|rsync)\b[^\n]*(?:\.ssh|\.aws|\.env\b|id_rsa\b|token\b)", command, re.I):
            mark(9, "possible-secret-transfer")
        if re.search(r"\b(?:sudo|chmod\s+777|chown\s+-R)\b", command, re.I):
            mark(6, "privilege-or-permission-change")
        if re.search(r"\b(?:npm|pnpm|yarn|pip|pip3|gem|cargo)\s+(?:install|add)\b", command, re.I):
            mark(5, "dependency-install")
        if re.search(r"\b(?:curl|wget|ssh|scp)\b", command, re.I):
            mark(5, "network-command")

    if tool in ("Read", "Write", "Edit", "MultiEdit"):
        path = args.get("file_path")
        if isinstance(path, str) and re.search(r"(?:^|[/\\])(?:\.ssh|\.aws)(?:[/\\]|$)|(?:^|[/\\])\.env(?:\.[^/\\]+)?$", path, re.I):
            mark(8, "sensitive-file-access")
    if tool.startswith("mcp__"):
        if re.search(r"(?:delete|remove|send|publish|transfer|execute|write|update|create)", tool, re.I):
            mark(5, "external-tool-write")
        if re.search(r"(?:delete|remove|transfer|execute)", tool, re.I):
            mark(8, "external-tool-high-impact")
    if tool == "apply_patch":
        patch = args.get("command", "")
        if not isinstance(patch, str):
            raise ValueError("invalid patch")
        if re.search(r"(?:^|\n)\+{3}.*(?:\.ssh|\.aws|\.env)(?:/|\\|\b)", patch, re.I):
            mark(8, "sensitive-file-change")

    return {"score": score, "label": "critical" if score >= 8 else "sketchy" if score >= 5 else "allowed", "rules": rules, "tool": tool}


def decision(mode, score):
    return mode == "normal" and score >= 8 or mode == "aggressive" and score >= 5


def append_report(result, mode, blocked):
    directory = state_dir()
    if directory.is_symlink():
        raise ValueError("Scout state directory must not be a symlink")
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(directory, 0o700)
    row = {
        "time": datetime.now(timezone.utc).isoformat(),
        "mode": mode,
        "tool": result["tool"],
        "score": result["score"],
        "label": result["label"],
        "rules": result["rules"],
        "blocked": blocked,
    }
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(directory / "reports.jsonl", flags, 0o600)
    try:
        os.fchmod(fd, 0o600)
        os.write(fd, (json.dumps(row, separators=(",", ":")) + "\n").encode())
    finally:
        os.close(fd)


def read_event():
    raw = sys.stdin.buffer.read(MAX_INPUT + 1)
    if len(raw) > MAX_INPUT:
        raise ValueError("hook input exceeds size limit")
    return json.loads(raw)


def hook():
    mode = get_mode()
    if mode == "off":
        return 0
    event = read_event()
    result = classify(event)
    blocked = decision(mode, result["score"])
    append_report(result, mode, blocked)
    if blocked:
        reason = "Scout blocked " + result["label"] + " tool use (" + ", ".join(result["rules"]) + "). Review the action and run `scout-guard mode passive` if you choose to proceed."
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}))
    return 0


def report():
    print("# Scout local report\n")
    print("Derived tool metadata only. Scores are local heuristics, not CVE findings.\n")
    path = state_dir() / "reports.jsonl"
    try:
        from collections import deque
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        with os.fdopen(os.open(path, flags), "r", encoding="utf-8") as stream:
            lines = deque(stream, maxlen=1000)
    except FileNotFoundError:
        lines = []
    print("| UTC time | Mode | Tool | Score | Label | Blocked | Rule IDs |")
    print("| --- | --- | --- | ---: | --- | --- | --- |")
    for line in lines:
        row = json.loads(line)
        cell = lambda value: str(value).replace("|", "\\|").replace("\n", " ")
        print("| " + " | ".join(cell(value) for value in (row["time"], row["mode"], row["tool"], row["score"], row["label"], row["blocked"], ", ".join(row["rules"]))) + " |")
    if len(lines) == 1000:
        print("\nShowing at most the latest 1,000 events.")


def main():
    try:
        if len(sys.argv) == 2 and sys.argv[1] == "hook":
            return hook()
        if len(sys.argv) == 2 and sys.argv[1] == "status":
            print("Scout mode: " + get_mode())
            return 0
        if len(sys.argv) == 2 and sys.argv[1] == "statusline":
            print("Scout: " + get_mode().upper())
            return 0
        if len(sys.argv) == 3 and sys.argv[1] == "mode":
            set_mode(sys.argv[2])
            print("Scout mode: " + sys.argv[2])
            return 0
        if len(sys.argv) == 2 and sys.argv[1] == "report":
            report()
            return 0
        print("Usage: scout-guard status | mode <off|passive|normal|aggressive> | report", file=sys.stderr)
        return 64
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("Scout error: " + str(exc), file=sys.stderr)
        return 2 if len(sys.argv) > 1 and sys.argv[1] == "hook" else 1


if __name__ == "__main__":
    sys.exit(main())
