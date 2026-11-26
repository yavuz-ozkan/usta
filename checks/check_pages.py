"""Check the pages of this repo. Two jobs.

Job 1, pointers between pages. Every place where a page names a file or a
folder of this repo by path must point at something that exists. A heading
named in words, as in: the security skill says under "Limits", must exist
in that skill's page. A quoted heading right after a path should exist in
that page. A rule number must be a rule that RULES.md has.

Job 2, a turn-in file. It must have the headings the turn-in skill asks for,
in order, and none of them empty. The headings are read from
skills/turn-in/SKILL.md each time the check runs.

Run from the repo root:
    python checks/check_pages.py
    python checks/check_pages.py --turn-in path/to/turn-in.md

It prints one line per finding and then one line with the count. The exit
code is 0 when there is no failure and 1 when there is one. A warning does
not change the exit code. It uses the standard library only, reads nothing
outside the repo except a turn-in file you name, uses no network and writes
nothing. It does not follow a symbolic link or a Windows junction in the repo:
a link is not read and not looked through. A hard link cannot be told from a
plain file, so that one is read.

A path that a page names never reaches the disk as the page wrote it. Each
part of it is first looked up, as plain text, in the list of names of a folder
of the repo, so a network path, a drive letter or a device name is turned
away with no call to the file system.

A name that a folder does list is opened only after two more checks. First,
as plain text: a name the system would open as something else, such as a
Windows name that ends in a dot, is refused. Second, on the disk: the name
must not be a link, and its real place must be the real place of the folder
above it plus the same name. See safe_part and real_place.
"""

import argparse
import collections
import os
import posixpath
import re
import stat
import sys

RULES_PAGE = "RULES.md"
TURN_IN_SKILL = "skills/turn-in/SKILL.md"
TURN_IN_EXAMPLE = "skills/turn-in/example.md"
FORMAT_SECTION = "The format"

# Paths the pages name that are not meant to exist in this repo.
# Each entry is (path, the pages that may name it, the reason).
# None for the pages means every page. A path that ends with "/" covers the
# folder and everything under it. Every entry needs a reason. Keep this short,
# and allow a path only on the pages that name it, so that every other
# pointer from those pages is still checked.
_REVIEW_PAGES = ("skills/review/SKILL.md", "skills/improve/SKILL.md", "skills/improve/sources.md")
_EXAMPLE = (TURN_IN_EXAMPLE,)
_TEMPO = "the example is a real turn-in about another repo, tempo; this path belongs to that repo"
_RECIPE_PAGES = ("README.md", "skills/usta/SKILL.md")
_INSTRUCTION_FILE = "the always-on instruction file of the reader's own project or machine, not of this repo"
ALLOWED_PATHS = [
    ("notes/", None, "git ignores notes/; the ready log and the improve lists live only in the owner's main folder"),
    ("REVIEW.md", _REVIEW_PAGES, "a file of the repo under review, not of this repo"),
    (".github/workflows/actions.lock", ("skills/security/SKILL.md",),
     "a file of a repo under a security audit, not of this repo"),
    ("NOTES.md", _EXAMPLE, _TEMPO),
    ("docs/BUILD_GUIDELINES.md", _EXAMPLE, _TEMPO),
    ("docs/SPEC.md", _EXAMPLE, _TEMPO),
    ("docs/screenshot.png", _EXAMPLE, _TEMPO),
    ("tempo/", _EXAMPLE, _TEMPO),
    ("frontend/", _EXAMPLE, _TEMPO),
    ("CLAUDE.md", _RECIPE_PAGES, _INSTRUCTION_FILE),
    ("AGENTS.md", _RECIPE_PAGES, _INSTRUCTION_FILE),
]

# Folders that are not scanned for pages.
SKIPPED_FOLDERS = {
    ".git": "git's own files",
    "notes": "git ignores it; nothing in it is part of the repo",
}

