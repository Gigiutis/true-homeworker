#!/usr/bin/env python3
"""Flag the things True Homeworker never ships: em dashes, bullet lists, bold, AI stock phrases,
repeated sentence starts, and Question:/Answer: labels.

usage: style_lint.py file.txt [--allow-lists] [--allow-bold]     (use '-' for stdin)
Exit code 1 when anything is flagged.
"""
import re, sys

PHRASES = ["in summary", "in conclusion", "i hope this helps", "hope this helps", "certainly!", "delve", "tapestry",
           "it is important to note", "it's important to note", "moreover", "furthermore", "additionally",
           "pivotal", "multifaceted", "plays a crucial role", "in today's world", "stands as a testament",
           "let me know if", "feel free to"]


def lint(text, allow_lists=False, allow_bold=False):
    out = []
    for n, line in enumerate(text.split("\n"), 1):
        low = line.lower()
        if "\u2014" in line:
            out.append((n, "em dash: use a comma, colon or period"))
        if not allow_lists and re.match(r"\s*([-*\u2022\u25cf])\s+\S", line):
            out.append((n, "bullet list item: use a paragraph or a numbered item"))
        if not allow_bold and re.search(r"\*\*[^*]+\*\*|__[^_]+__", line):
            out.append((n, "bold markup: only fill-in-the-blank answers may be bold (use --allow-bold)"))
        for ph in PHRASES:
            if re.search(r"(?<![a-z])" + re.escape(ph), low):
                out.append((n, f"AI stock phrase: {ph!r}"))
        if re.match(r"\s*(question|answer|pregunta|respuesta)\s*:", low):
            out.append((n, "Question:/Answer: label: write the question line, blank line, then the answer"))
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", text)) if s.strip()]
    starts = [re.sub(r"\W", "", s.split(" ")[0].lower()) for s in sents]
    for i in range(len(starts) - 2):
        if starts[i] and starts[i] == starts[i + 1] == starts[i + 2]:
            out.append((0, f"three sentences in a row start with {starts[i]!r}: {sents[i][:40]}..."))
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    text = sys.stdin.read() if args[0] == "-" else open(args[0], encoding="utf-8").read()
    res = lint(text, "--allow-lists" in sys.argv, "--allow-bold" in sys.argv)
    for n, msg in res:
        print(f"line {n}: {msg}" if n else f"text: {msg}")
    print("clean" if not res else f"{len(res)} issue(s)")
    sys.exit(1 if res else 0)
