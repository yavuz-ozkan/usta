# A real turn-in

This is the turn-in from the first task run under these rules: preparing my private repo `tempo` so I could decide whether to make it public. It was written before this skill existed, and I have moved it into the skill's format. The facts are the original's. The folder paths are swapped for neutral ones, and three phrases quoted from that repo are cut under heading 10. The verdict line and the recommendations under heading 11 are new, because the original had none. Under heading 12 the original had nothing, and it says so.

There was no tracker for this task, so the turn-in was a file.

It is a real turn-in, not a perfect one. It falls short of the skill in four places, and a turn-in written today must not copy them:

1. Heading 1: the verdict is not one of the three forms. Today it would read "ready with a decision for you".
2. Heading 5: the screenshot was "looked at" by agents. Today the screens come to me, with "look at the screens" under heading 11.
3. Heading 6: there is no "before" run of the tests, only the final run.
4. Heading 7: the reviewers' models are not named.

---

## 1. Verdict

Ready for your decision on publishing. Six choices need your accept or overrule. One gap to know before you decide: the dashboard was run only on its built-in mock data, never against the real API.

2026-11-18. First version.

## 2. What was asked

Prepare my private repo `tempo`, a dashboard of team-level engineering metrics, so I can decide whether to make it public: no employer, client or coworker details, no secrets, and a README that works for a stranger.

## 3. What changed

1. A new copy holds only the files git tracks: 78 files.
2. Three internal notes files are left out: `NOTES.md`, `docs/BUILD_GUIDELINES.md`, `docs/SPEC.md`.
3. About 145 comment lines were reworded, to remove pointers to those files and wording left over from the agent build.
4. README: the quick-start steps now work on a fresh copy, the needed Node version is stated, a screenshot is at the top, and three lines are reworded plainly.
5. The package file no longer holds my email address. My name stays.
6. The mock data is labelled `example/repo`, not a real open-source project.
7. The dashboard's build tool (vite) went from version 5 to version 7, to clear two security notices.

Left untouched: the original at `~/code/tempo` was only read. Nothing is committed, tagged or published. No code behavior changed; only comments did.

The copy is at `~/code/tempo-public`.

## 4. How it works, explained simply

Publishing a repo means strangers see every file and, normally, every past version of every file. So the safe way is to make a second folder that contains only what should be public, start its history from zero, and check that copy as if I were the stranger. The original stays private and untouched, which is also what makes every step easy to undo.

## 5. Before and after

| Check | Before | After |
|---|---|---|
| README quick start on a fresh copy | Fails: "program not found" | Works. The install step runs, and every command starts |
| Security notices in the dashboard's packages | 2 (one high, one moderate) | 0 |
| Screenshot | None | `docs/screenshot.png`, mock data, looked at by the builder, the reviewer and Claude |
| Agent-build wording, other project names, hosting provider, personal email | About 60 lines | 0 |
| My local settings file with a real token | A plain folder copy would have carried it | Not in the copy |
| Employer terms and work ticket numbers | 0 | 0 |

## 6. Test results

- 65 of 65 automated tests pass. Run by the builder, by the reviewer, and again by Claude after the last edit.
- The dashboard's type check, build and mock-data build pass.
- A comparison of the code structure, before and after, shows every file under `tempo/` is identical to the original apart from comments.
- Tests changed: four test files, only to use the new mock label. None removed.
- Secrets scan: one hit, the default login for the local database container, which is a placeholder.

## 7. Reviews

**The plan.** Claude wrote it. A second agent on a different model reviewed it before any work started and said "not as written". It caught four things:

- A plain folder copy would have carried my local settings file with a real token.
- Removing the notes files would leave about 20 dead pointers.
- The spec file was a bigger problem than one line.
- The build-tool update had to come before the screenshot.

The plan was changed before the build began.

**The change.** Two rounds, by an agent that did not do the work.

- Round 1: not ready. Ten findings, including a broken quick start, my email in the package file, and made-up numbers shown under a real project's name. All ten were fixed.
- Round 2: ready to consider publishing. It found that the fixes themselves had added comments claiming a check against a live database that no test performs. Claude corrected those comments, then reran the tests and the build.

## 8. What was not verified

1. The real data path. It needs a database and a GitHub token. Five quick-start commands were only shown to start.
2. The Docker image build.
3. A clean machine, or Linux. Everything ran on one Windows machine.
4. The automated checks on GitHub. They have not run on the copy.

## 9. What breaks if this is wrong, and how to undo it

- Biggest risk: the build tool jumped two major versions. Everything builds and the mock dashboard runs, but the dashboard talking to the real API was not exercised. Undo: restore two files in `frontend/` from the original.
- Any single file: take it again from the original repo.
- The whole job: delete `~/code/tempo-public`. Nothing else was touched.

## 10. Choices made without asking

1. `docs/SPEC.md` is left out of the public copy. The other option was to clean it line by line.
2. My email is removed from the package file. The other option was to keep it.
3. A README line was reworded plainly. The other option was to keep it. The wording is cut from this example.
4. A second README line was reworded plainly. The other option was to keep it.
5. A third README line was reworded plainly. The other option was to keep it.
6. The build tool is at version 7.3.8. Version 6.4.6 would be a smaller jump and also clears the notices, but was not tested.

## 11. Yours to do or decide

1. The first commit, the version tag, and publishing. A fresh history drops the old `v0.1.0` tag. Recommendation: publish with a fresh history and put the tag back on the new first commit.
2. The README says "zero consent needed, zero risk". That is an absolute claim about privacy. The reviewer suggested "public data only, so no consent step". Recommendation: take it.
3. The README does not tell a visitor the fastest way to see the dashboard. The reviewer suggested one line showing how to run it on mock data. Recommendation: take it.

## 12. Ideas not done

None were offered in the original. I asked for them afterwards, which is why this heading exists. The ideas that came then: a moving clip of the dashboard at the top of the README, in place of the still screenshot, and a banner image.
