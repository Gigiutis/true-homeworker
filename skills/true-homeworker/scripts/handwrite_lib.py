"""Helpers to fake red-pen handwriting in WordprocessingML (word/document.xml strings).

Higher level: split_paragraphs(), find_questions(), circle_option(), fill_blank(), fill_tf(),
write_open_answer(), ensure_namespaces(). Lower level: run(), wobble(), answer_paragraph(), hand_circle_run().
Use random.seed(n) first for reproducible output.
"""
import math, random, re

RED = "E00000"
_esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
_unesc = lambda t: t.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&apos;", "'").replace("&amp;", "&")
PARA_RE = re.compile(r"<w:p[ >].*?</w:p>", re.S)


def rpr(underline=False, pos=None, sz=None):
    pos = random.randint(-2, 2) if pos is None else pos
    sz = sz or random.choice([21, 22, 22, 23])
    u = '<w:u w:val="single"/>' if underline else ""
    return ('<w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>'
            f'<w:color w:val="{RED}"/><w:position w:val="{pos}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>{u}</w:rPr>')


def run(text, underline=False, pos=None, sz=None):
    return f'<w:r>{rpr(underline, pos, sz)}<w:t xml:space="preserve">{_esc(text)}</w:t></w:r>'


def wobble(text, lo=3, hi=5):
    """Answer text as runs of 3-5 words with jittered baselines."""
    w, out, i = text.split(" "), [], 0
    while i < len(w):
        n = random.randint(lo, hi)
        out.append(run(" ".join(w[i:i + n]) + (" " if i + n < len(w) else "")))
        i += n
    return "".join(out)


def answer_paragraph(text, base_indent=432):
    ind = base_indent + random.randint(0, 170)
    return f'<w:p><w:pPr><w:spacing w:after="60"/><w:ind w:left="{ind}"/></w:pPr>{wobble(text)}</w:p>'


