# Worksheet filler (red-pen handwriting)

Fill a worksheet in place, same layout and same questions, so it looks like a student answered it in red pen. Works on docx, PDF, photos or scans, pptx and xlsx. Only the editing method changes by format.

## Workflow
1. **Read everything first.** docx: `pandoc -t markdown`. PDF: `pdftotext -layout` and rasterize to look at it. Image: view it. Book pages or photos: read them as images. Apply `references/resource-only.md` if the user said "based on the book" or `/resourceonly`.
2. **Decide the answers**, always in the shortest correct form: V/F letters, option letters, one word or term for blanks, 1 to 3 sentences for development questions, numbered lines for algorithms or steps. Check each true/false statement against the source wording: a statement that changes a rule from the book is False.
3. **Fill using the method for the format** (table). Touch only the answer spots. Never rebuild the document.
4. **Render and look** at every page (`soffice --headless --convert-to pdf`, then `pdftoppm -jpeg -r 80`). Fix and repeat.
5. **Deliver** in the same format as the input, saved next to the original with its full path given to the user, plus a PDF if asked (a PDF is just the rendered file). Leave name, date and signature blank unless the user supplies them.

| Input | Method |
|---|---|
| .docx | `scripts/fill_docx.py` with a JSON spec (below). If a docx skill is available, read it first and use its validator (`validate.py --original`); otherwise open the result with python-docx and render it to check. For unusual layouts use `scripts/handwrite_lib.py` directly. |
| PDF (flat) | `scripts/overlay_lib.py`: `find_text()` to locate, then `Overlay.circle()`, `.write()`, `.underline_answer()`, `.save()`. If a pdf skill is available, read it first. If the PDF has real form fields, fill those and set Arial red in the field appearance. |
| Image, photo, scan | View it for pixel positions, `image_to_pdf()` to wrap it in a one-page PDF, overlay, then `pdftoppm -png` back. Deliver PNG, plus PDF if useful. |
| .pptx, .xlsx | Read the matching skill. Put answers in shapes or cells as red Arial with small random offsets (pptx) or red Arial font (xlsx). Circles in pptx: freeform, no fill, red outline. |
| Pasted text, no file | Reply with the answers numbered, no styling, and offer to produce a file. |

## The imperfect look (all formats)
- Arial, red `E00000`, 10.5 to 11.5pt, random per chunk.
- Wobble: answers split into chunks of 3 to 5 words, each with a baseline offset of about plus or minus 1pt. Each answer line gets a random left indent from 0 to about 0.12in.
- V/F: the letter in red inside the brackets or on the line, one or two leading spaces.
- Multiple choice: circle only the correct letter, such as `b)`. A hand-drawn loop that overshoots, slightly rotated, narrow (about 0.2in). Never a perfect ellipse.
- Fill-in blanks: red answer sitting on the line (docx: underscores replaced by an underlined answer padded with 1 to 3 spaces).
- Open questions: answer on the answer lines. No empty grey lines left over (docx).

## fill_docx.py spec

```json
{
  "mc":    {"1": "b", "4": "c"},
  "tf":    {"2": "V", "5": "F"},
  "blank": {"3": ["mitochondria"], "6": ["first answer", "second answer"]},
  "open":  {"7": "Short answer in one to three sentences."}
}
```

Keys are question numbers as printed on the sheet. Questions are detected as paragraphs starting with `N.`, `N)`, `N-` or `N:`. If numbering is different, use `--pattern` to give another regex with one capture group. Add `--seed 7` for reproducible output. The script prints every item it could not place; fix those by hand with `handwrite_lib.py` and tell the user.

## Pitfalls (docx)
- Option paragraphs are not uniform XML: some have `proofErr`, runs without `rPr`, split text. Find the option paragraph by its text inside that question's block only. A global regex circles the wrong question.
- Underscore blanks: match `_{3,}` greedily so all underscores are consumed, and add `xml:space="preserve"` on any `<w:t>` that starts or ends with a space, or the validator fails.
- The root element needs `xmlns:wp`, `xmlns:wps`, `xmlns:a`. `fill_docx.py` adds them if missing.
- Re-extract the original docx fresh before each rerun so edits are never applied twice. `fill_docx.py` always reads from the original.
- Circles were verified in LibreOffice. Tell the user they may shift slightly in Word.

## Pitfalls (PDF and image)
- PDF coordinates start bottom-left. `find_text` already converts from pdfplumber's top-left.
- Circle only the bounding box of the option letter token (`b)`), widened a little, never the whole line.
- `write()` wraps at `max_width`. Place the answer below the question text and check it does not hit the next question.
