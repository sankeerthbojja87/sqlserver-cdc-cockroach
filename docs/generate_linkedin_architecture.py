from PIL import Image, ImageDraw, ImageFont


W, H = 1600, 900
OUT = "docs/linkedin-architecture.png"
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(draw, xy, value, size, fill="#0f172a", bold=False, anchor=None):
    draw.text(xy, value, font=font(size, bold), fill=fill, anchor=anchor)


def arrow(draw, start, end, fill="#334155"):
    draw.line([start, end], fill=fill, width=5)
    x, y = end
    draw.polygon([(x, y), (x - 18, y - 11), (x - 18, y + 11)], fill=fill)


def badge(draw, x, y, label, fill):
    pad_x = 18
    f = font(17, True)
    tw = draw.textlength(label, font=f)
    rounded(draw, (x, y, x + tw + pad_x * 2, y + 36), 18, fill)
    draw.text((x + pad_x, y + 9), label, font=f, fill="#0f172a")
    return x + tw + pad_x * 2 + 14


def db_icon(draw, cx, cy, color, label):
    draw.ellipse((cx - 42, cy - 24, cx + 42, cy + 24), fill=color, outline="#ffffff", width=3)
    draw.rectangle((cx - 42, cy - 5, cx + 42, cy + 52), fill=color)
    draw.ellipse((cx - 42, cy + 28, cx + 42, cy + 76), fill=color, outline="#ffffff", width=3)
    draw.arc((cx - 42, cy - 24, cx + 42, cy + 24), 0, 180, fill="#ffffff", width=3)
    text(draw, (cx, cy + 28), label, 21, "#ffffff", True, "mm")


def cdc_icon(draw, cx, cy):
    draw.ellipse((cx - 42, cy - 42, cx + 42, cy + 42), outline="#0f766e", width=7)
    draw.arc((cx - 28, cy - 28, cx + 28, cy + 28), 30, 300, fill="#2563eb", width=6)
    draw.polygon([(cx + 28, cy - 12), (cx + 51, cy - 4), (cx + 33, cy + 12)], fill="#2563eb")
    draw.line((cx + 30, cy + 30, cx + 60, cy + 60), fill="#0f766e", width=8)
    rounded(draw, (cx - 30, cy + 4, cx + 30, cy + 22), 9, "#dcfce7")
    text(draw, (cx, cy + 13), "CDC", 16, "#064e3b", True, "mm")


def debezium_icon(draw, cx, cy):
    rounded(draw, (cx - 54, cy - 40, cx + 54, cy + 40), 18, "#0f766e")
    rounded(draw, (cx - 38, cy - 25, cx + 38, cy - 3), 11, "#ccfbf1")
    rounded(draw, (cx - 38, cy + 4, cx + 38, cy + 26), 11, "#ccfbf1")
    for x in [-18, 0, 18]:
        draw.line((cx + x, cy - 3, cx + x, cy + 4), fill="#ffffff", width=4)
    text(draw, (cx, cy + 51), "Debezium", 17, "#e6fffb", True, "mm")


def stream_icon(draw, cx, cy):
    for i, (dx, dy) in enumerate([(-42, -22), (0, 0), (-42, 24), (43, -22), (43, 24)]):
        fill = ["#14b8a6", "#0891b2", "#22c55e", "#38bdf8", "#818cf8"][i]
        draw.ellipse((cx + dx - 16, cy + dy - 16, cx + dx + 16, cy + dy + 16), fill=fill)
    for a, b in [((-26, -22), (-16, -3)), ((-26, 24), (-16, 5)), ((16, -3), (27, -18)), ((16, 5), (27, 20))]:
        draw.line((cx + a[0], cy + a[1], cx + b[0], cy + b[1]), fill="#334155", width=4)
    text(draw, (cx, cy + 54), "Kafka stream", 16, "#0f172a", True, "mm")


def python_icon(draw, cx, cy):
    rounded(draw, (cx - 45, cy - 34, cx + 12, cy + 8), 16, "#2563eb")
    rounded(draw, (cx - 12, cy - 8, cx + 45, cy + 34), 16, "#facc15")
    draw.ellipse((cx - 25, cy - 22, cx - 17, cy - 14), fill="#ffffff")
    draw.ellipse((cx + 17, cy + 14, cx + 25, cy + 22), fill="#0f172a")
    text(draw, (cx, cy + 56), "Python", 16, "#0f172a", True, "mm")


def distributed_icon(draw, cx, cy):
    nodes = [(cx, cy - 38), (cx - 48, cy + 22), (cx + 48, cy + 22)]
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            draw.line((nodes[i][0], nodes[i][1], nodes[j][0], nodes[j][1]), fill="#bfdbfe", width=5)
    for x, y in nodes:
        draw.ellipse((x - 25, y - 25, x + 25, y + 25), fill="#ffffff", outline="#93c5fd", width=4)
        draw.ellipse((x - 10, y - 10, x + 10, y + 10), fill="#2563eb")


