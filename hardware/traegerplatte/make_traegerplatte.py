#!/usr/bin/env python3
"""
Trägerplatte für den Einbau in den Aufnahmeraum der alten Steuerung.

Erzeugt eine Bohrschablone 1:1 (A4 hochkant, SVG und PDF in mm). Ausdrucken mit 100 %
(„Tatsächliche Größe“, nicht „An Seite anpassen“), beide Kontrollmaße 100 mm
nachmessen, aufkleben, körnen, bohren. Alles liegt mindestens 10 mm vom Blattrand
entfernt, damit der Drucker nichts abschneidet und nicht verkleinern muss.

Maße Aufnahmeraum (Skizze 23.11.2026): 145 mm breit, 220 mm tief,
Auflageleisten 10 mm, Laschen vorne: Bohrung 45 mm über der Leiste (gemessen),
7,5 mm vom Laschenrand, Blechschraube ca. 3,5–4,2 mm.

Koordinaten: X quer (0 = linke Plattenkante), Y in Einschubrichtung
(0 = Vorderkante an der Öffnung, wächst nach hinten).

Aufruf: python3 make_traegerplatte.py  ->  traegerplatte-bohrschablone.svg/.pdf (1:1)

Druckt ein Drucker trotz 100 % zu klein oder zu groß: Kontrollmaße messen und
  python3 make_traegerplatte.py --gemessen 95        (beide Richtungen gleich)
  python3 make_traegerplatte.py --gemessen 95 96     (waagrecht, senkrecht)
Erzeugt zusätzlich traegerplatte-bohrschablone-korrigiert.svg/.pdf, die auf
genau diesem Drucker 1:1 herauskommt. Nur für diesen Drucker verwenden.
"""
import argparse
import shutil
import subprocess
from pathlib import Path

# --- Platte -----------------------------------------------------------------
PLATE_W = 143.0          # 145 mm Raum - 2 mm Spiel
PLATE_D = 205.0          # 220 mm Raum - 15 mm Spalt hinten (kein Anschlag)
PLATE_T = 3.0            # Polycarbonat/FR4

# --- Platine 100 x 160, Netzklemmen (Platinen-x = 0) nach hinten ------------
PCB_W, PCB_L = 100.0, 160.0
PCB_X0 = (PLATE_W - PCB_W) / 2          # links/rechts gleich viel Luft
PCB_Y_BACK = 162.0                       # Hinterkante der Platine
PCB_HOLES = [(4, 4), (156, 4), (4, 96), (156, 96)]   # aus dem KiCad-Layout (H1-H4)


def pcb_to_plate(xb, yb):
    """Platinen-Koordinate (x 0..160 entlang, y 0..100 quer) -> Platte."""
    return PCB_X0 + yb, PCB_Y_BACK - xb


# --- Becherkondensatoren stehend, M8-Bolzen ---------------------------------
CAP_Y = (PCB_Y_BACK + PLATE_D) / 2
CAP_X = [PLATE_W / 2 - 30, PLATE_W / 2 + 30]
CAP_D_MAX = 40.0

# --- Winkel vorne (Alu 25 x 50, 15 mm breit), Langloch zur Lasche ----------
ANGLE_X0, ANGLE_W, ANGLE_LEG = 0.0, 15.0, 25.0
LASCHE_RAND = 7.5                        # Bohrung ab Laschenrand (gemessen)
LASCHE_H = 45.0 - PLATE_T                # über Plattenoberseite

holes = []   # (x, y, d, label)
for xb, yb in PCB_HOLES:
    x, y = pcb_to_plate(xb, yb)
    holes.append((x, y, 3.2, "M3 Abstandsbolzen Platine"))
for x in CAP_X:
    holes.append((x, CAP_Y, 8.5, "M8 Becherkondensator"))
for side in ("L", "R"):
    x0 = ANGLE_X0 + 7.5 if side == "L" else PLATE_W - 7.5
    for y in (7.0, 18.0):
        holes.append((x0, y, 3.2, f"M3 Winkel {side}"))
