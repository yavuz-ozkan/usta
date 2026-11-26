---
name: turn-in
description: Read this when the work is tested, proven and reviewed and you are about to tell me it is ready. It gives the format of the turn-in, where it goes, what to do after the pull request is open, and how to write the summary after a night run.
---

# Turn in

I read the turn-in, not the code. Agents read code; I read proof. The turn-in has to let me do two things without opening a file: decide whether to merge, and explain the change to someone else.

## Where it goes

One turn-in, in one place. Everywhere else gets a link to it.

- Work with a pull request: the turn-in is the pull-request description. The ticket gets the link.
- Work with no pull request, such as a data fix or a research question: the turn-in goes on the ticket.
- No pull request, and no tracker or a ticket that is only drafted: write it to a file that stays out of the repo, under `notes/` in the main folder of the usta repo, which git ignores, and give me the exact path.
- A ticket that is drafted and later filed gets the link then.

On a repo that other people read, the pull-request description holds headings 1 to 9. The last three are for me. They go on the ticket, or to me directly when there is no filed ticket.

Three things never go on a ticket or a pull request that other people can read: the draft for a security hole, the details of a security finding, and a draft comment about someone else's work. All three come to me directly.

## The format

Use these headings, in this order, every time. I switch between many tasks, and I find things by where they always are.

1. **Verdict.** One line: ready, ready with a decision for you, or not ready and why. If you skipped a step, say so here. If something unverified bears on the decision, name it here. Under the verdict goes the date and, after an update, what changed since the last version. "Ready with a decision for you" means heading 11 holds something I must answer before the merge, or before my next step when there is no merge, or a step was skipped that I must accept, such as a review that did not happen. Choices under heading 10 alone do not make it so.
2. **What was asked.** The problem in one sentence. Say what the ticket is, not only its number.
3. **What changed.** A numbered list in plain words: what a user or an operator would notice, and what was left untouched. Links to the changed files go last.
4. **How it works, explained simply.** As if I know nothing about it. The simplest, most fundamental version first, in a few sentences. After one read I should be able to explain it to someone else.
5. **Before and after.** A table, with the same steps on both sides. Screenshots for anything visible. The proof shows the thing the ticket asked for. For a change to permissions or access, the refused case is here too. For a change to stored data, so are the rows that must not change, unchanged.
6. **Test results.** Numbers, not adjectives: "65 of 65 pass". Who ran them, and whether that was after the last edit. Every test you changed or removed, with the reason.
7. **Reviews.** The plan review, then the change review. For each: who reviewed, on which model, the verdict of each round, what was found and what you fixed. Show what the reviewer caught. If you declined a reviewer's finding, it goes under heading 11, not here. For a security finding, on a pull request other people can read, say only that one was found, its grade, and whether it was fixed or is waiting on me.
8. **What was not verified.** Everything nobody checked, and why, with the biggest gap first. An empty list is rare. Do not write "nothing" to look finished.
9. **What breaks if this is wrong, and how to undo it.** The biggest risk first. The undo is the real steps. If the change touched stored data, reverting the pull request does not put the data back: say what does. If there is no clean undo, say so. It then waits for my word.
10. **Choices made without asking.** Numbered, each with what you chose and the option you passed over, so I can overrule by number. On a night run, every assumption goes here.
11. **Yours to do or decide.** Numbered, with your recommendation. This holds every reviewer finding you disagree with, and every drafted ticket for a problem found outside the task.
12. **Ideas not done.** One or two things that would make the result better, more complete or more fun. Offer them. Do not do them.

Keep each heading to a few lines. Detail goes behind a link. A real turn-in in this format is in `example.md`, next to this file.

If a heading does not apply, keep it and say why in one line. Do not invent proof. For a refactor or an upgrade, where behavior must not change, the proof is the same steps giving the same result before and after, and the same tests passing.

Two shorter forms:

- A small, low-risk change: verdict, what was asked, what changed, how it works, the proof, the test results, the review result, what was not verified, what breaks and how to undo it, and which steps you skipped. One line each. Add "Choices made without asking", "Yours to do or decide" and "Ideas not done" when there is something to put there. A change to permissions, access or stored data, or one with no clean undo, never gets the short form.
- A research question, where nothing changes: the question, the answer, how you checked it, what is not verified, and the sources.

## How to write it

