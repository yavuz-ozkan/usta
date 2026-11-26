---
name: ticket
description: Read this whenever you write, file or update a ticket. That covers a task I hand you with no ticket, a problem you find outside your task, a follow-up for a permanent fix, and a big task split into pieces. It gives the format, what must be settled before a builder starts, and when a ticket is filed.
---

# Ticket

A ticket is written for someone who was not here. Another agent, on another machine, should be able to pick it up cold and build it without asking me anything I already answered.

If two lines here pull apart, this order decides: the rules page, then the cases that do not wait, then the line under "Keeping a ticket true" that makes any text a customer can read a draft, then the rest.

## Draft or file

- **I say "create a ticket".** That is my word. Do the steps under "Before you write", create it, and give me the link. There is no draft step. If I gave too little for a heading, such as no "done when", do not fill it by guess. Put the gap under "Open questions" and tell me which gaps the ticket has. One exception: on a tracker customers can read, show me the text first.
- **You found it yourself.** Draft it. File it when I say so. The draft goes in the turn-in, and you do not interrupt me for it. End with a question I can answer in two words, such as "File as written?".
- **I hand you a task with no ticket.** Draft the ticket and start work. The draft is enough to start. File it when I say so. Until it is filed there is nothing to claim on the tracker. Say so, and claim it once it is filed.
- **Filing is not starting.** A filed ticket waits. Work on it begins when I say so.
- **Night run.** File nothing you found yourself. The drafts go in the morning summary, inside its one numbered list of decisions, as the turn-in skill says, so I can answer by number.

A draft is complete, in the format below, so it can be filed as written. It goes in the turn-in under "Yours to do or decide". With more than five drafts at once, put the numbered titles there and the full drafts in one file, kept outside the repo under `notes/` in the main folder of the usta repo, and give me its path. If there is no tracker, say so, and keep the drafts in the turn-in.

Two cases do not wait for the turn-in:

- **Already merged, or live in production.** Tell me right away, and draft the ticket as well. On a night run, tell me when you find it and repeat it at the top of the morning summary.
- **A security hole.** Tell me directly. Its draft goes only to me. It does not go on a tracker, in a pull request, in the file of drafts, or in any part of a turn-in that other people can read. On a night run, it goes at the top of the morning summary, and that summary stays out of the repo.

## Before you write

1. **Look for one that exists.** Search the tracker for the same problem, among open tickets and tickets closed in the last three months. If you find one, tell me.
   - Open, and it is your own work: do not make a second. Add what is new.
   - Open, and it is someone else's: do not make a second. What you would add is a draft comment.
   - Closed: do not reopen it. Make a new ticket that links to it and says the problem came back. It is filed or drafted as "Draft or file" says.
   - On a night run, all of these are drafts.
   - Marking a ticket as a duplicate is my call when the ticket is not yours.
2. **Know where it goes.** The tracker, and the project or queue, belong in the project's recipe, next to how to run the app. The front door says where the recipe is kept. Do not guess the place. If the recipe does not say and I told you to create the ticket, ask me once, and offer the answer as a drafted addition to the recipe. For a draft of something you found yourself, and on a night run, do not ask: name the place you propose in the draft and mark it unconfirmed.
3. **Write only what you checked.** Mark anything unconfirmed as unconfirmed. Do not invent an assignee, a date, a release or a related ticket.

## The format

Fixed headings, in this order. Leave a heading out only where the list says so. Otherwise, if there is nothing to say, write "none".

1. **Title.** One sentence that says the finished result in plain words. A person who is not a developer should understand it.
2. **Problem.** What is wrong or missing, in one or two sentences. Who it affects, by role and not by name, how many, and whether there is a way around it. Say what every code name is.
3. **What was seen.** For a bug: the steps, what happened, and what should have happened. Where: the environment, the version, and the role or the test user that shows it, never a real person's name. Add a screenshot for anything visible. If you could not reproduce it, say so. For a feature: the "before" capture that shows it is missing today, when someone has taken one. Otherwise leave the heading out.
4. **What is known.** The cause and how far it reaches, when someone has already shown them. Say for each whether it is shown or a guess. Leave the heading out if nothing is known yet.
5. **What was decided.** Every ruling I made about how it should behave, in so many words. If I said the delete must ask for confirmation, the ticket says so. A ruling that lives only in a chat is lost.
6. **Done when.** A numbered list of things a person can check in the running app, or by the proof that fits the work, as the prove skill says. These are the acceptance rules, and the proof will follow them one by one. "Works correctly" is not a rule.
7. **Not in this ticket.** What is left out on purpose, and where it went: a ticket, a numbered draft, or dropped by my ruling.
8. **Waits for my word.** Anything in the work that waits for me under the rules, such as a write to a shared database. Leave the heading out if there is nothing.
9. **Open questions.** Only what is mine to decide: the cases in the build skill under "When the plan comes to me first". Numbered, each with your recommendation. Small choices the builder can make do not go here. Leave the heading out if there are none.
10. **Links.** The ticket it came from, related tickets, the pull request, the project. The repo, and the branch to start from when that is not the mainline.
11. **Priority.** Your proposal in one line, from the facts under "Problem" and whether data is at risk.