# A name in backticks with no folder in it counts as a path only with one of these endings.
KNOWN_ENDINGS = {"md", "png", "svg", "jpg", "jpeg", "gif", "py", "json", "yml", "yaml", "toml", "txt"}

# How far after a path a quoted heading may start, in characters.
HEADING_REACH = 20

# Why a listed name is not read. "link": a symbolic link or a junction.
# "unsafe": a name that would not open as itself, by its text or by its real place.
NOT_READ = {
    "link": "it is a link, so it was not read",
    "unsafe": "its name does not open as itself here, so it was not read",
}
THROUGH = {
    "link": "goes through a link, not followed",
    "unsafe": "goes through a name that does not open as itself, not followed",
}
# How many skipped names the one summary line lists.
MOST_SKIPPED_SHOWN = 5

# A rule number or a list number longer than this is not turned into a number.
MOST_DIGITS = 9

WINDOWS = os.name == "nt"
# Before 3.8 Python cannot see a Windows junction without following it.
OLD_PYTHON = sys.version_info < (3, 8)
# Names that Windows gives to devices, with or without an ending: CON, nul.md.
_DEVICES = {"con", "prn", "aux", "nul", "conin$", "conout$"}
_DEVICES |= {"%s%s" % (name, digit) for name in ("com", "lpt") for digit in "0123456789\u00b9\u00b2\u00b3"}
# Characters a Windows name cannot hold, or that stand for other names when a folder is listed.
_NOT_IN_WINDOWS_NAMES = set('<>:"/\\|?*') | {chr(code) for code in range(32)}
# The mark Windows puts on a junction and on a mounted volume.
_JUNCTION_TAG = getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", 0xA0000003)

Finding = collections.namedtuple("Finding", "level file line message")
Finding.line_text = lambda self: "%s %s:%d: %s" % (self.level, self.file, self.line, self.message)

_FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
_DRIVE = re.compile(r"^[A-Za-z]:[\\/]")
# Two tight forms in which the pages name a heading of a skill in words.
# Do not loosen them: a looser form takes a turn-in's own heading for a skill's.
_SKILL_SAYS_UNDER = re.compile(r"\bthe ([a-z][a-z0-9-]*) skill(?: says)? under \"([^\"]+)\"")
_UNDER_IN_SKILL = re.compile(r"\bunder \"([^\"]+)\" in the ([a-z][a-z0-9-]*) skill\b")
# The patterns that read a line must not go back over it again and again:
# a long line written to be slow must still take time in step with its length.
# So a heading's tail and a link's closing bracket are found in plain Python.
_HEADING_START = re.compile(r"(#{1,6})\s")
_CODE = re.compile(r"`([^`]+)`")
_LINK_START = re.compile(r"\]\(\s*<?([^)\s>]+)")
_ATTR = re.compile(r"""\b(?:src|href)\s*=\s*["']([^"']+)["']""")
_SCHEME = re.compile(r"^([A-Za-z][A-Za-z0-9+.\-]*:|//|#)")
_PATH_CHARS = re.compile(r"[A-Za-z0-9_.\-/]+")
_QUOTED_NEXT = re.compile(r"[^\"“`.]{0,%d}[\"“]([^\"”]+)[\"”]" % HEADING_REACH)
_RULE_WORD = re.compile(r"\b[Rr]ules?\s+(\d+(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s+or\s+|\s+to\s+|\s*[-–]\s*)\d+)*)")
_RULE_LINE = re.compile(r"^(\d+)\.\s")
_FORMAT_ITEM = re.compile(r"^(\d+)\.\s+\*\*(.+?)\*\*")
_RULER = re.compile(r"^\s*([-*_]\s*){3,}$")


def read_text(path):
    with open(path, encoding="utf-8-sig") as handle:
        return handle.read()


def try_read(path):
    """Give (the text, None), or (None, the reason it cannot be read)."""
    try:
        return read_text(path), None
    except (OSError, UnicodeDecodeError) as error:
        return None, getattr(error, "strerror", None) or error.__class__.__name__


