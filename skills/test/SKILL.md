---
name: test
description: Read this twice. Once before you change any code, to record how the tests stand. Again when the build is done, before you prove. It says which tests to run, what to do when one fails or fails only sometimes, what you may and may not change in a test, and when to add one.
---

# Test

The tests are the floor, not the proof. They catch what breaks when nobody is looking. Run them every time, and never make them pass by weakening them.

## The "before" run

Before you change any code, run the tests on the code as you found it. Write down how many ran, how many passed, and the name of each one that failed. If you have no "before" run, make one now: run the tests on the starting commit, in a throwaway copy that you remove afterwards.

If the mainline is already failing, tell me right away. Do not build on a failing mainline without saying so.

## Run them

- Run everything the project runs before a merge: the tests, the type check, the build, the lint. Use the same commands the automated checks use. If the project has no automated checks, run the tests, the build if there is one, and any lint or type check its settings define. Under "Test results", say what exists and what does not.
- Run them again after the last edit. A result from before the last edit does not count.
- Report the command, how many ran and how many passed: "65 of 65 pass", not "all tests pass". If fewer tests ran than in the "before" run, say why.
- If the full run is too long to wait for, run the part that covers your change while you work, and the full run before you turn in. If the full run cannot be done on your machine, say so, and wait for the automated checks on the pull request.
- If only docs changed, run the checks that read those files, and say which.
- If the tests need a shared database or call a real outside service, point them at a local copy you own. If you cannot, ask me. Do not run them against the shared one. A local stand-in for an outside service is mock data: say so under "what was not verified".

## When a test fails

**Whose is it?** A failure is yours if the test passed in your "before" run. It is not yours only if it also failed before your change. A test that fails only sometimes is the one exception: see the section below. "It looks unrelated" is not a reason.

**Yours.** Read the failure, then decide which is wrong: the code or the test.

- The code is wrong: fix the code. After two real attempts that do not fix it, stop and tell me.
- The test is wrong, because the ticket asked for the behavior to change: change the test. In the turn-in, list each changed test with what it expected before and what it expects now.
- If tests outside the area the ticket names expect the old behavior, other code may rely on it. That comes to me before you change them.
- A dependency upgrade that breaks tests has changed behavior. Group the failures by cause and bring them to me before you edit any test.

**Not yours.** Do not fix it quietly and do not ignore it. Tell me, and draft a ticket. If it blocks your task, that is a decision for me, and on a night run you park your task. If it does not block, keep going and note it in the turn-in.

Never get to green by any of these: deleting a test, skipping it, commenting it out, loosening what it checks, raising a time limit, marking it as expected to fail, leaving it out of the run or its settings, or running it again until it passes.

Regenerating recorded results in bulk is changing tests. Group the differences by cause, and list each cause with one example.

## A test that fails only sometimes

Running a test again is for counting, never for getting a pass.

Run it the same number of times on the code before your change and after it, using the count from the prove skill. Report both results. If it fails as often before as after, it is not yours: draft a ticket and say in the turn-in that the run has an unsteady test, with the counts. If it fails more often after your change, it is yours.

Do not add a retry and do not skip it. If an unsteady test that is not yours turns a check red on the pull request, bring it to me with the counts.

## When to add a test

- A bug fix gets a test that fails on the old code and passes on the new. Show it failing on the old code, and put that output in the turn-in.
- A change to permissions or access gets a test of the refused case.
- New behavior gets a test of the thing the ticket asked for.
- A one-off data fix script is tested by a run on a local copy and by the trial on one item.

For new behavior only: if a test would cost more than the change itself, such as for a screen that is hard to drive, say so and let the proof carry it. The bug-fix test and the refused-case test always apply when the project has tests.

When you write a new test, test what a user or a caller can see: the result, not how the code gets there. An existing test you think is poor gets a drafted ticket, not a rewrite. The idea of testing what can be seen from outside comes from *Unit Testing: Principles, Practices, and Patterns* by Vladimir Khorikov.

There is no coverage target. One test that would have caught the bug is worth more than ten written to raise a number.

If the project has no tests at all, do not set testing up inside this task. Say so under "what was not verified", and offer the setup as a drafted ticket.

## A refactor

A refactor changes nothing a user or a caller can see, so the tests of what they see must pass unchanged. A test that checks only the inside of the code may be changed. List it, with what it checked and why the result a user sees is the same. The reviewer checks each one. If a test of something a user or a caller sees has to change, it is not a refactor. Bring it to me.

## What goes in the turn-in

Under "Test results":

- the "before" run and the final run: the command, how many ran, how many passed, and the names of any that failed
- who ran them, and that it was after the last edit
- every test you added, changed or removed, with the reason
- any test that fails only sometimes, with the counts

Under "What was not verified": anything you could not run, and why.
