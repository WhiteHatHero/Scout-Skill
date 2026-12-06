# Scout research and build record

Date: 2026-12-05. This is a reproducible research record for a future public report, not a claim of independent certification.

## 1. Source and initial interpretation

The source is `~/Downloads/shapes at 26-12-05 15.58.48.png`, titled “Proposal V1: Scout Plugin.” It proposes inspecting user prompts and anticipated tools, a 1–10 risk score, passive/normal/aggressive modes, a Markdown report, `/scout` commands, a CLI status bar, and optional local AI. It requires local processing with no proxy or off-host scanning.

The user's decisions in this session were: support Claude Code and Codex with a shared core; include all three modes as core functions; create a new public GitHub repository. The diagram's “critical” mode is called **aggressive** here to match the mode list.

## 2. Compound Engineering brainstorm

The [Compound Engineering repository](https://github.com/EveryInc/compound-engineering-plugin) describes a brainstorm → plan → build → review → capture loop. Its [ce-brainstorm skill](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-brainstorm/SKILL.md) calls for a requirements-only unified plan before implementation. The installed plugin was not available in this session, so its published brainstorm guidance was used as the method. The product contract began in `docs/plans/2026-12-05-scout-v1.md` and was enriched with implementation units as decisions settled.

The most important brainstorm correction: a prompt alone cannot guarantee a block. Enforcement must run on the host's pre-tool path. Likewise, scoring an intended action from a prompt cannot prove what tools the agent will later call. V1 scores actual proposed tool calls that the host exposes to hooks.

## 3. Host capability research

- [Claude Code hooks](https://code.claude.com/docs/en/hooks) document `PreToolUse`, `permissionDecision: "deny"`, wildcard matchers, and `onFailure: "block"`. They also document exclusions such as injected skill shell commands and `@`-mentioned file content. Scout uses the supported denial shape, and records these gaps instead of claiming complete coverage.
- [Codex hooks](https://learn.chatgpt.com/docs/hooks) document `PreToolUse` for local shell, patches, MCP, and many local function tools, plus the same denial shape. Hosted tools and some specialized paths are outside this hook path. Non-managed plugin hooks require user trust.
- [Codex plugin packaging](https://developers.openai.com/plugins/build/plugins) documents portable `plugin.json`, default discovery of `hooks/hooks.json`, and compatibility environment variables. Scout uses `${CLAUDE_PLUGIN_ROOT}` because Codex supplies it alongside `PLUGIN_ROOT`.
- A universal automatic status bar was not verified. `scout-guard statusline` supplies a short string for hosts that support custom status lines; it is not represented as auto-installed UI.

## 4. Threat and reference research

- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/) describes agentic tool misuse as a risk category. Scout rules focus on concrete high-impact calls, but a rule hit is not proof of an OWASP violation.
- [OWASP Top 10 for LLM Applications](https://owasp.org/projects/top-10-for-large-language-model-applications) includes prompt injection and excessive agency. V1 does not claim to detect prompt injection inside retrieved content.
- [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) is a governance framework, not a per-command vulnerability score. It informs documenting limits and evaluation, not numeric scores.
- [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) is a catalog of exploited product vulnerabilities. Matching KEV requires exact product/version evidence that a generic tool call does not contain. V1 does not fetch or use KEV.
- [NVD Product APIs](https://nvd.nist.gov/developers/products) describe CPE product and version applicability. V1 does not infer a product/version from a command string or claim an NVD match.

## 5. Security design decisions

1. No telemetry, proxy, account, external model, or network call in the runtime. Python's standard library does all inspection; the npm shim only launches the local script.
2. Never persist raw prompt text, command arguments, tool output, paths, or session IDs. Private JSONL keeps derived metadata only. The Markdown report is generated on demand.
3. Limit hook input to 1 MiB. Invalid input exits with code 2. The hook manifest sets `onFailure: "block"` for hosts that support it, so a crash or timeout does not silently permit execution.
4. Store mode configuration atomically with `0600` permissions and state directory with `0700`. Use no-follow flags for config/report files where the OS supports them.
5. Rules are intentionally explicit and reviewable. Scores are severity buckets for policy thresholds, not CVSS, exploit likelihood, or a validated security metric.
6. The hook never returns “allow”; a non-blocked call continues through the host's normal permissions.

## 6. Tests and findings

`python3 -m unittest discover -s tests -v` exercises all three thresholds, denial JSON, off mode, malformed input, sensitive-file access, and absence of raw arguments or paths from the report. CI adds Node syntax and CLI checks plus npm package inspection. CodeQL runs for Python and JavaScript. At this workspace, Python tests passed; Node and npm were unavailable, so their checks must run in GitHub Actions before release.

Known limitations: heuristic shell matching can be bypassed by quoting, aliases, encodings, scripts, or chained commands; some rules can overblock benign operations. Hook coverage differs by host and is never equivalent to OS sandboxing or an organization policy. The local report grows until the user removes it; the Markdown view shows at most the latest 1,000 events. An installed hook can be disabled by its owner. A missing Python runtime prevents the hook from running and, on supporting hosts, triggers the failure block.

## 7. Release research

[npm trusted publishing](https://docs.npmjs.com/trusted-publishers/) supports GitHub Actions OIDC and automatic provenance for public repositories. The release workflow uses an `npm-publish` environment, `id-token: write`, a tag/version equality check, tests, and `npm publish --access public`. The package owner must verify the npm name, perform any first publication or current bootstrap step required by npm, configure the exact GitHub repo and `publish.yml` as trusted publisher, and protect the environment. Public release has not occurred in this workspace.

The workflows use current major versions of [checkout](https://github.com/actions/checkout), [setup-node](https://github.com/actions/setup-node), [setup-python](https://github.com/actions/setup-python), and [CodeQL](https://github.com/github/codeql-action). Dependabot checks GitHub Actions updates weekly. A follow-up supply-chain hardening step is to pin reviewed action commit SHAs once GitHub CI establishes the exact working versions.

## 8. Outstanding verification

- npm package-name availability, account ownership, and trusted publisher activation.
- Claude Code and Codex end-to-end hook smoke tests on installed, trusted versions.
- A larger benign/malicious fixture corpus to measure false positives and false negatives before promoting the tool beyond an experimental release.

## 9. Repository and release preparation (2026-12-05)

The connected GitHub identity is `WhiteHatHero` (account ID `267874999`), with an all-repositories app installation. The user created the empty public repository `WhiteHatHero/Scout-Skill`, which the connector can access with write permission. The connector supports file and Git-object writes in an existing repository, but did not offer repository creation. This workspace has no GitHub browser-control tool, and shell DNS cannot resolve `github.com` or `registry.npmjs.org`. `package.json` now carries the exact repository, homepage, and issue URLs.

The six Python unit tests passed again. Node and npm are still unavailable locally. A direct npm registry check failed because of DNS, and a web search did not prove the package name's availability or ownership. Do not tag a release or claim a published package until the owner checks the npm name, completes npm's trusted-publisher setup for `WhiteHatHero/Scout-Skill` and `.github/workflows/publish.yml`, configures the `npm-publish` environment, and verifies both host hook smoke tests.

## 10. Public repository upload and CI (2026-12-05 local time)

The user created the empty public repository [WhiteHatHero/Scout-Skill](https://github.com/WhiteHatHero/Scout-Skill). The GitHub connector wrote an initial README commit, then one Git tree and commit containing the other 18 files. The resulting source commit is [`943a2ab`](https://github.com/WhiteHatHero/Scout-Skill/commit/943a2ab7cd1503cb517c9ccad6558cf43103f879). A read-back of its recursive Git tree found all 19 expected files. The repository is public and the connector reported write permission.

[CI](https://github.com/WhiteHatHero/Scout-Skill/actions/runs/47590828427) and [CodeQL](https://github.com/WhiteHatHero/Scout-Skill/actions/runs/47590828207) both completed successfully for that exact commit. CI covered Python tests, Node CLI syntax and startup, JSON validation, and `npm pack --dry-run`. These automated checks do not replace the pending Claude Code and Codex installed-hook smoke tests. Dependabot started an Actions update PR separately; its checks do not change the verified main-branch result.
