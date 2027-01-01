"""Prova 034: dal registro delle operazioni al conto (gruppi e coppie da sole), esame e file di uscita.

  python3 -m forex.ricerca.prova_034.conto"""
from __future__ import annotations
import json
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import INCROCI, PRINCIPALI, TUTTE
from forex.ricerca.esame import esame, sharpe, mesi_in_guadagno
from forex.ricerca.prova_034 import motore
from forex.ricerca.vault import controlla_serie

QUI = Path(__file__).parent
GRUPPO = PRINCIPALI + INCROCI
GRUPPI = {"28": GRUPPO, "altre20": [c for c in TUTTE if c not in GRUPPO], "48": list(TUTTE)}
QUOTA, TETTO = 0.5, 5.0
CAL = dati.calendario()


def leggi() -> pd.DataFrame:
    d = pd.concat([pd.read_parquet(motore.FUORI / f"op_{c}.parquet") for c in TUTTE if (motore.FUORI / f"op_{c}.parquet").exists()], ignore_index=True)
    d["giorno_entrata"] = motore.giorno_scambio(d["entrata"])
    return d


def quote(op: pd.DataFrame, quota: float = QUOTA) -> tuple[np.ndarray, float, dict]:
    """Quota di ogni operazione con il tetto di 5 volte; massimo aperto e massima esposizione netta per valuta."""
    t_in, t_out = motore.ns(op["entrata"]), motore.ns(op["uscita"])
    ordine = np.lexsort((op["coppia"].to_numpy(), t_in)); out = np.zeros(len(op)); aperte = []; massimo = 0.0; netta = {}; val = {}
    coppie, lati = op["coppia"].to_numpy(), op["lato"].to_numpy(); k = 0
    while k < len(ordine):
        h = k
        while h < len(ordine) and t_in[ordine[h]] == t_in[ordine[k]]: h += 1
        t = t_in[ordine[k]]; restano = []
        for x in aperte:
            if t_out[x] > t: restano.append(x)
            else:
                for v, segno in ((coppie[x][:3], 1), (coppie[x][3:], -1)): val[v] -= segno * lati[x] * out[x]
        aperte = restano
        libero = max(0.0, TETTO - sum(out[x] for x in aperte)); q = min(quota, libero / (h - k))
        for x in ordine[k:h]:
            out[x] = q
            if q > 0:
                aperte.append(x)
                for v, segno in ((coppie[x][:3], 1), (coppie[x][3:], -1)): val[v] = val.get(v, 0.0) + segno * lati[x] * q
        massimo = max(massimo, sum(out[x] for x in aperte))
        for v, e in val.items(): netta[v] = max(netta.get(v, 0.0), abs(e))
        k = h
    return out, massimo, netta


def giornaliero(op: pd.DataFrame) -> pd.DataFrame:
    """Per ogni operazione e giorno di scambio: il guadagno per unità di posizione (base, differenza doppia, lira con 20 punti in più)."""
    semplici = op[op["giorno_uscita"] == op["giorno_entrata"]]
    righe = [pd.DataFrame({"id": semplici.index, "giorno": semplici["giorno_uscita"], "base": semplici["netto_prezzi"],
                           "doppia": semplici["netto_prezzi_doppia"], "lira": semplici["netto_prezzi"]})]
    extra = []
    for c, g in op[op["giorno_uscita"] > op["giorno_entrata"]].groupby("coppia"):
        m = motore.carica(c); gm = motore.giorno_scambio(m.index); chiusure = m["c"].groupby(gm).last()
        for i, r in g.iterrows():
            prima = 0.0
            for giorno in pd.bdate_range(r["giorno_entrata"], r["giorno_uscita"] - pd.Timedelta(days=1)):
                mark = chiusure[chiusure.index <= giorno].iloc[-1]
                valore = r["lato"] * (mark / r["prezzo_entrata_netto"] - 1) * r["fattore_cambio"] if mark > 0 else prima
                n = spese.notte(c, [giorno], int(r["lato"]))[0]
                giro = spese.notte(c, [giorno], 1)[0]
                lira = -0.20 / 360 * (3 if giorno.dayofweek == (3 if c in spese.GIOVEDI else 2) else 1) if c in ("USDTRY", "EURTRY") and r["lato"] > 0 else 0.0
                extra.append((i, giorno, valore - prima + n, valore - prima + n, valore - prima + n + lira)); prima = valore
            extra.append((i, r["giorno_uscita"], r["netto_prezzi"] - prima, r["netto_prezzi_doppia"] - prima, r["netto_prezzi"] - prima))
    if extra: righe.append(pd.DataFrame(extra, columns=["id", "giorno", "base", "doppia", "lira"]))
    d = pd.concat(righe, ignore_index=True)
    d["giorno"] = CAL[np.minimum(CAL.searchsorted(d["giorno"]), len(CAL) - 1)]
    return d