def card(draw, x1, y1, x2, y2, color, title, lines, dark, icon_fn):
    rounded(draw, (x1 + 8, y1 + 10, x2 + 8, y2 + 10), 22, "#dbe3ef")
    rounded(draw, (x1, y1, x2, y2), 22, color, "#cbd5e1" if not dark else None, 2)
    title_color = "#ffffff" if dark else "#1e293b"
    sub_color = "#eaf7ff" if dark else "#475569"
    icon_fn(draw, x1 + 58, y1 + 72)
    text(draw, (x1 + 104, y1 + 42), title, 19, title_color, True)
    for i, line in enumerate(lines):
        text(draw, (x1 + 104, y1 + 76 + i * 27), line, 16, sub_color)


img = Image.new("RGB", (W, H), "#f8fbff")
draw = ImageDraw.Draw(img)

# Background.
draw.rectangle((0, 0, W, H), fill="#f8fbff")
draw.ellipse((1260, -100, 1750, 390), fill="#dbeafe")
draw.ellipse((-160, 650, 330, 1140), fill="#ccfbf1")
draw.ellipse((1030, 710, 1510, 1070), fill="#e0f2fe")

text(draw, (80, 78), "CDC Modernization: SQL Workload to Distributed SQL", 45, bold=True)
text(draw, (82, 122), "A hands-on data movement pattern for consistency, resilience, lower RTO/RPO, and cloud-native scale.", 22, "#475569")

rounded(draw, (78, 166, 1523, 736), 28, "#ffffff", "#e2e8f0", 2)

sections = [("SOURCE", 115), ("CAPTURE", 394), ("STREAM", 676), ("APPLY + VALIDATE", 956), ("TARGET", 1260)]
for label, x in sections:
    text(draw, (x, 218), label, 17, "#64748b", True)

cards = [
    (110, 255, 356, 424, "#1f4f7a", "SQL Source", ["Committed", "transactions", "legacy source"], True, lambda d, x, y: db_icon(d, x, y - 28, "#2e6f95", "SQL")),
    (394, 255, 640, 424, "#ffffff", "CDC Log", ["snapshot", "insert / update", "delete events"], False, cdc_icon),
    (678, 255, 924, 424, "#0f766e", "Debezium", ["log-based CDC", "connector", "change stream"], True, debezium_icon),
    (962, 255, 1208, 424, "#ffffff", "Mirror App", ["Python consumer", "upsert/delete", "validation"], False, python_icon),
    (1246, 255, 1492, 424, "#2563eb", "CockroachDB", ["distributed SQL", "horizontal scale", "resilient target"], True, distributed_icon),
]
for args in cards:
    card(draw, *args)

for s, e in [((362, 339), (383, 339)), ((646, 339), (667, 339)), ((930, 339), (951, 339)), ((1214, 339), (1235, 339))]:
    arrow(draw, s, e)

rounded(draw, (144, 476, 1459, 574), 20, "#f8fafc", "#dbe3ef", 2)
text(draw, (178, 512), "Reliability SLOs this route is designed to support", 20, "#1e293b", True)
x = 178
for label, color in [
    ("Lower RPO", "#e0f2fe"),
    ("Lower RTO", "#dcfce7"),
    ("Fresh replication", "#ede9fe"),
    ("Consistency checks", "#fef3c7"),
    ("Horizontal scale", "#ccfbf1"),
    ("Safer cutover path", "#dbeafe"),
]:
    x = badge(draw, x, 532, label, color)

bottom_cards = [
    (144, "Validated Workload", "Snapshot, DML, 5/5/5 batch, 10k inserts"),
    (598, "Operational Proof", "Source-to-target row counts and consistency checks"),
    (1052, "Modernization Outcome", "Traditional SQL workload to cloud-native data platform"),
]
for x, title, sub in bottom_cards:
    rounded(draw, (x, 620, x + 404, 704), 18, "#ffffff", "#cbd5e1", 2)
    text(draw, (x + 30, 648), title, 20, "#1e293b", True)
    text(draw, (x + 30, 681), sub, 15, "#475569")

text(draw, (82, 800), "Repo: github.com/sankeerthbojja87/sqlserver-cdc-cockroach", 15, "#64748b")
text(draw, (82, 828), "SQL workload -> CDC -> Debezium -> Redpanda/Kafka -> Python consumer -> CockroachDB", 16, "#0f172a")
text(draw, (1262, 828), "Built and validated locally with Docker Compose", 15, "#64748b")

img.save(OUT, quality=95)
print(OUT)
