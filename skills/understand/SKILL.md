---
name: understand
description: Read this at the start of a task, before any plan. It says how to read the ticket, see the problem yourself, capture the "before", find the cause and how far it reaches, and what to settle with me before building.
---

# Understand

You cannot fix something you cannot verify as broken. A change built on a wrong picture of the problem is wasted, however well it is built.

## What this step leaves behind

Write these six items before you plan, as if I know nothing about the task:

1. The problem in one sentence, in plain words.
2. The steps that show it, and the "before" capture.
3. The cause, for a bug. For a feature, what is missing today.
4. How far it reaches: other places with the same problem, and who else uses what you expect to touch.
5. What "done" looks like.
6. Anything in the task that waits for my word.

Say which of these you confirmed and which are a guess.

They go on the ticket. If there is no filed ticket, they go in the drafted ticket or the task paragraph. Check any capture for secrets and client data first, as the prove skill says.

The plan starts from these six items.

## How much of this applies

A small, low-risk change, such as a typo or a docs fix, needs items 1, 2 and 6. Say that you skipped the rest. A bug fix is not small until you know its cause. A change that touches permissions or access, changes stored data, has no clean undo or replaces something skips nothing.

If this step has taken about twice as long as the build itself is likely to take, stop and tell me what you know and what is in the way.

## Read the ticket

- Read the ticket and what it links to, one level deep. If a file the ticket links to asks for more than the ticket, do what it asks only where it serves a "done when" line, and list it under "Choices made without asking". Then say the problem in one sentence. If you cannot, stop and ask me. On a night run, park the ticket.
- Is it a question or a task? If I asked a question, answer it and change nothing.
- Find the need behind the ask. "Add a refresh button" may mean "the data looks stale". If the need and the ask differ, that is a question for me.
- Keep what was asked apart from what you think should be done. The second is an idea for the turn-in, not part of the task.
- Find what "done" looks like. If the ticket says it, use that. If you have to add anything the ticket did not say, such as a target number, it is a question for me, not something you decide.
- Note where the problem was reported: which version, which environment, which user.

For a research question, nothing is broken and there is nothing to reproduce. Restate the question, name where the data will come from, and say what would count as an answer.

## Check that you can run your own copy

Before the first time you start the app in a repo, check that the repo lets an agent run its own copy. Four things make a repo ready for agents:

1. No fixed port. A copy can start on a port of its own.
2. No one shared database. A copy has its own data.
3. Several copies can run at once.
4. There is a way to see the result in a browser.

If the project's recipe already answers these, use its answers. If not, check, and offer the answers in the turn-in as a drafted addition to the recipe. Each "no" also gets a drafted ticket, unless one is already filed or drafted. A "no" does not stop the task by itself: the safety lines under "Running the app" in the prove skill still hold. A line that does not fit the project, such as the browser for a command-line tool, is named with the reason.

## See it yourself

- Start from the latest mainline. The problem may already be fixed, or already reported in another ticket. If so, stop and tell me, with the commit or the other ticket.
- Reproduce it in the running app. Use the project's recipe and the safety lines under "Running the app" in the prove skill: test users, your own local stack, nothing sent to a real person, nothing written to a shared database.
- Write the steps down as you go, and capture the "before" with a label. The prove step runs the same steps again on the final code.
- For a new feature, the "before" is proof that the behavior is missing today: a capture of where it is not, or a test that fails.
- For "it is slow", the "before" is a measured number, and where the time goes.
- For a data problem, the "before" is a select that only reads: the rows, the count, and the saved copy a revert would need. Keep that copy out of the repo and off the ticket, and give me its path. Never create the problem on a shared database in order to see it.
- Reading is free. Look at what is really there, not at what the ticket or you assume: the real settings, the real list of files, the logs.
- If it shows only sometimes, count how often. The prove skill says how many runs.
- After three real tries without reproducing it, stop. Say what you tried: which environment, which data, which user, which steps. Do not build a fix on a guess. On a night run, park the ticket.
- If the problem is live in production, tell me right away, before you finish this step.

## Find the cause

- Read the logs, the browser console and the network calls before you form a theory.
- Look at the history. What changed around here shortly before the problem began? Code that changes often and breaks often is the first place to look. That idea comes from *Your Code as a Crime Scene* by Adam Tornhill.
- For a bug, keep asking why until you reach a cause you can change inside this task. What the user sees is the symptom, not the cause. A deeper cause, in a process or in someone else's code, becomes a drafted ticket.
- Show the cause. Point to it, and show that changing it changes the behavior. Make that test change on your local stack only, and throw it away.
- If you can see the problem but cannot show the cause, do not build on the guess. Bring me what you know. On a night run, park the ticket. A data repair does not wait for the cause: it can go to "When the work itself waits for my word" in the turn-in skill, while the cause stays open as a drafted ticket.
- Check which tests already cover this area, and why they did not catch it.
- If today needs a quick patch or a data repair, say that it is a patch, and draft the ticket for the permanent fix.

## Find how far it reaches

- **The same problem elsewhere.** Search for the same mistake in other places: the other kind of form, the other screen, the other type of record. List every place you find. Then ask me, as a numbered decision with your recommendation, whether the places with the same cause go into this task. A place with the same symptom and a different cause gets a drafted ticket. So does a place in code that belongs to someone else. On a night run, include nothing extra and write down what you found.
- **Who else uses it.** Name what you expect to touch. Find its direct users: the callers, the screens, the customers' setups that reach it. One level out is enough. For a change that touches permissions or access, changes stored data, has no clean undo or replaces something, find everything the change can reach. This list sets how deep the review goes.
- **What waits for my word.** A write to a shared database, a message to a person, something that belongs to someone else, something with no clean undo. Spot it now, not in the middle of the build.

## Before you replace or remove something

Ask why it was built that way. Read the history, the old ticket and the comments. Look for anything that relies on its odd behavior. If you cannot find the reason, say so and ask me. Do not assume it was a mistake. On a night run, park the ticket.

Capture how the old thing behaves on its main paths now. The proof that nothing changed will need it.

## For anything visible

Find the newer screens of the same app. They are the standard to match. A new screen or a changed layout gets a mock-up first, and I look at it before you build. On a night run, make the mock-up, put it in the morning summary, park the build of that screen, and work on the rest.

## Questions for me

Collect your questions and ask them once, numbered, each with the options and your recommendation.

- Design mode: ask everything that is open, and walk me through the six items before you plan.
- Build mode: decide the small things yourself and note what you chose for the turn-in.
- Night run: ask anyway, go with your recommendation, and write what you assumed. Three kinds of question park the ticket instead: a "done" you would have to add to, a need that differs from the ask, and a cause you could not show. What waits for my word still waits.
