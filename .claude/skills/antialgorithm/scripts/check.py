#!/usr/bin/env python3
import argparse
import copy
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

try:
    import numpy as np
    from PIL import Image
except ImportError as missing:
    sys.exit(f"check.py needs the numpy and Pillow packages ({missing})")

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
XLINK_HREF = "{http://www.w3.org/1999/xlink}href"
NUM = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
SHAPES = {"rect", "circle", "ellipse", "line", "polyline", "polygon", "path", "image", "use"}
HOLDERS = {"defs", "clipPath", "mask", "pattern", "filter", "marker", "symbol"}
LENGTH = re.compile(r"\s*([-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?)\s*(px|pt|pc|in|cm|mm|q|em|ex)?\s*$", re.IGNORECASE)
UNITS = {"px": 1, "pt": 4 / 3, "pc": 16, "in": 96, "cm": 96 / 2.54, "mm": 96 / 25.4, "q": 96 / 101.6, "em": 16, "ex": 8}
ALIGN = {"Min": 0.0, "Mid": 0.5, "Max": 1.0}
TRANSFORM = re.compile(r"(matrix|scale|rotate|skewX|skewY)\s*\(([^)]*)\)")


def tag(el):
    return el.tag.split("}")[-1]


def cairo_dir():
    if os.name != "nt":
        return None
    path = [d for d in os.environ.get("PATH", "").split(os.pathsep) if d]
    if any(os.path.isfile(os.path.join(d, "libcairo-2.dll")) for d in path):
        return None
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    apps = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")
    dirs = os.environ.get("CAIROCFFI_DLL_DIRECTORIES", "").split(";") + [
        r"C:\msys64\ucrt64\bin", r"C:\msys64\mingw64\bin",
        os.path.join(pf, "GTK3-Runtime Win64", "bin"), os.path.join(pf, "Inkscape", "bin"),
        os.path.join(pf, "Siril", "bin"), os.path.join(pf, "GIMP 3", "bin"),
        os.path.join(apps, "GIMP 3", "bin"), os.path.join(pf, "GIMP 2", "bin"),
        os.path.join(apps, "GIMP 2", "bin"),
    ]
    return next((d for d in dirs if d and os.path.isabs(d) and os.path.isfile(os.path.join(d, "libcairo-2.dll"))), None)


def render(svg_path, png_path, width):
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        done = subprocess.run([rsvg, "-w", str(width), svg_path, "-o", png_path], check=False, capture_output=True)
        if done.returncode:
            err = " ".join(done.stderr.decode("utf-8", "replace").split())
            sys.exit(f"rsvg-convert could not render the SVG: {err[:300] or 'exit code ' + str(done.returncode)}")
        return
    found = cairo_dir()
    if found:
        os.environ["PATH"] = found + os.pathsep + os.environ.get("PATH", "")
    try:
        import cairosvg
    except (ImportError, OSError):
        sys.exit("needs rsvg-convert, or the cairosvg python package with a cairo library it can load")
    tree = read_svg(svg_path)
    for_cairo(tree.getroot())
    try:
        cairosvg.svg2png(bytestring=ET.tostring(tree.getroot()), url=svg_path, write_to=png_path, output_width=width)
    except (ValueError, TypeError, LookupError, ArithmeticError, SyntaxError, OSError, MemoryError) as e:
        sys.exit(f"cairosvg could not render the SVG: {' '.join(str(e).split())[:300] or type(e).__name__}")


def style_value(el, prop):
    value = el.get(prop)
    for decl in el.get("style", "").split(";"):
        k, _, v = decl.partition(":")
        if k.strip() == prop:
            value = v.strip()
    return value


def add_style(el, decl):
    st = el.get("style", "")
    el.set("style", (st + ";" if st else "") + decl)


def stroke_first(order):
    words = [w for w in (order or "").split() if w in ("fill", "stroke", "markers")]
    words += [w for w in ("fill", "stroke", "markers") if w not in words]
    return words.index("stroke") < words.index("fill")


