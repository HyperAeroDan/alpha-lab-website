#!/usr/bin/env python3
"""Protect photos and videos before they go on the site.

  python3 tools/watermark.py ORIGINAL OUTPUT [left|right] [video quality: 21 is sharp, 29 is small]

Images (.jpg/.png, needs Pillow) get a small corner credit, ownership and
"no AI training" details inside the file, and, when the free TrustMark tool is
installed (pip install trustmark), a hidden watermark that software can read:
  python3 tools/watermark.py --read IMAGE
Videos (.mp4, needs ffmpeg) get the corner credit and ownership details.
Keep the clean originals OUTSIDE this repository, because everything here is public.
"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

CREDIT = "ALPHA Lab  |  drcuppoletti.com"
OWNER = "Daniel R. Cuppoletti"
RIGHTS = "Copyright Daniel R. Cuppoletti, ALPHA Lab. All rights reserved. Not licensed for AI training."
SITE = "https://www.drcuppoletti.com/"
HIDDEN = "ALPHALab"          # hidden watermark text: at most 8 characters
FONT = Path(__file__).resolve().parent.parent / "assets/fonts/archivo.woff2"

XMP = f'''<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/"
 xmlns:xmpRights="http://ns.adobe.com/xap/1.0/rights/" xmlns:plus="http://ns.useplus.org/ldf/xmp/1.0/"
 photoshop:Credit="ALPHA Lab" xmpRights:Marked="True" xmpRights:WebStatement="{SITE}">
<dc:creator><rdf:Seq><rdf:li>{OWNER}</rdf:li></rdf:Seq></dc:creator>
<dc:rights><rdf:Alt><rdf:li xml:lang="x-default">{RIGHTS}</rdf:li></rdf:Alt></dc:rights>
<plus:DataMining rdf:resource="http://ns.useplus.org/ldf/vocab/DMI-PROHIBITED-AIMLTRAINING"/>
</rdf:Description></rdf:RDF></x:xmpmeta>
<?xpacket end="w"?>'''.encode("utf-8")

def font(size):
    try:
        f = ImageFont.truetype(str(FONT), size)
        try: f.set_variation_by_axes([600, 100])
        except Exception: pass
        return f
    except Exception:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", size)

def credit(w, h, side):
    """Transparent overlay with white text on a dark tab in a bottom corner."""
    size = max(9, round(min(w, h * 1.6) / 44))
    f, im = font(size), Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = d.textbbox((0, 0), CREDIT, font=f)
    px, py = round(size * .7), round(size * .45)
    bw, bh = x1 - x0 + 2 * px, y1 - y0 + 2 * py
    left = 0 if side == "left" else w - bw
    d.rectangle((left, h - bh, left + bw, h), fill=(0, 0, 0, 140))
    d.text((left + px - x0, h - bh + py - y0), CREDIT, font=f, fill=(255, 255, 255, 230))
    return im

def tm():
    try: from trustmark import TrustMark
    except ImportError: return None
    return TrustMark(verbose=False, model_type="Q", encoding_type=TrustMark.Encoding.BCH_5)

def protect(src, out, side="left", crf="21", hidden=None):
    src, out = Path(src), Path(out)
    if src.suffix.lower() == ".mp4":
        w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                   "stream=width,height", "-of", "csv=p=0:s=x", str(src)], text=True).strip().split("x"))
        with tempfile.TemporaryDirectory() as t:
            credit(w, h, side).save(f"{t}/m.png")
            subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-i", f"{t}/m.png", "-filter_complex",
                "[0:v][1:v]overlay=format=auto,format=yuv420p", "-c:v", "libx264", "-crf", crf, "-preset", "slow",
                "-movflags", "+faststart", "-an", "-metadata", f"artist={OWNER}", "-metadata", f"copyright={RIGHTS}",
                "-metadata", f"comment={SITE}", f"{t}/o.mp4"])
            out.write_bytes(Path(f"{t}/o.mp4").read_bytes())
        return
    im = Image.open(src).convert("RGB")
    if hidden and min(im.size) < 200:      # too small to hold a hidden watermark reliably
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    if hidden: im = hidden.encode(im, HIDDEN, MODE="text").convert("RGB")
    im = Image.alpha_composite(im.convert("RGBA"), credit(*im.size, side)).convert("RGB")
    exif = Image.Exif(); exif[0x013B] = OWNER; exif[0x8298] = RIGHTS
    im.save(out, quality=88, optimize=True, progressive=True, exif=exif, xmp=XMP)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--read":
        print(tm().decode(Image.open(a[1]).convert("RGB"), MODE="text"))
    else:
        t = None if a[0].endswith(".mp4") else tm()
        if t is None and not a[0].endswith(".mp4"): print("Note: TrustMark is not installed, so no hidden watermark was added.")
        protect(*a[:4], hidden=t)
