"""Red-pen handwriting overlay for flat PDFs / images (non-docx path).
Coordinates are PDF points, origin bottom-left. Typical use:
    pages = find_text("in.pdf", "b) Lenguaje")   # -> [(page_idx, x0, y0, x1, y1)] in PDF coords
    ov = Overlay("in.pdf"); ov.circle(page, x0, y0, x1, y1); ov.write(page, x, y, "answer", max_width=400); ov.save("out.pdf")
Images: convert to a one-page PDF first (reportlab drawImage), overlay, then pdftoppm back to PNG.
"""
import io, math, random
import pdfplumber
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

RED = (0.88, 0, 0)
FONT = "Helvetica"  # Arial-metric fallback
for p in ("/usr/share/fonts/truetype/msttcorefonts/Arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
    try:
        pdfmetrics.registerFont(TTFont("HandArial", p)); FONT = "HandArial"; break
    except Exception:
        pass


def find_text(pdf_path, needle, ignore_case=True):
    """Locate the first words of `needle` on every page. Returns [(page, x0, y0, x1, y1)] (PDF coords)."""
    hits, parts = [], needle.split()
    with pdfplumber.open(pdf_path) as pdf:
        for i, pg in enumerate(pdf.pages):
            ws = pg.extract_words()
            for j in range(len(ws) - len(parts) + 1):
                got = [w["text"] for w in ws[j:j + len(parts)]]
                if (got == parts) or (ignore_case and [g.lower() for g in got] == [q.lower() for q in parts]):
                    seg = ws[j:j + len(parts)]
                    x0, x1 = seg[0]["x0"], seg[-1]["x1"]
                    top, bot = min(w["top"] for w in seg), max(w["bottom"] for w in seg)
                    hits.append((i, x0, pg.height - bot, x1, pg.height - top))
    return hits


class Overlay:
    def __init__(self, src):
        self.src = PdfReader(src)
        self.sizes = [(float(p.mediabox.width), float(p.mediabox.height)) for p in self.src.pages]
        self.bufs = [io.BytesIO() for _ in self.sizes]
        self.cv = [canvas.Canvas(b, pagesize=s) for b, s in zip(self.bufs, self.sizes)]
        for c in self.cv:
            c.setStrokeColorRGB(*RED); c.setFillColorRGB(*RED)

    def write(self, page, x, y, text, max_width=420, size=10.5, leading=15):
        """Wobbly handwriting: 3-5 word chunks, jittered baseline/size, random line indent, wraps at max_width."""
        c, words = self.cv[page], text.split()
        cx, cy = x + random.uniform(0, 8), y
        i = 0
        while i < len(words):
            chunk = " ".join(words[i:i + random.randint(3, 5)]) + " "
            sz = size + random.uniform(-.4, .5)
            w = pdfmetrics.stringWidth(chunk, FONT, sz)
            if cx + w > x + max_width:
                cx, cy = x + random.uniform(0, 8), cy - leading
            c.setFont(FONT, sz); c.drawString(cx, cy + random.uniform(-1.2, 1.2), chunk)
            cx += w; i += len(chunk.split())

    def underline_answer(self, page, x, y, text, size=10.5):
        """Fill-in-blank: red answer sitting on the line at (x, y)."""
        c = self.cv[page]; c.setFont(FONT, size)
        c.drawString(x + random.uniform(1, 5), y + random.uniform(1, 3), text)

    def circle(self, page, x0, y0, x1, y1, pad=2.5):
        """Hand-drawn loop around a box: overshoots, uneven radius, slight tilt."""
        c = self.cv[page]
        cx, cy = (x0 + x1) / 2 + random.uniform(-1, 1), (y0 + y1) / 2 + random.uniform(-1, 1)
        rx, ry = (x1 - x0) / 2 + pad + 2, (y1 - y0) / 2 + pad
        a0, sweep, N = random.uniform(0, 6.28), 6.28 * random.uniform(1.07, 1.16), 9
        tilt = math.radians(random.uniform(-6, 6))
        pts = []
        for k in range(N + 1):
            t = a0 + sweep * k / N
            jr = random.uniform(.93, 1.07) + .05 * k / N * random.choice([-1, 1])
            px, py = rx * jr * math.cos(t), ry * jr * math.sin(t)
            pts.append((cx + px * math.cos(tilt) - py * math.sin(tilt) + random.uniform(-.6, .6),
                        cy + px * math.sin(tilt) + py * math.cos(tilt) + random.uniform(-.6, .6)))
        p = c.beginPath(); p.moveTo(*pts[0])
        for k in range(N):
            p0, p1, p2, p3 = pts[max(k - 1, 0)], pts[k], pts[k + 1], pts[min(k + 2, N)]
            p.curveTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                      p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
        c.setLineWidth(1.25); c.setLineCap(1); c.drawPath(p, stroke=1, fill=0)

    def save(self, out):
        w = PdfWriter()
        for pg, c, b in zip(self.src.pages, self.cv, self.bufs):
            c.save(); b.seek(0); pg.merge_page(PdfReader(b).pages[0]); w.add_page(pg)
        w.write(out)


def image_to_pdf(img_path, out_pdf):
    """Wrap a photo/scan in a one-page PDF at its pixel size (1px = 1pt) so Overlay can draw on it.
    Coordinates for Overlay are then image pixels with origin bottom-left. Returns (width, height)."""
    from PIL import Image
    w, h = Image.open(img_path).size
    c = canvas.Canvas(out_pdf, pagesize=(w, h))
    c.drawImage(img_path, 0, 0, width=w, height=h)
    c.save()
    return w, h