def short_number(digits):
    """A run of digits as it is printed in a finding: a very long one is cut."""
    if len(digits) <= 2 * MOST_DIGITS:
        return digits
    return "%s... (%d digits)" % (digits[:MOST_DIGITS], len(digits))


def small_number(digits):
    """The number, or None if it has more digits than any rule or list has."""
    digits = digits.lstrip("0") or "0"
    return int(digits) if len(digits) <= MOST_DIGITS else None


def scan_fences(text):
    """Give (the lines outside fenced blocks, the line of a fence left open).

    The lines are (line number, line). A fence closes on a line of the same
    mark, at least as long, with nothing after it. If the text ends inside a
    fence, the second value is the line where that fence opened; else None.
    """
    kept, mark, opened = [], None, None
    for number, line in enumerate(text.splitlines(), 1):
        fence = _FENCE.match(line)
        if mark is None:
            if fence:
                mark, opened = fence.group(1), number
            else:
                kept.append((number, line))
        elif (fence and fence.group(1)[0] == mark[0]
              and len(fence.group(1)) >= len(mark) and not fence.group(2).strip()):
            mark = None
    return kept, (opened if mark is not None else None)


def open_lines(text):
    """Give (line number, line) for every line outside a fenced block."""
    return scan_fences(text)[0]


def heading_of(line):
    """Give (the # marks, the text) if the line is a # heading, else None.

    The text has no spaces around it and no closing run of # marks.
    """
    start = _HEADING_START.match(line)
    if not start:
        return None
    text = line[start.end():].strip().rstrip("#").rstrip()
    if "\n" in text:
        return None
    return start.group(1), text


def is_heading(line):
    return heading_of(line) is not None


def links_on(line):
    """Give (end column, target) for each markdown link target on the line.

    A target is what follows "](" up to a space, a ">" or the ")". The end
    column is just past the ")" that closes the link.
    """
    found, position = [], 0
    while True:
        start = _LINK_START.search(line, position)
        if not start:
            return found
        close = line.find(")", start.end())
        if close < 0:  # no ")" from here on, so no later link can close either
            return found
        found.append((close + 1, start.group(1)))
        position = close + 1


def plain(text):
    """A heading reduced to what is compared: no marks, no number, no case."""
    text = re.sub(r"[*_`]", "", text).strip()
    text = re.sub(r"^\d+[.)]\s*", "", text)
    text = text.rstrip(".:").strip()
    return re.sub(r"\s+", " ", text).lower()


# ---------------------------------------------------------------- job 1

def safe_part(part):
    """Layer 1. Would the system open this one name as itself? Plain text only, no disk.

    Windows rewrites a name before it opens it: it drops dots and spaces
    from the end, it takes some names for devices, it reads a colon as a
    drive or a stream, and it reads * and ? as any name when it lists a
    folder. Such a name can open as the name next to it, which may be a link.
    """
    if part in ("", ".", "..") or "\0" in part or os.sep in part or (os.altsep and os.altsep in part):
        return False
    if WINDOWS:
        if part[-1] in ". " or _NOT_IN_WINDOWS_NAMES.intersection(part):
            return False
        if part.split(".")[0].rstrip().lower() in _DEVICES:
            return False
    return True


def kind_of(entry):
    """Give "link", "folder" or "file" for one entry of a folder. A link is never followed."""
    try:
        if entry.is_symlink():
            return "link"
        if WINDOWS and getattr(entry.stat(follow_symlinks=False), "st_reparse_tag", 0) == _JUNCTION_TAG:
            return "link"
        return "folder" if entry.is_dir(follow_symlinks=False) else "file"
    except OSError:
        return "file"