def for_cairo(root):
    if style_value(root, "text-rendering") is None:
        root.set("text-rendering", "optimizeSpeed")
    parent = {c: p for p in root.iter() for c in p}
    for t in texts(root):
        el, order = t, None
        while el is not None and order is None:
            order = style_value(el, "paint-order")
            el = parent.get(el)
        if not stroke_first(order):
            continue
        under = copy.deepcopy(t)
        for e in under.iter():
            e.attrib.pop("id", None)
            add_style(e, "fill:none")
        for e in t.iter():
            add_style(e, "stroke:none")
        up = parent[t]
        up.insert(list(up).index(t), under)


def scaled(value, size):
    m = LENGTH.match(value)
    if not m:
        return None
    n, unit = float(m.group(1)), (m.group(2) or "px").lower()
    return n * size if unit == "em" else n * size / 2 if unit == "ex" else n * UNITS[unit]


def font_size(el, parent):
    chain = []
    while el is not None:
        chain.append(el)
        el = parent.get(el)
    size = 16.0
    for e in reversed(chain):
        v = (style_value(e, "font-size") or "").strip()
        if v.endswith("%") and NUM.fullmatch(v[:-1]):
            size *= float(v[:-1]) / 100
        elif v and scaled(v, size):
            size = scaled(v, size)
    return size


def transform_matrix(value):
    m = np.eye(2)
    for name, args in TRANSFORM.findall(value or ""):
        v = [float(n) for n in NUM.findall(args)]
        if not v:
            continue
        a = math.radians(v[0])
        if name == "matrix" and len(v) == 6:
            t = [[v[0], v[2]], [v[1], v[3]]]
        elif name == "scale":
            t = [[v[0], 0], [0, v[1] if len(v) > 1 else v[0]]]
        elif name == "rotate":
            t = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
        elif name == "skewX":
            t = [[1, math.tan(a)], [0, 1]]
        elif name == "skewY":
            t = [[1, 0], [math.tan(a), 1]]
        else:
            continue
        m = m @ np.array(t)
    return m


def ancestry(el, parent):
    chain = []
    while el is not None:
        chain.append(el)
        el = parent.get(el)
    return chain[::-1]


def line_direction(text, parent, vertical):
    m = np.eye(2)
    for e in ancestry(text, parent):
        m = m @ transform_matrix(e.get("transform"))
    return m @ np.array([0.0, 1.0] if vertical else [1.0, 0.0])


def opacity(text, parent):
    total, fill = 1.0, None
    for e in reversed(ancestry(text, parent)):
        for prop in ("opacity", "fill-opacity"):
            v = (style_value(e, prop) or "").strip()
            n = float(v[:-1]) / 100 if v.endswith("%") and NUM.fullmatch(v[:-1]) else float(v) if NUM.fullmatch(v) else None
            if n is None:
                continue
            if prop == "opacity":
                total *= min(max(n, 0.0), 1.0)
            elif fill is None:
                fill = min(max(n, 0.0), 1.0)
    return total * (1.0 if fill is None else fill)


def vertical_text(text, parent):
    for e in reversed(ancestry(text, parent)):
        mode = style_value(e, "writing-mode")
        if mode:
            return mode.strip().startswith(("tb", "vertical"))
    return False


def line_count(text, parent, axis):
    marks, pos = [], [0.0]

    def walk(el):
        size = font_size(el, parent)
        at = [v for v in (scaled(t, size) for t in (el.get(axis) or "").replace(",", " ").split()) if v is not None]
        by = [v for v in (scaled(t, size) for t in (el.get("d" + axis) or "").replace(",", " ").split()) if v is not None]
        k = 0

        def place(n):
            if n < len(at):
                pos[0] = at[n]
            if n < len(by):
                pos[0] += by[n]

        def chars(s):
            nonlocal k
            for ch in re.sub(r"\s+", " ", s or ""):
                if k:
                    place(k)
                k += 1
                if not ch.isspace():
                    marks.append(pos[0])

        place(0)
        chars(el.text)
        for c in el:
            walk(c)
            chars(c.tail)

    walk(text)
    gap = 0.5 * font_size(text, parent)
    return 1 + int((np.diff(sorted(marks)) > gap).sum())


def luminance(rgb):
    c = rgb / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def ratio(a, b):
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def text_contrast(img, mask, ring, cov):
    behind = img[ring].mean(axis=0)
    c = cov[mask][:, None]
    letters = ((img[mask] - (1 - c) * behind) / c).clip(0, 255)
    return ratio(luminance(letters).mean(), luminance(img[ring]).mean())


