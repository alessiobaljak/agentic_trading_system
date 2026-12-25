"""Misura in avanti, a tavolino: le monete di F5 segnate nei fatti gravi prima del lunedì (idea 320 del registro).

Regole in research/programma7/MIGLIORARE_F5.md, sezione «Le misure in avanti», scritte il 25 dicembre 2026 prima del primo lunedì che conta (28 dicembre).
Non tocca paper, demo né F5. Si lancia il lunedì mattina (salva i pesi di F5 del lunedì) e in qualunque altro giorno; la chiama anche `folla_avanti.py`.
Uso: python3 -m research.miglioramenti.misure_f5.ombra_fatti_gravi"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from research.notizie.fatti_gravi_misura import leggi_foglio, soglia_t_anticipata

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]
FOGLI = RADICE / "research" / "notizie" / "fatti_gravi"
PAPER = RADICE / "research" / "programma6" / "paper" / "paper.json"
PESI = QUI / "ombra_fatti_gravi_pesi.json"
PRIMO = date(2026, 12, 28)
CASI_MINIMI, CASI_GIUDIZIO, CASI_FINE = 15, 40, 80
GUADAGNO_MINIMO, GIUSTE_MINIME = 0.01, 0.55


def salva_pesi(paper: dict, prima: dict) -> dict:
    """I pesi di F5 del lunedì in corso, scritti la prima volta che si vedono e poi mai cambiati."""
    f = (paper.get("adesso") or {}).get("F5") or {}
    lun = f.get("lunedi")
    if lun and date.fromisoformat(lun) >= PRIMO and lun not in prima:
        prima = {**prima, lun: {"long": f.get("long") or {}, "short": f.get("short") or {}}}
    return prima


def segnate(lunedi: date, fogli: Path = FOGLI) -> dict:
    """{moneta: direzione} dai fogli dei 7 giorni prima del lunedì (dal lunedì prima alla domenica): l'ultima lettura vince."""
    out = {}
    for k in range(7, 0, -1):
        f = fogli / f"{lunedi - timedelta(days=k):%Y-%m-%d}.md"
        if f.exists():
            for c in leggi_foglio(f.read_text(encoding="utf-8")):
                out[c["moneta"]] = c["direzione"]
    return out


def casi_del_lunedi(lun: str, pesi: dict, segni: dict, rendimento) -> list:
    """Un caso per ogni comprata segnata «giù» e ogni venduta segnata «su»: il suo rendimento della settimana meno la media delle altre dello stesso
    lato non segnate contro. «vantaggio»: quanto si sarebbe guadagnato a non averla (positivo = la regola aiuta)."""
    out = []
    for lato, contro, verso in (("long", "giù", -1.0), ("short", "su", 1.0)):
        monete = list(pesi[lato])
        cattive = [s for s in monete if segni.get(s) == contro]
        altre = [x for x in (rendimento(s) for s in monete if s not in cattive) if x is not None]
        for s in cattive:
            r = rendimento(s)
            if r is not None and altre:
                out.append({"lunedi": lun, "moneta": s, "lato": lato, "rendimento": r, "altre": float(np.mean(altre)), "vantaggio": verso * (r - float(np.mean(altre)))})
    return out


def giudizio(v: list) -> str:
    n = len(v)
    if n < CASI_MINIMI:
        return f"in corso ({n} casi, si comincia a leggere da {CASI_MINIMI})"
    m, t = float(np.mean(v)), float(np.mean(v) / (np.std(v, ddof=1) / np.sqrt(n)))
    soglia = 2.0 if n >= CASI_GIUDIZIO else soglia_t_anticipata(n, True)
    if m >= GUADAGNO_MINIMO and t >= soglia and np.mean(np.array(v) > 0) >= GIUSTE_MINIME:
        return "serve"
    return "non serve: la misura si ferma" if n >= CASI_FINE else "in corso"


def main() -> int:
    from research.programma6 import seconda as sc
    pesi = json.loads(PESI.read_text()) if PESI.exists() else {}
    nuovi = salva_pesi(json.loads(PAPER.read_text()), pesi)
    if nuovi != pesi:
        PESI.write_text(json.dumps(nuovi, ensure_ascii=False, indent=1) + "\n")
    casi, in_attesa = [], []
    pan = sc.pannello() if nuovi else None
    for lun, p in sorted(nuovi.items()):
        d = date.fromisoformat(lun)
        g = int(sc.giorno(d.year, d.month, d.day)) - pan["t0"]
        segni = segnate(d)
        if g + 6 >= pan["open"].shape[0]:              # la domenica non è ancora nell'archivio
            in_attesa.append((lun, sorted(s for s in p["long"] if segni.get(s) == "giù"), sorted(s for s in p["short"] if segni.get(s) == "su")))
            continue

        def rendimento(s):
            if s not in pan["simboli"]:
                return None
            j = pan["simboli"].index(s)
            a, chiusure = pan["open"][g, j], pan["close"][g:g + 7, j]
            buone = chiusure[np.isfinite(chiusure)]    # moneta tolta a metà settimana: l'ultimo prezzo
            return float(buone[-1] / a - 1) if np.isfinite(a) and len(buone) else None
        casi += casi_del_lunedi(lun, p, segni, rendimento)
    v = [c["vantaggio"] for c in casi]
    n = len(v)
    t = float(np.mean(v) / (np.std(v, ddof=1) / np.sqrt(n))) if n > 1 and np.std(v) > 0 else float("nan")
    righe = ["# F5 senza le monete segnate contro nei fatti gravi: misura in avanti (idea 320)", "",
             "Regole: `research/programma7/MIGLIORARE_F5.md`. Vantaggio positivo = era meglio non averla.", "",
             f"Lunedì salvati: {len(nuovi)}; casi con la settimana finita: {n}" + (f"; vantaggio medio {np.mean(v):+.2%}, t {t:.2f}, giuste {np.mean(np.array(v) > 0):.0%}" if n else "")
             + f". **Giudizio: {giudizio(v)}**.", "", "| lunedì | moneta | lato | rendimento | le altre | vantaggio |", "|---|---|---|---|---|---|"]
    righe += [f"| {c['lunedi']} | {c['moneta']} | {'comprata, segnata giù' if c['lato'] == 'long' else 'venduta, segnata su'} | {c['rendimento']:+.2%} | {c['altre']:+.2%} | {c['vantaggio']:+.2%} |" for c in casi]
    righe += [f"| {lun} | in attesa della domenica: comprate «giù» {', '.join(a) or 'nessuna'}; vendute «su» {', '.join(b) or 'nessuna'} | | | | |" for lun, a, b in in_attesa]
    (QUI / "ombra_fatti_gravi.md").write_text("\n".join(righe) + "\n")
    print(f"[ombra_fatti_gravi] {righe[4]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
