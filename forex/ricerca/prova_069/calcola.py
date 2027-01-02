"""Prova 69: calcolo delle versioni A, B, C e della lettura sulle 48 coppie, una coppia alla volta. Seme 69 (nel calcolo non c'è niente di casuale).
  python3 -m forex.ricerca.prova_069.calcola
"""
import json
import subprocess
import traceback
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_069 import comune

QUI, OUT, NY = comune.QUI, comune.OUT, comune.NY
G = pd.bdate_range("2016-01-01", "2024-12-31")
CAL = dati.calendario()
MIN = 540
GIORNI_NERI = ["2016-10-07", "2019-01-03", "2024-08-05"]
DESCR = {"A": "tre valute con tasso piu alto, 1 volta ciascuna", "B": "valute col tasso sopra il dollaro, leva totale 3, max 1 per valuta",
         "C": "tre alte comprate e tre basse vendute, 0.8 ciascuna", "48": "lettura: ognuna delle 48 coppie, lato del tasso piu alto, 1 volta"}


def registra(versione, numeri, esito):
    f = QUI / "varianti.csv"
    commit = subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    r = {"data_ora": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "commit": commit, "versione": versione, "descrizione": DESCR[versione], "seme": 69}
    r.update({k: numeri.get(k, "") for k in ["operazioni", "rendimento_annuo", "discesa_max", "sharpe", "t_robusto", "probabilita"]}); r["esito"] = esito
    pd.DataFrame([r]).to_csv(f, mode="a", header=not f.exists(), index=False)


def sposta_minuti(coppia, r, peso, matrice):
    """Aggiunge alla matrice giorno x minuto il valore aperto di ogni operazione (chiusura di ogni minuto; dopo l'uscita il risultato fatto)."""
    m = pd.DataFrame(np.load(OUT / f"{coppia}_min.npy")).ffill(axis=1).to_numpy(float)
    righe = G.get_indexer(r.index)
    m = m[righe]
    s = spese.scarto(coppia)
    L = r["lato"].to_numpy()[:, None]
    d = r["spesa_diff"].to_numpy()[:, None]
    chiusa = np.where(L > 0, m * (1 - s), m * (1 + d + s))          # chi ha venduto paga la differenza ricomprando
    val = L * (chiusa / r["entrata_netta"].to_numpy()[:, None] - 1)
    if coppia in DOLLARO_DAVANTI:
        val = val * r["pe"].to_numpy()[:, None] / m
    else:
        assert coppia.endswith("USD")
    e0 = (r.index + pd.Timedelta(hours=8)).tz_localize(NY).tz_convert("UTC").tz_localize(None).as_unit("ns").asi8
    me = (pd.DatetimeIndex(r["te"]).as_unit("ns").asi8 - e0) // (60 * 10**9)
    mx = (pd.DatetimeIndex(r["tx"]).as_unit("ns").asi8 - e0) // (60 * 10**9)
    col = np.arange(MIN)[None, :]
    fatto = r["netto"].to_numpy() - r["notte_pagata"].to_numpy() - r["notte_incassata"].to_numpy()
    val = np.where(col >= mx[:, None], fatto[:, None], val)
    val = np.where(col < me[:, None], 0.0, val)
    np.add.at(matrice, righe, np.nan_to_num(val) * peso[:, None])


DOLLARO_DAVANTI = {"USDCAD", "USDCHF", "USDJPY", "USDNOK", "USDSEK"}


