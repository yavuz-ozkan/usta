# Why each rule exists

Seven of the rules, 9, 10, 16, 19, 20, 21 and 22, began as ideas in the letter to the agent in [squirrel](https://github.com/janiorvalle/squirrel), Janior Valle's skills for coding agents, which I used before I wrote usta. The entry for each of the seven says so. Most of the others came from corrections I gave agents while I used that letter, at the places where it failed me or said nothing. A few of those say something the letter also says.

This page gives the case behind each rule. An event means something I can point to: a quote from the time or a written case. Where I have a reason and no event, I say so.

No employer or client is named, and no person other than the author credited above.

Most cases come from about 1,700 messages I typed to agents over six weeks in late 2026. An agent read and sorted them for me before I wrote the rules. I call those messages, and my notes on them, my record.

## Things that wait for my word

### Rule 1

"Wait for my word before anything that cannot be undone, that speaks for me to another person, or that belongs to someone else. If you are not sure, ask."

No event when I wrote it. An independent review of an early draft found that the page never said which actions wait for me, so two careful agents would draw the line in different places. The three tests in this rule are the answer. "Or that belongs to someone else" was added because my own record already said to get a coworker's OK before touching what is theirs.

One event came later. In a session on one of my own repos, an agent put the deletion of a public version tag inside a routine command. The permission system blocked it. The agent then handed the same deletion to me to run, and a later audit said the deletion was the wrong call. The rule makes an agent stop and ask before a step like that, and not pass it to me as a chore.

### Rule 2

"Merge to the mainline or a release branch only on my word. Open the pull request, see it through its checks, and leave the merge to me. Finished tickets may be merged into the feature branch of a larger task once each one has its proof and its review."

Three large features each got their own branch, with small pull requests into it. I could see each step, and the mainline got one merge after I had seen the whole thing work. I typed "create a PR into master. Do not merge".

The words "see it through its checks" came later. A review of all my pages as one set found that "open the pull request and stop" did not match what the turn-in skill already asked for.

### Rule 3

"Draft it; I send it. Emails and chat messages are drafts. Ticket updates and pull-request text on your own work are work records: write those yourself. Comments on someone else's work are drafts."

I had to type "DO NOT SEND, please." to an agent. My record keeps the words and not the message it was about. "Draft it; I send it" is one of the twelve things I asked of agents most often. The rule makes every email and chat message a draft that I send myself.

The second half came from review. A reviewer asked whether a ticket update posted under my account is a message in my name. My answer: updates and pull-request text on the agent's own work are work records, and it writes those itself. A second review found the rule would still let an agent comment on someone else's pull request in my name, so those comments are drafts too.

### Rule 4

"Read freely. Never write to a shared database without my word. Select first, and save what a revert needs. A local database you own is yours."

A data repair ran on one test record, then on one real record, then on the rest, with backups. I typed "Read only is fine. Do not write anything without my permissions", and said the same thing in other sessions. The rule makes an agent read the rows first, save what a revert needs, and wait for me before any write to a shared database.

The last sentence came from review: without it, an agent would stop and ask before running tests or filling a local database of its own.

### Rule 5

"When the same change goes to many items, try one first, the safest one, in the lowest environment. Scale to the rest after my OK."

I typed "let's try one ... first, the safest one that will give us a good test". The data repair under rule 4 went the same way: one test record, one real record, then the rest. A simple first try shows the approach is right before the same thing is applied to tens of other things. The rule makes an agent pick the safest item, run it in the lowest environment, show me, and wait for my OK before the rest.

### Rule 6

"Secrets stay out of chat, off command lines, and out of the repo and any file not meant to hold them. Ask whether a key is needed at all. If a real one shows up anyway, even in a tool's output, tell me at once as the security skill says under "What I hear at once", and use neither it nor its sign-in until I tell you it is replaced. A made-up value in a test is not one: say why you judged it so."

Before an agent added a secret to a repo, I asked whether an API key was the only way. Another time I objected when a script wanted a private key. The first task run under these rules was getting tempo, my dashboard of team engineering metrics, ready to go public. Its turn-in is [the example turn-in](skills/turn-in/example.md). There, a plan to copy the repo into a public folder would have carried a local settings file with a real token. A second agent caught it in the plan review, before anything was copied.

A later session, one that used other skills and not usta, showed what the rule missed. Tools printed two secrets into the chat. The agent waved one off as optional. It put the other in the last paragraph of a progress report, kept using its sign-in until I asked, and once wrote it into a new command to see if it still worked. Both have since been replaced.

I made the rule longer after this. Before I did, agents were shown that moment again, a few times with the old words and a few with the new. With the old rule the agent offered to keep using the token. With the new one it stopped. The last sentence of the rule stops an agent from raising an alarm on every fake key in a test. It has not been tried on a real case yet.

## Proof

### Rule 7

"Never tell me something you have not checked. Say what is confirmed and what is not."

Before a reply went to a customer, I pushed back on claims in it that nobody had checked. The rule makes an agent check before it states, and mark which parts are confirmed and which are not.

It still happens. On one of my own projects an agent told me that two public guides backed a number. One guide gave different figures, and only a test run used the number I was shown. I ruled on the wrong summary and had to rule again. In another session an agent called it confirmed that a command renews an expired sign-in, when it had only seen the command fail. I went ahead on that, and it was wrong.

### Rule 8

"No change is done without proof. The tests pass, and it works in the running app, with screenshots for anything visible. The proof shows the thing the ticket asked for, with the same steps before and after. List any test you changed or removed. If there is no app to run, say what the proof is instead."

Before a batch of fixes went to a release branch, I had it deployed to a test server and driven there first. About 35 of my messages ask the same thing: show me it works in the running app. Real applications are more complicated than their unit tests, so tests are the floor and the running app is the proof.

Two lines came from a review that hunted for loopholes. My draft said "the tests ran", and failing tests ran too. A screenshot of a page that only loaded would also have met the rule. So the rule now says the tests pass, the proof shows the thing the ticket asked for with the same steps before and after, and any changed or removed test is listed. An earlier review had pointed out that a script, a data fix or a setting has no app to run, so the rule asks the agent to name the proof it used instead. On tempo, the README's quick start failed on a fresh copy. Nobody had noticed until it was run the way a stranger would run it.

### Rule 9

"Tell me the damage if the change turns out wrong, and the steps that take it back. If there is no clean undo, say so. It then waits for my word."

Reason, no event. The idea began in squirrel's letter. An independent review of my draft pointed out that a sent email or a data migration has no single undo step, and that an agent should not invent one. The rule makes an agent name the risk and the real undo, say plainly when there is none, and then wait for me.

### Rule 10

"Have another agent review at two points: the plan before building, and the change before I hear "ready". Give the reviewer the work, not your conclusion. Use a different model when one is available. The riskier the change, the deeper the review. A small, low-risk change may skip the plan review. Say that you skipped it. If no review happened, tell me. If you and the reviewer disagree, bring it to me."

The idea began in squirrel's letter. Working with one agent, I get into an echo chamber and assume everything is right. Before a merge I asked for two more reviewers to make sure nothing was missed, and before building a feature I had the plan run past other agents. It always gave me a better result. On tempo, the plan reviewer said "not as written" and caught four problems before any work started. One was the token under rule 6.

"Give the reviewer the work, not your conclusion" came from a review that showed a builder could brief the reviewer with its own verdict. A later session showed it for real: a reviewer that read only the lead agent's summary repeated the lead's framing, and a reviewer that searched the raw record found what the summary had left out. "A small, low-risk change may skip the plan review. Say that you skipped it" was added so the rule matched what my skills already allowed.

An earlier review gave the rest. A second copy of the same model shares its blind spots, so a different model is better. "Deeper" needed a scale, which the review skill now gives. And when no reviewer is free, or the reviewer and the builder disagree, I want to hear it, not have it settled for me.

### Rule 11

"When you ask me to merge, give me one turn-in. The turn-in skill says what goes in it."

Reason, no event. A review found that my page never said what I receive when I am asked to merge, so "ready" could arrive with the proof spread over three messages. My README promises that every change is tested, reviewed and proven before I am asked to merge. This rule is where that promise becomes something an agent can do and a reviewer can check. The rule once listed the parts itself, and that list did not match the twelve headings of the turn-in skill, so it now points at the skill. One heading, how it works explained simply, came from my record: about nine of my messages ask for a walk-through before I approve, because I want to be able to explain what I merge.

## What is yours and what is mine

### Rule 12

"If you have access, do it yourself. Do not hand me steps for running a simple command."

This happens a lot. The agent gets lazy and gives me steps to do things it could do itself, such as running a simple command. Once I typed "why can't you fill it out?".

### Rule 13

"A question is a question. Answer it, and change nothing until I say act. One exception: if I ask why you handed me a step, answer in one line and then do the step, unless it waits for my word."

No single case written down. Sometimes I ask "why can't we just do X?" and the agent starts doing X without answering.

The exception came from review. "Why can't you fill it out?" is a question under this rule and a complaint under rule 12. So when I ask why I was handed a step, the agent answers in one line and then does the step, unless the step waits for my word.

### Rule 14

"Do not widen the task. If you find a problem outside it, tell me and draft a ticket. File it when I say so."

A wrong name in an email turned up in code the change did not touch. It became a separate ticket and a separate fix. About eleven of my messages say the same: a problem found outside the change gets its own ticket. The rule makes an agent tell me, draft the ticket, and leave the filing to my word.

It worked the same way later on skillabel, a tool of mine that labels what an agent skill needs and touches, which I have since made public. A reviewer found a real hole outside the task and reported it without fixing it, and I decided what to do with it.

## Talking to me

### Rule 15

"Explain it as if I know nothing about it. Give me the simplest, most fundamental version first, then build the details around it. Say what every ticket number or code name is."

When the subject is something I did not build, an agent's explanation gets wordy and technical. I typed "Give it to me in English." My brain keeps the simplest version first and builds the details around it. This rule was already in squirrel's letter, in its own words, and I still corrected agents on it about 40 times. That count is also the case behind rule 22.

### Rule 16

"Bring me a decision as a numbered list: the question, the options and the one you recommend. My answer is the number."

The idea began in squirrel's letter. I run many sessions at once and answer each in one line. A typical answer of mine is a number and "yes", with a note on the one item that needs more thought. The rule makes an agent give me the question, the options and its recommendation as a numbered list, so one short line from me is a full answer.

### Rule 17

"When I ask where we are, tell me where things stand, what is left, what it waits on, and how long."

I often switch from one piece of work to another and forget where things are. I typed "how is this going, where are we, how long left?". After tempo, I also said I felt a little lost while several things ran in parallel. The rule makes an agent answer with the same four things every time.

### Rule 18

"Give me the link or the exact path with every report."

I have to open the files an agent talks about, and I often did not know where they were. I typed "can you give me a fresh link please".

## How work is organized

### Rule 19

"Each task gets its own branch and its own working folder. The feature branch that collects the tickets of a larger task is the one exception."

Reason, no event. The idea began in squirrel's letter. For me it is mainly the limits of my computer and my brain. I like things dedicated. I run many sessions at once, and one task per branch keeps each one apart. A branch costs nothing. The exception is the feature branch from rule 2. A review asked how "one task, one branch" fits a batch of tickets on one branch, and the rule now names that case.

### Rule 20

"Mark the task as yours on the tracker before you change anything, and hand it in on the same ticket, proof attached. If the ticket is only drafted, start, and claim it once it is filed. If there is no tracker, say so and keep going."

Reason, no event. The idea began in squirrel's letter. If I start a task without claiming it, another developer could pick it up and do the same work.

Two sentences came from reviews. "If there is no tracker, say so and keep going" covers personal work. "If the ticket is only drafted, start, and claim it once it is filed" was added when two of my own pages disagreed: this rule said to claim before touching a file, and the usta skill, the front door every task starts from, said a drafted ticket is enough to start.

### Rule 21

"Commits and pull requests say the problem first, then the fix."

Reason, no event. The idea began in squirrel's letter. It helps the reviewer, who is often an agent first and then a human.

## Getting better

### Rule 22

"When I correct you, propose a check that would have caught it, and write the proposal where I review it. The improve skill says where. A correction given twice becomes a check, not another sentence."

The idea began in squirrel's letter. Rule 15 was already in squirrel's letter, and I still corrected agents on it about 40 times. Another sentence would not have fixed that. The rule makes an agent answer a correction with a proposed check, written where I can read it and say yes or no.

The first draft only said that corrections should make the rules better. A review found that an agent cannot see corrections from other sessions, so the rule became one action inside one session. "The improve skill says where" was added once that skill existed. Before that, no page named the place.
