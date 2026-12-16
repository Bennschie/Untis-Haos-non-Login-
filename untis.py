#!/usr/bin/env python3
"""Öffentlichen WebUntis-Plan lesen und als JSON für Home Assistant ausgeben."""
import json, os, sys, datetime as dt, urllib.request
from xml.sax.saxutils import escape

# Aus der Adresszeile: https://SERVER.webuntis.com/WebUntis/?school=SCHULE
SERVER = "meinserver"
SCHULE = "meineschule"
KLASSE = "5a"
# Kurse mit mehreren Klassen (z. B. "Spf2", "M+"), die besucht werden:
MEINE_KURSE = []  # z. B. ["Spf2", "M+"]
BILD = "/config/www/untis/plan.svg"
BASIS = f"https://{SERVER}.webuntis.com/WebUntis/api/rest/view/v1/timetable"

def hole(pfad):
    req = urllib.request.Request(BASIS + pfad, headers={"anonymous-school": SCHULE})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def stunde(e):
    jetzt, weg = {}, {}
    for i in range(1, 8):
        for p in e.get(f"position{i}") or []:
            for ziel, key in ((jetzt, "current"), (weg, "removed")):
                x = p.get(key)
                if x:
                    ziel.setdefault(x["type"], []).append(x)
    def wert(typ, feld="shortName"):
        liste = jetzt.get(typ) or weg.get(typ) or []
        return ", ".join(x.get(feld) or "" for x in liste)
    status = e.get("status") or ""
    klassen = len(jetzt.get("CLASS") or weg.get("CLASS") or [])
    # Sehr viele Klassen = schulweite Veranstaltung, kein Wahlkurs
    event = klassen >= 20
    fach = wert("SUBJECT") or e.get("name") or e.get("lessonText") or e.get("substitutionText") or ("Schulveranstaltung" if event else "Termin")
    return {
        "von": e["duration"]["start"][11:16],
        "bis": e["duration"]["end"][11:16],
        "fach": fach,
        "raum": wert("ROOM"),
        "raum_alt": ", ".join(x.get("shortName") or "" for x in weg.get("ROOM") or []) if jetzt.get("ROOM") else "",
        "ausfall": "CANCEL" in status,
        "geaendert": status != "REGULAR" and "CANCEL" not in status,
        "kurs": klassen > 0 and not event,
        "event": event,
        "hinweis": e.get("substitutionText") or "",
        "lehrer": ", ".join(x.get("shortName") or "" for x in jetzt.get("TEACHER") or []),
        "lehrer_weg": ", ".join(x.get("shortName") or "" for x in weg.get("TEACHER") or []),
        "farbe": e.get("color") or "bfc8cf",
        "platz": e.get("layoutStartPosition") or 0,
    }

def tag(d):
    alle = sorted((stunde(e) for e in d.get("gridEntries") or []), key=lambda s: s["von"])
    alle = [s for s in alle if not s["kurs"] or s["fach"] in MEINE_KURSE]
    da = [s for s in alle if not s["ausfall"] and not s["event"]]
    return {
        "datum": d["date"],
        "beginn": min((s["von"] for s in da), default=None),
        "ende": max((s["bis"] for s in da), default=None),
        "ausfaelle": sum(s["ausfall"] for s in alle),
        "stunden": alle,
    }

def minuten(z):
    return int(z[:2]) * 60 + int(z[3:])

def spuren(stunden):
    """Gleichzeitige Stunden nebeneinander anordnen."""
    gruppen, ende = [], 0
    for s in sorted(stunden, key=lambda s: (s["von"], s["platz"])):
        if not gruppen or minuten(s["von"]) >= ende:
            gruppen.append([])
        gruppen[-1].append(s)
        ende = max(ende, minuten(s["bis"]))
    for g in gruppen:
        bahnen = []
        for s in g:
            i = next((i for i, b in enumerate(bahnen) if b <= minuten(s["von"])), len(bahnen))
            bahnen[i:i + 1] = [minuten(s["bis"])]
            s["bahn"] = i
        for s in g:
            yield s, s["bahn"], len(bahnen)

def text(x, y, t, groesse=20, farbe="#374151", extra=""):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{groesse}" fill="{farbe}" {extra}>{escape(t)}</text>'