def list_folder(folder, known):
    """Give {name: kind} for a folder, read once. Kind is "link", "unsafe", "folder" or "file".

    On Windows, two names that differ only in upper and lower case are both
    "unsafe": Windows may open either one for the other. kind_in adds the
    two layers for a name that is about to be opened.
    """
    if folder not in known:
        kinds = {}
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    kinds[entry.name] = kind_of(entry)
        except OSError:
            kinds = {}
        if WINDOWS:
            folded = collections.Counter(name.casefold() for name in kinds)
            for name in kinds:
                if folded[name.casefold()] > 1:
                    kinds[name] = "unsafe"
        known[folder] = kinds
    return known[folder]


def real_place(repo, folder, name, known):
    """Layer 2. Give the real place of folder/name, or None if it must not be opened.

    It is called only for a name that the list of the folder holds and that
    passed layer 1, in a folder that itself passed here, so the path is made
    of real names of the repo. First the name is asked about without
    following it (lstat). If it is a link or a junction, the answer is None
    and nothing else is asked. Only then is its real place looked up, which
    can no longer pass through a link: no part above it is one, and it is
    not one. The real place must be the real place of the folder plus the
    same name. That holds for a plain file or folder, and fails for a name
    the system opened as something else.
    """
    path = os.path.join(folder, name)
    key = ("real", path)
    if key not in known:
        if ("real", repo) not in known:
            known[("real", repo)] = os.path.realpath(repo)  # the folder you name is yours to name
        above, real = known.get(("real", folder)), None
        try:
            status = os.lstat(path)
            is_link = stat.S_ISLNK(status.st_mode) or getattr(status, "st_reparse_tag", 0) == _JUNCTION_TAG
            if above is not None and not is_link:
                found = os.path.realpath(path)
                if os.path.normcase(found) == os.path.normcase(os.path.join(above, name)):
                    real = found
        except (OSError, ValueError):
            real = None
        known[key] = real
    return known[key]


def kind_in(repo, folder, name, known):
    """The kind of a name in a folder after both layers, or None if the folder does not list it."""
    kinds = list_folder(folder, known)
    kind = kinds.get(name)
    if kind in ("file", "folder") and (not safe_part(name) or real_place(repo, folder, name, known) is None):
        kind = kinds[name] = "unsafe"
    return kind


def locate(repo, rel, known):
    """Find rel in the repo, with the same upper and lower case.

    Give ("found", its kind), ("link", the part of rel that is a link),
    ("unsafe", the part that would not open as itself) or ("missing", None).
    Each part is looked up, as plain text, in the list of the folder above
    it. Only a part that is in that list, and that passed both layers, is
    joined to the folder. So nothing the page wrote reaches the disk unless
    it is the name of a real file or folder of the repo, and nothing is
    listed or read through a link.
    """
    folder, walked, kind = repo, [], "folder"
    for part in rel.split("/"):
        if kind != "folder" or part not in list_folder(folder, known):
            return "missing", None
        kind = kind_in(repo, folder, part, known)
        walked.append(part)
        if kind in NOT_READ:
            return kind, "/".join(walked)
        folder = os.path.join(folder, part)
    return "found", kind


def scan_repo(repo, known):
    """Give (the pages, the skipped). Pages are sorted paths with forward slashes.

    A page is a .md file of the repo. The skipped are (path, kind) for each
    name that is a link or is unsafe. Such a name is not read and not
    entered, and a link is not asked what it leads to.
    """
    pages, skipped, todo = [], [], [(repo, "")]
    while todo:
        folder, prefix = todo.pop()
        for name, kind in sorted(list_folder(folder, known).items()):
            if kind != "file" and name in SKIPPED_FOLDERS:
                continue
            if kind == "folder" or (kind == "file" and name.lower().endswith(".md")):
                kind = kind_in(repo, folder, name, known)
            if kind in NOT_READ:
                skipped.append((prefix + name, kind))
            elif kind == "folder":
                todo.append((os.path.join(folder, name), prefix + name + "/"))
            elif name.lower().endswith(".md"):
                pages.append(prefix + name)
    return sorted(pages), sorted(skipped)


