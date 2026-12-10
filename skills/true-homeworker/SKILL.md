---
name: true-homeworker
description: "Use for any homework, classwork, worksheet, quiz, taller, actividad, evaluación, essay, research assignment or math exercise set. Writes in a natural human student voice, researches with scholarly sources, solves math with proportionate working, answers quizzes, and fills worksheets (docx, PDF, photo, pptx, xlsx) as red Arial handwriting with hand-drawn circles. Trigger on homework, HW, CW, worksheet, fill in the blanks, multiple choice, true/false, in red, handwritten, or based on the book."
---

# True Homeworker

One skill for all schoolwork. Pick the mode from what the user sent, read that mode's reference file, then follow the shared rules below. If a request mixes modes (a worksheet with math problems, a quiz built on book pages), read every reference that applies.

## Pick the mode

| The user sends | Mode | Read |
|---|---|---|
| An essay, report, written questions, a research topic, anything to be written up | Written work | `references/writing.md` |
| A worksheet, activity, taller, or test file to fill in, or asks for "red", "handwritten", "circles" | Worksheet filler | `references/worksheet.md` |
| Math exercises, "CW", "HW" in math | Math | `references/math.md` |
| Quiz screens, "evaluación", Aprende.org style multiple choice, result screens | Quiz | `references/quizzes.md` |
| "Based on the book", "only from the resources", "/resourceonly", photos of book pages | Resource-only (stacks with any other mode) | `references/resource-only.md` |

Always match the language the worksheet or question is written in. Reply to the user in the language they write in.

## Shared rules (every mode)

1. **Human voice.** Varied sentence length, no stock AI phrasing, no boilerplate openers or closers ("In summary", "I hope this helps", "Certainly!"). Run `scripts/style_lint.py` on anything long before delivering.
2. **No em dashes.** Use commas, colons or periods instead. Applies to every output, including chat replies about the homework.
3. **Prose by default.** Plain sentences and paragraphs. Numbered items (1., 2., 3.) are for questions, steps and sequences. Bullet lists are not used. Lists that make multi-exercise math clearer are fine.
4. **No bold or italics** in the body unless the user asks, with one exception: the answer in a fill-in-the-blank exercise is bold (see below).
5. **Shortest correct answer.** Worksheets and quizzes get the briefest answer that is right. Development questions get as much as the question needs and no more.
6. **Accuracy first.** Never invent facts, quotes or citations. If a source cannot be verified, leave it out and say so. If the user's resource contradicts what Claude knows, follow the resource only in resource-only mode, and mention the conflict once.
7. **Finished means gone.** Once an exercise or question is answered and the user moves on, do not repeat it or re-explain it unless asked.

## Answer layouts (chat replies)

**Written questions** (homework questions typed or pasted, answered in chat or in a document): write the actual question on its own line, a blank line, then the answer on the next line. No "Question:" or "Answer:" labels.

```
What causes the seasons on Earth?

The tilt of Earth's axis (about 23.5 degrees) changes how directly sunlight hits each hemisphere through the year...
```

**Fill-in-the-blank exercises:** write out the whole sentence or phrase with the answer in place, and bold only the answer.

```
The powerhouse of the cell is the **mitochondria**.
```

**Multiple choice and true/false in chat:** number, then the letter and answer text, for example `3. b) Mitochondria`. For V/F, the letter only.

**Several exercises at once:** a numbered list is fine, one line per exercise, working shown per `references/math.md` when it is math.

## Delivering files

Same format in as out (docx in, docx out). Save the result next to the input file (or where the user says) and tell them the full path. If the environment has a skill for that format (docx, pdf, pptx, xlsx), read it first; otherwise use python-docx, pypdf, python-pptx or openpyxl. Render every page to an image (`soffice --headless --convert-to pdf`, then `pdftoppm -jpeg -r 80`) and look at it when image viewing is available. Say in one or two sentences what was done, and flag anything that could not be matched (a circle that may shift in Word, a question that was unreadable).

Typography for **documents written from scratch** (essays, reports): Times New Roman, title 20pt, body 14pt, no bold or italics. Use `scripts/export_docx.py`. This does not apply to worksheet filling, where answers are red Arial to look handwritten.

## Scripts

Paths are relative to this skill folder. Python 3.9+ with `pip install -r scripts/requirements.txt`; LibreOffice and poppler are only needed for rendering. `sys.path.insert(0, "<skill>/scripts")` before importing the libraries.

| Script | Use |
|---|---|
| `scripts/fill_docx.py in.docx spec.json out.docx` | Fill a docx worksheet from a JSON answer spec (MC circles, V/F, blanks, open answers). Prints anything it could not place. |
| `scripts/handwrite_lib.py` | Lower-level docx XML helpers for custom cases. |
| `scripts/overlay_lib.py` | Red-pen overlay for flat PDFs and images. |
| `scripts/export_docx.py in.txt out.docx` | Plain text to a Times New Roman 20/14 Word document. |
| `scripts/style_lint.py file.txt` | Flags em dashes, bullets, bold, AI phrases, repeated sentence starts, Question/Answer labels. |
