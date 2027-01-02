"""Secondo passo: tetto sulle posizioni, serie giornaliere, esame e tabelle. Scrive i file della prova e un riassunto di lavoro in dati/p047."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system")
import json
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import esame as es
from forex.ricerca.coppie import INCROCI, PRINCIPALI, TUTTE
from forex.ricerca.prova_047.registra import registra

QUI = Path(__file__).parent
FUORI = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p047")
CAL = es.calendario()
GRUPPO = PRINCIPALI + INCROCI
GRUPPI = {"28 principali e incroci": GRUPPO, "altre 20": [c for c in TUTTE if c not in GRUPPO], "tutte le 48": TUTTE}
T0, NMIN = np.datetime64("2016-01-01T00:00", "m"), int((np.datetime64("2025-01-03T00:00", "m") - np.datetime64("2016-01-01T00:00", "m")) / np.timedelta64(1, "m"))


def carica(prefisso, coppie):
    o = pd.concat([pd.read_parquet(FUORI / f"{prefisso}_{c}.parquet") for c in coppie], ignore_index=True)
    return o.sort_values(["entrata", "coppia"], kind="stable").reset_index(drop=True)


def tetto(o):
    """Salta le entrate che porterebbero la somma oltre 5 volte il conto; a pari minuto vale l'ordine alfabetico."""
    e = o["entrata"].values.astype("datetime64[m]").astype(np.int64); u = o["uscita"].values.astype("datetime64[m]").astype(np.int64)
    w = o["peso"].to_numpy(); presa = np.zeros(len(o), bool); aperte, massimo = [], 0.0
    for i in range(len(o)):
        aperte = [x for x in aperte if x[0] >= e[i]]
        somma = sum(x[1] for x in aperte)
        if somma + w[i] <= 5 + 1e-9:
            presa[i] = True; aperte.append((u[i], w[i])); massimo = max(massimo, somma + w[i])
    o = o.copy(); o["eseguita"] = presa
    return o, massimo


def serie(o, colonna="netto"):
    x = (o[colonna] * o["peso"]).groupby(o["giorno"]).sum()
    assert x.index.isin(CAL).all()
    return x.reindex(CAL, fill_value=0.0)


def numeri(x, o, sh):
    r = es.esame(x, sh)
    anni = len(x) / 260
    w = o["peso"]; R = o["netto"] / o["dist"].where(o["dist"] > 0); Rl = o["lordo"] / o["dist"].where(o["dist"] > 0)
    r.update(operazioni=len(o), lordo_medio=o["lordo"].mean(), netto_medio=o["netto"].mean(), lordo_R=Rl.mean(), netto_R=R.mean(),
             differenza_media=o["differenza"].mean(), peso_medio=w.mean(), lordo_anno=(o["lordo"] * w).sum() / anni,
             differenza_anno=(o["differenza"] * w).sum() / anni, scarto_anno=(o["scarto"] * w).sum() / anni,
             notte_incassata=(o["notte"].clip(lower=0) * w).sum() / anni, notte_pagata=(o["notte"].clip(upper=0) * w).sum() / anni,
             netto_anno=(o["netto"] * w).sum() / anni, notti=int(o["notti"].sum()), vincenti=float((o["netto"] > 0).mean()),
             motivi_uscita=o["motivo"].value_counts().to_dict(), doppi=int(o["doppio_tocco"].sum()),
             peso_al_tetto=int((w >= 0.5 - 1e-12).sum()), senza_uscita=int(o["senza_uscita"].sum()),
             operazioni_anno={int(a): int(n) for a, n in o.groupby(o["giorno"].dt.year).size().items()},
             lordo_per_anno={int(a): float(n) for a, n in (o["lordo"] * w).groupby(o["giorno"].dt.year).sum().items()},
             spese_per_anno={int(a): float(n) for a, n in ((o["lordo"] - o["netto"]) * w).groupby(o["giorno"].dt.year).sum().items()})
    return r


def per_valuta(o):
    c = o["netto"] * o["peso"]
    a = c.groupby(o["coppia"].str[:3]).sum().add(c.groupby(o["coppia"].str[3:]).sum(), fill_value=0) / 2
    return a.sort_values().to_dict()