def find_pages(repo):
    """Every .md file of the repo that is read, as paths with forward slashes, sorted."""
    return scan_repo(repo, {})[0]


def exists_exact(repo, rel, known):
    """True if rel exists in the repo with the same upper and lower case, and no part is a link."""
    return locate(repo, rel, known)[0] == "found"


def is_allowed(page, path):
    for entry, pages, _reason in ALLOWED_PATHS:
        if pages is not None and page not in pages:
            continue
        if entry.endswith("/"):
            if path == entry or path.startswith(entry) or path + "/" == entry:
                return True
        elif path == entry:
            return True
    return False


def looks_like_path(token):
    """Is this name in backticks meant as a file or a folder?"""
    if not _PATH_CHARS.fullmatch(token) or not re.search(r"[A-Za-z]", token):
        return False
    if token.endswith("/"):
        return True
    last = token.rsplit("/", 1)[-1]
    ending = re.fullmatch(r".+\.([A-Za-z][A-Za-z0-9]*)", last)
    if not ending:
        return False
    return "/" in token or ending.group(1).lower() in KNOWN_ENDINGS


def pointers_on(line):
    """Give (end column, path, kind) for each path the line names."""
    found = []
    for match in _CODE.finditer(line):
        if _DRIVE.match(match.group(1)) or looks_like_path(match.group(1)):
            found.append((match.end(), match.group(1), "name"))
    targets = links_on(line) + [(match.end(), match.group(1)) for match in _ATTR.finditer(line)]
    for end, target in targets:
        if _DRIVE.match(target):  # C:/... is a place on a disk, not a web address
            found.append((end, target, "link"))
            continue
        if _SCHEME.match(target):
            continue
        target = re.split(r"[#?]", target, maxsplit=1)[0]
        if target:
            found.append((end, target, "link"))
    return sorted(found)


def resolve(repo, page, path, kind, listings):
    """Give (state, repo path). State is "found", "missing", "outside", "link" or "unsafe".

    For "link" and "unsafe" the repo path is the part that is not followed. A drive letter, a
    leading slash and a climb out of the repo are turned away here as plain
    text. Everything else goes to locate, which keeps the rest off the disk.
    """
    if _DRIVE.match(path):
        return "outside", None
    here = posixpath.dirname(page)
    # A link is read from the page's own folder, as a browser reads it.
    # A name in backticks may be given from the repo root or from that folder.
    bases = [here] if kind == "link" else ["", here]
    inside = []
    for base in bases:
        if path.startswith("/"):
            continue
        rel = posixpath.normpath(posixpath.join(base, path))
        if rel == ".." or rel.startswith("../"):
            continue
        inside.append(rel)
    if not inside:
        return "outside", None
    stopped = None
    for rel in inside:
        if rel == ".":
            return "found", rel
        state, part = locate(repo, rel, listings)
        if state == "found":
            return "found", rel
        if state in NOT_READ:
            stopped = stopped or (state, part)
    return stopped or ("missing", None)


def headings_of(text):
    """Every name a page can be pointed at by: headings and lead-in labels."""
    names = set()
    for _number, line in open_lines(text):
        heading = heading_of(line)
        if heading:
            names.add(plain(heading[1]))
            continue
        body = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", line.strip())
        whole = re.fullmatch(r"(\*{1,2}|_{1,2})(.+?)\1", body)
        if whole:
            names.add(plain(whole.group(2)))
            continue
        bold = re.match(r"\*\*(.+?)\*\*", body)
        if bold:
            names.add(plain(bold.group(1)))
        label = re.match(r"([^:]{1,80}):(\s|$)", body)
        if label:
            names.add(plain(label.group(1)))
    return names


def headings_named_in_words(line):
    """Give (skill name, heading) for each heading of a skill the line names in words."""
    found = [(m.start(), m.group(1), m.group(2)) for m in _SKILL_SAYS_UNDER.finditer(line)]
    found += [(m.start(), m.group(2), m.group(1)) for m in _UNDER_IN_SKILL.finditer(line)]
    return [(skill, heading) for _start, skill, heading in sorted(found)]


