"""Prova 364: legge i controlli di minuti.py. Informazione sui dati, non una versione. Scrive controllo_dati.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/prova_364")
import motore as M
from stock.ricerca.prova_001.esame import misure

D = M.Dati()
TMP = M.OUT / "tmp"
pos = {d: k for k, d in enumerate(D.cal)}
m = pd.DataFrame([json.loads(r) for r in (TMP / "minuti.jsonl").read_text().splitlines()]).drop_duplicates(["simbolo", "giorno", "limite"], keep="last")
out = {}
for nome in ("A", "B", "A_facili"):
    f = pd.read_parquet(TMP / f"casi_{nome}.parquet")
    f["giorno"] = f.entrata.dt.strftime("%Y-%m-%d")
    f["limite"] = f.prezzo_grezzo.where(~f.apertura_sopra, f.limite_grezzo)
    j = f.merge(m, on=["simbolo", "giorno", "limite"], how="left")
    senza = j.n.fillna(0) == 0
    tocca = j.massimo > j.limite * (1 + 1e-9)
    no = j[~senza & ~tocca]
    sopra = j[~senza & j.apertura_sopra]
    scarto = sopra.primo / sopra.prezzo_grezzo - 1
    quote = j.valore / j.prezzo_grezzo
    out[nome] = dict(riempimenti=len(j), senza_minuti=int(senza.sum()), massimo_al_minuto_non_sopra=len(no),
                     non_confermati=[(x.simbolo, x.giorno, round(x.limite, 2), x.massimo) for x in no.itertuples()][:15],
                     senza_minuti_casi=[(x.simbolo, x.giorno) for x in j[senza].itertuples()][:15],
                     volume_sopra_minore_di_10_volte_le_quote=int((j.vol_sopra < 10 * quote).sum()),
                     mai_un_minuto_intero_sopra=int((j.vol_tutto_sopra == 0).sum()), aperture_sopra=len(sopra),
                     primo_minuto_contro_prezzo_medio=float(scarto.mean()), primo_minuto_contro_prezzo_mediano=float(scarto.median()),
                     primo_minuto_oltre_1_per_cento_sotto=int((scarto < -0.01).sum()))
    if nome == "A":
        via = pd.concat([no, j[senza]])
        esclusi = frozenset((pos[x.entrata], x.col) for x in via.itertuples())
        # 30 operazioni piu' estreme
        est = j.reindex(j.resa.abs().sort_values(ascending=False).index).head(30)
        out["estremi_30"] = dict(confermati=int(((est.massimo > est.limite) & (est.n > 0)).sum()), casi=[(x.simbolo, x.giorno, round(float(x.resa), 2)) for x in est.itertuples()])
        # aste d'apertura delle ricompre
        aste = {}
        for r in (TMP / "aste.jsonl").read_text().splitlines():
            x = json.loads(r)
            aste.update({(s, x["giorno"]): p for s, p in x["prezzi"].items()})
        diff, guasti = [], 0
        for x in f[f.motivo == "uscita"].itertuples():
            s = D.serie[(x.anno, x.col)]["righe"].get(pos[x.uscita])
            asta = aste.get((x.simbolo, x.uscita.strftime("%Y-%m-%d")))
            if asta is None or s is None:
                guasti += 1
                continue
            diff.append(asta / (s[0] * s[2] / s[1]) - 1)
        d = np.array(diff)
        out["ricompre_asta_contro_apertura"] = dict(confrontate=len(d), senza_asta=guasti, media=float(d.mean()), mediana=float(np.median(d)),
                                                    media_tagliata_al_20=float(d[np.abs(d) < 0.2].mean()), oltre_1_per_cento=int((np.abs(d) > 0.01).sum()),
                                                    oltre_10_per_cento=int((np.abs(d) > 0.1).sum()))

r = M.simula(D, 0.05, esclusi=esclusi)
x = misure(r["rend"])
out["A_senza_i_non_confermati"] = dict(tolti=len(esclusi), operazioni=len(r["fatti"]), annuo=x["annuo_composto"], discesa=x["discesa_max"], sharpe=x["sharpe"])
s = json.loads((TMP / "salti_azioni.json").read_text())
out["salti"] = dict(controllati=len(s), con_frazionamento_dichiarato=[(x["simbolo"], x["giorno"], x["corretto"], list(x["azioni"])) for x in s if x["azioni"]])
(M.PROVA / "controllo_dati.json").write_text(json.dumps(out, indent=1, default=float))
print("fatto")
