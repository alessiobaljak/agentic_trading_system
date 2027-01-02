"""Apertura della 028: (1) la versione B con la commissione nuova rifatta dalle operazioni salvate il 1° gennaio; (2) il motore con le funzioni sostituite da `prepara(True)` sul 2024 vero
contro quello di sempre; (3) l'eccezione del proprietario con risposte e righe al contrario; (4) quanto distinguono le condizioni del 2025-2026. Solo dati fino al 2024.
python3 -m forex.revisioni.repro.apertura_028_controlli"""
import json, tempfile
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca import dati, esame as E, vault as V
from forex.ricerca.prova_028 import calcolo as C, motore as M, chiuso_028 as K
Q = M.QUI
def conto(x): c = (1 + x).cumprod(); a = (1 + x).groupby(x.index.year).prod() - 1; return dict(totale=round((c.iloc[-1] - 1) * 100, 2), sharpe=round(E.sharpe(x), 3), discesa=round(float((c / c.cummax() - 1).min()) * 100, 2), anni={int(k): round(v * 100, 2) for k, v in a.items()})
for v in "BA":
    o = pd.read_csv(Q / f"operazioni_{v}.csv.gz", parse_dates=["entrata", "uscita"]); vecchia = pd.read_csv(Q / f"serie_{v}.csv", index_col=0, parse_dates=True).netto
    x = vecchia.copy()                                                     # la commissione scende di 0,00003 per la quota: si paga il giorno dell'entrata se si compra la valuta, all'uscita se si vende la coppia
    for r in o.itertuples():
        d = (r.entrata if r.lato == 1 else r.uscita).normalize(); x[d] += 3e-5 * r.peso
    print(v, "rifatta con la commissione nuova", conto(x), "| ordini", len(o))
    e = E.esame(x, [E.sharpe(x)]); print("   t", round(e["t_robusto"], 2), "l'anno", round(e["rendimento_annuo"] * 100, 2))
print("== motore con le funzioni del periodo aperto, sul 2024 vero")
gg = [d for d in M.decisioni() if d.year == 2024]; base = {c: pd.DataFrame([M.operazione(c, a, b) for a, b in M.coppie_di_giorni(gg) if M.operazione(c, a, b)]) for c in M.GRUPPO}
with tempfile.TemporaryDirectory() as t:
    t = Path(t); pr = V.APERTURE, V.REGISTRO, V.DOMANDE, V.STRUMENTI; V.APERTURE = t / "a.json"; V.APERTURE.write_text('{"28": {}}'); M.annunci.cache_clear(); K.prepara(True); err = 0; n = 0
    for c in M.GRUPPO:
        z = pd.DataFrame([r for r in (M.operazione(c, a, b) for a, b in M.coppie_di_giorni(gg)) if r]); n += len(z); assert len(z) == len(base[c]); err = max(err, (z.netto - base[c].netto).abs().max(), (z.g1 - base[c].g1).abs().max())
    print("operazioni", n, "scarto massimo", err, "| riunioni lette", len(K.prepara(True)), "| ordini per tre nelle 15 riunioni", sum(M.per_tre(M.ora_ny(x, 16, 0)) == 3 for g in M.coppie_di_giorni(K.prepara(True)) for x in g), "| giorni fra entrata e uscita", sorted({(b - a).days for a, b in M.coppie_di_giorni(K.prepara(True))}))
    print("== l'eccezione"); V.APERTURE.unlink(); V.REGISTRO, V.DOMANDE, V.STRUMENTI = t / "R.md", t / "f.json", t / "S.md"; V.STRUMENTI.write_text("Verdetto: PASS"); rev = t / "r.md"; rev.write_text("Verdetto: PASS")
    def caso(nome, riga, ris, dom="d", prova=28, r="Verdetto: PASS"):
        V.APERTURE.unlink(missing_ok=True); rev.write_text(r); V.REGISTRO.write_text(riga + "\n"); V.DOMANDE.write_text(json.dumps({"risposte": ris}))
        try: V.segna_apertura(prova, "m", str(rev), dom); print("  APRE   ", nome, "| altre aperte:", [p for p in range(1, 60) if V.aperta(p) and p != prova], "| paper:", V.puo_entrare_nel_paper(prova))
        except Exception as e: print("  rifiuta", nome, "|", type(e).__name__, str(e)[:80])
    si, riga = dict(id="d", prova=28, risposta="Apri il 2025-2026"), "| 28 | x | esame intero: no; eccezione del proprietario |"
    caso("tutto a posto", riga, [si]); caso("revisore FAIL", riga, [si], r="Verdetto: FAIL"); caso("nessuna risposta", riga, []); caso("risposta senza numero della prova", riga, [{k: v for k, v in si.items() if k != "prova"}]); caso("risposta per la 29", riga, [si | {"prova": 29}])
    caso("registro senza la frase", "| 28 | x | esame intero: no |", [si]); caso("frase nella riga di un'altra prova", "| 28 | x | no |\n| 29 | x | eccezione del proprietario |", [si]); caso("RISPOSTA NEGATIVA", riga, [si | {"risposta": "No, tienila da parte"}]); caso("REGISTRO AL CONTRARIO", "| 28 | x | esame intero: no; nessuna eccezione del proprietario |", [si])
    V.APERTURE, V.REGISTRO, V.DOMANDE, V.STRUMENTI = pr
print("== quanto distinguono le condizioni del 2025-2026 (15 riunioni prese a caso dalle 71 del 2016-2024, zero dove la B non aveva operazioni)")
s = pd.read_csv(Q / "per_evento.csv", parse_dates=["data"]).query("versione=='B'").set_index("data").netto.reindex(M.decisioni()).fillna(0).to_numpy() ; r = np.random.default_rng(7)
def passa(v, n=100000):
    x = r.choice(v, (n, 15)); c = np.cumprod(1 + x, 1); a, b = c[:, 7] - 1, c[:, -1] / c[:, 7] - 1; f = np.hstack([np.ones((n, 1)), c]); dd = (f / np.maximum.accumulate(f, 1) - 1).min(1)
    m, q = x.sum(1) / 476, (x ** 2).sum(1) / 476; sh = m / np.sqrt(q - m ** 2) * 260 ** .5; return np.mean((a > 0) & (b > 0) & (sh >= .40) & (dd >= -.075)).round(3)
print("se il guadagno resta quello del 2016-2024:", passa(s), "| se vale la meta':", passa(s - s.mean() / 2), "| se il guadagno vero e' zero:", passa(s - s.mean()))
