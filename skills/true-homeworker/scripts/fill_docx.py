#!/usr/bin/env python3
"""Fill a .docx worksheet in red-pen style from a JSON spec.

usage: fill_docx.py in.docx spec.json out.docx [--seed N] [--pattern REGEX]

spec: {"mc": {"1": "b"}, "tf": {"2": "V"}, "blank": {"3": ["answer", ...]}, "open": {"4": "text"}}
Reads from the original every run, so reruns never double-apply. Prints anything it could not place and exits 1 if any.
"""
import argparse, json, random, sys, zipfile, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handwrite_lib as hw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("spec"); ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--pattern", default=r"^\s*(\d{1,3})\s*[.)\-:]")
    a = ap.parse_args()
    if a.seed is not None:
        random.seed(a.seed)
    spec = json.load(open(a.spec, encoding="utf-8"))

    zin = zipfile.ZipFile(a.src)
    xml = zin.read("word/document.xml").decode("utf-8")
    xml = hw.ensure_namespaces(xml)
    blocks = hw.find_questions(xml, a.pattern)
    edits, problems, shape = {}, [], 0   # edits: (start,end) -> replacement ("" deletes)

    def spans(q):
        if int(q) not in blocks:
            problems.append(f"question {q}: not found (pattern {a.pattern!r})")
            return None
        return blocks[int(q)]

    for q, letter in spec.get("mc", {}).items():
        b = spans(q)
        if b is None: continue
        hit = next(((s, e) for s, e in b[1:] if hw.is_option(xml[s:e], letter)), None)
        if hit is None:
            problems.append(f"question {q}: option {letter!r} not found"); continue
        shape += 1
        edits[hit] = hw.circle_option(xml[hit[0]:hit[1]], shape)

    for q, letter in spec.get("tf", {}).items():
        b = spans(q)
        if b is None: continue
        for s, e in b:
            new = hw.fill_tf(xml[s:e], letter)
            if new is not None:
                edits[(s, e)] = new; break
        else:
            problems.append(f"question {q}: no ( ), [ ] or blank found for the V/F letter")

    for q, answers in spec.get("blank", {}).items():
        b = spans(q)
        if b is None: continue
        answers = [answers] if isinstance(answers, str) else list(answers)
        for ans in answers:
            for s, e in b:
                cur = edits.get((s, e), xml[s:e])
                new = hw.fill_blank(cur, ans)
                if new is not None:
                    edits[(s, e)] = new; break
            else:
                problems.append(f"question {q}: no underscore blank left for {ans!r}")

    for q, text in spec.get("open", {}).items():
        b = spans(q)
        if b is None: continue
        qs, qe = b[0]
        edits[(qs, qe)] = edits.get((qs, qe), xml[qs:qe]) + hw.answer_paragraph(text)
        for s, e in b[1:]:               # drop the empty answer lines that follow
            if hw.is_empty_answer_line(xml[s:e]):
                edits[(s, e)] = ""
            else:
                break

    out, pos = [], 0
    for (s, e) in sorted(edits):
        out.append(xml[pos:s]); out.append(edits[(s, e)]); pos = e
    out.append(xml[pos:])
    new_xml = "".join(out)

    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename.endswith("/"):
                continue
            data = new_xml.encode("utf-8") if item.filename == "word/document.xml" else zin.read(item.filename)
            zout.writestr(item, data)
    print(f"wrote {a.out}: {len(edits)} paragraph edits")
    for p in problems:
        print("NOT PLACED:", p)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
