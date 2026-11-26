# Checks

One script, `checks/check_pages.py`, with two jobs. It is Python 3 with the standard library only. It uses no network and writes nothing. It reads nothing outside the repo except a turn-in file you name, and it does not follow a symbolic link or a Windows junction in the repo. A path that a page names never reaches the disk as the page wrote it: each part is first looked up, as plain text, in the list of names of a folder of the repo. So a network path, a drive letter or a device name in a page causes no call to the file system and no call to the network.

A name that a folder does list is opened only after two more checks. The first is plain text: a name the system would open as something else is refused. On Windows that is a name that ends in a dot or a space, a device name such as NUL or CON with or without an ending, a name with a colon or another character Windows names cannot hold, and two names in one folder that differ only in upper and lower case. The second is on the disk: the name is asked about without following it, and if it is a link nothing more is asked. Only then is its real place looked up, and it must be the real place of the folder above it plus the same name.

## What it checks

**Job 1, pointers between pages.** It reads every `.md` file of the repo, outside fenced blocks.

- A file or folder named by path must exist, with the same upper and lower case. A path is a name in backticks that ends in a file ending or a slash, a markdown link, or a `src` or `href`. A name in backticks may be given from the repo root or from the page's own folder. A link is read from the page's own folder, as a browser reads it. A miss is a failure.
- A path that leads out of the repo is a failure: a relative path that climbs out, a path that starts with a slash, or a path that starts with a Windows drive letter, in a link or in backticks.
- A heading of a skill named in words must exist in that skill's page. Two forms are read, and only these two: the X skill says under "H" (with or without "says"), and under "H" in the X skill. X is looked up as the SKILL.md page in the folder of that name under skills. A missing page or a missing heading is a failure. A heading here is a `#` line, a line that is all bold or italic, a bold lead-in, or a lead-in that ends with a colon.
- A heading in quotes right after a path, within 20 characters, should exist in that page. A miss is a warning, not a failure, because a quote after a path is not always a heading.
- A rule number, as in "rule N", "rules N and M" or a range with a dash, must be a rule that `RULES.md` has. The rules must be numbered 1, 2, 3 and so on with no gap. A number of more than nine digits is a failure and is printed cut short.
- A fenced block that is opened and never closed is a failure at the line where it opened, because everything below it would go unread.
- A symbolic link, a Windows junction, or a name that fails one of the two checks above is never read, never entered and never asked where it leads. It is a failure in two cases: when its name ends in `.md`, because then it would be a page, and when a page names a path that goes through it. Any other one is skipped and counted in one warning line, which names the first five. So the links a package tool keeps in its own folder, such as a `node_modules` folder or a Python virtual environment, do not fail the run. The price is that pages behind a skipped link or folder are not checked, and the warning line is the only sign of it. The folders that are never scanned, `.git` and `notes`, are left out of all this.
- A page that cannot be read, or that is not UTF-8 text, is a failure, and the other pages are still checked.

Paths that are not meant to exist here are on a short allow list at the top of the script. Each entry has its reason and the pages that may name it: files under `notes/`, which git ignores, on every page; the review file that belongs to a repo under review, on the three pages that name it; one file of a repo under a security audit, on the security page; the reader's own always-on instruction file, on the README and the front door; and the paths of the other repo that `skills/turn-in/example.md` is about, on that page only. Every other pointer from those pages is checked.

**Job 2, a turn-in file.** It reads the required headings from the numbered list under "The format" in `skills/turn-in/SKILL.md`, each time it runs. In the turn-in, each one must be a `#` heading, with or without its number, in the same order, once, with some text under it. A sub-heading alone is not text. A missing, repeated, out-of-order or empty heading is a failure, and so is a heading with extra words after its name. If the list cannot be read from the skill page, that is a failure too.

## How to run it

From the repo root:

```
python checks/check_pages.py
python checks/check_pages.py --turn-in path/to/turn-in.md
python -B -m unittest discover -s checks/tests
```

The first line runs job 1 on the whole repo, and job 2 on `skills/turn-in/example.md`. The second runs job 2 alone on the file you name, which may be outside the repo. The third runs the tests of the script; the `-B` keeps Python from writing a cache folder into the repo. `--repo` points it at another copy of the repo.

It prints one line per finding, then one line with the count. The exit code is 0 when there is no failure and 1 when there is one. A warning does not change the exit code.

## What it does not check

- Whether a page says anything true or useful. It checks pointers and headings, not content.
- The four places where `skills/turn-in/example.md` falls short of the skill. Those are about what its sections say, and the example passes job 2 because all twelve headings are there, in order, with text.
- A heading named in words in any other form than the two above. Today's pages have two such forms: a quoted heading "in the X skill" with no "under" before it (two places), and "my X skill" followed by a comma and the quoted heading, in the sources tables (three places). The two forms are kept tight on purpose: looser ones take a turn-in's own heading for a skill's.
- A page named in words with no heading, such as "the security skill".
- A folder named with no slash at its end, a reference-style link (a label, a colon and a path on a line of its own), and a path in backticks with a `#` part after it.
- Web links. It never opens one. The part of a link after `#`.
- The two shorter forms of a turn-in, and a pull request that holds headings 1 to 9 only. Job 2 knows the full form.
- A turn-in whose headings are not `#` lines.
- Anything inside a fenced block.
- A hard link. It cannot be told from a plain file, so a page that is a hard link to a file outside the repo is read.
- Whether the turn-in file you name, or the folder you give with `--repo`, is itself a link. Both are yours to name, and both are followed.
- A link that is swapped in while the check runs. Each folder is listed once, and its files are read after that.
- Anything at all on Windows with Python older than 3.8. That Python cannot see a junction without following it, so the check prints one failure and stops.
- Other kinds of Windows link than a symbolic link and a junction, such as a link made inside WSL or a cloud placeholder file. Windows opens these itself or cannot open them, and the check does not tell them apart from plain files.
- A path of more than about 260 characters on Windows. Its real place may come back in another form, and then it is refused as a name that does not open as itself.

Nothing runs this script by itself. There is no hook and no automated check on the pull request.
