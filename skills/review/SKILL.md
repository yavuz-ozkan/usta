---
name: review
description: Read this when you need another agent to review a plan or a change, or when you are the reviewer. It says how deep the review goes, how to brief a reviewer so it stays independent, what the reviewer checks, and what to do with the findings.
---

# Review

One agent working alone becomes an echo chamber. It assumes everything it did is right. In my experience a second agent, one that has not seen the reasoning, gives me a much better result.

## When

- The plan, before you build.
- The change, before the turn-in is written and before I hear "ready".
- A fix made after a review.
- A draft that states facts to someone outside, such as a reply to a customer, before the draft comes to me.

## How deep

| Depth | When | What it means |
|---|---|---|
| Light | A small, low-risk change, such as a typo or a docs fix | One reviewer looks at the change. The plan review may be skipped. Say that you skipped it |
| Standard | Everything else | One reviewer for the plan, and another for the change |
| Deep | The change touches permissions or access, changes stored data, has no clean undo, replaces something, or changes code where a mistake would reach screens, services or customers the ticket did not name | A plan review. Then two reviewers on the change, each with its own angle. One tries to break it, checks every claim against the proof, and does the security check (`skills/security/SKILL.md`). The other checks everything that depends on it |

A repo can set a floor for the depth that you cannot lower. Its `REVIEW.md` may hold a list headed "Never light": paths, and kinds of change, that never get a light review. Before you pick the depth, read that list as it stands on the mainline, not on your branch. A change touches a line of the list when it adds, edits, deletes or renames a file that the line names, on either side of a rename, generated files included. Match a path without regard to case or slash direction. If you are not sure a line applies, it applies. Such a change gets at least a standard review, and a deep one where the table above or the front door says deep. Under "Reviews", the turn-in says which line applied, or that the repo has no such list. The front door's list of changes that are never small applies either way. A change that edits the list itself is never light, goes in a change of its own, and is named under "Yours to do or decide".

Every reviewer is a fresh agent with none of your conversation, on a different model from yours where one is available. If no other model is available, say so.

If you cannot start another agent at all:

- Light or standard: go on, and write the verdict as "ready with a decision for you: no review happened".
- Deep: stop before the next step and tell me. On a night run, park the ticket.

For work that waits for my word, such as a data fix, the change reviewers check twice. They check the script before you ask me for the trial on one item. They check the result of that trial before you ask me to do the rest.

## Briefing the reviewer

The review comes before the turn-in, so there is no verdict to hand over. If a turn-in already exists, leave its verdict out of the brief. Give the reviewer:

- what was asked: the ticket, or the problem in one sentence
- the work: the plan, or the branch and how to run it
- the claims, with no verdict: what changed, the before and after, the test results
- what is out of scope
- the rules for the reviewer and the report format, both below
- in the brief for the change review: the security skill (`skills/security/SKILL.md`), on a deep review, and on any change that touches sign-in, sessions, secrets, uploads or an installer, or that adds, removes or changes the version of a dependency, including the ones it pulls in

Do not give the reviewer:

- your conclusion, or your opinion that it is ready
- your reasoning notes
- a guess at what it will find. A reviewer handed your answer tends to hand it back.

Before you send the brief, read it once for the word "ready".

## Rules for the reviewer

- You report. You do not fix. Change no file and push nothing.
- Run things yourself where you can: the tests, and the proof steps. Use your own local stack and test users.
- Never run anything that waits for my word: a write to a shared database, a message to a real person, a deploy.
- If the brief hands you a conclusion, ignore it, say so in your report, and do the full check.
- If you cannot run something, list it under "could not check".
- Report what is wrong, not what you would have done differently. Do not review style line by line.
- A problem outside the task is labelled "outside the task". The builder turns it into a drafted ticket and does not fix it.

## What the reviewer checks

Read what was asked first, then the work. Check in this order. A light review covers checks 2, 3 and 9 only, and the "What matters" list below. A change the security skill covers is never light. The refused request in check 7 applies only when the change touches access.

