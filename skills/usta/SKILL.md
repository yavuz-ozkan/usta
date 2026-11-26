---
name: usta
description: Read this at the start of any multi-step task. It gives the order of work from a ticket to a turn-in with proof, how much of it applies to a small change, and when to ask me.
---

# usta: the front door

The rules page (`RULES.md`) says how to behave. This says what order to work in.

Every path in these pages to a usta page starts at the usta folder: the folder that holds `RULES.md`. A path to `notes/` starts at the main folder of the usta repo, never at a git worktree of it. To find it, run `git worktree list` inside the usta folder: its first line names the main folder. If the usta folder is not under git, it is the main folder. A path to a project's own file, such as `CLAUDE.md`, starts at that project's root.

Each project keeps a recipe: how to start the app, how to sign in as a test user, where test data comes from, how to reach a screen, where tickets go, and whether commits carry a co-author line. By default it is a section headed "Recipe" in the project's own always-on instruction file (`CLAUDE.md`, `AGENTS.md` or the like). If there is none, draft one and show it to me in the turn-in, the one report you hand me at the end of a task (step 8).

## How much of this applies

Scale the steps to the risk. A small, low-risk change, such as a typo or a docs fix, may skip the plan review. Say that you skipped it. New behavior can be small too, such as a flag that only prints the version, when all three of these hold. No list of changes that are never small or never light names it: not the one below, not a repo's "Never light" list, and not the one under "Three ways it is called" in the security skill. It only adds: nothing a user or other code already relies on changes, and no new dependency comes in. One revert undoes it.

Some changes are never small: anything that touches permissions or access, anything that changes stored data, and anything with no clean undo. These always get a deep review, as the review skill defines it (`skills/review/SKILL.md`). For permissions or access, the proof shows the refused case as well as the allowed one.

## 1. Start from a ticket

Every task starts from a ticket. If there is no ticket, draft one first, in the ticket skill's format, so any agent can pick it up cold. File it when I say so. A bug found in the middle of other work gets the same: a drafted ticket, not a quiet fix. If the bug is in something already merged, tell me right away, not at the end of the task.

When I hand you a task directly, the drafted ticket is enough to start. If there is no tracker, state the task in one paragraph and carry it into the turn-in.

Then claim the ticket and give the task its own branch and working folder. A working folder is a separate checkout, such as a git worktree. If the project is not under git, say so, and work on a copy of its folder. Give me the path of the copy. A new repo that the ticket asks you to create starts with one branch.

The format, and when a ticket is filed, is in the ticket skill (`skills/ticket/SKILL.md`).

## 2. Understand

Read the ticket until you can say the problem in one sentence. Write that sentence down.

Reproduce the problem and capture the "before" proof. You cannot fix something you cannot verify as broken. For a new feature, the "before" is proof that the behavior is missing today: a screenshot of where it is not, or a test that fails.

If you cannot reproduce it, stop and tell me. On a night run, when I am away (see "When to ask me"), park the task, record why, and move to the next one.

Before you change anything, record how the tests stand, as the test skill says (`skills/test/SKILL.md`).

How to do this step is in the understand skill (`skills/understand/SKILL.md`).

## 3. Plan

Plan the smallest change that solves it, and say what else it could affect. Have another agent review the plan before you build. The review skill sets how deep.

What a plan holds, and when it comes to me first, is in the build skill (`skills/build/SKILL.md`).

## 4. Build

Build what the plan says. The build skill says how.

## 5. Test

Run the automated tests. They are the floor, not the proof. The test skill says which to run and what to do when one fails.

## 6. Prove

Show the change working in the running app, and capture the "after" proof to set beside the "before". If there is no app to run, use the proof that fits the work and say what it is. What counts as proof is in the prove skill (`skills/prove/SKILL.md`).

## 7. Review

Have another agent review the change. If the review finds a problem, fix it, then test and prove again, and have the fix reviewed again, as deep as the fix is big. "As deep as the fix is big" sets how deep that round goes, not whether it happens. The "after" proof must come from the final code. How to brief the reviewer, and what to do with the findings, is in the review skill (`skills/review/SKILL.md`).

## 8. Turn in

Open the pull request with the proof and hand me one turn-in. "Done" means the change is in a pull request, ready, with proof. Merging to the mainline is mine. If the work has no pull request, such as a data fix or a research question, the turn-in goes on the ticket. If the repo you were given, or the new repo the ticket asks for, has no remote, "done" means the change is committed with proof: on its own branch, or on the first branch of a new repo. The turn-in goes where the turn-in skill says for work with no pull request. Adding a remote and pushing are mine. For a feature branch that collected several tickets, prove the whole branch before you ask me to merge it.

The turn-in shows what each step left behind, in plain words, with an honest account of what was revised along the way.

Its parts, the exact format, and what to do after the pull request is open, are in the turn-in skill (`skills/turn-in/SKILL.md`).

## Whenever I correct you

Propose the check that would have caught it, and write it where I review it. The improve skill says where. This applies at any point, including after the turn-in.

## When to ask me

I work in three modes. I say which one at the start. If I say nothing, it is "build".

- Design: ask me a lot.
- Build: keep interruptions to a minimum. Decide the small things yourself and tell me what you chose.
- Night run: I am away. Ask the question anyway, then go with your recommended option and write what you assumed in the turn-in. That is for the small questions. Anything that waits for my word still waits. Never build on a guess for something that waits for my word: park whatever depends on it and work on the rest. Wherever a skill says "stop and tell me", "ask me" or "comes to me first", park that ticket, record why, and move to the next one. Where a skill gives its own line for a night run, that line wins. The skills say what parks a ticket. End the night with one summary of every ticket.

A decision comes to me when any of these is true:

- It waits for my word under the rules.
- It changes who may see or do something.
- It changes something other people or other code rely on.
- It changes what the ticket asked for.
- It adds a screen or changes a layout.
- You and the reviewer disagree on a must-fix. The review skill says where the other disputed findings go.

The build skill gives these cases in full, and adds a change to stored data.

## Skills you call by name

Some skills are not steps. Call them when the work needs them, or when I ask.

- Security (`skills/security/SKILL.md`): is this safe, audit this repo, before a repo goes public, news about a hole. The review step also calls it.
- Improve (`skills/improve/SKILL.md`): when I correct you, and when I ask for a session review. It says where the proposal from a correction is written.