The six items of the understand step land under these headings: the problem under 2, the steps and the "before" under 3, the cause and the reach under 4, what "done" looks like under 6, and what waits for my word under 8.

For a small, low-risk change, as the front door means it, four headings are enough: title, problem, done when, links. Any other heading that has something to say stays. A small bug keeps "What was seen". The headings you drop are dropped, with no "none".

A ticket to investigate something is a question, not a build. Its "done when" is the question answered with evidence, and a drafted ticket for whatever the answer calls for.

## Ready for a builder

A ticket goes to a builder only when all of these are true:

- The problem fits in one sentence.
- Every "done when" line can be checked by someone who was not here.
- It has no open questions. A ticket with an open question comes to me first. On a night run it is parked.
- The design is settled. For a new screen, the mock-up has my OK. For new stored data, the shape of the data has my OK.
- It reads cold. It has no "as discussed" and no name that is not explained.
- The "done when" lines can all be true at once. Read each one against the others.
- Everything a line relies on exists today, or the ticket says where it will come from: a file to start from, a folder of samples, a list of terms, the name a repo will take. What the builder is to make is not something that must exist.
- A word in a "done when" line that a builder must interpret, such as "pointer", is defined in the ticket.

The builder decides the small things itself. The ticket settles the things that are mine.

If you are the builder and the ticket fails one of these checks, do not guess. List the checks that fail and bring them to me. On a night run, park the ticket. One exception, on a night run: when two "done when" lines cannot both be true, when a line uses a word you must interpret, or when something a line relies on is missing but a close stand-in is in the repo, take the reading that does the least. List it under "Choices made without asking". This does not apply when the choice touches something that waits for my word. Something missing with no stand-in parks the ticket. After my answer, the ticket text is updated.

## The fields

This applies to every ticket, with three exceptions that are yours to do: claiming a ticket I gave you, as rule 20 says, moving its status as the work moves, and closing it after the merge, as the turn-in skill says.

- **Assignee.** I name the person. Leave it empty until I do.
- **Priority.** The field stays at the tracker's default until I name a priority or confirm yours. Your proposal sits under the "Priority" heading. "Urgent" is my call. Never mark a batch of tickets urgent so that they get seen.
- **Release and environment.** Write only what is true today. Do not attach a ticket to a release it is not in.
- **Everything else**, such as status, due date or labels: leave the tracker's default unless I say.

## How big, and when to split

- One ticket is one thing that one builder can finish and prove alone.
- A list of findings becomes one draft per finding, numbered, so I can rule on each one.
- If the work needs more than one ticket, or it is going to another person, ask me whether it becomes a project with tickets under it. Give me the list of titles first, before you write them out.
- A small extra found inside your task gets its own drafted ticket unless I say it rides along. Ask, with your recommendation.
- A patch today gets a drafted ticket for the permanent fix, which names the ticket that was patched. Say in the turn-in that you drafted it.
- If the tracker already has a standing ticket for a repeated chore, the new item is a line on that ticket and not a new ticket. Add the line if the standing ticket is your own work. Otherwise the line is a draft.
- An idea under "Ideas not done" in the turn-in stays one line. It becomes a draft when I ask. When I tell you to capture an idea that is not for now, it gets a ticket, filed as with "create a ticket", and I say where parked ideas go.

## Keeping a ticket true

- When a ruling changes what was decided, change the ticket text. A comment alone leaves the old ruling standing for the next reader. This is for a ticket for your own work. On someone else's ticket, the change is a draft.
- A comment that is meant for one person names that person in its first line.
- Ticket updates on your own work are work records, whoever filed the ticket: the claim, the notes, the turn-in. Write them yourself. A comment on someone else's work is a draft. So is any text a customer can read.
- Secrets and client data stay off the ticket. Check every screenshot before you attach it.
