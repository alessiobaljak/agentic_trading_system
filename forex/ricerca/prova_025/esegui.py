"""Prova 025: la versione unica, le quattro condizioni, i file dei risultati e i conti accanto."""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import esame
from forex.ricerca.prova_025 import motore

QUI = Path(__file__).parent
SEME, GIRI = 25, 200


def registra(stato, numeri=None, nota=""):
    f = QUI / "varianti.csv"
    riga = {"quando_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M"), "versione": "A", "stato": stato,
            "sharpe": "", "t_robusto": "", "anni_in_perdita": "", "rendimento_annuo": "", "nota": nota, **(numeri or {})}
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def misure(x: pd.Series) -> dict:
    v = x.to_numpy(float)
    conto = np.cumprod(1 + v)
    sh, n = esame.sharpe(v), esame.giorni_efficaci(v, 20)
    somma = x.groupby(x.index.year).sum()
    comp = (1 + x).groupby(x.index.year).prod() - 1
    picco = np.maximum(1, np.maximum.accumulate(conto))
    return {"netto_somma": float(v.sum()), "netto_composto": float(conto[-1] - 1), "rendimento_annuo": float(conto[-1] ** (260 / len(v)) - 1), "sharpe": sh,
            "t_robusto": float(sh * np.sqrt(n / 260)), "giorni": len(v), "giorni_efficaci": n, "oscillazione": float(v.std(ddof=1) * np.sqrt(260)),
            "anni_in_perdita": [int(a) for a in somma.index if not (somma[a] > 0 and comp[a] > 0)], "per_anno": {int(a): float(c) for a, c in comp.items()},
            "mesi_in_guadagno": esame.mesi_in_guadagno(x), "discesa_max": float((conto / picco - 1).min())}


def mescolati(m, sig):
    """I posti (cioè i segnali) di ogni valuta rimescolati fra le sue settimane con il posto calcolabile."""
    n = motore.nette()
    p = motore.posti(n)
    validi = {v: [] for v in motore.VALUTE}
    for g, giorno in m.mart.items():
        r = motore.rapporto_di(n, g)
        if r >= pd.Timestamp("2000-01-01") and not motore.in_pausa(g):
            for v in motore.VALUTE:
                if not np.isnan(p.at[r, v]):
                    validi[v].append(giorno)
    caso, out = np.random.default_rng(SEME), []
    for _ in range(GIRI):
        s = sig.copy()
        for v in motore.VALUTE:
            s.loc[validi[v], v] = caso.permutation(sig.loc[validi[v], v].to_numpy())
        x = motore.conto(m, s, tutto=False)
        out.append((esame.sharpe(x), float(x.sum())))
    return np.array(out)