def versione(v):
    pesi = comune.pesi(v, G)
    serie = pd.Series(0.0, index=G.append(pd.DatetimeIndex([pd.Timestamp("2025-01-01")])))
    doppia = serie.copy()
    matrice = np.zeros((len(G), MIN))
    ops, senza = [], 0
    for val in comune.NOVE:
        c = comune.coppia_di(val)
        lato = np.sign(pesi[val]) * (1 if val in comune.DIRETTE else -1)
        for mult, dove in ((1.0, serie), (2.0, doppia)):
            r, pezzi = comune.operazioni(c, lato, mult)
            peso = pesi[val].abs().reindex(r.index)
            w = peso.reindex(pezzi["op"]).to_numpy()
            somma = pd.Series(pezzi["v"].to_numpy() * w, index=pd.DatetimeIndex(pezzi["giorno"])).groupby(level=0).sum()
            assert somma.index.isin(dove.index).all()
            dove.loc[somma.index] += somma
            if mult == 1.0:
                compra = pd.DatetimeIndex(np.where(r["lato"] > 0, pd.DatetimeIndex(r["te"]).as_unit("ns").asi8, pd.DatetimeIndex(r["tx"]).as_unit("ns").asi8).astype("datetime64[ns]"))
                f = np.where(r["lato"] > 0, r["forte_entrata"], comune.forti(r["tx"]))
                r["spesa_diff"] = spese.differenza(c, compra, f)
                sposta_minuti(c, r, peso.to_numpy(), matrice)
                r["peso"], r["valuta"] = peso, val
                ops.append(r)
                senza += int(((pesi[val] != 0).sum()) - len(r))
    ops = pd.concat(ops).rename_axis("giorno").reset_index().sort_values(["giorno", "coppia"])
    x = comune.in_calendario(serie[serie != 0], CAL)
    x2 = comune.in_calendario(doppia[doppia != 0], CAL)
    controlla_serie(x)
    return pesi, x, x2, ops, matrice, senza


def leva_massima(ops):
    """Somma dei pesi aperti nel momento di ogni entrata."""
    te = pd.DatetimeIndex(ops["te"]).as_unit("ns").asi8; tx = pd.DatetimeIndex(ops["tx"]).as_unit("ns").asi8
    ev = pd.DataFrame({"t": np.r_[te, tx], "d": np.r_[ops["peso"], -ops["peso"]], "ord": np.r_[np.ones(len(te)), np.zeros(len(tx))]}).sort_values(["t", "ord"])
    return float(ev["d"].cumsum().max())


def conta(ops, x, x2, senza, matrice, e):
    anni = len(CAL) / 260
    w = ops["peso"]
    peggiore = matrice.min(axis=1)
    k = int(np.argmin(peggiore))
    per_valuta = (ops["netto"] * w).groupby(ops["valuta"]).sum()
    netto_anno = lambda s: {int(a): float((1 + s[s.index.year == a]).prod() - 1) for a in range(2016, 2025)}
    return {
        "operazioni": len(ops), "coppie_giorno_saltate": senza, "leva_massima": leva_massima(ops), "somma_netta": float(x.sum()),
        "lordo_medio_pb": float(ops["lordo"].mean() * 1e4), "netto_medio_pb": float(ops["netto"].mean() * 1e4), "spesa_media_pb": float(ops["spesa"].mean() * 1e4),
        "lordo_anno": float((ops["lordo"] * w).sum() / anni), "differenza_e_scarto_anno": float((ops["spesa"] * w).sum() / anni),
        "notte_pagata_totale": float((ops["notte_pagata"] * w).sum()), "notte_incassata_totale": float((ops["notte_incassata"] * w).sum()),
        "slittate": int(ops["slittata"].sum()), "notti_passate": int((ops["notti"] > 0).sum()), "netto_slittate": float((ops.loc[ops["slittata"], "netto"] * w[ops["slittata"]]).sum()),
        "perdita_peggiore_nel_giorno": float(peggiore[k]), "giorno_peggiore_nel_giorno": str(G[k].date()),
        "giorni_neri": {d: float(x.get(pd.Timestamp(d), 0.0)) for d in GIORNI_NERI},
        "giorni_neri_nel_giorno": {d: float(peggiore[G.get_loc(pd.Timestamp(d))]) for d in GIORNI_NERI},
        "peggior_giorno": [str(x.idxmin().date()), float(x.min())],
        "per_valuta": {k_: float(v) for k_, v in per_valuta.items()},
        "lordo_per_anno_pb": {int(a): float(v) for a, v in (ops["lordo"].groupby(pd.DatetimeIndex(ops["giorno"]).year).mean() * 1e4).items()},
        "doppia_rendimento_annuo": float(np.prod(1 + x2.to_numpy()) ** (260 / len(x2)) - 1), "doppia_per_anno": netto_anno(x2),
    }