def minuto(t):
    return ((np.asarray(t).astype("datetime64[m]") - T0) / np.timedelta64(1, "m")).astype(np.int64)


def esposizione(o):
    val = sorted(set(o.coppia.str[:3]) | set(o.coppia.str[3:])); out = {}
    e, u = minuto(o.entrata.values), minuto(o.uscita.values)
    for v in val:
        d = np.zeros(NMIN + 1)
        segno = np.where(o.coppia.str[:3] == v, 1.0, np.where(o.coppia.str[3:] == v, -1.0, 0.0)) * o.lato.to_numpy() * o.peso.to_numpy()
        np.add.at(d, e, segno); np.add.at(d, u + 1, -segno)
        a = np.abs(np.cumsum(d)); a[a < 1e-9] = 0
        out[v] = (float(a.max()), float(a.sum() / (480 * len(CAL))))
    return out


def dentro_il_giorno(o):
    """Perdita peggiore dentro il giorno: chiuso fino a quel minuto più aperto, sul conto di inizio giorno."""
    aperto, chiuso = np.zeros(NMIN), np.zeros(NMIN)
    segni = {}
    for c in GRUPPO:
        z = np.load(FUORI / f"segni_{c}.npz"); N, t, m = z["n"], z["t"], z["m"]; fine = np.cumsum(N)
        for g, n, f in zip(z["giorno"], N, fine): segni[(c, np.datetime64(g, "D"))] = (t[f - n:f], m[f - n:f])
    netto = (o.netto * o.peso).to_numpy(); e, u = minuto(o.entrata.values), minuto(o.uscita.values)
    for i, (c, g, w) in enumerate(zip(o.coppia, o.giorno.values.astype("datetime64[D]"), o.peso)):
        t, m = segni[(c, g)]
        if u[i] > e[i]:
            k = minuto(t); durata = np.diff(np.append(k, u[i]))
            aperto[e[i]:u[i]] += w * np.repeat(m.astype(float), durata)
        chiuso[u[i]] += netto[i]
    giorno = (T0 + np.arange(NMIN) * np.timedelta64(1, "m")).astype("datetime64[D]")
    _, inizio = np.unique(giorno, return_index=True)
    peggio, quando = 0.0, None
    for a, b in zip(inizio, np.append(inizio[1:], NMIN)):
        v = (np.cumsum(chiuso[a:b]) + aperto[a:b]).min()
        if v < peggio: peggio, quando = float(v), str(giorno[a])
    return peggio, quando