for x in (14.0, PLATE_W - 14.0):        # Kabelbinder innerhalb der Leisten (Leiste 10 mm)
    for y in (40.0, 100.0, 150.0, 195.0):
        holes.append((x, y - 3, 4.0, "Kabelbinder"))
        holes.append((x, y + 3, 4.0, "Kabelbinder"))


def svg(kx=1.0, ky=1.0):
    W, H = 210, 297
    ox, oy = (W - PLATE_W) / 2, 27          # Platte auf dem Blatt, Vorderkante unten
    def P(x, y):                             # Y wächst nach hinten = nach oben auf dem Blatt
        return ox + x, oy + PLATE_D - y
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" '
         f'font-family="Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<g transform="translate({W/2} {H/2}) scale({kx:.5f} {ky:.5f}) translate({-W/2} {-H/2})">',
         f'<text x="{ox}" y="13" font-size="4" font-weight="bold">Trägerplatte {PLATE_W:.0f} × {PLATE_D:.0f} × {PLATE_T:.0f} mm – Bohrschablone 1:1</text>',
         f'<text x="{ox}" y="18" font-size="2.8">Mit 100 % drucken („Tatsächliche Größe“), beide Kontrollmaße messen.</text>',
         f'<text x="{ox}" y="22" font-size="2.8">FR4 oder Polycarbonat. Blick von oben. ↑ hinten (geschlossen, ca. 15 mm Spalt)</text>']
    x, y = P(0, PLATE_D)
    o.append(f'<rect x="{x}" y="{y}" width="{PLATE_W}" height="{PLATE_D}" fill="none" stroke="#000" stroke-width="0.4"/>')
    # Platine
    x0, y0 = P(PCB_X0, PCB_Y_BACK)
    o.append(f'<rect x="{x0}" y="{y0}" width="{PCB_W}" height="{PCB_L}" fill="#2f7d46" fill-opacity="0.12" stroke="#2f7d46" stroke-width="0.3" stroke-dasharray="2 1"/>')
    o.append(f'<text x="{x0 + PCB_W/2}" y="{y0 + 6}" font-size="3" text-anchor="middle" fill="#2f7d46">Platine 100 × 160 – Netzklemmen hier (hinten)</text>')
    o.append(f'<text x="{x0 + PCB_W/2}" y="{y0 + PCB_L - 3}" font-size="3" text-anchor="middle" fill="#2f7d46">ESP32 / Kleinspannung vorne</text>')
    # Kondensatoren
    for cx in CAP_X:
        x, y = P(cx, CAP_Y)
        o.append(f'<circle cx="{x}" cy="{y}" r="{CAP_D_MAX/2}" fill="none" stroke="#1d4f99" stroke-width="0.3" stroke-dasharray="2 1"/>')
    # Winkel
    for xa in (ANGLE_X0, PLATE_W - ANGLE_W):
        x, y = P(xa, ANGLE_LEG)
        o.append(f'<rect x="{x}" y="{y}" width="{ANGLE_W}" height="{ANGLE_LEG}" fill="#999" fill-opacity="0.15" stroke="#666" stroke-width="0.3" stroke-dasharray="1.5 1"/>')
    # Bohrungen mit Fadenkreuz
    for hx, hy, d, _ in holes:
        x, y = P(hx, hy)
        o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{d/2}" fill="none" stroke="#c00" stroke-width="0.25"/>')
        o.append(f'<path d="M{x-d/2-1.5:.2f} {y:.2f} H{x+d/2+1.5:.2f} M{x:.2f} {y-d/2-1.5:.2f} V{y+d/2+1.5:.2f}" stroke="#c00" stroke-width="0.15"/>')
    # Legende
    ly = oy + PLATE_D + 4
    fs, lh = 2.8, 3.9                         # Schriftgröße und Zeilenabstand der Legende
    o.append(f'<text x="{ox}" y="{ly}" font-size="{fs}">↓ vorne (Öffnung, Einschub) – Winkel links/rechts an die Laschen</text>')
    lines = [("Ø 3,2", "4× Abstandsbolzen Platine M3 × 10"),
             ("", "4× Winkel M3 Senkkopf von unten (liegt auf der Leiste)"),
             ("Ø 8,5", "2× Becherkondensator M8 (Mutter unten)"),
             ("Ø 4,0", "16× Kabelbinder 2,5–3,6 mm (Zugentlastung)"),
             ("Winkel", "Alu 25 × 50 × 2 mm, 15 mm breit, Langloch 5 × 10 mm senkrecht im 50er-Schenkel"),
             ("", f"für Blechschraube 3,5–4,2 mm, Mitte {LASCHE_H:.0f} mm über Plattenoberseite (45 mm ab Leiste),"),
             ("", f"{str(LASCHE_RAND).replace('.', ',')} mm vom Laschenrand – beim Probeeinschub anzeichnen")]
    for i, (a, b) in enumerate(lines):
        y = ly + lh * (i + 1.3)
        o.append(f'<text x="{ox}" y="{y:.1f}" font-size="{fs}" font-weight="bold">{a}</text>')
        o.append(f'<text x="{ox + 12}" y="{y:.1f}" font-size="{fs}">{b}</text>')
    y = ly + lh * (len(lines) + 1.3)
    o.append(f'<text x="{ox}" y="{y:.1f}" font-size="{fs}" fill="#c00">Noch prüfen: Höhe ≥ 100 mm, Bolzengröße der Becherkondensatoren.</text>')
    # Kontrollmaße waagrecht (unten) und senkrecht (links), beide 100 mm
    cy = H - 14
    o.append(f'<path d="M{ox} {cy} H{ox+100} M{ox} {cy-2} V{cy+2} M{ox+100} {cy-2} V{cy+2}" stroke="#000" stroke-width="0.3"/>')
    o.append(f'<text x="{ox+50}" y="{cy-2.5}" font-size="{fs}" text-anchor="middle">Kontrollmaß 100 mm waagrecht</text>')
    cx, cy0 = 14, oy + 40
    o.append(f'<path d="M{cx} {cy0} V{cy0+100} M{cx-2} {cy0} H{cx+2} M{cx-2} {cy0+100} H{cx+2}" stroke="#000" stroke-width="0.3"/>')
    o.append(f'<text x="{cx-2.5}" y="{cy0+50}" font-size="{fs}" text-anchor="middle" transform="rotate(-90 {cx-2.5} {cy0+50})">Kontrollmaß 100 mm senkrecht</text>')
    if (kx, ky) != (1.0, 1.0):                # Hinweis unter der Legende
        o.append(f'<text x="{ox}" y="{y + lh:.1f}" font-size="{fs}" fill="#c00">Für einen bestimmten Drucker korrigiert '
                 f'(Faktor {kx:.3f} × {ky:.3f}). Nur dort drucken.</text>')
    o.append('</g>')
    o.append('</svg>')
    return "\n".join(o)


