# Security policy

Scout Guard is experimental. It does not provide a complete security boundary. Use the host's permissions and an operating-system sandbox for stronger enforcement.

Please report suspected vulnerabilities through a private GitHub security advisory once the repository is online. Until then, do not publish exploit details in a public issue; contact the repository owner through a private channel they provide.

The hook reads proposed tool input locally, keeps no raw arguments, and uses no network API. The JSONL report is stored in a user-private state directory. Scout does not modify the proposed tool call. A denial is returned through the host's `PreToolUse` contract. If the policy engine fails, it exits 2; the manifest also requests `onFailure: "block"` on hosts that support it.

Known security limits are detailed in [the research record](docs/RESEARCH.md). In particular, shell matching is heuristic, and hook coverage is incomplete. Do not use Scout as the sole control for secrets, high-impact writes, or untrusted code execution.