if __name__ == "__main__":
    ris = {}
    serie_acc = {}
    for nome, coppie in GRUPPI.items():
        pezzi = {}
        for v in "ABC":
            o = carica("ops", coppie); o = o[o.versione == v].reset_index(drop=True)
            o, massimo = tetto(o); presi = o[o.eseguita].reset_index(drop=True)
            pezzi[v] = (o, presi, serie(presi), massimo)
        sh = [es.sharpe(pezzi[v][2]) for v in "ABC"]
        for v in "ABC":
            o, presi, x, massimo = pezzi[v]
            r = numeri(x, presi, sh)
            r.update(saltate=int((~o.eseguita).sum()), leva_massima=massimo, valute=per_valuta(presi),
                     saltate_per_anno={int(a): int(n) for a, n in o[~o.eseguita].groupby(o.giorno.dt.year).size().items()},
                     per_coppia=(presi.netto * presi.peso).groupby(presi.coppia).sum().sort_values().to_dict(),
                     giorni_scelti={g: (float(x.get(pd.Timestamp(g), 0)), int((presi.giorno == pd.Timestamp(g)).sum())) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
                     peggiore_giorno=(float(x.min()), str(x.idxmin().date())), migliore_giorno=(float(x.max()), str(x.idxmax().date())))
            ris[f"{v}|{nome}"] = r
            if nome.startswith("28"):
                x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10g")
                t = presi[["entrata", "uscita", "coppia", "lato", "netto", "lordo", "differenza", "scarto", "notte", "motivo"]].copy()
                t["netto_conto"] = presi.netto * presi.peso
                t.rename(columns={"entrata": "entrata_utc", "uscita": "uscita_utc"}).to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8g")
                if v == "B":
                    r["esposizione"] = esposizione(presi); r["dentro_il_giorno"] = dentro_il_giorno(presi)
                    lira = presi[presi.coppia.isin(["USDTRY", "EURTRY"]) & (presi.lato == 1) & (presi.notti > 0)]; r["notti_lira"] = len(lira)
            else:
                serie_acc[f"{v} {nome}"] = x
                if v == "B": r["notti_lira"] = int((presi.coppia.isin(["USDTRY", "EURTRY"]) & (presi.lato == 1) & (presi.notti > 0)).sum())
            registra(versione=v, gruppo=nome, differenza_per=1, stato="calcolata", operazioni=r["operazioni"], rendimento_annuo=f"{r['rendimento_annuo']:.5f}",
                     discesa_max=f"{r['discesa_max']:.5f}", sharpe=f"{r['sharpe']:.3f}", t_robusto=f"{r['t_robusto']:.3f}", probabilita=f"{r['probabilita']:.4f}",
                     anni_in_perdita=" ".join(map(str, r["anni_in_perdita"])), mesi_in_guadagno=f"{r['mesi_in_guadagno']:.1f}", note=r["scritta"])
        if nome.startswith("28"):
            o = carica("doppia", GRUPPO); o, _ = tetto(o); presi = o[o.eseguita]; x = serie(presi)
            r = numeri(x, presi.reset_index(drop=True), [sh[0], es.sharpe(x), sh[2]]); ris["B doppia|" + nome] = r
            registra(versione="B", gruppo=nome, differenza_per=2, stato="calcolata (solo accanto)", operazioni=r["operazioni"], rendimento_annuo=f"{r['rendimento_annuo']:.5f}",
                     discesa_max=f"{r['discesa_max']:.5f}", sharpe=f"{r['sharpe']:.3f}", t_robusto=f"{r['t_robusto']:.3f}", probabilita=f"{r['probabilita']:.4f}",
                     anni_in_perdita=" ".join(map(str, r["anni_in_perdita"])), mesi_in_guadagno=f"{r['mesi_in_guadagno']:.1f}", note=r["scritta"])
    pd.DataFrame(serie_acc).rename_axis("giorno").to_csv(QUI / "serie_gruppi_accanto.csv.gz", float_format="%.10g")
    o = carica("ops", TUTTE); o = o[o.versione == "B"]
    S = pd.DataFrame({c: o[o.coppia == c].set_index("giorno")["netto"].reindex(CAL, fill_value=0.0) for c in TUTTE}).rename_axis("giorno")
    S.to_csv(QUI / "serie_coppie_B.csv.gz", float_format="%.10g")
    sh48 = [es.sharpe(S[c]) for c in TUTTE]
    righe = []
    nel = ris["B|28 principali e incroci"]["per_coppia"]
    for c in TUTTE:
        r = es.esame(S[c], sh48); oc = o[o.coppia == c]
        righe.append({"coppia": c, "gruppo": "giudicato" if c in GRUPPO else "altre", "operazioni": len(oc), "rendimento_annuo": r["rendimento_annuo"], "discesa_max": r["discesa_max"],
                      "sharpe": r["sharpe"], "t_robusto": r["t_robusto"], "probabilita_su_48": r["probabilita"], "anni_in_perdita": " ".join(map(str, r["anni_in_perdita"])),
                      "lordo_medio": oc.lordo.mean(), "netto_medio": oc.netto.mean(), "passa": r["passa"], "contributo_nel_gruppo_28": nel.get(c, np.nan)})
    P = pd.DataFrame(righe).sort_values("rendimento_annuo", ascending=False); P.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
    json.dump(ris, open(FUORI / "riassunto.json", "w"), indent=1, default=float)
    for k, r in ris.items():
        print(f"{k}: op {r['operazioni']} anno {r['rendimento_annuo']:.4f} disc {r['discesa_max']:.4f} sh {r['sharpe']:.2f} t {r['t_robusto']:.2f} p {r['probabilita']:.3f} mesi {r['mesi_in_guadagno']:.0f} neg {len(r['anni_in_perdita'])}")
    print("coppie in guadagno", int((P.rendimento_annuo > 0).sum()), "passano", int(P.passa.sum()))