def count_rules(rules_text):
    """Give (the highest rule number, problems). A problem is (line, message)."""
    expected, problems = 1, []
    for number, line in open_lines(rules_text):
        match = _RULE_LINE.match(line)
        if not match:
            continue
        found = small_number(match.group(1))
        if found is None:
            problems.append((number, "rule number is too long: " + short_number(match.group(1))))
            continue
        if found != expected:
            problems.append(
                (number, "rules are not numbered in order: expected %d, found %d" % (expected, found)))
        expected = found + 1
    return expected - 1, problems


def check_pointers(repo):
    """Job 1. Give the findings for every page of the repo."""
    return check_repo(repo)[0]


def check_repo(repo):
    """Job 1. Give (the findings for every page of the repo, the number of pages)."""
    repo = os.path.abspath(repo)
    findings, listings, heading_cache = [], {}, {}

    rule_count = None
    state, kind = locate(repo, RULES_PAGE, listings)
    if state in NOT_READ:
        findings.append(Finding("FAIL", RULES_PAGE, 1, "cannot read the rules page: " + NOT_READ[state]))
    elif state == "found" and kind == "file":
        text, reason = try_read(os.path.join(repo, RULES_PAGE))
        if text is None:
            findings.append(Finding("FAIL", RULES_PAGE, 1, "cannot read the rules page: " + reason))
        else:
            rule_count, problems = count_rules(text)
            for line, message in problems:
                findings.append(Finding("FAIL", RULES_PAGE, line, message))
    else:
        findings.append(Finding("FAIL", RULES_PAGE, 1, "cannot read the rules page: file not found"))

    def names_in(target):
        """The headings of a page that locate has found, or None if it cannot be read, as a folder cannot."""
        if target not in heading_cache:
            text = try_read(os.path.join(repo, *target.split("/")))[0]
            heading_cache[target] = None if text is None else headings_of(text)
        return heading_cache[target]

    # A skipped name is a failure where it matters: when it would be a page,
    # and when a page names a path that goes through it. The rest, such as
    # the links a package tool keeps in its own folder, are not followed
    # either, and are counted in one warning line.
    pages, skipped = scan_repo(repo, listings)
    named = {RULES_PAGE}
    for rel, kind in skipped:
        if rel.lower().endswith(".md") and rel != RULES_PAGE:
            findings.append(Finding("FAIL", rel, 1, NOT_READ[kind]))
            named.add(rel)

    for page in pages:
        text, reason = try_read(os.path.join(repo, *page.split("/")))
        if text is None:
            if page != RULES_PAGE:
                findings.append(Finding("FAIL", page, 1, "cannot read the page: " + reason))
            continue
        kept, left_open = scan_fences(text)
        if left_open:
            findings.append(Finding("FAIL", page, left_open, "fence opened here is never closed"))
        for number, line in kept:
            for end, path, kind in pointers_on(line):
                if is_allowed(page, path):
                    continue
                state, target = resolve(repo, page, path, kind, listings)
                if state == "outside":
                    findings.append(Finding("FAIL", page, number, "path points outside the repo: " + path))
                    continue
                if state in THROUGH:
                    named.add(target)
                    findings.append(Finding(
                        "FAIL", page, number, "path %s: %s (%s)" % (THROUGH[state], path, target)))
                    continue
                if state == "missing":
                    findings.append(Finding("FAIL", page, number, "path not found: " + path))
                    continue
                quoted = _QUOTED_NEXT.match(line, end)
                if not quoted or not target.lower().endswith(".md"):
                    continue
                names = names_in(target)
                if names is None:  # a folder, or a page that cannot be read and says so itself
                    continue
                if plain(quoted.group(1)) not in names:
                    findings.append(Finding(
                        "WARN", page, number,
                        'heading not found in %s: "%s"' % (target, quoted.group(1))))
            for skill, heading in headings_named_in_words(line):
                target = "skills/%s/SKILL.md" % skill
                state, kind = locate(repo, target, listings)
                if state in THROUGH:
                    named.add(kind)  # for this state, locate gives the part that was not followed
                    findings.append(Finding(
                        "FAIL", page, number,
                        'skill page %s: %s, named as "the %s skill"' % (THROUGH[state], target, skill)))
                elif state != "found" or kind != "file":
                    findings.append(Finding(
                        "FAIL", page, number,
                        'skill page not found: %s, named as "the %s skill"' % (target, skill)))
                elif names_in(target) is None:
                    findings.append(Finding(
                        "FAIL", page, number,
                        'skill page cannot be read: %s, named as "the %s skill"' % (target, skill)))
                elif plain(heading) not in names_in(target):
                    findings.append(Finding(
                        "FAIL", page, number, 'heading not found in %s: "%s"' % (target, heading)))
            if rule_count is None:
                continue
            for mention in _RULE_WORD.finditer(line):
                for digits in re.findall(r"\d+", mention.group(1)):
                    value = small_number(digits)
                    if value is None or not 1 <= value <= rule_count:
                        findings.append(Finding(
                            "FAIL", page, number,
                            "rule %s does not exist: %s has rules 1 to %d"
                            % (short_number(digits), RULES_PAGE, rule_count)))

    rest = [rel for rel, _kind in skipped if rel not in named]
    if rest:
        shown = ", ".join(rest[:MOST_SKIPPED_SHOWN])
        if len(rest) > MOST_SKIPPED_SHOWN:
            shown += " and %d more" % (len(rest) - MOST_SKIPPED_SHOWN)
        findings.append(Finding(
            "WARN", ".", 1,
            "%s skipped, not followed and not read, a link or a name that does not open as itself: %s"
            % (count_word(len(rest), "name"), shown)))

    return sorted(findings, key=lambda finding: (finding.file, finding.line)), len(pages)


