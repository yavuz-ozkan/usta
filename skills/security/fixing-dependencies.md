# Fixing dependencies

Use this to shape the suggested fixes and the drafted tickets in a security report. You do not apply them.

## The order
- Fixes for holes come first and go fast. Routine updates happen often and in small steps, because a project that is far behind cannot take an urgent fix quickly.
- Take one major version at a time. The major version is the first number. Read what changed.
- A hole in a package that another package pulled in is fixed by updating the package I depend on directly. If that package has no release that takes the fix, forcing the inner version is a choice for me, with the tests run.
- If the fix is late, apply the publisher's workaround, find my calls to the weak code, and keep the fix on the plan.
- If no fix will come, draft a ticket to replace the package.

## Why wait before taking a fresh release
In the attacks of 2026, the poisoned versions were found and removed within hours: under 4 hours for two packages on the Python site, about 3 hours for Axios, under 5 hours for TanStack. One attack, on the xz tool in 2024, went unseen for about five weeks. A wait of days would not have caught that one.

## The settings, by package manager
Minimum age for a new version: npm `min-release-age`, pnpm `minimumReleaseAge`, Yarn `npmMinimalAgeGate`, Bun `minimumReleaseAge`, pip `--uploaded-prior-to`, uv `exclude-newer`, Dependabot `cooldown`, Renovate `minimumReleaseAge`.

Install scripts: npm `ignore-scripts` and `allowScripts`; pnpm `allowBuilds`; Yarn `enableScripts`; Bun `trustedDependencies`; Deno `--allow-scripts`; pip `--only-binary :all:`; uv `no-build`.

Check each name against the tool's own docs for the version in use. These names were read on 2026-11-22 and the tools change.