def para_text(p_xml):
    return _unesc("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p_xml)))


def ensure_namespaces(xml):
    """Declare wp, wps, a on the root element if missing (python-docx files often lack wps)."""
    need = {"wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
            "wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
            "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    m = re.search(r"<w:document\b[^>]*>", xml)
    root = m.group(0)
    add = "".join(f' xmlns:{k}="{v}"' for k, v in need.items() if f"xmlns:{k}=" not in root)
    return xml[:m.start()] + root[:-1] + add + ">" + xml[m.end():] if add else xml


def split_paragraphs(xml):
    """[(start, end)] spans of every <w:p> in the document."""
    return [(m.start(), m.end()) for m in PARA_RE.finditer(xml)]


def find_questions(xml, pattern=r"^\s*(\d{1,3})\s*[.)\-:]"):
    """Group paragraphs into question blocks by a leading question number.
    Returns {qnum: [(start, end), ...]} (first span is the question line). Paragraphs before question 1 are ignored."""
    rx, blocks, cur = re.compile(pattern), {}, None
    for s, e in split_paragraphs(xml):
        m = rx.match(para_text(xml[s:e]))
        if m:
            cur = int(m.group(1))
            blocks.setdefault(cur, [])
        if cur is not None:
            blocks[cur].append((s, e))
    return blocks


def _run_regex(token):
    return re.compile(r'<w:r\b[^>]*>(?P<rp><w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?<w:t(?: [^>]*)?>(?P<pre>[^<]*?)'
                      + token + r'(?P<post>[^<]*)</w:t></w:r>', re.S)


def replace_in_run(p_xml, token, build):
    """Split the first run whose text matches `token` into pre / red middle / post.
    build(match, mk) -> xml for the middle, where mk(text) makes a run in the original formatting.
    Returns the new paragraph xml, or None if nothing matched."""
    rx = _run_regex(token)
    m = rx.search(p_xml)
    if not m:
        return None
    rp = m.group("rp") or ""
    mk = lambda t: f'<w:r>{rp}<w:t xml:space="preserve">{_esc(_unesc(t))}</w:t></w:r>' if t else ""
    mid = build(m, mk)
    new = mk(m.group("pre")) + mid + mk(m.group("post"))
    return p_xml[:m.start()] + new + p_xml[m.end():]


def fill_blank(p_xml, answer):
    """Red underlined answer in place of the first underscore blank; extra underscore-only runs are dropped."""
    pad = lambda: " " * random.randint(1, 3)
    out = replace_in_run(p_xml, r"_{3,}", lambda m, mk: run(pad() + answer + pad(), underline=True))
    if out is None:
        return None
    # underscores split over several runs: remove leftover runs that are only underscores
    return re.sub(r'<w:r\b[^>]*>(?:<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?<w:t(?: [^>]*)?>\s*_+\s*</w:t></w:r>', "", out, flags=re.S)


def fill_tf(p_xml, letter):
    """Put a red letter inside the first empty ( ) or [ ]; falls back to the first underscore blank."""
    out = replace_in_run(p_xml, r"(?P<o>[(\[])\s*(?P<c>[)\]])",
                         lambda m, mk: mk(m.group("o")) + run(" " * random.randint(1, 2) + letter + " ") + mk(m.group("c")))
    return out if out is not None else fill_blank(p_xml, letter)


def hand_circle_run(shape_id):
    """Floating hand-drawn loop (overshoots, rotated, jittered). Insert right after the option paragraph's </w:pPr>."""
    cx, cy = 500, 350
    rx, ry = random.uniform(430, 480), random.uniform(290, 330)
    a0 = random.uniform(0, 2 * math.pi)
    sweep = 2 * math.pi * random.uniform(1.07, 1.16)
    N, pts = 9, []
    for k in range(N + 1):
        t = a0 + sweep * k / N
        jr = random.uniform(.93, 1.07) + 0.05 * k / N * random.choice([-1, 1])
        pts.append((cx + rx * jr * math.cos(t) + random.uniform(-12, 12),
                    cy + ry * jr * math.sin(t) + random.uniform(-12, 12)))
    path = '<a:moveTo><a:pt x="%d" y="%d"/></a:moveTo>' % pts[0]
    for k in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(k - 1, 0)], pts[k], pts[k + 1], pts[min(k + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        path += '<a:cubicBezTo><a:pt x="%d" y="%d"/><a:pt x="%d" y="%d"/><a:pt x="%d" y="%d"/></a:cubicBezTo>' % (c1 + c2 + p2)
    W, H = random.randint(195000, 220000), random.randint(250000, 275000)
    ox, oy, rot = random.randint(-50000, -25000), random.randint(-55000, -20000), random.randint(-6, 6) * 60000
    return (
        f'<w:r><w:drawing><wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="{251659000 + shape_id}" '
        'behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1"><wp:simplePos x="0" y="0"/>'
        f'<wp:positionH relativeFrom="character"><wp:posOffset>{ox}</wp:posOffset></wp:positionH>'
        f'<wp:positionV relativeFrom="line"><wp:posOffset>{oy}</wp:posOffset></wp:positionV>'
        f'<wp:extent cx="{W}" cy="{H}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/>'
        f'<wp:docPr id="{900 + shape_id}" name="Circulo{shape_id}"/><wp:cNvGraphicFramePr/>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"><wps:wsp><wps:cNvSpPr/><wps:spPr>'
        f'<a:xfrm rot="{rot}"><a:off x="0" y="0"/><a:ext cx="{W}" cy="{H}"/></a:xfrm>'
        '<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/>'
        f'<a:pathLst><a:path w="1000" h="700" fill="none">{path}</a:path></a:pathLst></a:custGeom><a:noFill/>'
        f'<a:ln w="15875" cap="rnd"><a:solidFill><a:srgbClr val="{RED}"/></a:solidFill><a:round/></a:ln></wps:spPr><wps:bodyPr/></wps:wsp>'
        '</a:graphicData></a:graphic></wp:anchor></w:drawing></w:r>')


def circle_option(p_xml, shape_id):
    """Insert the hand-drawn circle at the start of an option paragraph."""
    m = re.search(r"</w:pPr>", p_xml)
    if m:
        i = m.end()
    else:
        i = re.match(r"<w:p\b[^>]*>", p_xml).end()
    return p_xml[:i] + hand_circle_run(shape_id) + p_xml[i:]


def is_option(p_xml, letter):
    """True if the paragraph's text starts with the option label, e.g. 'b)' / 'b.' / '(b)'."""
    t = para_text(p_xml).strip().lower()
    return bool(re.match(r"\(?" + re.escape(letter.lower()) + r"\s*[).:\-]", t))


def is_empty_answer_line(p_xml):
    t = para_text(p_xml).strip()
    return (t == "" or re.fullmatch(r"[_\-\s.]+", t) is not None) and "<w:drawing" not in p_xml


def write_open_answer(question_p_xml, text):
    """Answer paragraph to insert after the question paragraph."""
    return answer_paragraph(text)
