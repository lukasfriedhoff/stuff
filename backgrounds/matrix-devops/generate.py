"""Matrix digital rain with DevOps buzzwords hidden in the streams."""

import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 3840, 2160
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1999
OUT = sys.argv[1]
rng = random.Random(SEED)

LATIN_FONT = "/System/Library/Fonts/Menlo.ttc"
KANA_FONT = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"

KANA = [chr(c) for c in range(0xFF66, 0xFF9E)]  # half-width katakana
DIGITS = list("0123456789")
SYMBOLS = list(":.=*+-<>|¦\"_")

BUZZWORDS = [
    "KUBERNETES", "GITOPS", "NIXOS", "TERRAFORM", "CI/CD", "HELM",
    "ARGOCD", "FLUXCD", "OBSERVABILITY", "IaC", "SRE", "SLO", "MTTR",
    "DEVSECOPS", "SHIFT-LEFT", "CANARY", "BLUE/GREEN", "IMMUTABLE",
    "IDEMPOTENT", "YAML", "K8S", "PROMETHEUS", "GRAFANA", "DOCKER",
    "ZERO-TRUST", "SERVERLESS", "MICROSERVICES", "PLATFORM", "CLOUD-NATIVE",
    "AUTOSCALING", "ROLLBACK", "PIPELINE", "ANSIBLE", "OPENTELEMETRY",
    "CHAOS", "SIDECAR", "SERVICE-MESH", "TOIL", "ON-CALL", "POSTMORTEM",
    "DEPLOY", "kubectl", "git push", "LGTM", "SHIP IT", "99.99%",
    "RECONCILE", "DRIFT", "SOPS", "VAULT", "ISTIO", "OCI", "SBOM",
]

fonts = {}


def font(path, size):
    key = (path, size)
    if key not in fonts:
        fonts[key] = ImageFont.truetype(path, size)
    return fonts[key]


def glyph_image(ch, size, mirror):
    """Render one glyph to an L-mode tile; mirror katakana like the film."""
    path = KANA_FONT if "＀" <= ch <= "￯" else LATIN_FONT
    f = font(path, size)
    tile = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(tile)
    bbox = d.textbbox((0, 0), ch, font=f)
    gw, gh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size - gw) / 2 - bbox[0], (size - gh) / 2 - bbox[1]), ch, font=f, fill=255)
    return ImageOps.mirror(tile) if mirror else tile


def random_char():
    r = rng.random()
    if r < 0.72:
        return rng.choice(KANA)
    if r < 0.92:
        return rng.choice(DIGITS)
    return rng.choice(SYMBOLS)


front_spans = []  # x-ranges of nearer columns; words behind them would get garbled


