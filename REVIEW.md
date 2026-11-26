# Review

## What matters
- These pages are instructions an agent follows with a person's access. A changed line changes what an agent does on a real machine. Read a change as you would read code.
- Nothing here may tell an agent to go ahead without the human's word on anything that rules 1 to 6 of `RULES.md` hold back.
- Nothing here may tell an agent to work around a refusal. A tool or a permission check that says no is a stop (`skills/build/SKILL.md`, "Build in small steps").
- Some changes are never small: permissions or access, stored data, and anything with no clean undo (`skills/usta/SKILL.md`, "How much of this applies"). No page may add a shortcut around the deep review for these.
- A reviewer gets the work, not the builder's conclusion, and is a fresh agent on a different model where one is available (`RULES.md` rule 10, `skills/review/SKILL.md`). A change that lets the builder brief the reviewer with its own verdict breaks the review.
- The detail of a security finding goes only to the human. On a pull request or a ticket other people can read, the turn-in says only that a finding exists, its grade, and whether it is fixed or waiting (`skills/security/SKILL.md`, "Who else may read it"). No page may loosen that.
- A session record holds names and client data. It stays on the service the session ran on; another company's model waits for the human's word (`skills/improve/SKILL.md`).
- The improve skill changes no page before the human's yes by number. After that yes it applies only the approved text, on a branch of its own.
- The pages name each other by path, by heading and by rule number. A renamed or moved page is fixed in every page that points to it. After any change, `python -B checks/check_pages.py`, run from the repo root, ends with 0 failures, and a new warning is read and explained.
- `python -B -m unittest discover -s checks/tests` passes. After a change to `checks/check_pages.py`, `checks/README.md` still says what the script does and does not check.
- No employer, client or coworker name appears in any page or example. People are named only as the authors of public work that a page credits.
- An idea from outside is credited, in the skill's sources page where it has one (`skills/security/sources.md`, `skills/improve/sources.md`), or in the README. A change copies no sentence from another skill library.

## Never light
- `RULES.md`
- `skills/usta/SKILL.md`
- `skills/review/SKILL.md`
- `skills/turn-in/SKILL.md`
- `skills/security/`
- `skills/improve/`
- `checks/`
- `REVIEW.md`
- `SECURITY.md`
- Any change to when an agent must wait for the human's word.
- Any change that adds, removes or renames a page.

## Known noise
- The pages say "I" and "me" for the human. That is on purpose.
- `skills/turn-in/example.md` is a real turn-in with four known gaps, listed at its top. Do not bring it up to today's turn-in skill.
- The words are plain on purpose. A finding that asks for a more technical term needs a reason a reader would be misled.
- The only code is `checks/check_pages.py` and its tests. It checks pointers and headings, not whether a page is right (`checks/README.md`, "What it does not check"). The proof that a page works is a task run under it.