def flat(png, bg):
    im = np.asarray(Image.open(png).convert("RGBA"), dtype=np.float32)
    a = im[:, :, 3:4] / 255
    return im[:, :, :3] * a + bg * (1 - a)


def length(value):
    m = LENGTH.match(value or "")
    if not m:
        return None
    n = float(m.group(1)) * UNITS[(m.group(2) or "px").lower()]
    return n if 0 < n < math.inf else None


def view_box(root):
    vb = [float(n) for n in NUM.findall(root.get("viewBox", ""))]
    if len(vb) != 4:
        return None
    if not all(math.isfinite(v) for v in vb) or vb[2] <= 0 or vb[3] <= 0:
        sys.exit("the viewBox needs a width and height above zero")
    return vb


def renders_as_is(root):
    wv, hv = root.get("width"), root.get("height")
    if length(wv) and length(hv):
        return True
    return view_box(root) is not None and all(v is None or v.strip().endswith("%") for v in (wv, hv))


def canvas(root):
    vb = view_box(root)
    w, h = length(root.get("width")), length(root.get("height"))
    if vb is None:
        if w is None or h is None:
            sys.exit('the SVG has no viewBox and no width and height, so its canvas size is unknown; add viewBox="0 0 W H"')
        return w, h, [0.0, 0.0, w, h]
    if w is None and h is None:
        w, h = vb[2], vb[3]
    elif w is None:
        w = h * vb[2] / vb[3]
    elif h is None:
        h = w * vb[3] / vb[2]
    words = root.get("preserveAspectRatio", "").replace("defer", "").split()
    if words[:1] == ["none"]:
        return w, h, vb
    s = (max if "slice" in words[1:] else min)(w / vb[2], h / vb[3])
    m = re.fullmatch(r"x(Min|Mid|Max)Y(Min|Mid|Max)", words[0] if words else "")
    ax, ay = (ALIGN[m.group(1)], ALIGN[m.group(2)]) if m else (0.5, 0.5)
    return w, h, [vb[0] + (vb[2] - w / s) * ax, vb[1] + (vb[3] - h / s) * ay, w / s, h / s]


def texts(root):
    out = []

    def walk(el, inside_holder):
        for c in el:
            t = tag(c)
            if t in HOLDERS:
                walk(c, True)
            elif t == "text" and not inside_holder:
                out.append(c)
            else:
                walk(c, inside_holder)

    walk(root, False)
    return out


def label(el):
    s = " ".join("".join(el.itertext()).split())
    return s[:40] if s else "(empty)"


def hide(el):
    st = el.get("style", "")
    el.set("style", (st + ";" if st else "") + "display:none")


def drop(el, prop):
    el.attrib.pop(prop, None)
    st = el.get("style", "")
    if prop in st:
        el.set("style", re.sub(prop + r"\s*:[^;]*;?", "", st))


def text_paths(root):
    refs = (el.get("href") or el.get(XLINK_HREF) or "" for el in root.iter() if tag(el) == "textPath")
    return {r[1:] for r in refs if r.startswith("#")}


def strip(el, solo, keep=()):
    for c in el:
        if tag(c) in HOLDERS:
            continue
        if solo:
            if tag(c) in SHAPES and c.get("id") in keep:
                add_style(c, "opacity:0")
            elif tag(c) in SHAPES:
                hide(c)
            drop(c, "clip-path")
        drop(c, "filter")
        strip(c, solo, keep)


def write(tree, path):
    tree.write(path, encoding="unicode")


CJK = re.compile(r"[\u1100-\u11ff\u3000-\u30ff\u3130-\u318f\u31f0-\u31ff\u3400-\u9fff\uac00-\ud7af\uf900-\ufaff\uff00-\uffef\U00020000-\U0002fa1f]")


def cjk_codepoints(root):
    text = "".join("".join(el.itertext()) for el in root.iter() if tag(el) == "text")
    return {ord(c) for c in text if CJK.fullmatch(c)}


