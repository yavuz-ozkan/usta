"""Tests for checks/check_pages.py.

Run from the repo root:
    python -B -m unittest discover -s checks/tests

The -B keeps Python from writing a __pycache__ folder next to this file.

Each test builds a small made-up repo in a temp folder outside this repo,
runs the check on it, and looks at what a caller sees: the findings, the
printed lines and the exit code. Three tests at the end read the real pages
of this repo, so the check and the turn-in skill cannot drift apart.
"""

import contextlib
import io
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.dont_write_bytecode = True  # keep check_pages from writing a cache when it is imported below

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = os.path.dirname(HERE)
REAL_REPO = os.path.dirname(CHECKS)
sys.path.insert(0, CHECKS)

import check_pages  # noqa: E402


RULES = """# rules

## One

1. First rule.
2. Second rule.

## Two

3. Third rule.
"""

SKILL = """# Turn in

## The format

Use these headings, in this order.

1. **Verdict.** One line.
2. **What was asked.** The problem.
3. **What changed.** A list.

Keep each heading short.

## After

1. Wait.
2. Fix.
"""

GOOD_TURN_IN = """# Some turn-in

Intro text.

## 1. Verdict

Ready.

## 2. What was asked

A thing.

## 3. What changed

1. One thing.
"""


def make_repo(folder, pages):
    """Write a made-up repo. Rules and the turn-in skill are always there."""
    files = {"RULES.md": RULES, "skills/turn-in/SKILL.md": SKILL}
    files.update(pages)
    for rel, text in files.items():
        full = os.path.join(folder, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    return folder


def lines_of(findings):
    return [finding.line_text() for finding in findings]


class TempRepoCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = self._tmp.name

    def pointers(self, pages):
        make_repo(self.repo, pages)
        return lines_of(check_pages.check_pointers(self.repo))


class PathPointers(TempRepoCase):
    def test_a_path_that_exists_is_clean(self):
        found = self.pointers({
            "skills/a/SKILL.md": "See the rules (`RULES.md`) and `skills/turn-in/SKILL.md`.\n",
        })
        self.assertEqual(found, [])

    def test_a_missing_path_is_a_failure_with_file_line_and_path(self):
        found = self.pointers({
            "skills/a/SKILL.md": "# A\n\nSee `skills/gone/SKILL.md` for more.\n",
        })
        self.assertEqual(found, ["FAIL skills/a/SKILL.md:3: path not found: skills/gone/SKILL.md"])

    def test_a_path_next_to_the_page_is_found(self):
        found = self.pointers({
            "skills/a/SKILL.md": "An example is in `example.md`, next to this file.\n",
            "skills/a/example.md": "text\n",
        })
        self.assertEqual(found, [])

    def test_a_markdown_link_and_an_image_are_checked_from_the_page_folder(self):
        found = self.pointers({
            "README.md": (
                '<img src="docs/mark.svg" alt="x">\n'
                "![flow](docs/flow.png)\n"
                "[web](https://example.com/a.md) [top](#top)\n"
            ),
            "docs/flow.png": "x",
        })
        self.assertEqual(found, ["FAIL README.md:1: path not found: docs/mark.svg"])

    def test_a_link_is_not_looked_up_from_the_repo_root(self):
        found = self.pointers({
            "skills/a/SKILL.md": "[rules](RULES.md)\n",
        })
        self.assertEqual(found, ["FAIL skills/a/SKILL.md:1: path not found: RULES.md"])

    def test_the_wrong_case_is_a_failure_even_on_windows(self):
        found = self.pointers({
            "skills/a/SKILL.md": "See `rules.md`.\n",
        })
        self.assertEqual(found, ["FAIL skills/a/SKILL.md:1: path not found: rules.md"])

    def test_a_path_that_leaves_the_repo_is_a_failure(self):
        found = self.pointers({
            "skills/a/SKILL.md": "[out](../../../outside.md)\n",
        })
        self.assertEqual(
            found, ["FAIL skills/a/SKILL.md:1: path points outside the repo: ../../../outside.md"])

    def test_words_in_backticks_that_are_not_paths_are_left_alone(self):
        found = self.pointers({
            "skills/a/SKILL.md": "Use `reflect`, `git clone`, `.git`, `v0.1.0`, `uses:` and `min-release-age`.\n",
        })
        self.assertEqual(found, [])

    def test_a_fenced_block_is_not_read(self):
        found = self.pointers({
            "skills/a/SKILL.md": "Run:\n\n```\npython `tools/gone.py`\n```\n",
        })
        self.assertEqual(found, [])

    def test_notes_is_allowed_on_every_page(self):
        found = self.pointers({
            "skills/a/SKILL.md": "The log is `notes/ready-log.md`, in `notes/`.\n",
        })
        self.assertEqual(found, [])

    def test_review_md_is_allowed_only_on_the_pages_that_name_it_today(self):
        found = self.pointers({
            "skills/review/SKILL.md": "If the repo has a `REVIEW.md`, read it.\n",
            "skills/a/SKILL.md": "If the repo has a `REVIEW.md`, read it.\n",
        })
        self.assertEqual(found, ["FAIL skills/a/SKILL.md:1: path not found: REVIEW.md"])

    def test_the_instruction_file_is_allowed_only_on_the_pages_that_name_it_today(self):
        found = self.pointers({
            "skills/usta/SKILL.md": "The recipe is in `CLAUDE.md`, `AGENTS.md` or the like.\n",
            "skills/a/SKILL.md": "The recipe is in `CLAUDE.md`.\n",
        })
        self.assertEqual(found, ["FAIL skills/a/SKILL.md:1: path not found: CLAUDE.md"])

    def test_every_allow_list_entry_has_a_reason_and_names_its_pages(self):
        self.assertTrue(check_pages.ALLOWED_PATHS)
        for entry, pages, reason in check_pages.ALLOWED_PATHS:
            self.assertTrue(reason.strip(), entry)
            self.assertTrue(pages is None or len(pages) > 0, entry)

    def test_the_example_turn_in_may_name_only_its_listed_paths_of_the_other_repo(self):
        found = self.pointers({
            "skills/turn-in/example.md": (
                GOOD_TURN_IN
                + "\nLeft out: `docs/SPEC.md`, `NOTES.md`. Copy in `~/code/tempo-public`.\n"
                + "See `skills/gone/SKILL.md` and `docs/OTHER.md`.\n"
                + "The original is at `C:\\code\\tempo`.\n"
            ),
        })
        self.assertEqual(found, [
            "FAIL skills/turn-in/example.md:18: path not found: skills/gone/SKILL.md",
            "FAIL skills/turn-in/example.md:18: path not found: docs/OTHER.md",
            "FAIL skills/turn-in/example.md:19: path points outside the repo: C:\\code\\tempo",
        ])

    def test_a_windows_drive_path_is_outside_the_repo(self):
        found = self.pointers({
            "skills/a/SKILL.md": (
                "[x](C:/code/usta/RULES.md)\n"
                "The copy is in `C:\\code\\usta` and `D:/work/RULES.md`.\n"
                "[web](https://example.com/RULES.md) [mail](mailto:a@example.com)\n"
            ),
        })
        self.assertEqual(found, [
            "FAIL skills/a/SKILL.md:1: path points outside the repo: C:/code/usta/RULES.md",
            "FAIL skills/a/SKILL.md:2: path points outside the repo: C:\\code\\usta",
            "FAIL skills/a/SKILL.md:2: path points outside the repo: D:/work/RULES.md",
        ])

    def test_a_fence_that_is_never_closed_is_a_failure_where_it_opened(self):
        found = self.pointers({
            "skills/a/SKILL.md": "# A\n\n```\nsample\n```\n\ntext\n\n```\n\nSee `skills/gone/SKILL.md`.\n",
        })
        self.assertEqual(found, ["FAIL skills/a/SKILL.md:9: fence opened here is never closed"])

    def test_a_tilde_line_does_not_close_a_backtick_fence(self):
        found = self.pointers({
            "skills/a/SKILL.md": "```\n~~~\nSee `skills/gone/SKILL.md`.\n```\nSee `skills/gone2/SKILL.md`.\n",
        })
        self.assertEqual(found, ["FAIL skills/a/SKILL.md:5: path not found: skills/gone2/SKILL.md"])

    def test_the_ignored_notes_folder_is_not_scanned(self):
        found = self.pointers({
            "notes/scratch.md": "See `skills/gone/SKILL.md`.\n",
        })
        self.assertEqual(found, [])


class HeadingPointers(TempRepoCase):
    TARGET = (
        "# B\n\n## 2. What I hear at once\n\ntext\n\n"
        "*Before a new package is added*\n\ntext\n\n"
        "Who else may read it: nobody.\n"
    )

    def test_a_named_heading_that_exists_is_clean(self):
        found = self.pointers({
            "skills/b/SKILL.md": self.TARGET,
            "skills/a/SKILL.md": (
                'See `skills/b/SKILL.md`, "What I hear at once".\n'
                'See `skills/b/SKILL.md` under "Before a new package is added".\n'
                'See `skills/b/SKILL.md`, "Who else may read it".\n'
            ),
        })
        self.assertEqual(found, [])

    def test_a_named_heading_that_is_missing_is_a_warning(self):
        found = self.pointers({
            "skills/b/SKILL.md": self.TARGET,
            "skills/a/SKILL.md": 'See `skills/b/SKILL.md`, "What I never hear".\n',
        })
        self.assertEqual(found, [
            'WARN skills/a/SKILL.md:1: heading not found in skills/b/SKILL.md: "What I never hear"'])

    def test_a_quote_far_from_the_path_is_not_taken_as_a_heading(self):
        found = self.pointers({
            "skills/b/SKILL.md": self.TARGET,
            "skills/a/SKILL.md": (
                "The page `skills/b/SKILL.md` is long and it goes on for a good while, "
                'and somewhere later it says "ready" a lot.\n'
            ),
        })
        self.assertEqual(found, [])


class HeadingPointersInWords(TempRepoCase):
    TARGET = HeadingPointers.TARGET

    def test_both_word_forms_are_clean_when_the_heading_exists(self):
        found = self.pointers({
            "skills/b/SKILL.md": self.TARGET,
            "skills/a/SKILL.md": (
                'Tell me, as the b skill says under "What I hear at once".\n'
                'The cases in the b skill under "Who else may read it".\n'
                'Answer the questions under "Before a new package is added" in the b skill.\n'
            ),
        })
        self.assertEqual(found, [])

    def test_a_missing_heading_named_in_words_is_a_failure(self):
        found = self.pointers({
            "skills/b/SKILL.md": self.TARGET,
            "skills/a/SKILL.md": (
                'Tell me, as the b skill says under "No such heading".\n'
                'Answer the questions under "Nor this one" in the b skill.\n'
            ),
        })
        self.assertEqual(found, [
            'FAIL skills/a/SKILL.md:1: heading not found in skills/b/SKILL.md: "No such heading"',
            'FAIL skills/a/SKILL.md:2: heading not found in skills/b/SKILL.md: "Nor this one"',
        ])

    def test_a_skill_named_in_words_that_has_no_page_is_a_failure(self):
        found = self.pointers({
            "skills/a/SKILL.md": 'As the gone skill says under "Limits".\n',
        })
        self.assertEqual(found, [
            'FAIL skills/a/SKILL.md:1: skill page not found: skills/gone/SKILL.md, named as "the gone skill"'])

    def test_looser_wording_is_not_taken_as_a_pointer(self):
        found = self.pointers({
            "skills/b/SKILL.md": self.TARGET,
            "skills/a/SKILL.md": (
                'Run the checks, as the b skill says, and say under "What was not verified" that none ran.\n'
                'My b skill, "No such heading".\n'
                'Wherever a skill says "stop and tell me", park it.\n'
            ),
        })
        self.assertEqual(found, [])


class RuleNumbers(TempRepoCase):
    def test_rule_numbers_inside_the_range_are_clean(self):
        found = self.pointers({
            "skills/a/SKILL.md": "As rule 3 says. Rules 1 and 2. It narrows rule 2's line.\n",
        })
        self.assertEqual(found, [])

    def test_a_rule_number_past_the_last_rule_is_a_failure(self):
        found = self.pointers({
            "skills/a/SKILL.md": "# A\n\nAs rule 4 says.\n",
        })
        self.assertEqual(found, ["FAIL skills/a/SKILL.md:3: rule 4 does not exist: RULES.md has rules 1 to 3"])

    def test_each_number_in_a_list_of_rules_is_checked(self):
        found = self.pointers({
            "skills/a/SKILL.md": "Rules 2, 19 and 0.\n",
        })
        self.assertEqual(found, [
            "FAIL skills/a/SKILL.md:1: rule 19 does not exist: RULES.md has rules 1 to 3",
            "FAIL skills/a/SKILL.md:1: rule 0 does not exist: RULES.md has rules 1 to 3",
        ])

    def test_both_ends_of_a_range_with_a_dash_are_checked(self):
        found = self.pointers({
            "skills/a/SKILL.md": "Rules 1-3 hold. Rules 2-40 and rules 2\u20139 do not.\n",
        })
        self.assertEqual(found, [
            "FAIL skills/a/SKILL.md:1: rule 40 does not exist: RULES.md has rules 1 to 3",
            "FAIL skills/a/SKILL.md:1: rule 9 does not exist: RULES.md has rules 1 to 3",
        ])

    def test_rules_that_are_not_numbered_1_to_n_are_a_failure(self):
        make_repo(self.repo, {"RULES.md": "# rules\n\n1. One.\n3. Three.\n"})
        found = lines_of(check_pages.check_pointers(self.repo))
        self.assertEqual(found, ["FAIL RULES.md:4: rules are not numbered in order: expected 2, found 3"])


class RequiredHeadings(unittest.TestCase):
    def test_the_headings_are_read_from_the_format_section_only(self):
        self.assertEqual(
            check_pages.required_headings(SKILL),
            ["Verdict", "What was asked", "What changed"])

    def test_a_skill_page_with_no_format_list_gives_nothing(self):
        self.assertEqual(check_pages.required_headings("# Turn in\n\n## Other\n\n1. **A.** x\n"), [])

    def test_a_list_with_a_gap_in_its_numbers_gives_nothing(self):
        text = "## The format\n\n1. **A.** x\n3. **C.** x\n"
        self.assertEqual(check_pages.required_headings(text), [])


class TurnIn(unittest.TestCase):
    REQUIRED = ["Verdict", "What was asked", "What changed"]

    def check(self, text):
        return lines_of(check_pages.check_turn_in_text("t.md", text, self.REQUIRED))

    def test_a_good_turn_in_is_clean(self):
        self.assertEqual(self.check(GOOD_TURN_IN), [])

    def test_headings_without_numbers_are_accepted(self):
        self.assertEqual(self.check("## Verdict\nReady.\n## What was asked\nx\n## What changed\ny\n"), [])

    def test_a_missing_heading_is_a_failure(self):
        text = GOOD_TURN_IN.replace("## 2. What was asked\n\nA thing.\n\n", "")
        self.assertEqual(self.check(text), ['FAIL t.md:1: heading missing: 2. "What was asked"'])

    def test_a_heading_out_of_order_is_a_failure(self):
        text = "## 2. What was asked\n\nx\n\n## 1. Verdict\n\nReady.\n\n## 3. What changed\n\ny\n"
        self.assertEqual(
            self.check(text),
            ['FAIL t.md:5: heading out of order: 1. "Verdict" comes after 2. "What was asked"'])

    def test_an_empty_section_is_a_failure(self):
        text = GOOD_TURN_IN.replace("A thing.\n", "\n---\n")
        self.assertEqual(self.check(text), ['FAIL t.md:9: section is empty: 2. "What was asked"'])

    def test_an_empty_last_section_is_a_failure(self):
        text = GOOD_TURN_IN.replace("1. One thing.\n", "")
        self.assertEqual(self.check(text), ['FAIL t.md:13: section is empty: 3. "What changed"'])

    def test_a_section_with_a_sub_heading_and_text_is_not_empty(self):
        text = GOOD_TURN_IN.replace("A thing.\n", "### Detail\n\nA thing.\n")
        self.assertEqual(self.check(text), [])

    def test_a_section_with_only_a_sub_heading_is_empty(self):
        text = GOOD_TURN_IN.replace("A thing.\n", "### Detail\n")
        self.assertEqual(self.check(text), ['FAIL t.md:9: section is empty: 2. "What was asked"'])

    def test_a_heading_with_extra_words_says_so(self):
        text = GOOD_TURN_IN.replace("## 1. Verdict\n", "## 1. Verdict: ready\n")
        self.assertEqual(self.check(text), [
            'FAIL t.md:5: heading has extra words: 1. "Verdict" is written as "1. Verdict: ready"'])

    def test_a_fence_that_is_never_closed_is_a_failure_where_it_opened(self):
        text = GOOD_TURN_IN + "\n```\nsample\n"
        self.assertEqual(self.check(text), ["FAIL t.md:17: fence opened here is never closed"])

    def test_a_heading_given_twice_is_a_failure(self):
        text = GOOD_TURN_IN + "\n## 1. Verdict\n\nAgain.\n"
        self.assertEqual(self.check(text), ['FAIL t.md:17: heading appears twice: 1. "Verdict"'])

    def test_a_heading_inside_a_fenced_block_does_not_count(self):
        text = GOOD_TURN_IN.replace("## 2. What was asked\n", "```\n## 2. What was asked\n```\n")
        self.assertEqual(self.check(text), ['FAIL t.md:1: heading missing: 2. "What was asked"'])


class CommandLine(TempRepoCase):
    def run_main(self, args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_pages.main(args)
        return code, out.getvalue().splitlines()

    def test_a_clean_repo_exits_0_with_a_count_line(self):
        make_repo(self.repo, {"skills/turn-in/example.md": GOOD_TURN_IN})
        code, lines = self.run_main(["--repo", self.repo])
        self.assertEqual(code, 0)
        self.assertEqual(lines, ["0 failures, 0 warnings (3 pages, 1 turn-in checked)"])

    def test_a_failure_exits_1_with_one_line_per_finding_then_the_count(self):
        make_repo(self.repo, {"skills/a/SKILL.md": "See `skills/gone/SKILL.md` and rule 9.\n"})
        code, lines = self.run_main(["--repo", self.repo])
        self.assertEqual(code, 1)
        self.assertEqual(lines, [
            "FAIL skills/a/SKILL.md:1: path not found: skills/gone/SKILL.md",
            "FAIL skills/a/SKILL.md:1: rule 9 does not exist: RULES.md has rules 1 to 3",
            "2 failures, 0 warnings (3 pages, 0 turn-ins checked)",
        ])

    def test_a_warning_alone_exits_0(self):
        make_repo(self.repo, {"skills/a/SKILL.md": 'See `RULES.md`, "No such part".\n'})
        code, lines = self.run_main(["--repo", self.repo])
        self.assertEqual(code, 0)
        self.assertEqual(lines[-1], "0 failures, 1 warning (3 pages, 0 turn-ins checked)")

    def test_the_example_turn_in_of_the_repo_is_checked_in_the_default_run(self):
        make_repo(self.repo, {"skills/turn-in/example.md": "## 1. Verdict\n\nReady.\n"})
        code, lines = self.run_main(["--repo", self.repo])
        self.assertEqual(code, 1)
        self.assertEqual(lines[:2], [
            'FAIL skills/turn-in/example.md:1: heading missing: 2. "What was asked"',
            'FAIL skills/turn-in/example.md:1: heading missing: 3. "What changed"',
        ])

    def test_a_turn_in_outside_the_repo_is_checked_alone(self):
        make_repo(self.repo, {"skills/a/SKILL.md": "See `skills/gone/SKILL.md`.\n"})
        with tempfile.TemporaryDirectory() as other:
            path = os.path.join(other, "turn-in.md")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(GOOD_TURN_IN.replace("Ready.\n", ""))
            code, lines = self.run_main(["--repo", self.repo, "--turn-in", path])
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].endswith('turn-in.md:5: section is empty: 1. "Verdict"'), lines[0])
        self.assertEqual(lines[1], "1 failure, 0 warnings (0 pages, 1 turn-in checked)")

    def test_a_turn_in_that_is_not_there_exits_1(self):
        make_repo(self.repo, {})
        code, lines = self.run_main(["--repo", self.repo, "--turn-in", os.path.join(self.repo, "no.md")])
        self.assertEqual(code, 1)
        self.assertIn("cannot read the turn-in", lines[0])

    def test_a_skill_page_the_headings_cannot_be_read_from_is_a_failure(self):
        make_repo(self.repo, {
            "skills/turn-in/SKILL.md": "# Turn in\n\nNo list here.\n",
            "skills/turn-in/example.md": GOOD_TURN_IN,
        })
        code, lines = self.run_main(["--repo", self.repo])
        self.assertEqual(code, 1)
        self.assertEqual(
            lines[0],
            'FAIL skills/turn-in/SKILL.md:1: cannot read the required headings: '
            'no numbered list of bold names under "The format"')

    def test_the_run_writes_nothing_into_the_repo(self):
        make_repo(self.repo, {"skills/turn-in/example.md": GOOD_TURN_IN})

        def snapshot():
            seen = {}
            for folder, _dirs, names in os.walk(self.repo):
                for name in names:
                    full = os.path.join(folder, name)
                    seen[full] = os.path.getmtime(full)
            return seen

        before = snapshot()
        self.run_main(["--repo", self.repo])
        self.assertEqual(snapshot(), before)


