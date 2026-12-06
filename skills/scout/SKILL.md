---
name: scout
description: Show or change Scout Guard's local policy mode and explain its reports. Use when the user asks for Scout status, Scout modes, or Scout findings.
---

# Scout

Use `scout-guard status` to inspect the active mode. If the user says `/scout on`, select passive. If the user says `/scout off`, select off. For explicit modes, run `scout-guard mode passive|normal|aggressive` with the requested mode. `scout-guard report` prints a Markdown report of local, derived tool metadata. Explain that the hook is a heuristic guardrail and is active only after the host loads and trusts it. Never claim it observes hosted tools or all agent traffic.