def serie(g: pd.DataFrame, q: pd.Series, colonna: str) -> pd.Series:
    return (g[colonna] * q.reindex(g["id"]).to_numpy()).groupby(g["giorno"]).sum().reindex(CAL, fill_value=0.0)


def nel_giorno(op: pd.DataFrame, q: pd.Series) -> pd.Series:
    """Perdita peggiore dentro ogni giorno di scambio, minuto per minuto (posizioni aperte e chiuse nel giorno)."""
    tempi, passi = [], []
    for c, g in op.groupby("coppia"):
        m = motore.carica(c); t, chiusura = motore.ns(m.index), m["c"].to_numpy()
        for i, r in g.iterrows():
            a, b = int(r["i"]), int(r["j"])
            v = r["lato"] * (chiusura[a:b] / r["prezzo_entrata_netto"] - 1) * r["fattore_cambio"]
            v = np.append(v, r["netto_prezzi"] + r["notte"]) * q[i]
            tempi.append(t[a:b + 1]); passi.append(np.diff(v, prepend=0.0))
    d = pd.DataFrame({"t": np.concatenate(tempi), "x": np.concatenate(passi)}).groupby("t", sort=True)["x"].sum()
    istanti = pd.DatetimeIndex(d.index.to_numpy().astype("datetime64[us]"))
    giorno = motore.giorno_scambio(istanti)
    cammino = pd.Series(d.to_numpy(), index=giorno).groupby(level=0).cumsum()
    return cammino.groupby(level=0).min().clip(upper=0)


def composto(x: pd.Series) -> tuple[float, float]:
    c = np.cumprod(1 + x.to_numpy())
    return float(c[-1] ** (260 / len(x)) - 1), float((c / np.maximum(1, np.maximum.accumulate(c)) - 1).min())