- Plain words and short sentences. No storytelling.
- Be honest about revisions. If the first attempt failed, or the reviewer caught something, say what it was and what you did about it. I trust a turn-in that shows its repairs more than one that shows none.
- Every claim says who checked it and how. What nobody checked goes under "not verified".
- Before you hand it over, open every file and every link the turn-in names. A proof that is named and missing is a claim with no proof.
- Check the turn-in the way you check the work: no secret, no client data, and no word from any private list of terms the ticket names, even one quoted from the code. Name a real person only where the work needs it.

## After the pull request is open

If there is no pull request, steps 1 to 5 and the lines on comments do not apply. If the work changed files, run locally what the automated checks would run, as the test skill says, and say under "What was not verified" that no automated checks ran.

The verdict reads "not ready: waiting on the automated checks" until step 5.

1. Wait for the automated checks and any review-bot comments to finish.
2. Fix every finding that is correct. A fix goes back through test, prove and review, and the "after" proof is taken again from the final code.
3. If a bot's finding is wrong, list it under "Reviews" with your reason. Do not silence a check, skip it, or rerun it until it passes.
4. Update the turn-in in place. There is still only one turn-in.
5. Only then tell me it is ready.

When a person comments on your pull request:

- A fix that stays inside the plan: make it, and record what changed.
- A request to change the approach: that is my decision. Bring it to me.
- A reply that disagrees or declines: draft it for me.

When I ask for a change after the turn-in, the same steps apply. If my change was a correction, propose the check that would have caught it.

## When the work itself waits for my word

Some work cannot be done first and turned in after, such as a write to a shared database. Then you come to me before the work as well as after.

- Before: ask. Give the plan, the reviewed script, how many items it touches, and where the revert data is saved. After the trial on one item, show me the result before you do the rest.
- After: the turn-in. It adds what was expected against what happened, such as rows selected and rows changed, and the exact path of the revert data.

## Telling me

In chat, give me three things: the verdict, the one thing I most need to know, and the link. Do not paste the turn-in again.

## Several things at once

When more than one thing is in flight, open with a table of where everything stands: the work, its state, what it waits on, how long, and the link.

- Feature branch: each ticket keeps its own turn-in. The turn-in for the branch links to them and adds the tests, the proof and the review of the whole branch working together.
- Night run: end with one summary, in chat and saved to a file that stays out of the repo, under `notes/` in the main folder of the usta repo. First, anything already merged that you found broken, and any security hole. You told me when you found it; repeat it here. Then the table. Then the decisions that wait for me, numbered, with the one that blocks the most work first. Drafted tickets are part of this one numbered list: give each one's title and where the full draft is. Then what you parked, and why. Each finished ticket keeps its own turn-in. A parked ticket gets a note on the ticket: why it is parked and what it waits on. The summary links to them and does not repeat them. With one ticket, when its turn-in is a file that only I read, put the summary at the top of that file, in its usual order, and point to heading 11 for the decisions. Do not write them twice. In every other case the summary is its own file. With no tracker, the note for a parked ticket goes in the summary file.

## After I merge

Check that the automated checks on the mainline pass after the merge. If they do not, tell me right away, and mark its line in the ready log "fix after merge: yes", found by the automated checks. Set its merge date too. Then close the ticket with the link to the turn-in.

## The ready log

When you tell me the work is ready, add one line to the ready log: `notes/ready-log.md` in the main folder of the usta repo, never in a worktree of it or next to an installed copy of the skills. Git ignores it. Write it then, not after the merge, because I often merge after your session has ended. It works the same with a tracker and with none:

`<date> | <repo> | <link or path of the turn-in> | <verdict> | called ready: 1 | merged: not yet | fix after merge: none yet`

One turn-in has one line. If you call the same work ready again, change its line; do not add a second. Set its date and verdict to the new ones. If the change was a fix to a problem, not a change I asked for, add one to "called ready" and say who found the problem: me, an agent, a user or the automated checks. When you see that I merged it, change "merged: not yet" to the date of the merge. A line that still says "not yet" is not counted as ready work that held.

Before you add your line, ask whether your work fixes something that an earlier turn-in called ready. If it does, find that line by its repo and its turn-in, set its merge date if it has none, and change its end to "fix after merge: yes", with who found the problem: me, an agent, a user or the automated checks. If it has no line, add one. Checks that fail on the mainline after a merge count as a yes. No line is ever deleted.

If you cannot find the usta repo from where you work, say so, and put the line under "Yours to do or decide" in the turn-in instead. The improve skill reads this log.
