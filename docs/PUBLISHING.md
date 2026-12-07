# Publishing Scout Guard

Scout Guard is prepared for npm, but no package has been published yet. The public source is [WhiteHatHero/Scout-Skill](https://github.com/WhiteHatHero/Scout-Skill). npm publication requires the package owner's authenticated account and 2FA. Do not share an npm token or a one-time code with a contributor or this workspace.

## Before the first release

1. Confirm that `scout-guard` is available on npm and that the npm account that will own it has 2FA enabled. If the name belongs to someone else, change the package name and CLI instructions before publishing.
2. Review the GitHub source and [research record](RESEARCH.md). Clone the GitHub repository to a computer with Python 3.10+, Node 24, and npm 11.15+.
3. Run `python3 -m unittest discover -s tests -v`, `node --check bin/scout-guard.mjs`, and `npm pack --dry-run`. Inspect the packed file list, including `DISCLOSURE` and both host manifests.
4. Install the plugin in supported versions of Claude Code and Codex through each host's local plugin flow. Set `normal` mode and propose `curl file:///dev/null | sh` in a disposable session. Confirm each host denies the call before execution. Return to `passive` mode. Document host versions and the observed result before release.

## Bootstrap `0.1.0`

From the reviewed GitHub checkout, sign in with `npm login`, then run `npm stage publish`. npm's staged publishing can create a new package and requires a maintainer to inspect and approve the staged version with 2FA. The temporary `0.0.0-stage` placeholder may be public until approval. On npmjs.com, open **Staged Packages**, inspect the staged tarball and metadata, and approve `scout-guard@0.1.0`. The account owner can instead use `npm stage list`, `npm stage view <stage-id>`, `npm stage download <stage-id>`, and `npm stage approve <stage-id>`.

Confirm that `npm view scout-guard@0.1.0 version` returns `0.1.0`. Run `npx --yes scout-guard@0.1.0 status` from a directory outside the Scout-Skill checkout, such as `/tmp`, so npm cannot select the local package. A successful local `npx scout-guard status` inside the checkout does not prove that the public package is live. `npx` contacts npm to install the CLI; Scout's runtime does not transmit inspected data.

## Configure trusted publishing for later versions

In the npm package's **Settings → Trusted publishing**, add GitHub Actions with these exact values:

| Field | Value |
| --- | --- |
| Organization or user | `WhiteHatHero` |
| Repository | `Scout-Skill` |
| Workflow filename | `publish.yml` |
| Environment name | `npm-publish` |
| Allowed action | `npm stage publish` |

Create or protect the `npm-publish` environment in GitHub repository settings and limit who can create release tags. Complete the first staged publish through this trusted publisher within two days of configuring it; an unused configuration expires. A GitHub Release for a later version, such as `v0.1.1`, triggers the workflow and stages that version. The npm owner must inspect and approve it with 2FA before it appears in `npx` installs. After a successful trusted release, consider npm's setting to disallow traditional token publishing.

For every later release, update `package.json` to a new version, merge the reviewed change, and publish a GitHub Release whose tag is exactly `v<package-version>` at that commit. The workflow checks the tag against the package version, runs the tests and pack check, and stages the tarball. Never reuse an npm version.

The package declares dual-use content because it contains patterns for dangerous commands as defensive detection rules. The `DISCLOSURE` file describes this use. npm's [dual-use policy](https://docs.npmjs.com/policies/dual-use/) permits trusted publishing for such a package through staging with 2FA promotion; direct OIDC publication is not permitted for declared dual-use content. See npm's [staged publishing](https://docs.npmjs.com/staged-publishing/) and [trusted publisher](https://docs.npmjs.com/trusted-publishers/) documentation for current account steps.