# ---------------------------------------------------------------- job 2

def required_headings(skill_text):
    """The headings a turn-in must have, read from the turn-in skill page.

    They are the numbered bold names under "The format". If that list is not
    there, or its numbers do not run 1, 2, 3 and so on, the answer is an
    empty list and the caller reports it.
    """
    names, inside = [], False
    for _number, line in open_lines(skill_text):
        heading = heading_of(line)
        if heading:
            if inside and len(heading[0]) <= 2:
                break
            if plain(heading[1]) == plain(FORMAT_SECTION):
                inside = True
            continue
        item = _FORMAT_ITEM.match(line) if inside else None
        if item:
            if small_number(item.group(1)) != len(names) + 1:
                return []
            names.append(item.group(2).strip().rstrip(".").strip())
    return names


def check_turn_in_text(label, text, required):
    """Job 2. Give the findings for one turn-in, given its text."""
    wanted = {plain(name): index for index, name in enumerate(required)}

    def named(index):
        return '%d. "%s"' % (index + 1, required[index])

    lines = text.splitlines()
    kept, left_open = scan_fences(text)
    headings = []  # (line number, level, index into required or None)
    longer = {}    # index -> (line, text) of a heading that starts with the name and goes on
    for number, line in kept:
        match = heading_of(line)
        if not match:
            continue
        name = plain(match[1])
        headings.append((number, len(match[0]), wanted.get(name)))
        if name not in wanted:
            starts = [w for w in wanted if name.startswith(w) and not name[len(w)].isalnum()]
            if starts:
                longer.setdefault(wanted[max(starts, key=len)], (number, match[1]))

    findings, first, highest = [], {}, None
    if left_open:
        findings.append(Finding("FAIL", label, left_open, "fence opened here is never closed"))
    for position, (number, level, index) in enumerate(headings):
        if index is None:
            continue
        if index in first:
            findings.append(Finding("FAIL", label, number, "heading appears twice: " + named(index)))
            continue
        first[index] = number
        if highest is not None and index < highest:
            findings.append(Finding(
                "FAIL", label, number,
                "heading out of order: %s comes after %s" % (named(index), named(highest))))
        else:
            highest = index
        end = len(lines)
        for later_number, later_level, _index in headings[position + 1:]:
            if later_level <= level:
                end = later_number - 1
                break
        body = lines[number:end]
        # A sub-heading alone is not text: the section needs a line of its own or under one.
        if not any(part.strip() and not _RULER.match(part) and not is_heading(part) for part in body):
            findings.append(Finding("FAIL", label, number, "section is empty: " + named(index)))

    for index in range(len(required)):
        if index in first:
            continue
        if index in longer:
            number, written = longer[index]
            findings.append(Finding(
                "FAIL", label, number,
                'heading has extra words: %s is written as "%s"' % (named(index), written)))
        else:
            findings.append(Finding("FAIL", label, 1, "heading missing: " + named(index)))
    return sorted(findings, key=lambda finding: finding.line)


