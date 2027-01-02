"""Il blocco con il registro e le risposte VERI (sola lettura) e il file delle aperture in una cartella temporanea: chi passa? Il file vero delle aperture non si tocca.
python3 -m forex.revisioni.repro.apertura_028_blocco"""
import re, tempfile
from pathlib import Path
from forex.ricerca import vault as V, scarica as SC
VERO = V.APERTURE; prima = VERO.read_text(); DOM = "dollaro-giorno-banca-centrale"; R = Path(V.__file__).parents[1] / "revisioni"
with tempfile.TemporaryDirectory() as t:
    t = Path(t); V.APERTURE = t / "a.json"; si, no = t / "si.md", t / "no.md"; si.write_text("Verdetto: PASS\n"); no.write_text("Verdetto: FAIL\n"); inc = t / "inc.md"; inc.write_text("Verdetto: INCONCLUSIVE\n")
    def apre(p, f, d=DOM):
        V.APERTURE.unlink(missing_ok=True)
        try: V.segna_apertura(p, "controllo", str(f), d); return True
        except V.PeriodoChiuso: return False
    print("28 con un file PASS", apre(28, si), "| FAIL", apre(28, no), "| INCONCLUSIVE", apre(28, inc), "| file che non c'e'", apre(28, t / "x.md"), "| PASS ma senza nome della domanda", apre(28, si, None))
    nn = [int(m[1]) for m in re.finditer(r"(?m)^\|\s*(\d+)\s*\|", V.REGISTRO.read_text())]
    print("prove nel registro", len(nn), "| si aprono con la domanda della 28", [p for p in nn if apre(p, si)], "| senza domanda", [p for p in nn if apre(p, si, None)], "| con «esame intero: passa»", [p for p in nn if re.search(r"\besame intero: passa\b", V.riga_registro(p), re.I)])
    for f in sorted(R.glob("2027-*.md")): print("28 con", f.name, apre(28, f))
    assert apre(28, si); print("aperta la 28: lette come aperte", [p for p in range(1, 100) if V.aperta(p)], "| nel paper", V.puo_entrare_nel_paper(28)); SC._prendi = lambda *a, **k: (_ for _ in ()).throw(AssertionError("rete"))
    for p in (1, 29, 43):
        try: SC.chiuso(p, ["EURUSD"]); print("PASSA", p)
        except V.PeriodoChiuso: print("scarico per la", p, "rifiutato")
    try: V.segna_apertura(28, "x", str(si), DOM); print("SI RIAPRE")
    except V.PeriodoChiuso as e: print("seconda volta:", e)
assert VERO.read_text() == prima; print("file vero delle aperture intatto:", prima.strip())