def zeichne(tage, montag, heute):
    breite, links, oben, je_min = 1400, 80, 80, 2.15
    start = 7 * 60 + 45
    spaet = [minuten(s["bis"]) for t in tage for s in t["stunden"] if not s["event"]]
    schluss = max([13 * 60 + 45] + spaet)
    spalte = (breite - links - 10) / 5
    hoehe = oben + (schluss - start) * je_min + 20
    y = lambda m: oben + (m - start) * je_min
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {breite} {hoehe:.0f}" width="{breite}" height="{hoehe:.0f}" font-family="Roboto,Arial,sans-serif">',
         f'<rect width="{breite}" height="{hoehe:.0f}" rx="16" fill="#eef0f3"/>',
         text(16, 44, KLASSE, 30, "#111827", 'font-weight="700"')]
    for z in ("08:00", "09:30", "10:00", "11:30", "12:00", "13:30", "14:15", "15:00"):
        if minuten(z) > schluss:
            continue
        yy = y(minuten(z))
        o.append(f'<line x1="{links}" x2="{breite - 10}" y1="{yy:.0f}" y2="{yy:.0f}" stroke="#c9ced6"/>')
        o.append(text(12, yy + 6, z, 18, "#6b7280"))
    nach_datum = {t["datum"]: t for t in tage}
    for n, name in enumerate(("Mo", "Di", "Mi", "Do", "Fr")):
        d = montag + dt.timedelta(days=n)
        x = links + n * spalte
        if d == heute:
            o.append(f'<rect x="{x + 4:.0f}" y="14" width="{spalte - 8:.0f}" height="44" rx="22" fill="#f4613d"/>')
        o.append(text(x + spalte / 2, 44, f"{name} {d:%d.%m.}", 24, "#ffffff" if d == heute else "#4b5563", 'text-anchor="middle" font-weight="700"'))
        for s, bahn, anzahl in spuren((nach_datum.get(str(d)) or {}).get("stunden", [])):
            w = (spalte - 10) / anzahl
            bx = x + 5 + bahn * w
            von, bis = minuten(s["von"]), min(minuten(s["bis"]), schluss)
            if von >= schluss:
                continue
            by, bh = y(von), (bis - von) * je_min - 3
            gruen = s["geaendert"] or s["event"]
            stil = 'text-decoration="line-through"' if s["ausfall"] else ""
            grau = "#9ca3af" if s["ausfall"] else "#4b5563"
            o.append(f'<clipPath id="c{n}{von}{bahn}"><rect x="{bx:.0f}" y="{by:.0f}" width="{w - 4:.0f}" height="{bh:.0f}" rx="6"/></clipPath><g clip-path="url(#c{n}{von}{bahn})">')
            o.append(f'<rect x="{bx:.0f}" y="{by:.0f}" width="{w - 4:.0f}" height="{bh:.0f}" fill="{"#dcf6e8" if gruen else "#ffffff"}"/>')
            o.append(f'<rect x="{bx + 6:.0f}" y="{by + 6:.0f}" width="6" height="{bh - 12:.0f}" rx="3" fill="#{s["farbe"]}"/>')
            tx = bx + 20
            if s["event"]:
                o.append(text(tx, by + 28, "Schul-", 20, "#111827", 'font-weight="700"'))
                o.append(text(tx, by + 52, "veranstaltung", 16, "#111827", 'font-weight="700"'))
                o.append(text(tx, by + 78, f'bis {s["bis"]}', 18))
            else:
                if s["lehrer"]:
                    o.append(text(tx, by + 26, s["lehrer"], 22, grau, 'font-weight="700" ' + stil))
                elif s["lehrer_weg"]:
                    o.append(text(tx, by + 26, s["lehrer_weg"], 22, "#15803d", 'font-weight="700" text-decoration="line-through"'))
                fach = s["fach"]
                platz = max(6, int((w - 28) / 10))
                if len(fach) > platz:
                    fach = fach[:platz - 1] + "…"
                o.append(text(tx, by + 50, fach, 20, grau, stil))
                o.append(text(tx, by + 73, s["raum"], 18, grau, stil))
            if s["ausfall"]:
                o.append(f'<path d="M{bx + w - 24:.0f} {by + 8:.0f}l9 16h-18z" fill="#f87171"/>')
            elif s["geaendert"]:
                o.append(f'<rect x="{bx + w - 28:.0f}" y="{by + 8:.0f}" width="16" height="16" rx="3" fill="#16a05d"/>')
            o.append("</g>")
    o.append("</svg>")
    return "".join(o)