def font_paths():
    from pathlib import Path
    dirs = []
    if os.name == "nt":
        if os.environ.get("WINDIR"):
            dirs.append(Path(os.environ["WINDIR"]) / "Fonts")
        if os.environ.get("LOCALAPPDATA"):
            dirs.append(Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts")
    else:
        dirs.extend([Path("/usr/share/fonts"), Path("/usr/local/share/fonts"),
                     Path.home() / ".local" / "share" / "fonts", Path.home() / ".fonts",
                     Path("/System/Library/Fonts"), Path("/Library/Fonts"), Path.home() / "Library" / "Fonts"])
    for directory in dirs:
        if directory.is_dir():
            for path in directory.rglob("*"):
                if path.suffix.lower() in {".ttf", ".otf", ".ttc", ".otc"}:
                    yield path


def file_glyph_coverage(required):
    try:
        from fontTools.ttLib import TTFont, TTCollection
    except ImportError:
        return None
    remaining = set(required)
    inspected = False
    for path in font_paths():
        try:
            if path.suffix.lower() in {".ttc", ".otc"}:
                collection = TTCollection(path, lazy=True)
                try:
                    for font in collection.fonts:
                        remaining.difference_update((font.getBestCmap() or {}).keys())
                        inspected = True
                finally:
                    collection.close()
            else:
                with TTFont(path, lazy=True) as font:
                    remaining.difference_update((font.getBestCmap() or {}).keys())
                    inspected = True
        except Exception:
            # Broken/unsupported font files do not establish coverage.
            continue
        if not remaining:
            break
    return remaining if inspected else None


def cjk_glyph_problems(root):
    required = cjk_codepoints(root)
    if not required:
        return []
    missing = None
    if shutil.which("fc-list"):
        try:
            missing = set()
            for code in sorted(required):
                run = subprocess.run(["fc-list", f":charset={code:x}", "family"],
                                     capture_output=True, text=True, timeout=5, check=True)
                if not run.stdout.strip():
                    missing.add(code)
        except (OSError, subprocess.SubprocessError):
            missing = None
    if missing is None:
        missing = file_glyph_coverage(required)
    if missing is None:
        return ["CJK glyph availability could not be verified: install fontconfig or fontTools and Japanese-capable fonts; inspect the actual render"]
    if missing:
        sample = " ".join(f"U+{code:04X} ({chr(code)})" for code in sorted(missing)[:12])
        return [f"no installed font coverage found for {len(missing)} CJK character(s): {sample}; install the appropriate fonts (e.g. Noto Sans CJK JP)"]
    return []


def bounded(kind, low, high):
    def parse(text):
        try:
            value = kind(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"not a number: {text}") from None
        if not low <= value <= high:
            raise argparse.ArgumentTypeError(f"must be from {low:g} to {high:g}")
        return value

    return parse


def read_svg(path):
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as e:
        sys.exit(f"cannot open {path}: {e.strerror}")
    if data[:2] == b"\x1f\x8b":
        sys.exit(f"{path} is gzip-compressed (svgz); unzip it to a plain .svg first")
    try:
        return ET.ElementTree(ET.fromstring(data))
    except ET.ParseError as e:
        sys.exit(f"{path} is not valid SVG XML: {e}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--out", default=None)
    ap.add_argument("--width", type=bounded(int, 100, 4000), default=800)
    ap.add_argument("--small", type=bounded(int, 8, 1024), default=64)
    ap.add_argument("--min-text", type=bounded(float, 0, 100), default=1.2, help="smallest text height as a percent of the image side; about 0.6 for interfaces")
    ap.add_argument("--background", choices=["both", "white", "black"], default="both",
                    help="test contrast on both backgrounds for transparency, or a known destination background")
    args = ap.parse_args()
    tmp = tempfile.mkdtemp()
    try:
        check(args, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check(args, tmp):
    tree = read_svg(args.svg)
    root = tree.getroot()
    vw, vh, (x0, y0, w, h) = canvas(root)
    full_h = args.width * vh / vw
    sx, sy = args.width / w, full_h / h
    p = round(0.25 * max(args.width, full_h))
    if (args.width + 2 * p) * (full_h + 2 * p) > Image.MAX_IMAGE_PIXELS:
        sys.exit(f"the image is too tall to check at --width {args.width}; use a smaller --width")
    src = args.svg
    if not renders_as_is(root):
        root.set("width", str(vw))
        root.set("height", str(vh))
        src = os.path.join(tmp, "sized.svg")
        write(tree, src)

    name = os.path.splitext(os.path.basename(args.svg))[0]
    if args.out:
        out = args.out
        os.makedirs(out, exist_ok=True)
    else:
        base = os.path.join(tempfile.gettempdir(), "antialgorithm_check")
        os.makedirs(base, exist_ok=True)
        out = tempfile.mkdtemp(prefix=name + "-", dir=base)
    full_png = os.path.join(out, "full.png")
    small_png = os.path.join(out, "small.png")
    render(src, full_png, args.width)
    render(src, small_png, args.small)
    full = flat(full_png, 255)
    rows, cols = full.shape[:2]
    if cols != args.width or abs(rows - full_h) > 1:
        sys.exit(f"the renderer drew {cols}x{rows} px, not {args.width}x{full_h:.0f}; check the width, height and viewBox of the svg element")
    clear = bool((np.asarray(Image.open(full_png).convert("RGBA"))[:int(full_h + 1e-6), :, 3] < 250).any())
    full_dark = flat(full_png, 0) if clear else None

    parent = {c: p for p in root.iter() for c in p}

    def has_filter(el):
        return "filter" in el.attrib or "filter" in el.get("style", "")

    def filtered(el):
        while el is not None:
            if has_filter(el):
                return True
            el = parent.get(el)
        return False

    text_filtered = [filtered(t) for t in texts(root)]
    plain = None
    if any(text_filtered):
        nf = copy.deepcopy(tree)
        strip(nf.getroot(), False)
        nf_svg = os.path.join(tmp, "nofilter.svg")
        nf_png = os.path.join(tmp, "nofilter.png")
        write(nf, nf_svg)
        render(nf_svg, nf_png, args.width)
        plain = flat(nf_png, 255)

    problems = []
    problems.extend(cjk_glyph_problems(root))
    if cjk_codepoints(root):
        print("note: installed glyph availability does not prove the selected Japanese font; inspect all labels in the render")
    n = len(texts(root))
    paths = text_paths(root)
    on_path = [any(tag(e) == "textPath" for e in t.iter()) for t in texts(root)]
    unseen = []
    skipped = 0
    for i in range(n):
        solo = copy.deepcopy(tree)
        sroot = solo.getroot()
        strip(sroot, True, paths)
        for j, t in enumerate(texts(sroot)):
            if j != i:
                hide(t)
        sroot.set("viewBox", f"{x0 - p / sx} {y0 - p / sy} {(args.width + 2 * p) / sx} {(rows + 2 * p) / sy}")
        sroot.set("width", str(args.width + 2 * p))
        sroot.set("height", str(rows + 2 * p))
        sroot.set("preserveAspectRatio", "none")
        sp = os.path.join(tmp, f"s{i}.svg")
        write(solo, sp)
        pp = os.path.join(tmp, f"s{i}.png")
        render(sp, pp, args.width + 2 * p)
        a = np.asarray(Image.open(pp).convert("RGBA"))[:, :, 3]
        peak = int(a.max())
        name = label(texts(root)[i])
        if peak < 3 and on_path[i] and shutil.which("rsvg-convert"):
            unseen.append((name, "is on a textPath, which rsvg-convert does not draw, so it is missing from the renders and was not checked; check it by eye"))
            skipped += 1
            continue
        if peak < 3:
            problems.append(f"text '{name}': draws nothing")
            continue
        ys, xs = np.nonzero(a > 40 * peak / 255)
        t = texts(root)[i]
        vertical = vertical_text(t, parent)
        sideways = vertical and not shutil.which("rsvg-convert")
        cw, ch = cols, rows
        sides = []
        if xs.min() < p:
            sides.append("left")
        if xs.max() >= p + cw:
            sides.append("right")
        if ys.min() < p:
            sides.append("top")
        if ys.max() >= p + ch:
            sides.append("bottom")
        if sideways:
            sides = []
        if sides:
            problems.append(f"text '{name}': runs off the {'/'.join(sides)} edge")
        upright = vertical and not sideways
        d = np.array([sx, sy]) * line_direction(t, parent, upright)
        across = np.array([-d[1], d[0]]) / (np.hypot(*d) or 1)
        reach = xs * across[0] + ys * across[1]
        lines = line_count(t, parent, "x" if upright else "y")
        share = (reach.max() - reach.min() + 1) / lines / max(args.width, full_h)
        if share * 100 < args.min_text and not sides:
            problems.append(f"text '{name}': very small, about {share * 100:.1f}% of the image side (want {args.min_text:g}%+)")
        if sideways:
            unseen.append((name, "uses a vertical writing-mode, which cairosvg does not support, so the renders show it sideways; only its size was checked, check the rest by eye"))
            continue

        rgba = np.asarray(Image.open(pp).convert("RGBA"), dtype=np.float32)
        inner = rgba[p:p + ch, p:p + cw]
        ih, iw = min(inner.shape[0], ch), min(inner.shape[1], cw)
        mask = np.zeros(full.shape[:2], bool)
        mask[:ih, :iw] = inner[:ih, :iw, 3] > 200 * peak / 255
        if mask.sum() < 4:
            continue
        own = np.zeros_like(full)
        own[:ih, :iw] = inner[:ih, :iw, :3]
        base = plain if text_filtered[i] else full
        solid = mask.copy()
        if opacity(t, parent) < 0.98:
            behind = copy.deepcopy(nf if text_filtered[i] else tree)
            hide(texts(behind.getroot())[i])
            bp = os.path.join(tmp, f"b{i}.svg")
            write(behind, bp)
            render(bp, bp + ".png", args.width)
            alpha = np.zeros(full.shape[:2] + (1,), np.float32)
            alpha[:ih, :iw] = inner[:ih, :iw, 3:4] / 255
            own = own * alpha + flat(bp + ".png", 255) * (1 - alpha)
        else:
            solid[:ih, :iw] &= inner[:ih, :iw, 3] > 200
        cover = (np.abs(base - own).mean(axis=2)[solid] > 60).mean() if solid.sum() >= 4 else 0.0
        ring = np.zeros_like(mask)
        r = max(2, int(3 * sx))
        padded = np.pad(mask, r)
        for dy in (-r, 0, r):
            for dx in (-r, 0, r):
                ring |= padded[r - dy:r - dy + rows, r - dx:r - dx + cols]
        ring[:ih, :iw] &= inner[:ih, :iw, 3] == 0
        ring &= ~mask
        contrast = math.inf
        if ring.any():
            cov = np.zeros(full.shape[:2], np.float32)
            cov[:ih, :iw] = inner[:ih, :iw, 3] / peak
            backgrounds = [full]
            if full_dark is not None:
                backgrounds = {"both": [full, full_dark], "white": [full], "black": [full_dark]}[args.background]
            contrast = min(text_contrast(img, mask, ring, cov) for img in backgrounds)
        else:
            unseen.append((name, "contrast could not be estimated; check manually"))
        # AA-oriented conservative heuristic: treat only clearly large text as large.
        transform = np.diag([sx, sy])
        for el in ancestry(t, parent):
            transform = transform @ transform_matrix(el.get("transform"))
        px = font_size(t, parent) * float(np.min(np.linalg.svd(transform, compute_uv=False)))
        need = 3.0 if px >= 24 else 4.5
        if cover > 0.04:
            problems.append(f"text '{name}': {cover * 100:.0f}% covered or changed by something drawn over it")
        elif contrast < need:
            problems.append(f"text '{name}': low contrast with what is behind it ({contrast:.1f}:1, want {need}:1 or more)")

    print(f"render: {full_png}")
    print(f"small {args.small}px: {small_png}")
    print(f"texts checked: {n - skipped}")
    if clear:
        print(f"background has see-through parts; contrast tested on {args.background} background(s), worst case counts")
    for name, why in unseen:
        print(f"note: text '{name}' {why}")
    if problems:
        print("problems:")
        for pr in problems:
            print(f"  - {pr}")
        sys.exit(1)
    print("no automated text problems found. Inspect both renders; this is a heuristic, not WCAG certification.")


if __name__ == "__main__":
    try:
        main()
    except RecursionError:
        sys.exit("the SVG nests its elements too deeply to check")