def main() -> None:
    op = leggi(); ris = {}; righe_var = []; coppie_righe = []
    for v, (n, minimo, k) in motore.VERSIONI.items():
        tutto = op[op["versione"] == v]
        g_tutto = giornaliero(tutto)
        for nome, lista in GRUPPI.items():
            s = tutto[tutto["coppia"].isin(lista)]
            q, massimo, netta = quote(s); q = pd.Series(q, index=s.index)
            g = g_tutto[g_tutto["id"].isin(s.index)]
            x, doppia, lira = serie(g, q, "base"), serie(g, q, "doppia"), serie(g, q, "lira")
            controlla_serie(x)
            presi = s[q > 0]; peso = q[q > 0]
            r = {"serie": x, "doppia": doppia, "lira": lira, "massimo": massimo, "netta": netta, "operazioni": len(presi), "senza_spazio": int((q == 0).sum()),
                 "ridotte": int(((q > 0) & (q < QUOTA - 1e-12)).sum()), "lordo_medio": presi["lordo"].mean(), "netto_medio": (presi["netto_prezzi"] + presi["notte"]).mean(),
                 "lordo_pesato": float((presi["lordo"] * peso).sum()), "differenza_pagata": float((presi["dif"] * peso).sum()), "scarto_pagato": float((presi["scarto_tot"] * peso).sum()),
                 "notte_pagata": float((presi["notte"].clip(upper=0) * peso).sum()), "notte_incassata": float((presi["notte"].clip(lower=0) * peso).sum()),
                 "con_notte": int((presi["notte"] != 0).sum())}
            if nome == "28":
                d = nel_giorno(presi, q); r["nel_giorno"] = d
                x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
                fuori = tutto[["entrata", "uscita", "coppia", "lato", "lordo"]].copy()
                fuori["netto"] = tutto["netto_prezzi"] + tutto["notte"]; fuori["notte"] = tutto["notte"]; fuori["quota_nel_gruppo"] = q.reindex(tutto.index).fillna(0.0)
                fuori.rename(columns={"entrata": "entrata_utc", "uscita": "uscita_utc"}).sort_values(["entrata_utc", "coppia"]).to_csv(
                    QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f", compression={"method": "gzip", "mtime": 0})
            ris[(v, nome)] = r
        # coppie da sole, una volta il conto
        sole, sh = {}, {}
        for c in TUTTE:
            s = tutto[tutto["coppia"] == c]
            q = pd.Series(quote(s, 1.0)[0], index=s.index)
            sole[c] = serie(g_tutto[g_tutto["id"].isin(s.index)], q, "base"); sh[c] = sharpe(sole[c])
        quota28 = {}
        for nome_g in ("28", "altre20"):
            s = tutto[tutto["coppia"].isin(GRUPPI[nome_g])]; q = pd.Series(quote(s)[0], index=s.index)
            quota28[nome_g] = (q * (s["netto_prezzi"] + s["notte"])).groupby(s["coppia"]).sum()
        for c in TUTTE:
            s = tutto[tutto["coppia"] == c]; x = sole[c]
            rend, disc = composto(x)
            e = esame(x, list(sh.values())) if x.abs().sum() > 0 else None
            anni = (1 + x).groupby(x.index.year).prod() - 1
            nome_g = "28" if c in GRUPPO else "altre20"
            coppie_righe.append({"versione": v, "coppia": c, "gruppo": nome_g, "operazioni": len(s), "lordo_medio": s["lordo"].mean(),
                                 "netto_medio": (s["netto_prezzi"] + s["notte"]).mean(), "differenza_pagata": s["dif"].sum(), "scarto_pagato": s["scarto_tot"].sum(),
                                 "notte_pagata": s["notte"].clip(upper=0).sum(), "notte_incassata": s["notte"].clip(lower=0).sum(),
                                 "totale_composto": float((1 + x).prod() - 1), "rendimento_annuo": rend, "discesa": disc, "sharpe": sh[c],
                                 "t_robusto": e["t_robusto"] if e else 0.0, "probabilita_su_48": e["probabilita"] if e else 0.0,
                                 "anni_in_perdita": len(e["anni_in_perdita"]) if e else 9, "esame": e["scritta"] if e else "nessuna operazione",
                                 "somma_nel_suo_gruppo": float(quota28[nome_g].get(c, 0.0))})
        if v == "V1":
            pd.DataFrame(sole).rename_axis("giorno").to_csv(QUI / "serie_coppie_V1.csv.gz", float_format="%.10f", compression={"method": "gzip", "mtime": 0})
    pd.DataFrame(coppie_righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.8f")

    var = QUI / "varianti.csv"; ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")
    for nome in GRUPPI:
        sh = [sharpe(ris[(v, nome)]["serie"]) for v in motore.VERSIONI]
        for v, (n, minimo, k) in motore.VERSIONI.items():
            r = ris[(v, nome)]; e = esame(r["serie"], sh); r["esame"] = e
            r["esame_doppia"] = esame(r["doppia"], sh); r["esame_lira"] = esame(r["lira"], sh)
            righe_var.append({"ora_utc": ora, "versione": v, "lettura": nome, "decide": int(v == "V1" and nome == "28"), "N": n, "K": k, "operazioni": r["operazioni"],
                              "rendimento_annuo": e["rendimento_annuo"], "discesa": e["discesa_max"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"],
                              "probabilita": e["probabilita"], "esito": e["scritta"]})
    pd.DataFrame(righe_var).to_csv(var, mode="a", header=not var.exists(), index=False, float_format="%.6f")

    for (v, nome), r in ris.items():
        e = r["esame"]; x = r["serie"]
        out = {k: (round(float(val), 7) if isinstance(val, (float, np.floating)) else val) for k, val in r.items()
               if k not in ("serie", "doppia", "lira", "esame", "esame_doppia", "esame_lira", "nel_giorno", "netta")}
        out.update({k: e[k] for k in ("scritta", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "mesi_in_guadagno", "per_anno", "giorni_efficaci")})
        out["somma_netta"] = float(x.sum())
        out["doppia"] = {k: r["esame_doppia"][k] for k in ("scritta", "rendimento_annuo", "sharpe", "discesa_max")}
        out["lira_20"] = {k: r["esame_lira"][k] for k in ("scritta", "rendimento_annuo")}
        out["esposizione_netta"] = {a: round(float(b), 2) for a, b in sorted(r["netta"].items(), key=lambda z: -z[1])[:4]}
        if nome == "28":
            d = r["nel_giorno"]
            out["peggiore_nel_giorno"] = (str(d.idxmin().date()), float(d.min()))
            out["giorni_speciali"] = {g: (float(x.get(pd.Timestamp(g), 0)), float(d.get(pd.Timestamp(g), 0))) for g in ("2016-10-07", "2019-01-03", "2024-08-05")}
        ris[(v, nome)]["riassunto"] = out
    json.dump({f"{v}_{n}": r["riassunto"] for (v, n), r in ris.items()}, open(motore.FUORI / "riassunto.json", "w"), indent=1, default=str)

    # per ora di Londra e per valuta (gruppo delle 28)
    for v in motore.VERSIONI:
        tutto = op[(op["versione"] == v) & op["coppia"].isin(GRUPPO)]; q = pd.Series(quote(tutto)[0], index=tutto.index)
        p = tutto[q > 0].assign(netto=lambda d: d["netto_prezzi"] + d["notte"], peso=q[q > 0])
        a = p.groupby("h1").agg(operazioni=("lordo", "size"), lordo=("lordo", "mean"), netto=("netto", "mean"))
        a.to_csv(motore.FUORI / f"ore_{v}.csv", float_format="%.8f")
        c = p.assign(c=p["netto"] * p["peso"])
        valute = {val: float(c[c["coppia"].str[:3].eq(val) | c["coppia"].str[3:].eq(val)]["c"].sum()) for val in ("EUR", "GBP", "USD", "JPY", "CHF", "AUD", "NZD", "CAD")}
        print(v, "per valuta", {a: round(b, 4) for a, b in valute.items()}, "totale", round(float(c["c"].sum()), 4))


if __name__ == "__main__":
    main()