def draw_layer(size, density, brightness, word_chance):
    """One depth layer: returns (glow-ish green mask, white head mask, word mask)."""
    body = Image.new("L", (W, H), 0)
    heads = Image.new("L", (W, H), 0)
    words = Image.new("L", (W, H), 0)
    step = int(size * 1.05)
    front_spans_next = []
    cols = W // step + 1
    rows = H // step + 2
    for c in range(cols):
        if rng.random() > density:
            continue
        x = c * step
        hidden = any(a < x + size and x < b for a, b in front_spans)
        front_spans_next.append((x, x + size))
        # a column may hold several streams stacked vertically
        y_cursor = rng.randint(-rows, rows // 2)
        while y_cursor < rows:
            length = rng.randint(8, 34)
            head = y_cursor + length  # head is the lowest glyph
            seq = [random_char() for _ in range(length)]
            word_rows = set()
            if not hidden and rng.random() < word_chance:
                word = rng.choice(BUZZWORDS)
                lo = max(1, -y_cursor + 1)
                hi = min(length - len(word) - 1, rows - 3 - y_cursor - len(word))
                if hi >= lo:
                    start = rng.randint(lo, hi)
                    seq[start - 1] = rng.choice(KANA)
                    if start + len(word) < length:
                        seq[start + len(word)] = rng.choice(KANA)
                    for i, ch in enumerate(word):
                        seq[start + i] = ch
                        word_rows.add(start + i)
            for i, ch in enumerate(seq):
                row = y_cursor + i
                if row < -1 or row > rows:
                    continue
                fade = (i + 1) / length  # 0 at tail, 1 at head
                is_head = i == length - 1
                if ch == " ":
                    continue
                mirror = "＀" <= ch <= "￯" and rng.random() < 0.5
                g = glyph_image(ch, size, mirror)
                pos = (x, row * step)
                if is_head:
                    heads.paste(255, pos, g)
                elif i in word_rows:
                    a = int(255 * min(1.0, 0.55 + 0.5 * fade) * brightness)
                    words.paste(a, pos, g)
                else:
                    flicker = rng.uniform(0.75, 1.0)
                    a = int(255 * (fade ** 1.6) * flicker * brightness)
                    body.paste(a, pos, g)
            y_cursor = head + rng.randint(4, rows)
    front_spans.extend(front_spans_next)
    return body, heads, words


def tint(mask, rgb):
    layer = Image.new("RGB", (W, H), rgb)
    black = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(layer, black, mask)


def add(a, b):
    return ImageChops.add(a, b)


canvas = Image.new("RGB", (W, H), (1, 6, 3))

layers = [
    # size, density, brightness, word chance, blur
    (30, 0.55, 0.35, 0.10, 2.2),
    (44, 0.50, 0.65, 0.22, 0.8),
    (62, 0.30, 1.00, 0.45, 0.0),
]

rendered = {}
for spec in reversed(layers):
    rendered[spec] = draw_layer(*spec[:4])

for spec in layers:
    size, density, brightness, word_chance, blur = spec
    body, heads, words = rendered[spec]
    if blur:
        body = body.filter(ImageFilter.GaussianBlur(blur))
        heads = heads.filter(ImageFilter.GaussianBlur(blur))
        words = words.filter(ImageFilter.GaussianBlur(blur))
    green = tint(body, (0, 255, 70))
    word_rgb = tint(words, (150, 255, 170))
    head_rgb = tint(heads, (225, 255, 230))
    sharp = add(add(green, word_rgb), head_rgb)
    glow = sharp.filter(ImageFilter.GaussianBlur(size * 0.35))
    halo = add(
        tint(words.filter(ImageFilter.GaussianBlur(size * 0.6)), (0, 140, 50)),
        tint(heads.filter(ImageFilter.GaussianBlur(size * 0.5)), (60, 200, 90)),
    )
    canvas = add(canvas, add(sharp, add(glow, halo)))

# vignette: darken edges and, gently, the centre where a login card sits
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
for i in range(60):
    t = i / 60
    inset_x, inset_y = int(W * 0.5 * t), int(H * 0.5 * t)
    vd.ellipse([inset_x - W * 0.25, inset_y - H * 0.25, W - inset_x + W * 0.25, H - inset_y + H * 0.25],
               fill=int(255 * min(1, 0.35 + t)))
vig = vig.filter(ImageFilter.GaussianBlur(200))
canvas = Image.composite(canvas, Image.new("RGB", (W, H), (0, 0, 0)), vig)

# faint CRT scanlines
scan = Image.new("L", (W, H), 255)
sd = ImageDraw.Draw(scan)
for y in range(0, H, 4):
    sd.line([(0, y), (W, y)], fill=215)
canvas = ImageChops.multiply(canvas, Image.merge("RGB", (scan, scan, scan)))

canvas.save(OUT, optimize=True)
canvas.resize((1920, 1080), Image.LANCZOS).save(OUT.replace(".png", "-1080p.png"), optimize=True)
canvas.resize((1920, 1080), Image.LANCZOS).convert("RGB").save(OUT.replace(".png", "-1080p.jpg"), quality=88)
print("wrote", OUT)
