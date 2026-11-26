---
name: build
description: Read this after the understand step, when you plan the change and when you build it. It says what a plan holds, when a plan comes to me first, how to keep the change small, how to build so the old way keeps working, and when to stop.
---

# Build

My yardstick is the blast radius: how far the damage reaches if the change is wrong. Weigh what the change gives against its effort and its blast radius, and pick the smallest thing that solves the problem.

## The plan

Write the plan before you build. It starts from the six items of the understand step, and it fits on one screen.

1. What you will change, in plain words, with the files you expect to touch, and what you will leave alone.
2. Why this is the smallest change that solves it, and the bigger option you passed over.
3. The blast radius: what else it could affect, and who else uses it.
4. The steps in order, and each point where it stops for my word.
5. How you will prove it, and what the test will be.
6. What breaks if it is wrong, and how to undo it.

A small, low-risk change, as the front door means it, needs two lines: what you will change and how to undo it. It may skip the plan review. Say that you skipped it.

The blast radius sets the depth of the review. If a mistake would reach screens, services or customers the ticket did not name, the review is deep, as the review skill says.

## When the plan comes to me first

The plan is reviewed first. Then it comes to me with the review result, before you build, when any of these is true. In design mode, every plan comes to me.

1. **Something in it waits for my word under the rules.** A write to a shared database, a message to a real person, a deploy you would do yourself during the task, a change with no clean undo, a change to code that belongs to someone else, or a new secret key, which is mine to create.
2. **It changes who may see or do something.**
3. **It rewrites, replaces or changes something that people or other code rely on:** a module, a screen, a flow or a behavior. A bug fix comes to me only if you find code or customers that rely on the wrong behavior.
4. **The scope is not what the ticket asked.** It does more, or less. Or the small version would not be clearly better than what is there today. Or it is the second time the same ask has come up, and a general answer may be better. Give me the options and your recommendation. A smaller fix that the reviewer offered and the next round accepted, as the review skill says, does not change the scope.
5. **It adds a screen or changes a layout.** The mock-up comes first, as the understand skill says.
6. **You and the plan reviewer disagree on a must-fix.**

On a night run, write the plan, put it in the morning summary so I can answer by number, park that ticket, and work on the rest.

A plan that changes stored data also comes to me first: a new table or column, or a change to rows that runs when it is deployed. The shape of the data has my OK before you build. Such a change is not undone by reverting the code, so plan the undo for the data. Rehearse the change on a copy you own, at a realistic size. The result of the rehearsal comes to me before the turn-in. That rehearsal stands in for the trial on one item.

## Keep it small

- Build the smallest change that solves the problem. Later phases can wait. List them as drafted tickets.
- Do not widen the task. If you are about to change a file the plan did not name, stop. Either the plan was wrong, or you are widening the task.
- A plan that was wrong gets corrected, checked again against the list above, and reviewed again if the blast radius grew. If the corrected plan is wrong too, stop and tell me.

## Build so the old way keeps working

- **Add beside what exists.** Do not change behavior people already rely on. The old way and the new way run side by side until people have moved, and a drafted ticket removes the old way later. Two exceptions: a bug fix, and a ticket that asks for the old way to be changed or replaced.
- **New behavior ships switched off**, when the project already has a way to switch features on and off. Merging then changes nothing for anyone, and turning it on for real users is my decision. If the project has no such way, do not build one: say so in the plan. A bug fix is not switched off. A switch does not cover a change to the database, which runs on deploy whatever the switch says.
- **Do it the way the rest of the app does it.** Find the nearest thing of the same kind and follow its shape. If you think the existing way is poor, follow it anyway and draft a ticket. If the existing way is unsafe or loses data, do not copy it. Ask me. On a night run, park the ticket.

## Build in small steps

- One step at a time, with the tests passing after each.
- Tidy only in the files the plan names, and only what the change needs. Keep tidying in its own commits, apart from changes in behavior, so the reviewer can see the tidying changed nothing. The test skill says what a refactor may change.
- If something does not work after two real attempts, stop and tell me. Do not switch to a new approach quietly. A new approach is a new plan.
- Small choices you make along the way go in the turn-in under "Choices made without asking".
- If a tool or a permission check refuses an action, do not work around it. If the refusal asks for a step first, such as reading a file before editing it, take that step. Otherwise stop and tell me. On a night run, park whatever depends on it.

The ideas of small steps and of keeping tidying apart from changes in behavior come from *Refactoring* by Martin Fowler.

## What I always want

- **Names** say what the thing is, in plain words. If more than one product may use it, do not name it after one product.
- **Anything that runs unattended**, such as a nightly job, reports that it ran and what it found, and fails loudly, in a place a person looks. Running it twice must not send twice. A job nobody hears from is broken. That idea comes from *Release It!* by Michael Nygard.
- **A destructive action in the product** asks first. It says what will be removed, how much, and whether it can be undone. The safe choice is the default.
- **A new dependency** is named in the plan, with its license, its exact version, and why the project's own code will not do. Before you install a new package, answer the questions under "Before a new package is added" in the security skill, and follow its wait for fresh releases. If it fails one, do not install it. Find another way, or bring it to me in the plan. On a night run, park the ticket.
- **Comments and docs** say only what is true.

## What I do not ask for

I do not review code line by line, so there are no style rules here. Follow the project's own formatter and checks.

## Working beside other agents

Never work in another agent's folder. Before a finished ticket joins the feature branch, bring your branch up to date with the feature branch and run the tests again. Two agents may have changed the same file.
