"""Prova 015: il conto (quote, limiti, interessi, valutazione di ogni giorno), l'esame e i file di uscita. Prima: prepara.py 1 e 2."""
import csv
import heapq
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.prova_015.prepara import OUT, T17, T_CAL, BDAY

QUI = Path(__file__).parent
CAL = dati.calendario()
VENTOTTO = sorted(PRINCIPALI + INCROCI)
ALTRE = sorted(set(TUTTE) - set(VENTOTTO))
LIRA = ("USDTRY", "EURTRY")
NOTTI = {}
CACHE = {}


def interessi_cumulati(coppia, lato, lira):
    k = (coppia, lato, lira)
    if k not in NOTTI:
        v = np.nan_to_num(spese.notte(coppia, BDAY, lato), nan=0.0)
        if lira and lato > 0 and coppia in LIRA:
            notti = np.where(BDAY.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
            v = v - 0.20 / 360 * notti
        NOTTI[k] = np.concatenate([[0.0], np.cumsum(v)])
    return NOTTI[k]


def carica(coppia, v, mult):
    k = (coppia, v, mult)
    if k not in CACHE:
        r = pd.read_pickle(OUT / f"cand_{coppia}_{v}_{mult}.pkl")
        CACHE[k] = {n: r[n].to_numpy() for n in r.columns}
        if (coppia, mult) not in CACHE:
            CACHE[(coppia, mult)] = dict(np.load(OUT / f"marche_{coppia}_{mult}.npz"))
    return CACHE[k], CACHE[(coppia, mult)]


def simula(coppie, v, mult=1, modo="acquisto", lira=False):
    C = {c: carica(c, v, mult) for c in coppie}
    eventi = []
    for c in coppie:
        r = C[c][0]
        eventi += [(ti, c, s, i) for i, (ti, s) in enumerate(zip(r["t_in"].astype("int64"), r["sig"].astype("int64")))]
    eventi.sort()
    tin = {c: C[c][0]["t_in"].astype("int64") for c in coppie}
    tout = {c: C[c][0]["t_out"].astype("int64") for c in coppie}
    sig = {c: C[c][0]["sig"].astype("int64") for c in coppie}
    t17, tcal = T17.astype("int64"), T_CAL.astype("int64")
    ht = {c: C[c][1]["ht"].astype("int64") for c in coppie}
    cassa, aperte, uscite, ultima = 1.0, {}, [], {}
    netto_val, lordo_val = {}, 0.0
    ops, saltati = [], {"somma": 0, "valuta": 0}
    eq = np.empty(len(tcal))
    leva = np.empty(len(tcal))
    numero = np.empty(len(tcal))
    valute = sorted({c[:3] for c in coppie} | {c[3:] for c in coppie})
    netti = np.zeros((len(tcal), len(valute)))
    leva_max, d = 0.0, 0

    def valore(p, t, prezzo, cambio):
        cum = p["cum"]
        inter = cum[np.searchsorted(t17, t, "right")] - p["i0"]
        return p["V"] * (p["lato"] * (prezzo / p["pe"] - 1) * cambio / p["ce"] + inter)

    def chiudi():
        nonlocal cassa, lordo_val
        t, _, c = heapq.heappop(uscite)
        p = aperte.pop(c)
        r, i = C[c][0], p["i"]
        lato = p["lato"]
        lordo = lato * (r["px"][i] / r["pe"][i] - 1) * r["c_out"][i] / r["c_in"][i]
        inter = p["cum"][np.searchsorted(t17, t, "right")] - p["i0"]
        if modo == "acquisto":
            fine = r["s_out"][i] + (r["d_out"][i] if lato < 0 else 0)
        else:
            fine = r["s_out"][i] + r["d_out"][i] / 2
        cassa += p["V"] * (lordo - fine + inter)
        lordo_val -= p["V"]
        netto_val[c[:3]] -= lato * p["V"]
        netto_val[c[3:]] += lato * p["V"]
        ultima[c] = t
        s = p["ini"] + fine
        ops.append((c, lato, r["t_in"][i], r["t_out"][i], int(r["motivo"][i]), p["peso"], lordo, s, inter, lordo - s + inter,
                    p["V"] * (lordo - s + inter), int(r["ritardo"][i])))

    def marca():
        nonlocal d
        T = tcal[d]
        tot = cassa
        for c, p in aperte.items():
            m = C[c][1]
            tot += valore(p, T, m["Pd"][d], m["cd"][d])
        eq[d] = tot
        leva[d] = lordo_val / tot
        numero[d] = len(aperte)
        for k, x in enumerate(valute):
            netti[d, k] = netto_val.get(x, 0.0) / tot
        d += 1

    def avanza(t):
        while True:
            u = uscite[0] if uscite else None
            scade = u is not None and (u[0] < t or (u[0] == t and u[1] == 0))
            if d < len(tcal) and tcal[d] <= t and not (scade and u[0] < tcal[d]):
                marca()
            elif scade:
                chiudi()
            else:
                return

    for t, c, s, i in eventi:
        avanza(t)
        if c in aperte or s <= ultima.get(c, -1):
            continue
        tot = cassa
        for c2, p in aperte.items():
            m = C[c2][1]
            j = np.searchsorted(ht[c2], t, "right") - 1
            if ht[c2][j] > p["t_in"]:
                tot += valore(p, t, m["hp"][j], m["hc"][j])
            else:
                tot += valore(p, t, p["pe"], p["ce"])
        r = C[c][0]
        lato = int(r["lato"][i])
        peso = min(1.0, 0.0015 / r["dist"][i])
        V = tot * peso
        if lordo_val + V > 5 * tot * (1 + 1e-12):
            saltati["somma"] += 1
            continue
        a, b = netto_val.get(c[:3], 0.0) + lato * V, netto_val.get(c[3:], 0.0) - lato * V
        if max(abs(a), abs(b)) > 2 * tot * (1 + 1e-12):
            saltati["valuta"] += 1
            continue
        if modo == "acquisto":
            ini = r["s_in"][i] + (r["d_in"][i] if lato > 0 else 0)
        else:
            ini = r["s_in"][i] + r["d_in"][i] / 2
        cum = interessi_cumulati(c, lato, lira)
        cassa -= V * ini
        aperte[c] = {"V": V, "lato": lato, "pe": r["pe"][i], "ce": r["c_in"][i], "i": i, "cum": cum, "peso": peso, "ini": ini,
                     "t_in": t, "i0": cum[np.searchsorted(t17, t, "right")]}
        lordo_val += V
        netto_val[c[:3]], netto_val[c[3:]] = a, b
        leva_max = max(leva_max, lordo_val / tot)
        heapq.heappush(uscite, (int(tout[c][i]), 0 if r["mercato"][i] else 1, c))
    avanza(int(tcal[-1]))
    while uscite:
        chiudi()
    while d < len(tcal):
        marca()
    eq[-1] = cassa
    x = pd.Series(eq / np.concatenate([[1.0], eq[:-1]]) - 1, index=CAL)
    o = pd.DataFrame(ops, columns="coppia lato t_entrata t_uscita motivo peso lordo spese interessi netto netto_conto ritardo".split())
    extra = {"saltati_somma": saltati["somma"], "saltati_valuta": saltati["valuta"], "leva_media": float(leva.mean()),
             "leva_max_apertura": float(leva_max), "leva_max_giorno": float(leva.max()), "posizioni_medie": float(numero.mean()),
             "netto_medio_valuta": {x_: float(np.abs(netti[:, k]).mean()) for k, x_ in enumerate(valute)}}
    return x, o, extra


def riassunto(x, o, sh_versioni):
    e = esame(x, sh_versioni)
    if len(o):
        e["operazioni"] = len(o)
        e["op_anno"] = len(o) / 9
        e["lordo_medio"] = float(o.lordo.mean())
        e["spese_medie"] = float(o.spese.mean())
        e["dopo_spese_medio"] = float((o.lordo - o.spese).mean())
        e["interessi_medi"] = float(o.interessi.mean())
        e["netto_medio"] = float(o.netto.mean())
        e["peso_medio"] = float(o.peso.mean())
        e["giorni_durata"] = float(((o.t_uscita - o.t_entrata).dt.total_seconds() / 86400).mean())
        e["quota_protezione"] = float((o.motivo == 1).mean())
        e["ritardi_uscita"] = int(o.ritardo.sum())
    else:
        e["operazioni"] = 0
    return e


def dettagli(x, o):
    tot = o.netto_conto.sum()
    val = sorted({c[:3] for c in o.coppia} | {c[3:] for c in o.coppia})
    per_val = {v: float(o.netto_conto[(o.coppia.str[:3] == v) | (o.coppia.str[3:] == v)].sum()) for v in val}
    inter = o.peso * o.interessi
    return {"netto_operazioni": float(tot), "per_valuta": per_val, "per_coppia": o.groupby("coppia").netto_conto.sum().to_dict(),
            "interessi_incassati": float(inter[inter > 0].sum()), "interessi_pagati": float(inter[inter < 0].sum()),
            "spese_conto": float((o.peso * o.spese).sum()), "lordo_conto": float((o.peso * o.lordo).sum()),
            "giorni": {g: float(x.get(pd.Timestamp(g), np.nan)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
            "dieci_giorni_migliori": float(x.nlargest(10).sum()), "somma_giorni": float(x.sum())}


def registra(v, gruppo, lettura, e, nota="fatto"):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with f.open("a", newline="") as fh:
        w = csv.writer(fh)
        if nuovo:
            w.writerow("ora_utc versione ore_candela gruppo lettura operazioni rendimento_annuo sharpe t_robusto probabilita discesa anni_in_perdita esito".split())
        n = {"A": 1, "B": 2, "C": 4}.get(v)
        w.writerow([pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), v, n, gruppo, lettura, e.get("operazioni"),
                    e.get("rendimento_annuo"), e.get("sharpe"), e.get("t_robusto"), e.get("probabilita"), e.get("discesa_max"),
                    " ".join(map(str, e.get("anni_in_perdita", []))), e.get("scritta", nota)])


def principale():
    ris = {}
    for nome, coppie in (("ventotto", VENTOTTO), ("altre", ALTRE)):
        base = {v: simula(coppie, v) for v in "ABC"}
        sh = [sharpe(base[v][0]) for v in "ABC"]
        for v in "ABC":
            x, o, extra = base[v]
            e = riassunto(x, o, sh)
            ris[f"{nome}_{v}"] = {**e, **extra, **dettagli(x, o)}
            registra(v, nome, "base", e)
            x.rename("netto").rename_axis("giorno").to_csv(QUI / (f"serie_{v}.csv" if nome == "ventotto" else f"serie_altre_{v}.csv"))
        for v in "ABC":
            x, o, _ = simula(coppie, v, modo="meta")
            e = riassunto(x, o, [sharpe(simula(coppie, w, modo="meta")[0]) for w in "ABC"])
            ris[f"{nome}_{v}_meta"] = e
            registra(v, nome, "differenza meta e meta", e)
        x, o, _ = simula(coppie, "C", mult=2)
        e = riassunto(x, o, sh)
        ris[f"{nome}_C_doppia"] = e
        registra("C", nome, "differenza doppia", e)
        if nome == "altre":
            lira = {v: simula(coppie, v, lira=True) for v in "ABC"}
            shl = [sharpe(lira[v][0]) for v in "ABC"]
            for v in "ABC":
                e = riassunto(lira[v][0], lira[v][1], shl)
                ris[f"altre_{v}_lira"] = e
                registra(v, nome, "lira turca piu 20 punti", e)
    for v in "ABC":
        pezzi = []
        for nome, coppie in (("ventotto", VENTOTTO), ("altre", ALTRE)):
            o = simula(coppie, v)[1]
            pezzi.append(o.assign(gruppo=nome))
        o = pd.concat(pezzi).sort_values(["t_entrata", "coppia"])
        o[["gruppo", "coppia", "lato", "t_entrata", "t_uscita", "motivo", "peso", "lordo", "spese", "interessi", "netto"]].to_csv(
            QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.7f")
    sole = {(c, v): simula([c], v) for c in TUTTE for v in "ABC"}
    sh144 = [sharpe(sole[k][0]) for k in sole]
    righe = []
    for (c, v), (x, o, _) in sole.items():
        e = riassunto(x, o, sh144)
        r = {"coppia": c, "ore_candela": {"A": 1, "B": 2, "C": 4}[v], "gruppo": "ventotto" if c in VENTOTTO else "altre",
             "operazioni": e["operazioni"], "lordo_medio": e.get("lordo_medio"), "dopo_spese_medio": e.get("dopo_spese_medio"),
             "interessi_medi": e.get("interessi_medi"), "netto_medio": e.get("netto_medio"), "rendimento_annuo": e["rendimento_annuo"],
             "discesa": e["discesa_max"], "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])), "t": e["t_robusto"],
             "probabilita": e["probabilita"] if v == "C" else None, "esame": e["scritta"] if v == "C" else None}
        if v == "C":
            d2 = simula([c], v, mult=2)[0]
            r["rendimento_diff_doppia"] = float((1 + d2).prod() ** (260 / len(d2)) - 1)
            if c in LIRA:
                xl = simula([c], v, lira=True)[0]
                r["rendimento_lira_piu_20"] = float((1 + xl).prod() ** (260 / len(xl)) - 1)
        righe.append(r)
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.7g")
    pd.DataFrame({c: sole[(c, "C")][0] for c in TUTTE}).rename_axis("giorno").to_csv(QUI / "serie_coppie_C.csv.gz", float_format="%.8g")
    saltate = {}
    for v in "ABC":
        s = [carica(c, v, 1)[1][f"senza_{v}"] for c in TUTTE]
        tutti = np.concatenate(s)
        saltate[v] = {"entrate_senza_prezzo": len(tutti), "giorni": len(np.unique(tutti.astype("datetime64[D]"))),
                      "di_cui_2023": int((tutti.astype("datetime64[Y]").astype(int) + 1970 == 2023).sum()),
                      "candele_valide": int(sum(carica(c, v, 1)[1][f"n_valide_{v}"][0] for c in TUTTE))}
    ris["saltate"] = saltate
    (QUI / "esiti.json").write_text(json.dumps(ris, indent=1, default=float))


if __name__ == "__main__":
    try:
        principale()
    except Exception as err:
        registra("-", "-", "errore", {}, f"errore: {type(err).__name__}: {err}")
        raise
