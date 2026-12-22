"""Prova 134: pulizia delle barre PRIMA di ogni rendimento di portafoglio. Scrive risultati/<pref>correzioni.csv (una riga per errore),
<pref>da_guardare.csv (movimenti estremi rimasti), <pref>copertura_uscite.csv e dati/pulito.pkl.
  1) barre a volume zero tolte (non sono un prezzo);
  2) un buco di oltre 10 giorni di borsa senza scambi spezza la serie in due titoli (simboli riusati, prova 128 e 131);
  3) la stessa serie trovata sotto piu' simboli/asof si tiene una volta (quella piu' lunga);
  4) rettifiche sbagliate (lista in AMBIGUITA.md, sezione pulizia).
Uso dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_134.pulizia [cartella] [fine] [prefisso]
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_134 import scarica as sc

QUI = Path(__file__).resolve().parent
BUCO = 10                 # giorni di borsa senza scambi che chiudono il titolo
PROVA_BORSA = r"ZZT$|TEST$|^ZEXIT$|^ZIEXT$"          # simboli di collaudo delle borse (ZVZZT, ZWZZT...)
# serie che dopo la data e' un'altra societa' o un concambio non rettificato: il titolo si chiude alla chiusura del giorno prima
TAGLI = {("BHVN", "2022-10-04"), ("GRUB", "2021-06-15"), ("SPRT", "2021-09-14"), ("INBX", "2024-05-31")}
# distribuzioni non (o mal) rettificate trovate a mano: il giorno vale 0 (ne' guadagno ne' perdita)
NEUTRI = {("UHAL", "2022-11-10"), ("IAC", "2020-07-01"), ("TRN", "2018-11-01"), ("SITC", "2018-07-02"), ("CNX", "2017-11-29")}


def azioni_per_simbolo(ca: dict):
    """(simbolo) -> {data: [(tipo, fattore_prezzo)]}. fattore = di quante volte cambia il numero di azioni."""
    out: dict[str, list] = {}

    def metti(s, d, tipo, f):
        if s and d:
            out.setdefault(s, []).append((pd.Timestamp(d), tipo, f))

    for x in ca.get("forward_splits", []) + ca.get("reverse_splits", []):
        metti(x.get("symbol"), x.get("ex_date") or x.get("process_date"), "frazionamento", x["new_rate"] / x["old_rate"])
    for x in ca.get("unit_splits", []):
        metti(x.get("old_symbol"), x.get("effective_date"), "unita", None)
        metti(x.get("new_symbol"), x.get("effective_date"), "unita", None)
    for x in ca.get("stock_dividends", []):
        metti(x.get("symbol"), x.get("ex_date"), "dividendo in azioni", float(x.get("rate") or 0) if (x.get("rate") or 0) > 1 else 1 + float(x.get("rate") or 0))
    for x in ca.get("spin_offs", []):
        metti(x.get("source_symbol"), x.get("ex_date"), "scorporo", None)
    for x in ca.get("cash_dividends", []):
        metti(x.get("symbol"), x.get("ex_date"), "dividendo", float(x.get("rate") or 0))
    for k in ("stock_mergers", "cash_mergers", "stock_and_cash_mergers"):
        for x in ca.get(k, []):
            metti(x.get("acquiree_symbol"), x.get("effective_date") or x.get("process_date"), "fusione", None)
    return out


def carica(dati: Path, fine: str):
    e = pd.read_csv(dati / "entita.csv", keep_default_na=False)
    barre = {}
    for agg in ("raw", "all"):
        d = pd.read_csv(dati / f"giornalieri_{agg}.csv.gz", dtype={"ent": "int32"}, parse_dates=["data"])
        assert d["data"].max() <= pd.Timestamp(fine)
        barre[agg] = d.drop_duplicates(["ent", "data"]).set_index(["ent", "data"]).sort_index()
    return e, barre


def main(cartella="dati", fine="2024-12-31", prefisso=""):
    dati = QUI / cartella
    ris = QUI / "risultati"
    ris.mkdir(exist_ok=True)
    e, barre = carica(dati, fine)
    spy = pd.DataFrame(sc.barre(["SPY"], "1Day", "raw", "", fine=fine), columns=sc.COL)
    cal = pd.DatetimeIndex(pd.to_datetime(spy["data"]))
    pos = pd.Series(np.arange(len(cal)), index=cal)
    ca = sc.azioni_societarie() if cartella == "dati" else __import__("json").loads(__import__("gzip").open(dati / "azioni_societarie.json.gz", "rt").read())
    azioni = azioni_per_simbolo(ca)

    j_fuori = set(e.loc[~e["scelta"].astype(str).eq("True"), "ent"])
    for k in barre:
        barre[k] = barre[k][~barre[k].index.get_level_values(0).isin(j_fuori)]
    j = barre["raw"].join(barre["all"], lsuffix="_r", rsuffix="_a", how="inner")
    prova = set(e.loc[e["alias"].astype(str).str.split().map(lambda a: any(pd.Series(a).str.contains(PROVA_BORSA))), "ent"])
    j = j[~j.index.get_level_values(0).isin(prova)]
    n_tot = len(j)
    n_zero = int((j["v_r"] <= 0).sum())
    j = j[(j["v_r"] > 0) & (j["c_r"] > 0) & (j["c_a"] > 0)].reset_index()
    j["p"] = j["data"].map(pos)
    j = j[j["p"].notna()].copy()
    j["p"] = j["p"].astype(np.int32)
    j = j.sort_values(["ent", "p"]).reset_index(drop=True)
    # barre finte: meno di 1.000 $ scambiati e prezzo lontano oltre il 50% dalla barra prima (AQB 9-10/1/2017)
    finta = (j["v_r"] * j["c_r"] < 1000) & (j["ent"].diff() == 0) & ((j["c_r"] / j["c_r"].shift() - 1).abs() > 0.5)
    finte = j.loc[finta, ["ent", "data"]]
    j = j[~finta].reset_index(drop=True)
    sim = j["ent"].map(dict(zip(e["ent"], e["simbolo"])))
    taglio = pd.Series(list(zip(sim, j["data"].dt.strftime("%Y-%m-%d"))), index=j.index).isin(TAGLI)
    nuovo = (j["ent"].diff() != 0) | (j["p"].diff() > BUCO + 1) | taglio
    j["seg"] = nuovo.cumsum() - 1
    print("barre", n_tot, "a volume zero", n_zero, "tratti", int(j.seg.max()) + 1, flush=True)

    # --- doppioni: stessa (data, chiusura, volume) non rettificati sotto entita' diverse
    lung = j.groupby("seg").size().sort_values(ascending=False)
    chiavi = pd.factorize(pd.MultiIndex.from_arrays([j["p"], j["c_r"], j["v_r"]]))[0]
    preso = np.zeros(chiavi.max() + 1, bool)
    tieni = np.ones(len(j), bool)
    gruppi = j.groupby("seg").indices
    tolti_interi = 0
    for s in lung.index:
        idx = gruppi[s]
        gia = preso[chiavi[idx]]
        if gia.mean() > 0.5:
            tieni[idx] = False
            tolti_interi += 1
            continue
        tieni[idx[gia]] = False
        preso[chiavi[idx[~gia]]] = True
    j = j[tieni].reset_index(drop=True)
    nuovo = (j["seg"].diff() != 0) | (j["p"].diff() > BUCO + 1)
    j["seg"] = nuovo.cumsum() - 1
    print("tratti doppi tolti", tolti_interi, "tratti rimasti", int(j.seg.max()) + 1, flush=True)

    alias = dict(zip(e["ent"], e["alias"]))
    simbolo = dict(zip(e["ent"], e["simbolo"]))

    # --- rettifiche
    prev_stesso = j["seg"].diff() == 0
    ra = (j["c_a"] / j["c_a"].shift() - 1).where(prev_stesso)
    rr = (j["c_r"] / j["c_r"].shift() - 1).where(prev_stesso)
    sospetti = j.index[((ra - rr).abs() > 0.08) | (rr.abs() > 0.45) | (ra.abs() > 0.60) | (ra < -0.15)]
    correzioni, lasciati = [], []
    nuovo_r = ra.copy()
    for i in sospetti:
        ent, d, p = int(j.at[i, "ent"]), j.at[i, "data"], int(j.at[i, "p"])
        a, r = float(ra[i]), float(rr[i])
        p_prima = int(j.at[i - 1, "p"])
        eventi = [x for s in alias[ent].split() for x in azioni.get(s, [])
                  if cal[max(p_prima - 1, 0)] < x[0] <= cal[min(p + 1, len(cal) - 1)]]
        fraz = [x[2] for x in eventi if x[1] in ("frazionamento", "dividendo in azioni") and x[2]]
        capitale = [x for x in eventi if x[1] in ("frazionamento", "dividendo in azioni", "scorporo", "unita")]
        div = sum(x[2] for x in eventi if x[1] == "dividendo")
        resa_div = div / float(j.at[i - 1, "c_r"])
        regola, val = None, a
        scorporo = any(x[1] == "scorporo" for x in eventi)
        frazionamento_rotto = any(x[1] == "frazionamento" and x[2] and x[2] < 1 and abs((1 + r) * x[2] - 1) >= 0.30 for x in eventi) and abs(a - r) > 0.15
        fattori = sorted({float(f) for f in fraz})
        f_ok = next((f for f in fattori + ([float(np.prod(fattori))] if len(fattori) > 1 else []) if abs((1 + r) * f - 1) < 0.30), None)
        if (simbolo[ent], str(d.date())) in NEUTRI:
            regola, val = "distribuzione o separazione non rettificata (vista a mano): giorno a zero", 0.0
        elif (scorporo and abs(a) > 0.15 and min(a, r) < -0.15) or (frazionamento_rotto and r < 0.10 and a < -0.10):
            regola, val = "scorporo non o mal rettificato (Alpaca): giorno a zero", 0.0
        elif f_ok is not None and abs(f_ok - 1) > 0.15:
            atteso = (1 + r) * f_ok - 1
            if abs(a - atteso) > 0.15:
                regola, val = "frazionamento noto non applicato (o applicato male)", atteso
        elif abs(a) > 0.50 and abs(r) <= 0.25:
            regola, val = "rettificato oltre 50%, non rettificato entro 25%", r
        elif abs(a - r) > 0.08 and abs(r) <= 0.25 and not capitale and abs((a - r) - resa_div) > 0.08:
            regola, val = "rettificato diverso dal non rettificato senza operazione societaria", r + resa_div
        if regola:
            nuovo_r[i] = val
            correzioni.append({"ent": ent, "simbolo": simbolo[ent], "alias": alias[ent], "data": str(d.date()), "resa_rettificata": round(a, 4),
                               "resa_non_rettificata": round(r, 4), "resa_usata": round(val, 4), "regola": regola,
                               "operazioni": "; ".join(f"{x[1]} {x[2] if x[2] is not None else ''}" for x in eventi)})
        elif abs(a) > 0.60:
            lasciati.append({"ent": ent, "simbolo": simbolo[ent], "data": str(d.date()), "resa_rettificata": round(a, 4),
                             "resa_non_rettificata": round(r, 4), "chiusura_prima": float(j.at[i - 1, "c_r"]), "chiusura": float(j.at[i, "c_r"]),
                             "volume_prima": float(j.at[i - 1, "v_r"]), "volume": float(j.at[i, "v_r"]), "giorni_di_buco": p - p_prima - 1,
                             "operazioni": "; ".join(f"{x[1]} {x[2] if x[2] is not None else ''}" for x in eventi)})
    for s_, d_ in sorted(TAGLI):
        correzioni.append({"simbolo": s_, "data": d_, "regola": "serie tagliata (altra societa' o concambio non rettificato)"})
    for x in finte.itertuples():
        correzioni.append({"ent": x.ent, "simbolo": simbolo[x.ent], "data": str(x.data.date()), "regola": "barra finta (meno di 1.000 $): tolta"})
    for x in sorted(prova):
        correzioni.append({"ent": x, "simbolo": simbolo[x], "regola": "simbolo di collaudo della borsa: escluso"})
    pd.DataFrame(correzioni).to_csv(ris / f"{prefisso}correzioni.csv", index=False)
    pd.DataFrame(lasciati).to_csv(ris / f"{prefisso}da_guardare.csv", index=False)

    # la serie rettificata si ricostruisce all'indietro con le rese corrette; apertura, massimo e minimo scalati insieme
    fatt = ((1 + nuovo_r.fillna(0.0)) / (1 + ra.fillna(0.0))).to_numpy()
    cum = pd.Series(np.log(fatt)).groupby(j["seg"]).cumsum()
    scala = np.exp(cum - cum.groupby(j["seg"]).transform("last")).to_numpy()
    for k in ("o", "h", "l", "c"):
        j[f"{k}_a"] = j[f"{k}_a"] * scala
    print("sospetti", len(sospetti), "corretti", len(correzioni), "estremi lasciati", len(lasciati), flush=True)

    j["simbolo"] = j["ent"].map(simbolo)
    j["dollari"] = j["v_r"] * j["vw_r"].fillna(j["c_r"])
    out = j[["seg", "ent", "simbolo", "p", "o_a", "h_a", "l_a", "c_a", "c_r", "dollari"]]
    pd.to_pickle({"barre": out, "cal": cal, "alias": alias, "azioni": azioni,
                  "conti": {"barre": n_tot, "volume_zero": n_zero, "tratti_doppi": tolti_interi, "corretti": len(correzioni)}}, dati / "pulito.pkl")


if __name__ == "__main__":
    main(*sys.argv[1:])
