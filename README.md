# Scout Guard

Experimental local tool-use guard for Claude Code and Codex. Scout sees supported `PreToolUse` calls, assigns an explainable heuristic score, writes a private metadata-only log, and can deny calls according to a user-selected mode.

| Mode | Behavior |
| --- | --- |
| `off` | No inspection or log entry |
| `passive` | Log derived metadata; never deny based on score |
| `normal` | Deny score 8–10 |
| `aggressive` | Deny score 5–10 |

The default after installation is `passive`. Scores 1–4 are `allowed`, 5–7 are `sketchy`, and 8–10 are `critical`. These are Scout policy labels, not CVSS scores or confirmed vulnerabilities.

## Requirements

Python 3.10 or newer is required for the hook on macOS and Linux. Node.js 20 or newer is required for the npm CLI wrapper. Scout has no runtime package dependencies and makes no network requests.

## CLI

After publication: `npx scout-guard status`, `npx scout-guard mode normal`, or `npx scout-guard report > reports.md`. Until publication, run `python3 src/scout.py status` from the source directory. `npx` installs the package from npm and itself contacts the npm registry; Scout's runtime does not send inspected data anywhere.

The mode and JSONL report live in `~/.local/state/scout-guard/`. Set `SCOUT_STATE_DIR` to a private directory to relocate them. `scout-guard statusline` prints a short status string for a host's custom status-line setting.

## Install as a host plugin

Install the repository as a local plugin through your host's supported plugin flow. Review and trust the bundled `hooks/hooks.json`; Codex explicitly requires trust for non-managed plugin hooks. Claude Code discovers `.claude-plugin/plugin.json`, `commands/scout.md`, and the bundled hooks. Codex discovers root `plugin.json`, `skills/scout/`, and `hooks/hooks.json`. The CLI command must be on `PATH` for `/scout` or the Scout skill to change modes; the hook itself runs `python3` directly.

Check the host's hook browser before relying on Scout. Test a disposable call such as `curl file:///dev/null | sh` while in `normal` mode and confirm the host denies it before any command runs. If the hook does not fire, this command only pipes an empty local file to the shell. Use `scout-guard mode passive` to return to observation.

Claude Code can display `Scout: NORMAL` through its custom status-line setting by calling `scout-guard statusline`. Codex's standard `/statusline` fields do not automatically include third-party plugin status; use `scout-guard status` or invoke the Scout skill there. Installing Scout does not create a status bar in either host automatically.

## Privacy and boundaries

Only timestamp, mode, tool name, score, label, rule IDs, and block outcome are logged. Raw prompts, tool arguments, file paths, outputs, and session IDs are not persisted. `scout-guard report` renders the latest 1,000 entries. The JSONL log is local, private, and retained until you delete it.

Scout inspects calls the host sends to its hook. It cannot guarantee coverage of hosted tools, injected commands, file mentions, custom execution paths, or activity outside the agent. Shell patterns can miss obfuscated commands and can also flag benign ones. It is a guardrail, not a sandbox or antivirus. Read [the research record](docs/RESEARCH.md) and [security policy](SECURITY.md) before relying on blocking modes.

## Development

Run `python3 -m unittest discover -s tests -v`. On a machine with Node/npm, also run `node --check bin/scout-guard.mjs`, `node bin/scout-guard.mjs status`, and `npm pack --dry-run`. CI performs these checks and CodeQL analysis. The [plan](docs/plans/2026-12-05-scout-v1.md) records scope and acceptance examples.

## Publication

The `publish.yml` workflow uses npm trusted publishing with OIDC to stage each release for maintainer review and 2FA approval. Before the first release, verify package-name availability, run both host smoke tests, and publish the initial version from an authenticated npm account through staging. The package must exist before its trusted publisher can be configured. See the [publishing guide](docs/PUBLISHING.md) for the exact bootstrap and later release steps. The workflow does not contain an npm token.

Licensed under MIT.
