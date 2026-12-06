"""make.fun bounty: Sum up 5 December's world news in one image.
Deterministic, no network. Writes /output/entry.png (1024x1024, <1 MiB).

Layout: newspaper front page. Masthead, a lead story on the F-16 crash
near the Strait of Hormuz with a schematic strait diagram, a dark data
panel for the U.S. November jobs report, and four varied columns:
Bolton sentenced; missiles on Kyiv; third night of attacks on Riyadh;
Eisenkot's government-formation deadline.
Facts as reported 5 Dec 2026 (AP/CENTCOM, CNN, ABC/AP wire, Suspilne,
SPA, Reuters, Israeli media, BLS USDL-26-1747).
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 36                      # page margin
RIGHT = W - M               # 988
INK = (17, 24, 39)
GRAY = (100, 116, 139)
RED = (185, 28, 28)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, sz):
    return ImageFont.truetype(path, sz)


def fit(path, text, max_w, start):
    """Largest font size <= start whose text fits max_w."""
    sz = start
    while sz > 8:
        f = F(path, sz)
        if ImageDraw.Draw(Image.new("RGB", (8, 8))).textlength(text, font=f) <= max_w:
            return f
        sz -= 2
    return F(path, sz)


def wrap(d, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=fill)


def dashed(d, pts, fill, width=3, dash=14, gap=9):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        n = max(1, int(seg / (dash + gap)))
        for i in range(n + 1):
            t0 = i * (dash + gap) / seg
            t1 = min(1.0, t0 + dash / seg)
            if t0 >= 1.0:
                break
            d.line([x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0,
                    x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1], fill=fill, width=width)


def schematic(d, x0, y0, x1, y1):
    """Abstract Strait of Hormuz diagram inside the given box."""
    d.rectangle([x0, y0, x1, y1], fill=(203, 226, 246), outline=(120, 150, 190), width=2)
    land = (224, 206, 165)
    landline = (158, 138, 96)
    w_, h_ = x1 - x0, y1 - y0

    def P(fx, fy):
        return (x0 + fx * w_, y0 + fy * h_)

    # Iran: northern shore along the top
    d.polygon([P(0, 0), P(1, 0), P(1, 0.22), P(0.72, 0.30), P(0.45, 0.20),
               P(0.22, 0.28), P(0, 0.18)], fill=land, outline=landline, width=2)
    # Oman / Musandam: southern shore, peninsula jutting up mid-left
    d.polygon([P(0, 1), P(0, 0.78), P(0.16, 0.66), P(0.30, 0.46), P(0.40, 0.62),
               P(0.52, 0.80), P(0.75, 0.88), P(1, 0.92), P(1, 1)],
              fill=land, outline=landline, width=2)
    # Shipping route through the strait, out into the Gulf of Oman
    dashed(d, [P(0.02, 0.52), P(0.30, 0.42), P(0.55, 0.50), P(0.80, 0.44), P(0.97, 0.50)],
           fill=(30, 64, 175))
    # Crash area marker in the Gulf of Oman
    sx, sy = P(0.80, 0.62)
    star(d, sx, sy, 15, RED)
    fb = F(SANSB, 15)
    fs = F(SANSB, 14)
    d.text(P(0.60, 0.03), "IRAN", font=fb, fill=(110, 88, 40))
    d.text(P(0.60, 0.90), "OMAN", font=fb, fill=(110, 88, 40))
    d.text(P(0.03, 0.30), "STRAIT OF HORMUZ", font=fs, fill=(30, 64, 175))
    t = "GULF OF OMAN"
    tw = d.textlength(t, font=fs)
    d.text((x1 - 12 - tw, P(0, 0.30)[1]), t, font=fs, fill=(30, 64, 175))
    t = "F-16 CRASH AREA"
    tw = d.textlength(t, font=F(SANSB, 14))
    d.text((sx - tw / 2, sy + 20), t, font=F(SANSB, 14), fill=RED)


def story(d, x, y, w_, color, kicker, source, headline, body):
    """One bottom-section story; returns y just below the body text."""
    d.rectangle([x, y, x + 13, y + 13], fill=color)
    d.text((x + 20, y - 3), kicker, font=F(SANSB, 19), fill=color)
    sf = F(SANS, 13)
    sw = d.textlength(source, font=sf)
    d.text((x + w_ - sw, y + 1), source, font=sf, fill=GRAY)
    yy = y + 26
    for ln in wrap(d, headline, F(SERIF, 21), w_):
        d.text((x, yy), ln, font=F(SERIF, 21), fill=INK)
        yy += 26
    yy += 2
    for ln in wrap(d, body, F(SANS, 17), w_):
        d.text((x, yy), ln, font=F(SANS, 17), fill=(45, 55, 72))
        yy += 22
    return yy


def main():
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    # ---------- Masthead ----------
    d.rectangle([M, 22, RIGHT, 28], fill=RED)
    title = "THE WORLD IN ONE IMAGE"
    tf = fit(SERIF, title, RIGHT - M, 62)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 38), title, font=tf, fill=INK)
    d.text((M, 112), "SATURDAY, 5 DECEMBER 2026", font=F(SANSB, 20), fill=INK)
    rt = "WORLD NEWS  \u2022  SIX STORIES, ONE PAGE"
    rf = F(SANS, 18)
    d.text((RIGHT - d.textlength(rt, font=rf), 114), rt, font=rf, fill=GRAY)
    d.line([M, 142, RIGHT, 142], fill=INK, width=1)
    d.line([M, 146, RIGHT, 146], fill=INK, width=4)

    # ---------- Lead story: Hormuz ----------
    d.rectangle([M, 158, RIGHT, 198], fill=RED)
    d.text((M + 16, 167), "LEAD STORY  \u2014  STRAIT OF HORMUZ", font=F(SANSB, 24), fill="white")
    hf = F(SERIF, 40)
    d.text((M, 208), "U.S. F-16 down near Hormuz;", font=hf, fill=INK)
    d.text((M, 252), "friendly fire suspected", font=hf, fill=INK)
    lead = ("The U.S. is investigating the F-16 crash near the Strait of Hormuz; "
            "friendly fire is suspected. The pilot ejected off the Oman coast on "
            "Dec. 4 and was rescued by an uncrewed Saronic Corsair vessel, in "
            "good condition.")
    yy = 306
    for ln in wrap(d, lead, F(SANS, 22), 500):
        d.text((M, yy), ln, font=F(SANS, 22), fill=(45, 55, 72))
        yy += 29
    d.text((M, yy + 4), "Sources: AP / CENTCOM \u00b7 CNN", font=F(SANS, 16), fill=GRAY)
    schematic(d, 566, 302, RIGHT, 502)
    d.line([M, 518, RIGHT, 518], fill=INK, width=2)

    # ---------- Data panel: U.S. economy ----------
    d.rectangle([M, 532, RIGHT, 704], fill=(15, 23, 42))
    d.text((M + 20, 546), "U.S. ECONOMY", font=F(SANSB, 22), fill=(251, 191, 36))
    kw = d.textlength("U.S. ECONOMY", font=F(SANSB, 22))
    d.text((M + 28 + kw, 548), "\u2014 NOVEMBER JOBS REPORT", font=F(SANS, 20), fill=(226, 232, 240))
    stats = [("-6,000", "NOVEMBER PAYROLLS"),
             ("4.0%", "UNEMPLOYMENT RATE"),
             ("6.9M", "PEOPLE UNEMPLOYED"),
             ("-78K", "SEP\u2013OCT REVISIONS")]
    colw = (RIGHT - M - 40) // 4
    for i, (num, lab) in enumerate(stats):
        cx = M + 20 + i * colw
        d.text((cx, 580), num, font=F(SANSB, 46), fill="white")
        d.text((cx, 636), lab, font=F(SANS, 14), fill=(148, 163, 184))
    # Unemployment scale bar, 0-10%
    bx0, bx1, by = M + 20, M + 620, 672
    d.text((bx0, by - 20), "UNEMPLOYMENT RATE \u2014 0% TO 10% SCALE",
           font=F(SANS, 12), fill=(148, 163, 184))
    src = "BLS USDL-26-1747 \u00b7 Reuters"
    sf = F(SANS, 14)
    d.text((RIGHT - 20 - d.textlength(src, font=sf), by - 22), src, font=sf, fill=(148, 163, 184))
    d.rectangle([bx0, by, bx1, by + 10], fill=(51, 65, 85))
    d.rectangle([bx0, by, bx0 + (bx1 - bx0) * 0.40, by + 10], fill=(251, 191, 36))
    for pct, lab in ((0, "0%"), (5, "5%"), (10, "10%")):
        tx = bx0 + (bx1 - bx0) * pct / 10
        d.line([tx, by + 12, tx, by + 15], fill=(148, 163, 184), width=2)
        lw = d.textlength(lab, font=F(SANS, 11))
        d.text((tx - lw / 2, by + 17), lab, font=F(SANS, 11), fill=(148, 163, 184))

    # ---------- Four stories, two rows ----------
    y1 = 720
    story(d, M, y1, 504, (6, 95, 70), "UKRAINE", "ABC / AP wire \u00b7 Suspilne",
          "Missiles hit Kyiv: 2 dead, 17+ wounded",
          "Russian ballistic missiles struck Kyiv overnight. Ukraine, the U.S. "
          "and European partners jointly said they are ready for peace talks.")
    story(d, 556, y1, 432, (30, 64, 175), "SAUDI ARABIA", "SPA \u00b7 Reuters",
          "Riyadh hit for third straight night",
          "Saudi air defenses intercepted a ballistic missile and drones early "
          "Saturday. The coalition announced a decisive response.")
    d.line([540, y1 + 2, 540, y1 + 112], fill=(203, 213, 225), width=2)
    d.line([M, 852, RIGHT, 852], fill=(203, 213, 225), width=2)
    y2 = 866
    story(d, M, y2, 416, (180, 83, 9), "USA", "AP",
          "Bolton gets 6 months in prison",
          "John Bolton was sentenced to 6 months in federal prison and fined "
          "$2.25M for illegally retaining defense information.")
    story(d, 484, y2, 504, (14, 116, 144), "ISRAEL", "Israeli media",
          "Eisenkot races Sunday deadline",
          "Mandate expires at midnight Sunday. His bloc holds 48 of 120 seats "
          "and needs 61; he plans to tell President Herzog he has formed a "
          "government.")
    d.line([468, y2 + 2, 468, y2 + 100], fill=(203, 213, 225), width=2)

    # ---------- Footer ----------
    d.line([M, 990, RIGHT, 990], fill=INK, width=2)
    foot = ("Sources: AP \u00b7 Reuters \u00b7 CNN \u00b7 SPA \u00b7 Suspilne \u00b7 BLS "
            "\u2014 reporting as of 5 Dec 2026")
    ff = F(SANS, 15)
    d.text(((W - d.textlength(foot, font=ff)) / 2, 997), foot, font=ff, fill=GRAY)

    out = "/output/entry.png"
    os.makedirs("/output", exist_ok=True)
    img.save(out, optimize=True)


if __name__ == "__main__":
    main()
