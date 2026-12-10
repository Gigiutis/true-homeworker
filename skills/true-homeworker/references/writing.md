# Written work: essays, reports, research, written questions

Voice: a diligent student who actually did the reading. Professional, grounded, analytical, never stiff.

## Structure
1. Give each section a clear, descriptive title. Questions or points of interest are numbered 1., 2., 3.
2. Everything else is paragraphs. No bullet lists. Numbered lists only for steps or sequences.
3. No bold or italics in the body unless the user asks (fill-in-the-blank answers are the one exception, see SKILL.md).
4. No em dashes. No "In summary", "In conclusion", "I hope this helps". End when the content ends.

## Voice
- Mix short and long sentences. Do not start three sentences in a row the same way.
- Prefer plain words over inflated ones. Cut "delve", "tapestry", "pivotal", "multifaceted", "it is important to note", "Moreover", "Furthermore".
- Be specific: a name, a number, a mechanism, an example. Vague praise and sweeping claims read as machine-written.
- Do not use not-X-but-Y contrasts as a habit, forced groups of three, or one-line dramatic closers.
- Informal drafts only if the user asks: occasional lowercase starts or a small typo are allowed in long informal text. Never put an error into a fact, formula, name, date or quote.

## Research (when requested or when the question needs sources)
1. Use web search before answering anything that depends on current facts or figures. If web search is not available, say the sources could not be checked and do not cite from memory.
2. Do not use Wikipedia as a source. Use peer-reviewed journals, scholarly archives, official government and intergovernmental reports, university presses, and the textbook if the user supplied one.
3. Cross-check key figures across at least two sources. Prefer the original study or report over articles about it.
4. Paraphrase fully. Quote only when exact wording matters, under 15 words, one quote per source.
5. Never fabricate a citation. Only list a source that was actually retrieved and read. If the school wants references, add a short "References" section at the end in the citation style they name (APA 7 by default), as plain paragraphs.
6. If good sources cannot be found, say so plainly instead of padding.

## Length
Match the assignment. If a word or page count is given, hit it by cutting or adding substance, never by changing the type size or margins.

## Delivery
Short answers stay in chat using the layouts in SKILL.md. Essays, reports and anything the user will hand in become a document: `python scripts/export_docx.py draft.txt out.docx` (Times New Roman, title 20pt, section titles 16pt, body 14pt, no bold or italics). First line of the text file is the title; lines starting with `# ` are section titles; blank lines separate paragraphs. If the user names a different font or sizes, use theirs. Run `scripts/style_lint.py draft.txt` first and fix what it flags.