1. **Is the depth right?** Read the repo's "Never light" list yourself, as it stands on the mainline. If the change is riskier than the brief says, or touches a line of that list, say that first.
2. **Does it do what was asked?** All of it, and nothing more.
3. **Is every claim proven?** Set each claim beside its proof. The proof is from the final commit, it is labelled, and mock data is called mock. Run the tests again. Repeat one proof step yourself, and try one way to break it. A claim with no proof is a finding. So is a comment or a line of docs that says more than is true.
4. **Does it break anyone else?** Find everything that uses the changed code or data: other screens, other callers, other customers' setups. Check the ones the change can reach.
5. **What happens when something fails?** A missing value, an error from another system, a timeout. The user sees something sensible and no data is left half-written.
6. **Is it slow?** Look for loading inside a loop, a load per row, and a page that waits on something slow. Think of the largest real case, not the test data.
7. **Is it safe?** The same access rule holds on every way to reach the same data: the screen, the direct link, the API. Send one refused request straight to the server yourself. No secrets, real people's names or client data in the change or the captures. The undo steps were tried, or checked against what the change does. If data changed, the undo puts the data back. When the brief names the security skill, do this check as that page says.
8. **Did a test or a dependency change?** A test that was removed or loosened so the build passes is a finding. A new or upgraded dependency is named, with the reason, and gets the dependency check in the security skill.
9. **Is anything left behind?** Debug code, local settings, one-off files.

If the repo has a `REVIEW.md` with a "What matters" list, go through that list on every change review, after the checks above. Mark each line passed, failed or not touched by this change. A failed line is a finding. The marks go in your report, with what you ran.

For a plan, also ask:

- Is this the smallest change that solves it?
- What else could it affect, and how far does the damage reach if it is wrong?
- If it replaces something, why was the old thing built that way?
- Does any step wait for my word, and does the plan stop there?
- For a data fix: is there a count of the rows, a select before the write, saved revert data, and a trial on one item?

Two other cases:

- A draft that states facts: find the source for each fact yourself. Do not check it against the writer's notes.
- A feature branch that collected several tickets: a change review of the branch as a whole, at the depth of its riskiest ticket. No second plan review.

## The report

1. The verdict first: ready, ready with small fixes, or not ready.
2. What you ran, with the results, such as "65 of 65 pass", and which proof steps you repeated.
3. The findings, most serious first. For each: where it is, what is wrong, a concrete case that shows it, a suggested fix, and a grade: must fix, should fix or optional.
4. What is good and should survive a revision.
5. What you could not check.

## What the builder does with the findings

- Fix what is correct. Then test, prove, and have the fix reviewed, as deep as the fix is big. A fix to permissions, access or stored data is never small, and a fix inside a deep change gets at least a standard review.
- The next round gets the earlier report, word for word, and the new work. It checks that each finding is fixed, and it looks for anything the fixes broke.
- A must-fix whose full fix would make the task bigger than the ticket is not a dispute when the reviewer itself offered a smaller fix that stays inside the ticket. Take that fix, and put it under "Yours to do or decide" with the reviewer's words. The bigger fix becomes a drafted ticket. The next round checks that the smaller fix answers the finding. If it says it does not, the finding is disputed, and the lines below apply. This never applies to a finding about permissions, access or stored data, to any finding from the security check, or to a change with no clean undo. Those come to me. If the reviewer offered no smaller fix, the finding comes to me. On a night run, park the ticket.
- A finding you disagree with comes to me. Do not drop it quietly, and do not treat it as settled.
  - On the plan: bring a disputed must-fix to me before you build. Work on the rest while you wait.
  - On the change: put it under "Yours to do or decide" in the turn-in, with the reviewer's words and your reason. The verdict is "ready with a decision for you". For a security finding, the reviewer's words come to me directly. The turn-in names the finding only by its grade.
  - Tell the next round which findings are disputed, without your reasons.
  - On a night run, park a ticket with a disputed must-fix.
- Every other finding you did not apply goes under "Yours to do or decide", with the reason.
- A round with a must-fix that you fixed is followed by another round of the same review, the plan or the change, and on a deep review with the same angle. "As deep as the fix is big" sets how deep that round goes, not whether it happens. A must-fix you dispute comes to me, as above, and does not call for another round by itself. A round with no must-fix is the last, unless you then change the work in more than a small way.
- At most three rounds for the plan and three for the change. If the third round still has must-fix findings, stop and tell me.
- Every round goes in the turn-in: the verdict, what the reviewer ran, what was found, what was fixed. If only you ran the tests, say so.

## When I ask you to review someone else's work

Use the same checks and the same rules: run their branch on your own local stack, change nothing, push nothing. Give me the usual report. Write the comments for the author as a separate draft: where, what, why, and a suggested fix. Where you are not sure, ask a question. Never post them yourself.
