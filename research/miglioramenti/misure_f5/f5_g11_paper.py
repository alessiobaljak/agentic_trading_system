"""Prova 239, il paper: F5 e G11 metà e metà, dalle equity del paper del bot (regole in research/programma7/DUECENTOTRENTANOVESIMA.md).

Ogni risposta «stato» della macchina (ops/results/*stato*.md) ha l'equity del paper F5 e del paper G11. Da una risposta alla successiva
(una al giorno, dopo il ribilancio della mezzanotte) si prende il rendimento di ciascuna; la miscela è la media (ribilanciata ogni giorno).
Si parte dalla risposta del 15 dicembre 2026 (tutte e due al 300%). Uso: python3 -m research.miglioramenti.misure_f5.f5_g11_paper
"""
import re
from pathlib import Path

QUI = Path(__file__).parent
RIS = QUI.parents[2] / "ops" / "results"
INIZIO = "2026-12-15"
SEZ = {"F5": "## Paper F5", "G11": "## Paper G11"}


def leggi(f: Path):
    testo = f.read_text(encoding="utf-8")
    m = re.search(r"ultimo heartbeat: (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})", testo)
    if not m:
        return None
    eq = {}
    for k, titolo in SEZ.items():
        i = testo.find(titolo)
        if i < 0:
            return None
        e = re.search(r"equity: \*\*\$([0-9,\.]+)\*\*", testo[i:i + 600])
        if not e:
            return None
        eq[k] = float(e.group(1).replace(",", ""))
    return m.group(1), m.group(2), eq


def righe():
    visti = {}
    for f in sorted(RIS.glob("*stato*.md")):
        x = leggi(f)
        if x and x[0] >= INIZIO:
            visti[x[0]] = x            # una sola per giorno: l'ultima del giorno
    return [visti[k] for k in sorted(visti)]


def main():
    r = righe()
    out = ["# F5 e G11 metà e metà nel paper (prova 239)", "",
           "Dalle equity del paper del bot nelle risposte «stato» della macchina (`ops/results/`), una al giorno dopo la mezzanotte; dal",
           f"{INIZIO} (F5 e G11 tutte e due al 300%). La miscela è la media dei rendimenti del giorno (ribilanciata ogni giorno, senza spese",
           "in più). Regole: `research/programma7/DUECENTOTRENTANOVESIMA.md`.", "",
           "| giorno | F5 | G11 | metà e metà | F5 dall'inizio | G11 dall'inizio | metà e metà dall'inizio |", "|---|---|---|---|---|---|---|"]
    cf = cg = cm = 1.0
    for a, b in zip(r, r[1:]):
        rf = b[2]["F5"] / a[2]["F5"] - 1
        rg = b[2]["G11"] / a[2]["G11"] - 1
        rm = (rf + rg) / 2
        cf, cg, cm = cf * (1 + rf), cg * (1 + rg), cm * (1 + rm)
        out.append(f"| {b[0]} | {rf:+.2%} | {rg:+.2%} | {rm:+.2%} | {cf - 1:+.2%} | {cg - 1:+.2%} | {cm - 1:+.2%} |")
    if len(r) < 2:
        out.append("| (ancora nessun giorno intero) | | | | | | |")
    (QUI / "f5_g11_paper.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(out[-1])


if __name__ == "__main__":
    main()
