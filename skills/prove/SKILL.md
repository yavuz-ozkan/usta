---
name: prove
description: Read this when the tests pass and you need to show the change working. It says what counts as proof, how to capture before and after, what to capture for each kind of change, and what to do when you cannot prove it.
---

# Prove

The tests are the floor. They tell you the code does what the tests say. Proof shows me the thing I asked for, working in the running app. Real applications are more complicated than their tests, so I want both.

## What counts as proof

Proof is something I can look at, produced by the running thing, from the final code.

These count:

- a screenshot or a short recording of the app in use
- a command and its output, shown together
- a request to the running app and its response
- rows read from the database before and after

These do not:

- "the tests pass", alone
- reading the code and reasoning that it must work
- a capture taken before the last edit
- a screen that only shows the page loaded
- a success message alone. For anything that saves, show that it held: reload the page, or read it back.
- mock data shown as if it were real. Mock data is fine when you say it is mock. If all of the proof is on mock data, say so in the verdict of the turn-in and under "what was not verified".

## How much of this applies

Scale the proof to the risk. A small, low-risk change may skip the "try to break it" step and the extra window sizes and states. Say that you skipped them.

A change to permissions, access or stored data, or one with no clean undo, skips nothing.

## Running the app

Each project needs a recipe: how to start the app, how to sign in as a test user, where test data comes from, and how to reach a screen. It also says where tickets go: the tracker, and the project or queue. It also says whether commits carry a co-author line, which is a line at the end of each commit message that names the AI as a co-author. If the recipe does not say, keep the line and list it under "Choices made without asking". Look for it in the project first, where the front door says it is kept. If there is none, work it out, use it, and offer it to me in the turn-in as a drafted addition to the project. The recipe says where the test login is kept. It never holds the login itself.

- Use test users and test data. Never my own login.
- Prove on your own local stack first. Use the lowest environment that can show the thing.
- Deploying to a shared environment to prove something waits for my word.
- Anything the change sends out, such as an email, a chat message or a payment, goes to a local catcher or a test address. The proof is what the catcher received. Nothing reaches a real person.
- If the app will not start after two real attempts, stop and tell me what you tried.

## Before and after

1. Use the steps and the "before" capture from the Understand step. If there are none, write the steps now and capture the "before" from the code as it was before the change.
2. Run the same steps on the final code and capture the "after".
3. Look at each capture as I would. Is there an error message, an empty table, the wrong user, a spinner? Does it show the thing the ticket asked for?
4. If the code changes after a capture, capture again.

Keep everything else the same on both sides: the user, the data, the window size. The only difference I should see is the change.

## What to capture, by kind of change

- **Something visible.** The whole screen in use, not only the changed piece. For the "after", add a narrow and a wide window, and the states a user will meet: empty, filled, error. I judge screens by eye, so do not tell me it looks good. Show me, and put "look at the screens" under "Yours to do or decide" in the turn-in.
- **A bug.** The steps that showed it broken now show it fixed. Add one related case the fix should also cover, and say why you chose it. If dates were wrong on one kind of form, show the other kind too.
- **Behavior with no screen**, such as an API or a job. The real request and response, or the command and its output.
- **A command-line tool or a library.** There is no app, and it can still be proven. For a tool, the command and its output. For a library, a short script that calls it the way a user would, and its output.
- **Permissions or access.** The allowed case and the refused case. Try the direct link as a user who should not get in. Then send the request straight to the server as that user, and show the refusal. A hidden button is not a refusal.
- **Stored data.** The rows before, the rows after, the count you expected against the count that changed, and rows that must not change, unchanged. On a shared database nothing is written to make a capture: follow "When the work itself waits for my word" in the turn-in skill.
- **A setting that switches new behavior on.** Show it off, matching the "before". Then show it on.
- **A refactor or an upgrade**, where behavior must not change. The main paths through the changed code, each giving the same result before and after, and the same tests passing.
- **Instructions or docs.** Follow them yourself on a fresh copy.

## After the asked thing works, try to break it

Pick three to five ways a real user could get it wrong: empty input, very long input, the wrong user, the same action twice, the back button. Try them. Say what you tried and what happened. A problem inside the task is fixed. A problem outside it gets a drafted ticket.

The idea for this step comes from *Explore It!* by Elisabeth Hendrickson.

## When you cannot prove it

- **The proof does not show it working.** Then the change is not done. Go back to build. Do not crop the capture or pick the one run that passed. If the second attempt also fails, stop and tell me. On a night run, park the ticket, with the failed capture and what you tried.
- **The bug shows only sometimes.** Count how often it failed before the change. Before you start, choose a number of runs large enough that the old bug would almost surely have shown. For a bug that showed one time in five, that is at least 20 runs. Run that many before and after, and report both counts. One failure after the change means it is not fixed.
- **You cannot run the app.** Say what you tried. If a test login or a key is what is missing, ask me for one. On a night run, park whatever depends on it. If you turn in without proof from the running app, say so in the verdict and first under "what was not verified". Do not pass a weaker proof off as the real one.
- **You can show part of it.** Show that part. List the rest under "what was not verified" in the turn-in, biggest gap first.

## Label every capture

Under each one, one plain line: what it shows, which commit, which environment, which user, mock or real data. Name the files so "before" and "after" are obvious, and give the path or the link.

Claim only what the capture shows. If no check ran against a live database, do not write that one did.

Before a capture goes anywhere, check it for secrets, real people's names and client data. Also check it for data the tool read from this machine, such as logs, history or settings. Make the capture with that reading switched off where you can.