class RealEntryPoint(TempRepoCase):
    """Runs the script the way a person does: python -B checks/check_pages.py."""

    SCRIPT = os.path.join(CHECKS, "check_pages.py")

    def run_script(self, args):
        done = subprocess.run(
            [sys.executable, "-B", self.SCRIPT] + args,
            capture_output=True, text=True, encoding="utf-8", cwd=self.repo, timeout=60)
        return done.returncode, done.stdout.splitlines(), done.stderr

    def tree(self, top):
        seen = {}
        for folder, _dirs, names in os.walk(top):
            for name in names:
                full = os.path.join(folder, name)
                seen[full] = (os.path.getsize(full), os.path.getmtime(full))
        return seen

    def test_a_clean_repo_exits_0_and_nothing_is_written(self):
        make_repo(self.repo, {"skills/turn-in/example.md": GOOD_TURN_IN})
        before = (self.tree(self.repo), self.tree(CHECKS))
        code, lines, errors = self.run_script(["--repo", self.repo])
        self.assertEqual((code, lines, errors),
                         (0, ["0 failures, 0 warnings (3 pages, 1 turn-in checked)"], ""))
        self.assertEqual((self.tree(self.repo), self.tree(CHECKS)), before)

    def test_a_failure_exits_1(self):
        make_repo(self.repo, {"skills/a/SKILL.md": "See `skills/gone/SKILL.md`.\n"})
        code, lines, errors = self.run_script(["--repo", self.repo])
        self.assertEqual((code, lines, errors), (1, [
            "FAIL skills/a/SKILL.md:1: path not found: skills/gone/SKILL.md",
            "1 failure, 0 warnings (3 pages, 0 turn-ins checked)",
        ], ""))


