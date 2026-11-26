# Where the security skill comes from

Every line in the security skill has one of three origins:

1. **A case from my own work.** Something that went wrong, or nearly did, and the rule I took from it.
2. **Outside guidance.** Public sources I respect, named and linked below. The ideas are theirs. The wording is mine, and no sentence is copied.
3. **My own rule.** A line I wrote where no source says it. These are marked "mine", so nobody mistakes them for someone else's advice.

The sources were read on 2026-11-22. Tools and guidance change, so check the links before you rely on a detail.

## Other skill sets

- **pstack**, by poteto ([cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack)). Its `blast-radius` skill lists what it cleared next to what it found, and I took that idea for the report. It also grades how sure a finding is, as this skill does.

## My own cases

These lines come from my own work, not from a source:

- An audit reads and changes nothing unless I say so.
- A key lives in an ignored file or in the environment, never in a commit, and the ignore rule is checked.
- Look at what git ignores before a folder is copied to a public repo. A plain copy carries those files with it.
- What leaves with a repo: names, work email addresses, ticket keys, and what is on the screen behind a screenshot.
- The same access rule on every way to reach the same data, and a refused request sent straight to the server.
- The cookie settings, the forged request from another site, and old and new sign-in running side by side.
- Development services that listen on the local machine only.
- Never install a package from the public site when it is meant to come from a private store.
- An installer piped from the web into a shell is run by a person.
- A download is checked against a published checksum before it runs. My repo [hat](https://github.com/yavuz-ozkan/hat) does this.
- Describe an attack the way an attacker would really do it, and check a story before repeating it.
- Never let a secrets scanner send what it finds to another service to test it. This came from the skill's first trial.

The first real audit under this skill also changed the page. It showed that a lock file means little if an install path ignores it, that a tool with no server needs its own way to be probed, and that read-only git commands can still write.

## The dependency check

| Part of the check | Source |
|---|---|
| What counts as a dependency: build tools and GitHub actions too | [SLSA specification v1.2, Threats and mitigations](https://slsa.dev/spec/v1.2/threats). [GitHub Docs, Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) |
| A hash for every package | [pip documentation, Secure installs](https://pip.pypa.io/en/stable/topics/secure-installs/). [PyPI Blog, incident report of 2026-04-02](https://blog.pypi.org/posts/2026-04-02-incident-report-litellm-telnyx-supply-chain-attack/) |
| Every install the project runs itself uses the lock | [npm Docs, npm ci](https://docs.npmjs.com/cli/v11/commands/npm-ci). [uv documentation, Locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/) |
| What a user installs cannot use my lock | [OpenSSF, npm Best Practices Guide](https://github.com/ossf/package-manager-best-practices/blob/main/published/npm.md). Auditing what the version ranges allow is mine |
| A package from a git address or a web link is a finding | [GitHub Advisory GHSA-g7cv-rxg3-hmpx](https://github.com/advisories/GHSA-g7cv-rxg3-hmpx). [pnpm documentation, Supply chain security](https://pnpm.io/supply-chain-security). Treating it as a finding is mine |
| Actions pinned to a full commit ID, or GitHub's lock file for actions | [GitHub Docs, Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) and [Workflow dependency lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles). [GitHub Advisory GHSA-mrrh-fwg8-r2c3](https://github.com/advisories/GHSA-mrrh-fwg8-r2c3), where tags were moved. GitHub allows a tag when you trust the publisher. Asking for a commit ID every time is stricter, and mine |
| The severity score alone does not set the order | [FIRST, CVSS v4.0 FAQ](https://www.first.org/cvss/v4.0/faq) and [User Guide](https://www.first.org/cvss/v4.0/user-guide) |
| The four questions: used in real attacks, reachable from outside, can be automated, how much the attacker gets | [CISA, Binding Operational Directive 26-04](https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk). [CISA, SSVC](https://www.cisa.gov/stakeholder-specific-vulnerability-categorization-ssvc), made with CMU SEI. [CISA, Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) |
| When such a hole is a must-fix, and what counts as shown | Mine |
| The five reasons for "not affected" | [CISA, Minimum Requirements for VEX](https://www.cisa.gov/sites/default/files/2023-04/minimum-requirements-for-vex-508c.pdf), section 2.7, with the five labels in 2.7.1.1.3. The same five are in [OpenVEX](https://github.com/openvex/spec/blob/main/OPENVEX-SPEC.md) and [CSAF 2.0](https://docs.oasis-open.org/csaf/csaf/v2.0/os/csaf-v2.0-os.html). The format also accepts a written statement in place of a named reason. Asking for a named reason every time is stricter, and mine |
| Two of the reasons are hard to prove | [OpenVEX Specification v0.2.0](https://github.com/openvex/spec/blob/main/OPENVEX-SPEC.md) |
| A tool's "not reached" is a hint, not proof | [CISA, VEX Status Justifications](https://www.cisa.gov/sites/default/files/publications/VEX_Status_Justification_Jun22.pdf). [The Go project, govulncheck](https://pkg.go.dev/golang.org/x/vuln/cmd/govulncheck), which lists what it cannot see. [GitHub Docs, Dependabot alerts](https://docs.github.com/en/code-security/dependabot/dependabot-alerts/viewing-and-updating-dependabot-alerts). Calling "never called" the weakest of the five reasons is mine |
| Search the code yourself; build-only packages are not "not shipped"; the reasons never clear a poisoned package | Mine |
| Clear one hole at a time, with a reason | [OWASP, Vulnerable Dependency Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Vulnerable_Dependency_Management_Cheat_Sheet.html) |
| Build-only packages rank lower, for a known hole | [GitHub Docs, About Dependabot auto-triage rules](https://docs.github.com/en/code-security/dependabot/dependabot-auto-triage-rules/about-dependabot-auto-triage-rules) dismisses some low-impact alerts on development-only packages by default. [SLSA v1.2](https://slsa.dev/spec/v1.2/threats) says anything in the build can change the output. The condition I set between the two is mine |
| A poisoned package never ranks lower | Mine, from reading the incident reports listed under "Poisoned packages" below |
| Before a new package: do I need it, is it the real one, is it looked after, what does it run at install | [OpenSSF, Concise Guide for Evaluating Open Source Software](https://best.openssf.org/Concise-Guide-for-Evaluating-Open-Source-Software). "One maintainer is a note" and the line about Python are mine |
| A package name an AI suggested is checked before it is installed | Spracklen and others, [We Have a Package for You!](https://www.usenix.org/conference/usenixsecurity25/presentation/spracklen), USENIX Security 2025. [OWASP, NPM Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/NPM_Security_Cheat_Sheet.html). Checking when a package was published, and its history: Bar Lanyado, [AI package hallucinations](https://www.lasso.security/blog/ai-package-hallucinations), Lasso Security, 2024. "Under 90 days is recent" and "every package an agent picks counts" are mine |
| The same name on the public site as in a private store | My own case. Also [pip documentation, pip install](https://pip.pypa.io/en/stable/cli/pip_install/) and [The GitHub Blog, Avoiding npm substitution attacks](https://github.blog/security/supply-chain-security/avoiding-npm-substitution-attacks/) |
| What a failed question does to the verdict | Mine |
| The audit tool run against the lock file; each new package named in the plan | My own cases |
| The tools fetched for these checks follow the same wait; a version that was too fresh when it entered the lock file is a should-fix; the checks for an Action that other people call | Mine |
| Wait before taking a fresh release | [OpenSSF, Concise Guide for Developing More Secure Software](https://best.openssf.org/Concise-Guide-for-Developing-More-Secure-Software) says about 3 days. [CISA, alert of 2026-04-20](https://www.cisa.gov/news-events/alerts/2026/04/20/supply-chain-compromise-impacts-axios-node-package-manager) says 7. The PyPI report above gives 3-day examples. I chose 7 |
| A fix for a hole does not wait | [GitHub Docs, Dependabot options reference](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference). [Renovate Docs, Minimum release age](https://docs.renovatebot.com/key-concepts/minimum-release-age/). The PyPI report above |
| Install scripts switched off, with a short allow list | The CISA alert of 2026-04-20. [OWASP, NPM Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/NPM_Security_Cheat_Sheet.html). The docs of pnpm, Yarn, Bun and Deno, where this is the default |
| The project's own automated checks: least permission, no outside value pasted into a script, no stranger's code where secrets are | [GitHub Docs, Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) and [Script injections](https://docs.github.com/en/actions/concepts/security/script-injections). [The Nx advisory GHSA-cxm3-wv7p-598c](https://github.com/nrwl/nx/security/advisories/GHSA-cxm3-wv7p-598c) |
| No cache from a stranger's run is used by a job with secrets | [TanStack, postmortem of 2026-05-11](https://tanstack.com/blog/npm-supply-chain-compromise-postmortem) |

## Fixing dependencies (the reference file)

| Line | Source |
|---|---|
| Fixes first and fast, routine updates often and small; one major version at a time | [Renovate Docs, Upgrade best practices](https://docs.renovatebot.com/upgrade-best-practices/). The OpenSSF guide for developing more secure software, linked above |
| Fix through the package I depend on directly | The OWASP cheat sheet on vulnerable dependencies, linked above. The way out when that fails is mine |
| The fix is late, or no fix will come | The same OWASP cheat sheet. [NIST SP 800-218](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf), task RV.2.2 |
| How fast poisoned versions were removed | The PyPI report and the TanStack postmortem, linked above. [The Axios post-mortem](https://github.com/axios/axios/issues/10636). The five weeks for xz: William Woodruff, [We should all be using dependency cooldowns](https://blog.yossarian.net/2025/11/21/We-should-all-be-using-dependency-cooldowns) |
| The setting names | Each tool's own documentation |

## Poisoned packages

| Line | Source |
|---|---|
| Search the caches; treat a machine that installed it as broken into; replace keys without waiting for proof; go back to a version from before the attack | CISA alerts of [2025-03-18](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-tj-actionschanged-files-cve-2025-30066-and-reviewdogaction), [2025-09-23](https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem) and [2026-04-20](https://www.cisa.gov/news-events/alerts/2026/04/20/supply-chain-compromise-impacts-axios-node-package-manager). The Axios post-mortem, the TanStack advisory and the Nx advisory, linked above |
| A poisoned action: the runs, their logs, the secrets they could see | [GitHub Advisory GHSA-mrrh-fwg8-r2c3](https://github.com/advisories/GHSA-mrrh-fwg8-r2c3). The CISA alert of 2025-03-18 |
| How a news check is run: three questions for each repo, the installed version as proof, no other check on the way, no tool downloaded during an alert | Mine |
| Install nothing during the alert; a bad version in a lock file or a cache counts as installed until shown otherwise; stop other work on that machine; clean nothing yourself | Mine, and stricter than the sources. No official source says to stop all installs. They say not to install the affected versions |

## What has no source

Three checks rest on general knowledge and not on a case of mine or a source I can name: input from outside, what the app tells a stranger, and agents and the skills they load. They stay in the page as candidates. Each one is kept only if it finds something in a real run.

Not covered at all: container images, and languages beyond Python and JavaScript in any detail.