def check_turn_in(repo, path, label):
    """Job 2 on a file. Give (findings, whether the turn-in was checked)."""
    state, kind = locate(repo, TURN_IN_SKILL, {})
    if state in NOT_READ:
        return [Finding("FAIL", TURN_IN_SKILL, 1, "cannot read the required headings: " + NOT_READ[state])], False
    if state != "found" or kind != "file":
        return [Finding("FAIL", TURN_IN_SKILL, 1, "cannot read the required headings: file not found")], False
    skill_text, reason = try_read(os.path.join(repo, *TURN_IN_SKILL.split("/")))
    if skill_text is None:
        return [Finding("FAIL", TURN_IN_SKILL, 1, "cannot read the required headings: " + reason)], False
    required = required_headings(skill_text)
    if not required:
        return [Finding(
            "FAIL", TURN_IN_SKILL, 1,
            'cannot read the required headings: no numbered list of bold names under "%s"' % FORMAT_SECTION)], False
    text, reason = try_read(path)
    if text is None:
        return [Finding("FAIL", label, 1, "cannot read the turn-in: %s" % reason)], False
    return check_turn_in_text(label, text, required), True


# ---------------------------------------------------------------- the run

def count_word(count, word):
    return "%d %s%s" % (count, word, "" if count == 1 else "s")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check the pointers between the pages of this repo, or the headings of one turn-in.")
    parser.add_argument(
        "--repo", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        help="the repo to check (default: the repo this script is in)")
    parser.add_argument(
        "--turn-in", metavar="FILE",
        help="check only this turn-in file against the turn-in skill of the repo")
    args = parser.parse_args(argv)
    repo = os.path.abspath(args.repo)
    if WINDOWS and OLD_PYTHON:
        print("FAIL .:1: on Windows this check needs Python 3.8 or later")
        return 1

    findings, pages, turn_ins = [], 0, 0
    if args.turn_in:
        found, checked = check_turn_in(repo, args.turn_in, args.turn_in.replace(os.sep, "/"))
        findings += found
        turn_ins += checked
    else:
        found, pages = check_repo(repo)
        findings += found
        if locate(repo, TURN_IN_EXAMPLE, {}) == ("found", "file"):
            example = os.path.join(repo, *TURN_IN_EXAMPLE.split("/"))
            found, checked = check_turn_in(repo, example, TURN_IN_EXAMPLE)
            findings += found
            turn_ins += checked

    for finding in findings:
        print(finding.line_text())
    failures = sum(1 for finding in findings if finding.level == "FAIL")
    warnings = len(findings) - failures
    print("%s, %s (%s, %s checked)" % (
        count_word(failures, "failure"), count_word(warnings, "warning"),
        count_word(pages, "page"), count_word(turn_ins, "turn-in")))
    return 1 if failures else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