def fmt(v):
    """Zahl im deutschen Format ohne überflüssige Nachkommastelle."""
    return (f"{v:.1f}".rstrip("0").rstrip(".")).replace(".", ",")


def svg_bemassung():
    """Bemaßte Zeichnung (Maße gelten, nicht abmessen): X ab Mittellinie, Y ab Vorderkante."""
    W, H = 210, 297
    s = 0.85                                   # Zeichnungsmaßstab, nur für die Darstellung
    c = PLATE_W / 2
    ox, oy = 52, 34                            # linke obere Ecke der Platte auf dem Blatt
    def P(x, y):                               # Plattenkoordinate -> Blatt (Y nach oben)
        return ox + x * s, oy + (PLATE_D - y) * s
    fs = 2.6
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" '
         f'font-family="Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<text x="15" y="13" font-size="4" font-weight="bold">Trägerplatte {PLATE_W:.0f} × {PLATE_D:.0f} × {PLATE_T:.0f} mm – Bohrbild bemaßt</text>',
         f'<text x="15" y="18.5" font-size="{fs}">Maße in mm. Quer (X) ab Mittellinie, Tiefe (Y) ab Vorderkante. Zeichnung nicht maßstäblich: Maße gelten, nicht abmessen.</text>',
         f'<text x="15" y="23" font-size="{fs}">Blick von oben. Mittellinie = {fmt(c)} mm von der linken Kante (bei {fmt(PLATE_W)} mm Breite).</text>']
    x0, y0 = P(0, PLATE_D)
    o.append(f'<rect x="{x0}" y="{y0}" width="{PLATE_W*s}" height="{PLATE_D*s}" fill="none" stroke="#000" stroke-width="0.4"/>')
    # Platine und Becherkondensatoren als Orientierung
    px, py = P(PCB_X0, PCB_Y_BACK)
    o.append(f'<rect x="{px}" y="{py}" width="{PCB_W*s}" height="{PCB_L*s}" fill="#2f7d46" fill-opacity="0.08" stroke="#2f7d46" stroke-width="0.25" stroke-dasharray="2 1"/>')
    o.append(f'<text x="{px + PCB_W*s/2}" y="{py + PCB_L*s/2}" font-size="{fs}" text-anchor="middle" fill="#2f7d46">Platine 100 × 160</text>')
    for cx in CAP_X:
        x, y = P(cx, CAP_Y)
        o.append(f'<circle cx="{x}" cy="{y}" r="{CAP_D_MAX/2*s}" fill="none" stroke="#1d4f99" stroke-width="0.25" stroke-dasharray="2 1"/>')
    # Mittellinie (Strich-Punkt)
    mx, _ = P(c, 0)
    o.append(f'<path d="M{mx} {y0-3} V{y0 + PLATE_D*s + 6}" stroke="#000" stroke-width="0.2" stroke-dasharray="6 1.5 1 1.5"/>')
    o.append(f'<text x="{mx}" y="{y0-4}" font-size="{fs}" text-anchor="middle">Mittellinie</text>')
    # Bohrungen
    for hx, hy, d, _ in holes:
        x, y = P(hx, hy)
        o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{max(d/2*s, 1.0):.2f}" fill="none" stroke="#c00" stroke-width="0.25"/>')
        o.append(f'<path d="M{x-2.5:.2f} {y:.2f} H{x+2.5:.2f} M{x:.2f} {y-2.5:.2f} V{y+2.5:.2f}" stroke="#c00" stroke-width="0.12"/>')
    # X-Koordinatenbemaßung unten
    yb = oy + PLATE_D * s
    xs = sorted({round(abs(hx - c), 1) for hx, *_ in holes} | {c})
    for v in xs:
        for sgn in (-1, 1):
            x, _ = P(c + sgn * v, 0)
            top = min(P(hx, hy)[1] for hx, hy, *_ in holes if abs(hx - (c + sgn*v)) < 0.05) if v != c else yb
            o.append(f'<path d="M{x:.2f} {top + 2:.2f} V{yb + 9:.2f}" stroke="#777" stroke-width="0.12"/>')
            o.append(f'<text x="{x:.2f}" y="{yb + 10.5:.2f}" font-size="{fs}" text-anchor="end" transform="rotate(-90 {x:.2f} {yb + 10.5:.2f})">{fmt(v)}</text>')
    o.append(f'<text x="{mx}" y="{yb + 10.5}" font-size="{fs}" text-anchor="end" transform="rotate(-90 {mx} {yb + 10.5})">0</text>')
    o.append(f'<text x="{mx}" y="{yb + 27}" font-size="{fs}" text-anchor="middle">X ab Mittellinie, nach links und rechts gleich</text>')
    # Y-Koordinatenbemaßung links, Paare (Abstand 6 bzw. 11 mm) als Mitte ± Abstand
    ylab = [(6, "6"), (7, "7"), (18, "18"), (40, "40 ± 3"), (100, "100 ± 3"), (150, "150 ± 3"),
            (158, "158"), (CAP_Y, fmt(CAP_Y)), (195, "195 ± 3"), (PLATE_D, fmt(PLATE_D) + " (Hinterkante)")]
    ys_hole = sorted({hy for *_, in [(h[1],) for h in holes]})
    lab_y, last = [], 1e9
    for v, t in ylab:                          # Beschriftung von unten nach oben, Mindestabstand 3,5 mm
        y = P(0, v)[1]
        y = min(y, last - 3.5)
        lab_y.append((v, t, y)); last = y
    for v, t, ly in lab_y:
        _, y = P(0, v)
        o.append(f'<path d="M{ox + 0.5} {y:.2f} H{ox - 4} L{ox - 8} {ly:.2f} H{ox - 10}" stroke="#777" stroke-width="0.12" fill="none"/>')
        o.append(f'<text x="{ox - 11}" y="{ly + 0.9:.2f}" font-size="{fs}" text-anchor="end">{t}</text>')
    o.append(f'<text x="{ox - 11}" y="{yb + 0.9}" font-size="{fs}" text-anchor="end" font-weight="bold">0 Vorderkante</text>')
    o.append(f'<path d="M{ox} {yb} H{ox - 10}" stroke="#000" stroke-width="0.2"/>')
    # Bohrtabelle
    ty = yb + 36
    o.append(f'<text x="15" y="{ty}" font-size="3.2" font-weight="bold">Bohrtabelle</text>')
    head = ["Zweck", "Anzahl", "Ø", "X ab Mitte", "Y ab Vorderkante"]
    rows = [["Abstandsbolzen Platine M3", "4", "3,2", "± 46", "6 und 158"],
            ["Becherkondensator M8", "2", "8,5", "± 30", fmt(CAP_Y)],
            ["Winkel vorne M3, Senkkopf von unten", "4", "3,2", "± 64", "7 und 18"],
            ["Kabelbinder", "16", "4,0", "± 57,5", "37/43, 97/103, 147/153, 192/198"]]
    cols = [15, 82, 97, 108, 128]
    for i, r in enumerate([head] + rows):
        y = ty + 5 + 4.4 * i
        for x, t in zip(cols, r):
            o.append(f'<text x="{x}" y="{y:.1f}" font-size="{fs}"{" font-weight=\"bold\"" if i == 0 else ""}>{t}</text>')
    y = ty + 5 + 4.4 * len(rows) + 2
    o.append(f'<path d="M15 {ty + 1.8} H195" stroke="#000" stroke-width="0.2"/>')
    o.append(f'<text x="15" y="{y + 4}" font-size="{fs}" font-weight="bold">Kontrollmaße nach dem Anreißen</text>')
    diag = ((2 * 46) ** 2 + (158 - 6) ** 2) ** 0.5
    checks = [f"Platinenbolzen: 92 quer, 152 längs, Diagonale {fmt(round(diag, 1))} (beide Diagonalen gleich = rechtwinklig)",
              "Becherkondensatoren: 60 Mitte zu Mitte. Winkel: 128 quer, 11 längs. Kabelbinder: 115 quer",
              "Vorgehen: Mittellinie mit Anschlagwinkel ab Vorderkante anreißen, Y-Maße mit Winkel quer, X-Maße von der Mittellinie",
              "abtragen, körnen, erst Ø 2 vorbohren, dann aufbohren. Platte vorher auf 143 × 205 sägen und Kanten rechtwinklig prüfen."]
    for i, t in enumerate(checks):
        o.append(f'<text x="15" y="{y + 8.5 + 4.2*i:.1f}" font-size="{fs}">{t}</text>')
    o.append('</svg>')
    return "\n".join(o)