def main():
    ris, serie, dati_v = {}, {}, {}
    for v in "ABC":
        try:
            pesi, x, x2, ops, matrice, senza = versione(v)
        except Exception:
            registra(v, {}, "errore: " + traceback.format_exc().strip().splitlines()[-1]); raise
        serie[v] = x; dati_v[v] = (x, x2, ops, matrice, senza)
    sh = [sharpe(serie[v]) for v in "ABC"]
    for v in "ABC":
        x, x2, ops, matrice, senza = dati_v[v]
        e = esame(x, sh)
        ris[v] = {**{k: e[k] for k in ["scritta", "motivi", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "per_anno", "mesi_in_guadagno", "giorni_efficaci"]},
                  **conta(ops, x, x2, senza, matrice, e)}
        registra(v, ris[v], e["scritta"])
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10g")
        t = ops[["giorno", "te", "tx", "coppia", "lato", "peso", "lordo", "spesa", "notte_pagata", "notte_incassata", "netto"]].rename(columns={"te": "entrata_utc", "tx": "uscita_utc"})
        t.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8g")

    # lettura sulle 48 coppie
    tassi = spese.tassi().reindex(G, method="ffill")
    colonne, righe = {}, []
    for c in TUTTE:
        lato = pd.Series(np.sign((tassi[c[:3]] - tassi[c[3:]]).round(10)).astype(int), index=G)
        r, pezzi = comune.operazioni(c, lato)
        somma = pezzi.groupby("giorno")["v"].sum()
        x = comune.in_calendario(somma, CAL) if len(somma) else pd.Series(0.0, index=CAL)
        colonne[c] = x
        righe.append({"coppia": c, "operazioni": len(r), "saltate": int((lato != 0).sum()) - len(r), "comprate": int((r["lato"] > 0).sum()), "vendute": int((r["lato"] < 0).sum()),
                      "lordo_medio_pb": r["lordo"].mean() * 1e4, "netto_medio_pb": r["netto"].mean() * 1e4, "spesa_media_pb": r["spesa"].mean() * 1e4,
                      "notte_pagata": r["notte_pagata"].sum(), "notte_incassata": r["notte_incassata"].sum(), "slittate": int(r["slittata"].sum()),
                      "comprate_con_notte": int(((r["lato"] > 0) & (r["notti"] > 0)).sum())})
    sh48 = [sharpe(colonne[c]) for c in TUTTE]
    for riga, c in zip(righe, TUTTE):
        e = esame(colonne[c], sh48 + sh)
        riga.update({"rendimento_annuo": e["rendimento_annuo"], "discesa_max": e["discesa_max"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"],
                     "probabilita": e["probabilita"], "anni_in_perdita": len(e["anni_in_perdita"]), "mesi_in_guadagno": e["mesi_in_guadagno"], "passa": e["passa"]})
    p = pd.DataFrame(righe)
    p.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
    pd.DataFrame(colonne).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g")
    registra("48", {"operazioni": int(p["operazioni"].sum())}, f"coppie in guadagno {(p['rendimento_annuo'] > 0).sum()} su 48; passano {int(p['passa'].sum())}")
    (OUT / "riepilogo.json").write_text(json.dumps(ris, indent=1))
    for v in "ABC":
        r = ris[v]
        print(v, r["scritta"], f"| ops {r['operazioni']} rend {r['rendimento_annuo']*100:.2f}% disc {r['discesa_max']*100:.1f}% sh {r['sharpe']:.2f} t {r['t_robusto']:.2f} p {r['probabilita']:.3f} mesi {r['mesi_in_guadagno']:.1f}")
        print("  anni " + " ".join(f"{a}:{x*100:+.2f}" for a, x in r["per_anno"].items()))
    print("48: in guadagno", int((p["rendimento_annuo"] > 0).sum()), "passano", int(p["passa"].sum()))


if __name__ == "__main__":
    main()
