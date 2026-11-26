<img src="docs/mark.svg" width="110" align="right" alt="The usta mark: tested, reviewed, proven before merge">

# usta

Usta means "the craftsman" in Turkish. Software engineers are craftsmen: over the years we build skills to solve problems, develop graceful solutions and verify our work end to end. This repo is my skills, written down as instructions an AI agent can follow.

Skills that make AI-written code safe to trust: every change is tested, reviewed and proven before a human is asked to merge, and every correction makes the skills better.

![A workshop bench with nine stations: Ticket, Understand, Plan, Build, Test, Prove, Review, Turn in, Merge. A master craftsman stands at Ticket and at Merge, a second robot inspects at Plan and Review, and a robot apprentice works the other stations.](docs/flow.png)

*Amber: a human decides. Blue: a second agent reviews. Everything else: the agent does the work and shows the proof.*

## Who it's for

usta is written for one person: me, and I am its only user. I have run real tasks under it. I publish it so others can read how I work with AI agents, and take what is useful to them.

It is not a product. There is no installer and no support. If you copy a page, change it until every line is true for you: most rules here come from a real case in my own work, and [the page on why each rule exists](WHY.md) says which do not.

## What it answers

"AI wrote that code. What if it is slop? What if it breaks things?"

The answer is not a promise that the agent was careful. It is a turn-in with proof for every change, which a human can read in two minutes before saying merge.

## What is in it

One page of rules, one front door, and nine skills the front door sends the agent to.

| Page | The agent reads it |
|---|---|
| [RULES.md](RULES.md) | Always. 22 rules for working with me |
| [usta](skills/usta/SKILL.md) | At the start of any task with more than one step. The order of work, from a ticket to a turn-in with proof |
| [ticket](skills/ticket/SKILL.md) | When it writes or files a ticket |
| [understand](skills/understand/SKILL.md) | Before any plan: read the ticket, see the problem, capture the "before" |
| [build](skills/build/SKILL.md) | When it plans the change and when it builds it |
| [test](skills/test/SKILL.md) | Before it changes any code, and again when the build is done |
| [prove](skills/prove/SKILL.md) | When the tests pass and it must show the change working |
| [review](skills/review/SKILL.md) | When another agent reviews a plan or a change |
| [turn-in](skills/turn-in/SKILL.md) | When it is about to tell me the work is ready |
| [security](skills/security/SKILL.md) | Before any repo of mine goes public, and when I ask "is this safe" |
| [improve](skills/improve/SKILL.md) | When I correct it, and when I ask it to review a session for lessons |

Three more pages sit beside them:

- [WHY.md](WHY.md) gives the case or the reason behind each of the 22 rules.
- [REVIEW.md](REVIEW.md) lists what a change to usta must not break, and how that is checked.
- [SECURITY.md](SECURITY.md) says how to report a security problem.

## How to use it

The pages are plain text. They are written for any agent that can read a file.

1. Clone this repo somewhere the agent can read and write:

   ```
   git clone https://github.com/yavuz-ozkan/usta
   ```

2. In your agent's always-on instruction file (`CLAUDE.md`, `AGENTS.md` or the like), add two lines. Use the machine-wide file to use usta everywhere, or one project's file to try it there.

   ```
   Follow the rules in <path>/usta/RULES.md on every task.
   At the start of any task with more than one step, read <path>/usta/skills/usta/SKILL.md and follow it. Paths to these pages start at <path>/usta.
   ```

   `<path>` is the folder you ran the clone in, for example:

   ```
   Windows:         C:/code
   macOS or Linux:  ~/code
   ```

3. The front door names the other pages by their path in this repo. The agent opens each one when it reaches that step.

"I" and "me" on every page mean the human the agent works for.

Know what these pages let an agent do without asking each time: run commands, commit on its own branch, open a pull request, which means pushing that branch, merge a finished ticket into the feature branch of a larger task once it has its proof and its review, claim the ticket it was given and write updates on its own work, and write files under `notes/` in the usta clone. It also sends its plan and its change to another agent for review, on a different model when one is available, which can mean another company's model reads the change. A merge to the mainline or a release branch always waits for the human. So does anything that cannot be undone or that belongs to someone else, any message in the human's name, and any write to shared data.

## One real change, from ask to proof

- [skillabel](https://github.com/yavuz-ozkan/skillabel) is a tool of mine that was cleaned up, audited, fixed and published under these pages. Its [REVIEW.md](https://github.com/yavuz-ozkan/skillabel/blob/main/REVIEW.md) lists what a change to it must not break, and names the test behind each line that has one.
- [A real turn-in](skills/turn-in/example.md) is the turn-in from the first task run under these rules, with the four places where it falls short of today's turn-in skill.

## How the skills change

Every lesson an agent finds in a session is checked against the session record by a second agent. A lesson that shows up twice, or a correction I give twice, becomes a proposed change to a page, and only my yes makes it a change. The [improve skill](skills/improve/SKILL.md) says how.

The rules were drawn from about six weeks of my messages to agents. The pages were written and corrected after that, before they were published here. Starting from the first public commit, the history shows each later change. The [example turn-in](skills/turn-in/example.md) shows one correction that became a change: the turn-in skill's heading 12, "Ideas not done", exists because I asked for ideas after that turn-in.

The project is new and constantly evolving. Its purpose is to get me reliable results on any project, with any model or combination of models, in my personal and professional work.

Greatly influenced by [pstack](https://github.com/cursor/plugins/tree/main/pstack) by @poteto for the excellent antislop ideas (ways to keep careless AI output out of the work), [squirrel](https://github.com/janiorvalle/squirrel) by Janior Valle and [tstack](https://github.com/t3dotgg/tstack) by Theo, thankful for their creativity and expertise.

## License

MIT. See [LICENSE](LICENSE).