class HostileLines(TempRepoCase):
    """A long line written to be slow must not hold the check up."""

    SIZE = 5000
    LIMIT = 1.0  # seconds

    def timed(self, call):
        start = time.perf_counter()
        result = call()
        took = time.perf_counter() - start
        self.assertLess(took, self.LIMIT, "took %.1f seconds" % took)
        return result

    def test_a_heading_with_a_long_run_of_spaces_is_read_fast(self):
        line = "# a" + " " * (self.SIZE - 4) + "b"
        self.assertEqual(self.timed(lambda: check_pages.heading_of(line)), ("#", line[2:]))
        text = GOOD_TURN_IN + "\n" + line + "\n"
        found = self.timed(lambda: check_pages.check_turn_in_text("t.md", text, TurnIn.REQUIRED))
        self.assertEqual(lines_of(found), [])

    def test_a_line_of_link_starts_that_never_close_is_read_fast(self):
        line = "](" * (self.SIZE // 2)
        self.assertEqual(self.timed(lambda: check_pages.pointers_on(line)), [])

    def test_a_page_of_other_long_lines_is_read_fast(self):
        size = self.SIZE
        lines = [
            "# " + "# " * (size // 2) + "b",
            "](  " * (size // 4),
            "](a" + " " * size,
            "`a" * (size // 2),
            'src="' * (size // 5),
            "rule 1" + " " * size + "x",
            "rule 1" + " ," * (size // 2),
            'the a skill under "' * (size // 19),
            "- " * (size // 2) + "x",
            "**" + "a*" * (size // 2) + "b",
            "1. **" + "a*" * (size // 2),
            "`" + "a." * (size // 2) + "-`",
        ]
        for line in lines:
            self.assertGreaterEqual(len(line), size - 20)
        make_repo(self.repo, {"skills/a/SKILL.md": "\n\n".join(lines) + "\n"})
        self.timed(lambda: check_pages.check_pointers(self.repo))
        text = GOOD_TURN_IN + "\n" + "\n\n".join(lines) + "\n"
        self.timed(lambda: check_pages.check_turn_in_text("t.md", text, TurnIn.REQUIRED))
        self.timed(lambda: check_pages.required_headings("## The format\n\n" + "\n\n".join(lines) + "\n"))

    def test_the_heading_and_link_forms_are_still_read_as_before(self):
        for line, expected in [
            ("## 2. What was asked", ("##", "2. What was asked")),
            ("#\tTabbed  ", ("#", "Tabbed")),
            ("### Closed ###  ", ("###", "Closed")),
            ("# Closed##", ("#", "Closed")),
            ("# One ## #", ("#", "One ##")),
            ("# ", ("#", "")),
            ("# #", ("#", "")),
            ("#", None),
            ("#No space", None),
            ("####### Seven", None),
            (" # Indented", None),
        ]:
            self.assertEqual(check_pages.heading_of(line), expected, line)
        for line, expected in [
            ("[a](b.md)", [(9, "b.md")]),
            ('[a]( <b.md> "Title") and [c](d.md)', [(20, "b.md"), (34, "d.md")]),
            ("[a](b.md", []),
            ("[a]() [c]( )", []),
            ("[a](b.md c](d.md)", [(17, "b.md")]),
        ]:
            self.assertEqual(check_pages.links_on(line), expected, line)


SKIPPED = "WARN .:1: %s skipped, not followed and not read, a link or a name that does not open as itself: %s"


class Links(TempRepoCase):
    """The check reads nothing through a link. Skipped where no link can be made."""

    NOT_READ = "it is a link, so it was not read"

    def setUp(self):
        super().setUp()
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        self.outside = other.name
        with open(os.path.join(self.outside, "page.md"), "w", encoding="utf-8") as handle:
            handle.write("See `skills/gone/SKILL.md`.\n")

    def link(self, target, rel):
        full = os.path.join(self.repo, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        try:
            os.symlink(target, full, target_is_directory=os.path.isdir(target))
        except (OSError, NotImplementedError, AttributeError) as error:
            self.skipTest("this system does not let the test make a symbolic link: %s" % error)

    def test_a_linked_page_is_a_failure_and_is_not_read(self):
        make_repo(self.repo, {})
        self.link(os.path.join(self.outside, "page.md"), "skills/a/SKILL.md")
        self.assertEqual(
            lines_of(check_pages.check_pointers(self.repo)),
            ["FAIL skills/a/SKILL.md:1: " + self.NOT_READ])
        self.assertEqual(check_pages.find_pages(self.repo), ["RULES.md", "skills/turn-in/SKILL.md"])

    def test_a_link_to_a_page_inside_the_repo_is_a_failure_too(self):
        make_repo(self.repo, {})
        self.link(os.path.join(self.repo, "RULES.md"), "copy.md")
        self.assertEqual(lines_of(check_pages.check_pointers(self.repo)), ["FAIL copy.md:1: " + self.NOT_READ])

    def test_a_linked_folder_no_page_names_is_not_entered_and_is_one_warning(self):
        make_repo(self.repo, {})
        self.link(self.outside, "linked")
        self.assertEqual(lines_of(check_pages.check_pointers(self.repo)), [SKIPPED % ("1 name", "linked")])
        self.assertEqual(check_pages.find_pages(self.repo), ["RULES.md", "skills/turn-in/SKILL.md"])

    def test_the_links_of_a_tool_folder_do_not_fail_the_run_and_are_counted_in_one_line(self):
        make_repo(self.repo, {"node_modules/.store/real/readme.md": "See `RULES.md`.\n"})
        for number in range(7):
            self.link(self.outside, "node_modules/pack%d" % number)
        self.link(os.path.join(self.outside, "page.md"), "node_modules/.bin/tool")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_pages.main(["--repo", self.repo])
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue().splitlines(), [
            SKIPPED % ("8 names", "node_modules/.bin/tool, node_modules/pack0, node_modules/pack1, "
                                  "node_modules/pack2, node_modules/pack3 and 3 more"),
            "0 failures, 1 warning (3 pages, 0 turn-ins checked)",
        ])

    def test_a_path_that_goes_through_a_link_is_a_failure(self):
        make_repo(self.repo, {
            "README.md": 'See `linked/page.md`, "Any heading".\n[page](linked/page.md)\n',
        })
        self.link(self.outside, "linked")
        self.assertEqual(lines_of(check_pages.check_pointers(self.repo)), [
            "FAIL README.md:1: path goes through a link, not followed: linked/page.md (linked)",
            "FAIL README.md:2: path goes through a link, not followed: linked/page.md (linked)",
        ])

    def test_a_skill_named_in_words_behind_a_link_is_a_failure(self):
        make_repo(self.repo, {"README.md": 'As the b skill says under "Limits".\n'})
        self.link(self.outside, "skills/b")
        self.assertEqual(lines_of(check_pages.check_pointers(self.repo)), [
            'FAIL README.md:1: skill page goes through a link, not followed: '
            'skills/b/SKILL.md, named as "the b skill"',
        ])

    def test_linked_rules_and_a_linked_example_are_not_read_in_the_default_run(self):
        make_repo(self.repo, {})
        os.remove(os.path.join(self.repo, "RULES.md"))
        with open(os.path.join(self.outside, "turn-in.md"), "w", encoding="utf-8") as handle:
            handle.write("## 1. Verdict\n\nReady.\n")
        self.link(os.path.join(self.outside, "page.md"), "RULES.md")
        self.link(os.path.join(self.outside, "turn-in.md"), "skills/turn-in/example.md")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_pages.main(["--repo", self.repo])
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue().splitlines(), [
            "FAIL RULES.md:1: cannot read the rules page: " + self.NOT_READ,
            "FAIL skills/turn-in/example.md:1: " + self.NOT_READ,
            "2 failures, 0 warnings (1 page, 0 turn-ins checked)",
        ])

    def test_a_linked_turn_in_skill_page_is_not_read(self):
        make_repo(self.repo, {})
        os.remove(os.path.join(self.repo, "skills", "turn-in", "SKILL.md"))
        with open(os.path.join(self.outside, "skill.md"), "w", encoding="utf-8") as handle:
            handle.write(SKILL)
        self.link(os.path.join(self.outside, "skill.md"), "skills/turn-in/SKILL.md")
        found, checked = check_pages.check_turn_in(
            self.repo, os.path.join(self.outside, "page.md"), "page.md")
        self.assertEqual(lines_of(found), [
            "FAIL skills/turn-in/SKILL.md:1: cannot read the required headings: " + self.NOT_READ])
        self.assertFalse(checked)


class Junctions(TempRepoCase):
    """A Windows junction is a link too. Skipped where no junction can be made."""

    NOT_READ = Links.NOT_READ

    def setUp(self):
        super().setUp()
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        self.outside = other.name
        with open(os.path.join(self.outside, "page.md"), "w", encoding="utf-8") as handle:
            handle.write("See `skills/gone/SKILL.md`.\n")

    def junction(self, target, rel):
        full = os.path.join(self.repo, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        try:
            import _winapi
            _winapi.CreateJunction(target, full)
        except (ImportError, AttributeError, OSError) as error:
            self.skipTest("this system does not let the test make a junction: %s" % error)
        self.addCleanup(os.rmdir, full)  # take the junction away before the temp folders go

    def test_a_path_through_a_junction_to_a_folder_outside_is_a_failure_and_it_is_not_entered(self):
        make_repo(self.repo, {"README.md": "[page](linked/page.md)\n"})
        self.junction(self.outside, "linked")
        self.assertEqual(lines_of(check_pages.check_pointers(self.repo)), [
            "FAIL README.md:1: path goes through a link, not followed: linked/page.md (linked)",
        ])

    def test_a_junction_to_a_folder_inside_the_repo_is_not_entered_either(self):
        make_repo(self.repo, {"skills/a/SKILL.md": "text\n"})
        self.junction(os.path.join(self.repo, "skills", "a"), "copy")
        self.assertEqual(lines_of(check_pages.check_pointers(self.repo)), [SKIPPED % ("1 name", "copy")])
        self.assertEqual(
            check_pages.find_pages(self.repo), ["RULES.md", "skills/a/SKILL.md", "skills/turn-in/SKILL.md"])


class DiskWatch:
    """While it is on, every call that reaches the file system is recorded.

    A call with a path that is not the repo or under it is not passed on. It
    fails the test at once, so no test can reach a network path or a device.
    """

    OS = ["scandir", "listdir", "stat", "lstat", "readlink", "open", "access", "walk"]
    PATH = ["exists", "lexists", "isfile", "isdir", "islink", "isjunction", "ismount",
            "realpath", "getsize", "getmtime", "samefile"]

    def __init__(self, repo):
        self.repo = repo
        self.real = os.path.realpath(repo)
        self.seen = []   # the paths under the repo that were asked about
        self.calls = []  # (the name of the call, the path) for the same

    def __enter__(self):
        self._stack = contextlib.ExitStack()
        for module, names in ((os, self.OS), (os.path, self.PATH)):
            for name in names:
                if hasattr(module, name):
                    self._stack.enter_context(
                        mock.patch.object(module, name, self._wrap(name, getattr(module, name))))
        self._stack.enter_context(mock.patch("builtins.open", self._wrap("open", open)))
        return self

    def __exit__(self, *_error):
        self._stack.close()

    def _wrap(self, name, real):
        def call(path, *args, **kwargs):
            if not isinstance(path, int):
                text = os.fspath(path)
                inside = any(text == top or text.startswith(top + os.sep) for top in (self.repo, self.real))
                # The folders above the repo are the user's own: finding the real place of the repo walks them.
                above = any(top.startswith(text.rstrip(os.sep) + os.sep) for top in (self.repo, self.real))
                if not inside and not above:
                    raise AssertionError("the file system was asked about %r" % text)
                if inside:
                    self.seen.append(text)
                    self.calls.append((name, text))
            return real(path, *args, **kwargs)
        return call

    def asked(self, path):
        """The names of the calls that were made about this one path."""
        return sorted({name for name, text in self.calls if text == path})

    def not_real(self):
        """The recorded paths that are not, part by part, real names in the repo."""
        wrong = []
        for text in self.seen:
            top = self.repo if text == self.repo or text.startswith(self.repo + os.sep) else self.real
            folder = top
            for part in text[len(top):].split(os.sep)[1:]:
                if part not in os.listdir(folder):
                    wrong.append(text)
                    break
                folder = os.path.join(folder, part)
        return wrong


class NoDiskForPathsThatLeave(TempRepoCase):
    """A path a page names reaches the disk only as real names of the repo.

    host.invalid is a name that can never exist, and DiskWatch stops any call
    about it before it is made.
    """

    PAGE = "\n".join([
        r"[a](\\host.invalid\share\a.md)",
        r'<img src="\\host.invalid\share\a.png"> <a href="\\host.invalid\share">',
        r"[a](\\?\C:\Windows\win.ini) [b](\\.\pipe\name) [c](\\?\UNC\host.invalid\share\a.md)",
        r"[a](C:\Windows\win.ini) [b](D:/x.md) `C:\Windows\win.ini`",
        r"[a](sub/D:x.md) [b](sub/b:c.md) [c](sub\..\..\out.md)",
        r"[a](CON) [b](NUL.md) [c](sub/con.txt) `nul.md` `sub/COM1.txt` `aux/x.md`",
        r"[a](../../../out.md) [b](sub/../../../../out.md) [c](/etc/passwd) `../out.md`",
        r"[a](//host.invalid/share/a.md) [b](file://host.invalid/share/a.md)",
        r"[a](sub/gone.md) `sub/real.md` [b](sub/real.md/more.md)",
    ]) + "\n"

    EXPECTED = [
        r"FAIL skills/a/SKILL.md:1: path not found: \\host.invalid\share\a.md",
        r"FAIL skills/a/SKILL.md:2: path not found: \\host.invalid\share\a.png",
        r"FAIL skills/a/SKILL.md:2: path not found: \\host.invalid\share",
        r"FAIL skills/a/SKILL.md:3: path not found: \\",
        r"FAIL skills/a/SKILL.md:3: path not found: \\.\pipe\name",
        r"FAIL skills/a/SKILL.md:3: path not found: \\",
        r"FAIL skills/a/SKILL.md:4: path points outside the repo: C:\Windows\win.ini",
        r"FAIL skills/a/SKILL.md:4: path points outside the repo: D:/x.md",
        r"FAIL skills/a/SKILL.md:4: path points outside the repo: C:\Windows\win.ini",
        r"FAIL skills/a/SKILL.md:5: path not found: sub/D:x.md",
        r"FAIL skills/a/SKILL.md:5: path not found: sub/b:c.md",
        r"FAIL skills/a/SKILL.md:5: path not found: sub\..\..\out.md",
        r"FAIL skills/a/SKILL.md:6: path not found: CON",
        r"FAIL skills/a/SKILL.md:6: path not found: NUL.md",
        r"FAIL skills/a/SKILL.md:6: path not found: sub/con.txt",
        r"FAIL skills/a/SKILL.md:6: path not found: nul.md",
        r"FAIL skills/a/SKILL.md:6: path not found: sub/COM1.txt",
        r"FAIL skills/a/SKILL.md:6: path not found: aux/x.md",
        r"FAIL skills/a/SKILL.md:7: path points outside the repo: ../../../out.md",
        r"FAIL skills/a/SKILL.md:7: path points outside the repo: sub/../../../../out.md",
        r"FAIL skills/a/SKILL.md:7: path points outside the repo: /etc/passwd",
        r"FAIL skills/a/SKILL.md:7: path not found: ../out.md",
        r"FAIL skills/a/SKILL.md:9: path not found: sub/gone.md",
        r"FAIL skills/a/SKILL.md:9: path not found: sub/real.md/more.md",
    ]

    def test_no_call_is_made_about_a_path_that_leaves_the_repo_or_is_not_listed(self):
        make_repo(self.repo, {"skills/a/SKILL.md": self.PAGE, "skills/a/sub/real.md": "text\n"})
        with DiskWatch(self.repo) as watch:
            found = lines_of(check_pages.check_pointers(self.repo))
        self.assertEqual(found, self.EXPECTED)
        self.assertEqual(watch.not_real(), [])
        self.assertIn(os.path.join(self.repo, "skills", "a", "sub", "real.md"), watch.seen)
        for text in watch.seen:
            for word in ("host", "pipe", "Windows", "out.md", "gone", "more", ":x", "b:c"):
                self.assertNotIn(word, text[len(self.repo):])

    def test_the_whole_run_makes_no_such_call_either(self):
        make_repo(self.repo, {"skills/a/SKILL.md": self.PAGE, "skills/a/sub/real.md": "text\n"})
        out = io.StringIO()
        with DiskWatch(self.repo) as watch, contextlib.redirect_stdout(out):
            code = check_pages.main(["--repo", self.repo])
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue().splitlines()[:-1], self.EXPECTED)
        self.assertEqual(watch.not_real(), [])

    def test_a_part_is_judged_as_plain_text(self):
        for part in ["", ".", "..", "a\0b", "a" + os.sep + "b"]:
            self.assertFalse(check_pages.safe_part(part), repr(part))
        on_windows_only = [
            "\\\\host.invalid\\share", "a\\b", "D:x.md", "b:c.md", "a.md:stream",
            "CON", "con", "NUL.md", "nul.tar.gz", "aux", "PRN.txt", "COM1", "com9.md", "LPT1.txt",
            "CONIN$", "conout$", "nul .md",
            "sub.", "sub ", "page.md.", "page.md ", "sub. .", "...", "a*b", "a?b", 'a"b', "a<b", "a>b", "a|b",
            "a\x01b", "a\tb", "a\nb",
        ]
        for part in ["RULES.md", "skills", "console.md", "com.md", "nully", ".git", "a b.md"]:
            for windows in (True, False):
                with mock.patch.object(check_pages, "WINDOWS", windows):
                    self.assertTrue(check_pages.safe_part(part), part)
        for part in on_windows_only:
            with mock.patch.object(check_pages, "WINDOWS", True):
                self.assertFalse(check_pages.safe_part(part), part)
        if os.sep == "/":
            for part in ["sub.", "sub ", "a*b", "b:c.md", "nul.md"]:  # plain names where nothing rewrites them
                with mock.patch.object(check_pages, "WINDOWS", False):
                    self.assertTrue(check_pages.safe_part(part), part)

    def test_a_listed_device_name_or_drive_name_is_still_not_touched_on_windows(self):
        make_repo(self.repo, {})
        # Made-up lists, as if the folder held these names. Windows would open a device for them.
        listings = {self.repo: {"NUL.md": "file", "CON": "folder", "b:c.md": "file", "RULES.md": "file"}}
        with mock.patch.object(check_pages, "WINDOWS", True), DiskWatch(self.repo) as watch:
            for rel, part in (("NUL.md", "NUL.md"), ("CON/x.md", "CON"), ("b:c.md", "b:c.md")):
                self.assertEqual(check_pages.locate(self.repo, rel, listings), ("unsafe", part), rel)
            self.assertEqual(check_pages.locate(self.repo, "RULES.md", listings), ("found", "file"))
        self.assertEqual(sorted(set(watch.seen)), [self.repo, os.path.join(self.repo, "RULES.md")])

    def test_a_link_is_not_asked_where_it_leads(self):
        make_repo(self.repo, {"README.md": "[a](linked/page.md) `linked/`\n"})
        full = os.path.join(self.repo, "linked")
        try:
            os.symlink(os.path.join(self.repo, "no-such-place"), full)
        except (OSError, NotImplementedError, AttributeError) as error:
            self.skipTest("this system does not let the test make a symbolic link: %s" % error)
        with DiskWatch(self.repo) as watch:
            found = lines_of(check_pages.check_pointers(self.repo))
        self.assertEqual(found, [
            "FAIL README.md:1: path goes through a link, not followed: linked/page.md (linked)",
            "FAIL README.md:1: path goes through a link, not followed: linked/ (linked)",
        ])
        self.assertEqual([text for text in watch.seen if "linked" in text or "no-such" in text], [])

    def test_each_folder_is_listed_once_however_many_paths_a_page_names(self):
        names = " ".join("`skills/a/gone%d.md` `skills/turn-in/SKILL.md` `gone%d/x.md`" % (n, n)
                         for n in range(500))
        make_repo(self.repo, {"skills/a/SKILL.md": names + "\n"})
        with DiskWatch(self.repo) as watch:
            found = check_pages.check_pointers(self.repo)
        self.assertEqual(len(found), 1000)
        listed = [text for name, text in watch.calls if name == "scandir"]
        opened = [text for name, text in watch.calls if name == "open"]
        self.assertEqual((len(listed), len(set(listed))), (4, 4))  # each folder once
        self.assertEqual((len(opened), len(set(opened))), (4, 3))  # each page once, and the rules once more
        # Layer 2 asks once about each real name on the way to a page, and never about a name that is not there.
        asked = [text for name, text in watch.calls if name == "lstat"]
        self.assertEqual(len(set(asked)), 6)
        self.assertEqual(watch.not_real(), [])


class NamesThatOpenAsSomethingElse(TempRepoCase):
    """Two layers stand between a listed name and a read.

    Layer 1 is safe_part, plain text. Layer 2 is real_place, on the disk.
    """

    def setUp(self):
        super().setUp()
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        self.outside = other.name
        with open(os.path.join(self.outside, "page.md"), "w", encoding="utf-8") as handle:
            handle.write("# Outside\n\nSee `SECRETMARKER.md`.\n")

    def dot_folder_beside_a_link(self):
        """Make a real folder "sub." beside a link "sub" that leads outside. Windows only."""
        if os.name != "nt":
            self.skipTest("only Windows drops a dot from the end of a name")
        make_repo(self.repo, {})
        raw = "\\\\?\\" + os.path.join(os.path.realpath(self.repo), "sub.")
        try:
            os.mkdir(raw)
            with open(raw + "\\inner.md", "w", encoding="utf-8") as handle:
                handle.write("See `RULES.md`.\n")
        except OSError as error:
            self.skipTest("this system does not let the test make a name that ends in a dot: %s" % error)
        self.addCleanup(shutil.rmtree, raw, True)
        link = os.path.join(self.repo, "sub")
        try:
            os.symlink(self.outside, link, target_is_directory=True)
        except (OSError, NotImplementedError, AttributeError):
            try:
                import _winapi
                _winapi.CreateJunction(self.outside, link)
            except (ImportError, AttributeError, OSError) as error:
                self.skipTest("this system does not let the test make a link or a junction: %s" % error)
        self.addCleanup(os.rmdir, link)
        return os.path.join(self.repo, "sub.")

    def run_watched(self):
        out = io.StringIO()
        with DiskWatch(self.repo) as watch, contextlib.redirect_stdout(out):
            code = check_pages.main(["--repo", self.repo])
        return code, out.getvalue(), watch

    EXPECTED = (SKIPPED % ("2 names", "sub, sub.")) + "\n0 failures, 1 warning (2 pages, 0 turn-ins checked)\n"

    def test_a_folder_named_with_a_dot_at_its_end_is_refused_by_its_name_alone(self):
        dotted = self.dot_folder_beside_a_link()
        code, printed, watch = self.run_watched()
        self.assertEqual((code, printed), (0, self.EXPECTED))
        self.assertNotIn("SECRET", printed)
        self.assertEqual(watch.asked(dotted), [])  # layer 1: not one call about it

    def test_with_layer_1_off_layer_2_still_keeps_the_dot_folder_shut(self):
        dotted = self.dot_folder_beside_a_link()
        with mock.patch.object(check_pages, "safe_part", lambda part: True):
            code, printed, watch = self.run_watched()
        self.assertEqual((code, printed), (0, self.EXPECTED))
        self.assertNotIn("SECRET", printed)
        # Layer 2 asked about the name without following it, saw a link, and asked nothing more.
        self.assertEqual(watch.asked(dotted), ["lstat"])

    def test_with_layer_2_off_layer_1_still_keeps_the_dot_folder_shut(self):
        dotted = self.dot_folder_beside_a_link()
        with mock.patch.object(check_pages, "real_place", lambda repo, folder, name, known: "unchecked"):
            code, printed, watch = self.run_watched()
        self.assertEqual((code, printed), (0, self.EXPECTED))
        self.assertEqual(watch.asked(dotted), [])

    def test_a_path_through_a_name_that_does_not_open_as_itself_is_a_failure(self):
        self.dot_folder_beside_a_link()
        with open(os.path.join(self.repo, "README.md"), "w", encoding="utf-8") as handle:
            handle.write("[page](sub./page.md) and `sub./inner.md`\n")
        self.assertEqual(lines_of(check_pages.check_pointers(self.repo)), [
            SKIPPED % ("1 name", "sub"),
            "FAIL README.md:1: path goes through a name that does not open as itself, not followed: "
            "sub./page.md (sub.)",
            "FAIL README.md:1: path goes through a name that does not open as itself, not followed: "
            "sub./inner.md (sub.)",
        ])

    def test_layer_2_refuses_a_link_that_the_list_took_for_a_folder_and_never_follows_it(self):
        make_repo(self.repo, {"README.md": "[page](linked/page.md)\n"})
        link = os.path.join(self.repo, "linked")
        try:
            os.symlink(self.outside, link, target_is_directory=True)
        except (OSError, NotImplementedError, AttributeError) as error:
            self.skipTest("this system does not let the test make a symbolic link: %s" % error)
        # As if the list had been wrong about the link, or the link had come after the list was read.
        with mock.patch.object(check_pages, "kind_of", lambda entry: "folder" if entry.name == "linked" else (
                "folder" if entry.is_dir(follow_symlinks=False) else "file")):
            code, printed, watch = self.run_watched()
        self.assertEqual(printed.splitlines(), [
            "FAIL README.md:1: path goes through a name that does not open as itself, not followed: "
            "linked/page.md (linked)",
            "1 failure, 0 warnings (3 pages, 0 turn-ins checked)",
        ])
        self.assertEqual(watch.asked(link), ["lstat"])

    def fake_status(self, mode, tag=0):
        return mock.Mock(st_mode=mode, st_reparse_tag=tag)

    def test_layer_2_does_not_look_up_the_real_place_of_a_link_or_a_junction(self):
        # Patched calls only. The made-up link could lead to a network place: its real place is never asked for.
        make_repo(self.repo, {"sub/page.md": "text\n"})
        sub = os.path.join(self.repo, "sub")
        real_lstat, real_realpath = os.lstat, os.path.realpath
        for status in (self.fake_status(stat.S_IFLNK | 0o777),
                       self.fake_status(stat.S_IFDIR | 0o777, check_pages._JUNCTION_TAG)):
            looked_up = []

            def lstat(path, *args, **kwargs):
                return status if path == sub else real_lstat(path, *args, **kwargs)

            def realpath(path, *args, **kwargs):
                looked_up.append(path)
                if path == sub:
                    raise AssertionError("the real place of a link was looked up")
                return real_realpath(path, *args, **kwargs)

            with mock.patch.object(os, "lstat", lstat), mock.patch.object(os.path, "realpath", realpath):
                known = {}
                self.assertEqual(check_pages.locate(self.repo, "sub/page.md", known), ("unsafe", "sub"))
                self.assertEqual(check_pages.find_pages(self.repo), ["RULES.md", "skills/turn-in/SKILL.md"])
            self.assertNotIn(sub, looked_up)

    def test_layer_2_refuses_a_name_whose_real_place_is_somewhere_else(self):
        make_repo(self.repo, {"sub/page.md": "See `skills/gone/SKILL.md`.\n", "other/keep.txt": "x"})
        sub = os.path.join(self.repo, "sub")
        real_realpath = os.path.realpath
        for elsewhere in (self.outside, os.path.join(self.repo, "other"), sub + "x"):
            def realpath(path, *args, **kwargs):
                return elsewhere if path == sub else real_realpath(path, *args, **kwargs)

            with mock.patch.object(os.path, "realpath", realpath):
                self.assertEqual(check_pages.locate(self.repo, "sub/page.md", {}), ("unsafe", "sub"))
                self.assertEqual(lines_of(check_pages.check_pointers(self.repo)), [SKIPPED % ("1 name", "sub")])
        self.assertEqual(check_pages.locate(self.repo, "sub/page.md", {}), ("found", "file"))

    def test_on_windows_two_names_that_differ_only_in_case_are_both_refused(self):
        make_repo(self.repo, {})

        class Entry:
            def __init__(self, name):
                self.name = name

            def is_symlink(self):
                return False

            def is_dir(self, follow_symlinks=True):
                return True

            def stat(self, follow_symlinks=True):
                return mock.Mock(st_reparse_tag=0)

        @contextlib.contextmanager
        def scandir(_folder):
            yield [Entry("Sub"), Entry("sub"), Entry("other")]

        for windows, expected in ((True, {"Sub": "unsafe", "sub": "unsafe", "other": "folder"}),
                                  (False, {"Sub": "folder", "sub": "folder", "other": "folder"})):
            with mock.patch.object(os, "scandir", scandir), mock.patch.object(check_pages, "WINDOWS", windows):
                self.assertEqual(check_pages.list_folder(self.repo, {}), expected)

    def test_a_page_whose_name_does_not_open_as_itself_is_a_failure(self):
        make_repo(self.repo, {"skills/a/SKILL.md": "text\n"})
        with mock.patch.object(check_pages, "safe_part", lambda part: part != "SKILL.md"):
            found = lines_of(check_pages.check_pointers(self.repo))
        self.assertEqual(found, [
            "FAIL skills/a/SKILL.md:1: its name does not open as itself here, so it was not read",
            "FAIL skills/turn-in/SKILL.md:1: its name does not open as itself here, so it was not read",
        ])

    def test_an_old_python_on_windows_is_turned_away(self):
        make_repo(self.repo, {})
        out = io.StringIO()
        with mock.patch.object(check_pages, "WINDOWS", True), mock.patch.object(check_pages, "OLD_PYTHON", True), \
                DiskWatch(self.repo) as watch, contextlib.redirect_stdout(out):
            code = check_pages.main(["--repo", self.repo])
        self.assertEqual((code, out.getvalue()), (1, "FAIL .:1: on Windows this check needs Python 3.8 or later\n"))
        self.assertEqual(watch.seen, [])


class QuotedHeadingInPlace(TempRepoCase):
    """The quoted heading after a path is matched in the line itself, with no copy of the rest of the line."""

    def test_the_line_is_never_copied_to_look_for_a_quoted_heading(self):
        line = '`RULES.md` "One" ' * 300
        make_repo(self.repo, {"skills/a/SKILL.md": line + "\n"})
        real, given = check_pages._QUOTED_NEXT, []

        class Spy:
            def match(self, text, *position):
                given.append((len(text), position))
                return real.match(text, *position)

        with mock.patch.object(check_pages, "_QUOTED_NEXT", Spy()):
            found = check_pages.check_pointers(self.repo)
        self.assertEqual(len(found), 0)
        self.assertEqual(len(given), 300)
        # Each time the whole line is given, with the place to start from. A copy would be shorter.
        self.assertEqual({length for length, _position in given}, {len(line)})
        self.assertEqual(sorted(position[0] for _length, position in given), list(range(10, len(line), 17)))


class OddInputs(TempRepoCase):
    """Input that used to end the run with a traceback gives a finding."""

    def test_a_rule_number_thousands_of_digits_long_is_a_failure(self):
        found = self.pointers({
            "skills/a/SKILL.md": "As rule %s says. Rule 0002 and rule %s are fine.\n" % ("9" * 5000, "0" * 5000 + "3"),
        })
        self.assertEqual(found, [
            "FAIL skills/a/SKILL.md:1: rule 999999999... (5000 digits) does not exist: RULES.md has rules 1 to 3"])

    def test_a_rule_line_with_a_number_thousands_of_digits_long_is_a_failure(self):
        make_repo(self.repo, {"RULES.md": "# rules\n\n1. One.\n%s. Long.\n2. Two.\n" % ("7" * 5000)})
        found = lines_of(check_pages.check_pointers(self.repo))
        self.assertEqual(found, ["FAIL RULES.md:4: rule number is too long: 777777777... (5000 digits)"])

    def test_a_format_list_with_a_number_thousands_of_digits_long_gives_nothing(self):
        text = "## The format\n\n1. **A.** x\n%s. **B.** x\n" % ("2" * 5000)
        self.assertEqual(check_pages.required_headings(text), [])

    def test_a_page_that_is_not_utf_8_is_a_failure_and_the_rest_is_still_checked(self):
        make_repo(self.repo, {
            "skills/b/SKILL.md": 'See `skills/gone/SKILL.md`. See `skills/a/SKILL.md` "Any". '
                                 'As the a skill says under "Limits".\n',
        })
        os.makedirs(os.path.join(self.repo, "skills", "a"))
        with open(os.path.join(self.repo, "skills", "a", "SKILL.md"), "wb") as handle:
            handle.write(b"caf\xe9 `skills/gone/SKILL.md`\n")
        self.assertEqual(lines_of(check_pages.check_pointers(self.repo)), [
            "FAIL skills/a/SKILL.md:1: cannot read the page: UnicodeDecodeError",
            "FAIL skills/b/SKILL.md:1: path not found: skills/gone/SKILL.md",
            'FAIL skills/b/SKILL.md:1: skill page cannot be read: skills/a/SKILL.md, named as "the a skill"',
        ])

    def test_rules_and_a_turn_in_skill_page_that_are_not_utf_8_are_failures(self):
        make_repo(self.repo, {})
        for rel in ("RULES.md", "skills/turn-in/SKILL.md"):
            with open(os.path.join(self.repo, *rel.split("/")), "wb") as handle:
                handle.write(b"\xff\xfe1\x00.\x00")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_pages.main(["--repo", self.repo])
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue().splitlines(), [
            "FAIL RULES.md:1: cannot read the rules page: UnicodeDecodeError",
            "FAIL skills/turn-in/SKILL.md:1: cannot read the page: UnicodeDecodeError",
            "2 failures, 0 warnings (2 pages, 0 turn-ins checked)",
        ])
        found, checked = check_pages.check_turn_in(self.repo, os.path.join(self.repo, "RULES.md"), "t.md")
        self.assertEqual(lines_of(found), [
            "FAIL skills/turn-in/SKILL.md:1: cannot read the required headings: UnicodeDecodeError"])
        self.assertFalse(checked)

    def test_a_folder_named_like_a_page_is_not_read_as_a_page(self):
        make_repo(self.repo, {
            "skills/a/SKILL.md": 'See `dir.md` "Heading". As the x skill says under "Limits".\n',
            "dir.md/keep.txt": "x",
            "skills/x/SKILL.md/keep.txt": "x",
        })
        self.assertEqual(lines_of(check_pages.check_pointers(self.repo)), [
            'FAIL skills/a/SKILL.md:1: skill page not found: skills/x/SKILL.md, named as "the x skill"'])

    def test_a_path_with_a_colon_in_it_is_not_found_and_is_not_called_a_link(self):
        found = self.pointers({"README.md": "[a](a/D:x.md) [b](a/b:c.md)\n", "a/keep.txt": "x"})
        self.assertEqual(found, [
            "FAIL README.md:1: path not found: a/D:x.md",
            "FAIL README.md:1: path not found: a/b:c.md",
        ])


class TodaysPages(unittest.TestCase):
    """These read the real pages, so the check cannot drift from the skill."""

    TWELVE = [
        "Verdict",
        "What was asked",
        "What changed",
        "How it works, explained simply",
        "Before and after",
        "Test results",
        "Reviews",
        "What was not verified",
        "What breaks if this is wrong, and how to undo it",
        "Choices made without asking",
        "Yours to do or decide",
        "Ideas not done",
    ]

    def read(self, rel):
        with open(os.path.join(REAL_REPO, *rel.split("/")), encoding="utf-8") as handle:
            return handle.read()

    def test_the_turn_in_skill_gives_the_twelve_headings(self):
        self.assertEqual(
            check_pages.required_headings(self.read("skills/turn-in/SKILL.md")), self.TWELVE)

    def test_the_example_turn_in_has_every_heading_in_order_and_none_empty(self):
        required = check_pages.required_headings(self.read("skills/turn-in/SKILL.md"))
        found = check_pages.check_turn_in_text(
            "skills/turn-in/example.md", self.read("skills/turn-in/example.md"), required)
        self.assertEqual(lines_of(found), [])

    def test_the_headings_named_in_words_today_are_seen_and_all_resolve(self):
        seen = set()
        for page in check_pages.find_pages(REAL_REPO):
            for number, line in check_pages.open_lines(self.read(page)):
                for skill, heading in check_pages.headings_named_in_words(line):
                    seen.add((page, number, skill, heading))
        for pointer in [
            ("RULES.md", 12, "security", "What I hear at once"),
            ("skills/build/SKILL.md", 67, "security", "Before a new package is added"),
            ("skills/understand/SKILL.md", 53, "prove", "Running the app"),
            ("skills/understand/SKILL.md", 58, "prove", "Running the app"),
            ("skills/improve/SKILL.md", 36, "turn-in", "The ready log"),
            ("skills/ticket/SKILL.md", 50, "build", "When the plan comes to me first"),
        ]:
            self.assertIn(pointer, seen)
        problems = [
            text for text in lines_of(check_pages.check_pointers(REAL_REPO))
            if "heading not found" in text or "skill page not found" in text]
        self.assertEqual(problems, [])

    def test_the_rules_page_has_22_rules(self):
        count, problems = check_pages.count_rules(self.read("RULES.md"))
        self.assertEqual((count, problems), (22, []))


if __name__ == "__main__":
    unittest.main()
