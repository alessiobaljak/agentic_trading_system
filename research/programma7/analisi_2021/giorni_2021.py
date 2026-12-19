"""G1 al 300% nel 2021, giorno per giorno: il risultato del giorno, Bitcoin, e per i giorni in perdita le monete che hanno perso di più.

Richiesta del proprietario, 19 dicembre 2026: «focalizzati solo sul 2021 su tutti i gg in perdita analizza le singole monete e cerca di capire cosa
è successo [...] condividi con me il 2021 giorno per giorno cosa è successo e per quelli in perdita quali hanno perso». Fonti: il rendimento del giorno di
G1 (`risultati_duecentocinquantasettesima/base_G1.csv.gz`, motore orario della prova 257, 300%, con spese, funding e stop del conto vero), le candele di
ogni posizione (`risultati_duecentosettantaduesima/candele_posizioni_G1.csv.gz`: lato, peso, chiusura del giorno dalle 00:00) e la chiusura di Bitcoin
dal pannello dello sviluppo. Il contributo di una moneta è peso × chiusura del giorno (prezzo, senza spese e funding). Solo descrittivo.
Uso: python3 -m research.programma7.analisi_2021.giorni_2021
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
P7 = QUI.parent
INIZIO, FINE = 18631, 18992          # 4 gennaio - 31 dicembre 2021 (giorni dall'epoca)


def data(g: int) -> str:
    return pd.Timestamp(int(g) * 86400, unit="s").strftime("%d/%m")


def main() -> int:
    from research.src import vault
    base = pd.read_csv(P7 / "risultati_duecentocinquantasettesima" / "base_G1.csv.gz", index_col=0)["rendimento"]
    c = pd.read_csv(P7 / "risultati_duecentosettantaduesima" / "candele_posizioni_G1.csv.gz")
    c = c[(c.giorno >= INIZIO) & (c.giorno <= FINE)].copy()
    c["contributo"] = c["peso_300"] * c["chiusura"]
    p = vault.pannello_sviluppo()
    sim = list(p["simboli"])
    t0 = int(p["t0"])
    j = sim.index("BTCUSDT")
    chiusure = np.asarray(p["close"])[:, j]
    aperture = np.asarray(p["open"])[:, j]
    righe, perdenti = [], []
    for g in range(INIZIO, FINE + 1):
        if g not in base.index:
            continue
        k = g - t0
        btc = float(chiusure[k] / aperture[k] - 1) if 0 <= k < len(chiusure) else float("nan")
        x = c[c.giorno == g]
        lunghi, corti = x[x.lato == "comprata"], x[x.lato == "venduta"]
        r = float(base.loc[g])
        riga = {"giorno": int(g), "data": data(g), "g1": r, "btc": btc, "lato_comprato": float(lunghi.contributo.sum()),
                "lato_venduto": float(corti.contributo.sum()), "monete": int(len(x))}
        if r < 0 and len(x):
            peggiori = x.nsmallest(3, "contributo")
            riga["peggiori"] = [(m, l, float(w), float(ch), float(ct)) for m, l, w, ch, ct in
                                peggiori[["moneta", "lato", "peso_300", "chiusura", "contributo"]].itertuples(index=False)]
            for m, l, w, ch, ct in peggiori[["moneta", "lato", "peso_300", "chiusura", "contributo"]].itertuples(index=False):
                perdenti.append({"giorno": int(g), "moneta": m, "lato": l, "contributo": float(ct), "chiusura": float(ch)})
        righe.append(riga)
    d = pd.DataFrame(righe)
    neg = d[d.g1 < 0]
    pdf = pd.DataFrame(perdenti)
    riassunto = {
        "giorni": int(len(d)), "in_perdita": int(len(neg)),
        "perdita_media": float(neg.g1.mean()), "guadagno_medio": float(d[d.g1 > 0].g1.mean()),
        "nei_giorni_in_perdita_perde_il_lato_comprato": int((neg.lato_comprato < 0).sum()),
        "nei_giorni_in_perdita_perde_il_lato_venduto": int((neg.lato_venduto < 0).sum()),
        "perdita_media_dal_lato_comprato": float(neg.lato_comprato.mean()),
        "perdita_media_dal_lato_venduto": float(neg.lato_venduto.mean()),
        "giorni_in_perdita_con_bitcoin_su_oltre_3": int((neg.btc > 0.03).sum()),
        "giorni_in_perdita_con_bitcoin_giu_oltre_3": int((neg.btc < -0.03).sum()),
        "giorni_in_perdita_con_bitcoin_fra_meno3_e_3": int(((neg.btc >= -0.03) & (neg.btc <= 0.03)).sum()),
        "g1_medio_quando_bitcoin_sale_oltre_3": float(d[d.btc > 0.03].g1.mean()),
        "g1_medio_quando_bitcoin_scende_oltre_3": float(d[d.btc < -0.03].g1.mean()),
        "g1_medio_quando_bitcoin_fermo": float(d[(d.btc >= -0.03) & (d.btc <= 0.03)].g1.mean()),
    }
    if len(pdf):
        cont = pdf.groupby("moneta").agg(volte=("giorno", "count"), punti=("contributo", "sum")).sort_values("punti")
        riassunto["monete_piu_spesso_fra_le_peggiori"] = [(m, int(v), float(pt)) for m, (v, pt) in cont.head(15).iterrows()]
        riassunto["peggiori_dal_lato_venduto"] = int((pdf.lato == "venduta").sum())
        riassunto["peggiori_dal_lato_comprato"] = int((pdf.lato == "comprata").sum())
    mesi = d.assign(mese=pd.to_datetime(d.giorno * 86400, unit="s").dt.month).groupby("mese").agg(
        giorni_in_perdita=("g1", lambda s: int((s < 0).sum())), g1_mese=("g1", lambda s: float((1 + s).prod() - 1)),
        btc_mese=("btc", lambda s: float((1 + s).prod() - 1)))
    (QUI / "riassunto_2021.json").write_text(json.dumps(riassunto, ensure_ascii=False, indent=1))
    d.to_csv(QUI / "giorni_2021.csv", index=False)
    # il foglio da leggere
    L = ["# G1 nel 2021, giorno per giorno", "",
         "G1 al 300% (motore orario della prova 257, con spese, funding e stop del conto vero). «Bitcoin» è il suo movimento dalle 00:00 alle 24:00. "
         "«Lato comprato» e «lato venduto» sono quanto hanno fatto, in punti del conto, le monete comprate e quelle vendute (solo prezzo). Per i giorni in "
         "perdita, le tre monete che hanno tolto di più: nome, comprata o venduta, movimento del giorno, punti tolti al conto.", "",
         "## I mesi", "", "| mese | giorni in perdita | G1 nel mese | Bitcoin nel mese |", "|---|---|---|---|"]
    nomi = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
    for m, x in mesi.iterrows():
        L.append(f"| {nomi[m - 1]} | {x.giorni_in_perdita} | {x.g1_mese * 100:+.1f}% | {x.btc_mese * 100:+.1f}% |")
    L += ["", "## Ogni giorno", "", "| giorno | G1 | Bitcoin | lato comprato | lato venduto | chi ha tolto di più (nei giorni in perdita) |",
          "|---|---|---|---|---|---|"]
    for _, x in d.iterrows():
        chi = ""
        if x.g1 < 0 and isinstance(x.get("peggiori"), list):
            chi = "; ".join(f"{m.replace('USDT', '')} {'comprata' if l == 'comprata' else 'venduta'} {ch * 100:+.0f}% ({ct * 100:+.1f})"
                            for m, l, w, ch, ct in x.peggiori)
        L.append(f"| {x.data} | {x.g1 * 100:+.2f}% | {x.btc * 100:+.1f}% | {x.lato_comprato * 100:+.1f} | {x.lato_venduto * 100:+.1f} | {chi} |")
    (QUI / "G1_2021_GIORNO_PER_GIORNO.md").write_text("\n".join(L) + "\n")
    print(json.dumps({k: v for k, v in riassunto.items() if not isinstance(v, list)}, ensure_ascii=False))
    print("monete più spesso fra le peggiori:", riassunto.get("monete_piu_spesso_fra_le_peggiori", [])[:10])
    print(mesi.round(3).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