NAMEN = {"D": "Deutsch", "Ma": "Mathe", "E": "Englisch", "Sp": "Sport", "BKu": "Kunst",
         "Mu": "Musik", "Rel": "Religion", "The": "Theater", "Kl": "Klassenstunde", "LB Gew": "Gesellschaft"}

def _min(z):
    return int(z[:2]) * 60 + int(z[3:5])

def aenderungen(tage, heute):
    """Alle Ausfälle und Änderungen ab heute als sprechbare Textzeilen.
    Gleiche Stunden direkt hintereinander (Doppelstunde) werden zusammengefasst."""
    liste = []
    for t in tage:
        d = dt.date.fromisoformat(t["datum"])
        if d < heute:
            continue
        tagname = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")[d.weekday()]
        gruppen = []
        for s in t["stunden"]:
            if not (s["ausfall"] or s["geaendert"]):
                continue
            schluessel = (s["fach"], s["ausfall"], s["raum"], s["raum_alt"], s["lehrer_weg"])
            if gruppen and gruppen[-1]["key"] == schluessel and _min(s["von"]) - _min(gruppen[-1]["bis"]) <= 5:
                gruppen[-1]["n"] += 1
                gruppen[-1]["bis"] = s["bis"]
            else:
                gruppen.append({"key": schluessel, "s": s, "n": 1, "bis": s["bis"]})
        for g in gruppen:
            s, n = g["s"], g["n"]
            name = NAMEN.get(s["fach"], s["fach"])
            vorn = "Doppelstunde " if n == 2 else (f"{n} Stunden " if n > 2 else "")
            if s["ausfall"]:
                text = f"{vorn}{name} entfällt"
            else:
                teile = []
                if s["lehrer_weg"]:
                    teile.append("wird vertreten")
                if s["raum_alt"] and s["raum"] and s["raum"] != s["raum_alt"]:
                    teile.append(f"jetzt in Raum {s['raum']} statt {s['raum_alt']}")
                elif s["raum"] and not teile:
                    teile.append(f"geändert, Raum {s['raum']}")
                text = f"{vorn}{name} " + (", ".join(teile) if teile else "geändert")
            liste.append(f"{tagname} {d:%d.%m.} {s['von']} {text}")
    return liste

def main():
    heute = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
    montag = heute - dt.timedelta(days=heute.weekday())
    if heute.weekday() > 4:  # Wochenende: kommende Woche zeigen
        montag += dt.timedelta(days=7)
    bis = heute + dt.timedelta(days=7)
    zeitraum = f"start={min(montag, heute)}&end={bis}"
    klassen = hole(f"/filter?resourceType=CLASS&timetableType=STANDARD&{zeitraum}")["classes"]
    kid = next(k["class"]["id"] for k in klassen if k["class"]["shortName"].lower() == KLASSE.lower())
    daten = hole(f"/entries?{zeitraum}&resourceType=CLASS&resources={kid}&timetableType=STANDARD")
    tage = sorted((tag(d) for d in daten["days"]), key=lambda t: t["datum"])
    h = next((t for t in tage if t["datum"] == str(heute)), None)
    n = next((t for t in tage if t["datum"] > str(heute) and t["stunden"]), None)
    os.makedirs(os.path.dirname(BILD), exist_ok=True)
    with open(BILD, "w", encoding="utf-8") as f:
        f.write(zeichne(tage, montag, heute))
    neu = aenderungen(tage, heute)
    for t in (h, n):  # Sensor klein halten
        for s_ in (t or {}).get("stunden", []):
            for k in ("farbe", "platz", "bahn"):
                s_.pop(k, None)
    print(json.dumps({"ende": (h or {}).get("ende") or "frei", "heute": h, "naechster": n, "aenderungen": neu}, ensure_ascii=False))

if __name__ == "__main__":
    main()