def write(name, text):
    out = Path(__file__).resolve().parent / name
    out.write_text(text, encoding="utf-8")
    print("geschrieben:", out)
    # PDF zum Drucken (LibreOffice, falls installiert): Drucker skalieren PDFs seltener als SVGs im Browser
    soffice = shutil.which("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    if Path(soffice).exists():
        subprocess.run([soffice, "--headless", "--convert-to", "pdf:draw_pdf_Export",
                        "--outdir", str(out.parent), str(out)], check=True, capture_output=True)
        print("geschrieben:", out.with_suffix(".pdf"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--gemessen", nargs="+", type=float, metavar="MM",
                    help="gemessene Kontrollmaße in mm: einer für beide Richtungen oder waagrecht senkrecht")
    args = ap.parse_args()
    write("traegerplatte-bohrschablone.svg", svg())
    write("traegerplatte-bemassung.svg", svg_bemassung())
    if args.gemessen:
        mx, my = (args.gemessen * 2)[:2]
        write("traegerplatte-bohrschablone-korrigiert.svg", svg(100 / mx, 100 / my))
    for hx, hy, d, lab in holes:
        print(f"  X {hx:6.1f}  Y {hy:6.1f}  Ø {d:3.1f}  {lab}")


if __name__ == "__main__":
    main()