def main():
    registra("avviata")
    try:
        m = motore.Mercato()
        n = motore.nette()
        sig = motore.segnali(n, motore.posti(n), m.mart)
        r = motore.conto(m, sig)
        x = r["netto"]
        e = misure(x)
    except Exception as errore:
        registra("errore", nota=repr(errore)[:200])
        raise
    registra("calcolata", {"sharpe": round(e["sharpe"], 4), "t_robusto": round(e["t_robusto"], 3), "anni_in_perdita": len(e["anni_in_perdita"]),
                           "rendimento_annuo": round(e["rendimento_annuo"], 5)}, "28 coppie, 2000-2015")
    x.rename_axis("giorno").to_csv(QUI / "serie_A.csv", float_format="%.10f")
    pc = r["per_coppia"]
    voci = pc.T.groupby(level=1).sum().T[motore.VOCI]
    op = pd.DataFrame(r["operazioni"]).drop(columns="_conto")
    op["netto"] = op[motore.VOCI].sum(axis=1)
    op.to_csv(QUI / "operazioni_A.csv.gz", index=False, float_format="%.8f")
    righe = []
    for c in motore.GRUPPO:
        y = pc[c]
        s = y.sum(axis=1)
        righe.append({"coppia": c, "contributo_annuo": s.sum() * 260 / len(s), "contributo_totale": s.sum(), **{f"{k}_totale": y[k].sum() for k in motore.VOCI},
                      "sharpe_del_contributo": esame.sharpe(s), "operazioni": int((op["coppia"] == c).sum())})
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    tot = float(x.sum())
    pd.DataFrame([{"valuta": v, "contributo_totale": g, "contributo_annuo": g * 260 / len(x), "quota_del_netto": g / tot if tot else np.nan,
                   "settimane_con_segnale": int((sig[v] != 0).sum())} for v, g in r["per_valuta"].items()]).to_csv(QUI / "per_valuta.csv", index=False, float_format="%.6f")
    alto = misure(motore.conto(m, sig, margine=0.015, tutto=False))
    caso = mescolati(m, sig)
    meta = {k: misure(x[a:b]) for k, a, b in (("2000-2007", "2000", "2007"), ("2008-2015", "2008", "2015"))}
    ottobre = x["2008-10"]
    peggiori = x.nsmallest(8)
    out = {"esame": e, "condizioni": {"1_netto_positivo": bool(e["netto_somma"] > 0 and e["netto_composto"] > 0), "2_sharpe_0_33": bool(e["sharpe"] >= 0.33),
                                      "3_anni_in_perdita_max_4": bool(len(e["anni_in_perdita"]) <= 4), "4_t_2": bool(e["t_robusto"] >= 2)},
           "voci_totali": voci.sum().to_dict(), "voci_annue": (voci.sum() * 260 / len(voci)).to_dict(),
           "voci_per_anno": {int(a): g.sum().to_dict() for a, g in voci.groupby(voci.index.year)}, "meta": meta, "margine_1_5": alto,
           "mescolati": {"giri": GIRI, "meglio_sharpe": int((caso[:, 0] > e["sharpe"]).sum()), "meglio_guadagno": int((caso[:, 1] > tot).sum()),
                         "sharpe_medio": float(caso[:, 0].mean()), "sharpe_95": float(np.quantile(caso[:, 0], .95)), "sharpe_max": float(caso[:, 0].max())},
           "ottobre_2008": float((1 + ottobre).prod() - 1), "ottobre_2008_peggiore": [str(ottobre.idxmin().date()), float(ottobre.min())],
           "15_gennaio_2015": float(x["2015-01-15"]), "giorni_peggiori": {str(d.date()): float(v) for d, v in peggiori.items()},
           "leva_max": r["leva_max"], "operazioni": len(op), "aperte_alla_fine": r["aperte"],
           "operazione_media_netto": float(op["netto"].mean()), "operazione_media_lordo": float(op["cambio"].mean()),
           "giorni_fermi_su_100": float((x == 0).mean() * 100), "settimane": len(sig), "settimane_senza_segnale": int((sig.abs().sum(axis=1) == 0).sum()),
           "guadagno_senza_anno_migliore": float(tot - x.groupby(x.index.year).sum().max()), "anno_migliore": int(x.groupby(x.index.year).sum().idxmax())}
    (QUI / "riassunto.json").write_text(json.dumps(out, indent=1))
    print(out["condizioni"])
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in e.items() if k != "per_anno"})
    print("anni", {k: round(v * 100, 2) for k, v in e["per_anno"].items()})
    print("voci totali", {k: round(v, 4) for k, v in out["voci_totali"].items()})
    print("voci annue", {k: round(v * 100, 3) for k, v in out["voci_annue"].items()})
    for k, v in meta.items():
        print(k, "rend", round(v["rendimento_annuo"] * 100, 2), "sharpe", round(v["sharpe"], 2), "t", round(v["t_robusto"], 2), "somma", round(v["netto_somma"], 3))
    print("margine 1,5: rend", round(alto["rendimento_annuo"] * 100, 2), "sharpe", round(alto["sharpe"], 3), "t", round(alto["t_robusto"], 2), "anni persi", len(alto["anni_in_perdita"]), "composto", round(alto["netto_composto"], 3))
    print("mescolati", out["mescolati"])
    for k in ("ottobre_2008", "ottobre_2008_peggiore", "15_gennaio_2015", "giorni_peggiori", "leva_max", "operazioni", "operazione_media_netto", "operazione_media_lordo",
              "settimane", "settimane_senza_segnale", "giorni_fermi_su_100", "guadagno_senza_anno_migliore", "anno_migliore"):
        print(k, out[k])
    print(pd.read_csv(QUI / "per_valuta.csv").to_string(index=False))


if __name__ == "__main__":
    main()
