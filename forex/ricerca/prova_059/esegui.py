"""Prova 059, il calcolo intero. Uso: python3 -m forex.ricerca.prova_059.esegui (da lanciare dopo controlli.py).
Scrive solo in forex/ricerca/prova_059/. Niente di casuale."""
from __future__ import annotations
import gc, json, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import esame as E
from forex.ricerca.prova_059 import calcolo as K

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_059")
STRESS = ["2016-10-07", "2019-01-03", "2024-08-05"]


def registra(righe: list) -> None:
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)


def riga(versione, gruppo, conto_, r, commit, nota=""):
    return {"quando_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), "commit": commit, "versione": versione, "gruppo": gruppo, "conto": conto_,
            "sharpe": round(r["sharpe"], 4), "t_robusto": round(r["t_robusto"], 3), "probabilita": round(r["probabilita"], 4), "prove_contate": r["versioni"],
            "rendimento_annuo": round(r["rendimento_annuo"], 5), "discesa_max": round(r["discesa_max"], 5), "esito": r["scritta"], "nota": nota}


def gruppo_intero(pronte, conto, nome):
    return {v: K.simula([t for c in K.GRUPPI[nome] for t in pronte[v][c]], conto) for v in pronte}


def esami(sim):
    sh = [E.sharpe(sim[v][0]) for v in sim]
    return {v: E.esame(sim[v][0], sh) for v in sim}


def riassunto(serie, prese, equity, info, r):
    t = pd.DataFrame([{k: p[k] for k in ("coppia", "lato", "motivo", "t_entra", "t_esce", "lordo", "prezzo", "pagati", "incassati", "netto", "N", "eq_entrata", "notti")} for p in prese])
    q = t["N"] / t["eq_entrata"]; anni = len(serie) / 260
    dol = t["N"] * t["netto"]
    valute = {}
    for c, x in dol.groupby(t["coppia"]).sum().items():
        for v in (c[:3], c[3:]): valute[v] = valute.get(v, 0.0) + float(x)
    giorni = (t["t_esce"] - t["t_entra"]).dt.total_seconds() / 86400
    out = dict(r, operazioni=len(t), per_anno_operazioni={int(a): int(n) for a, n in t.groupby(t["t_entra"].dt.year).size().items()},
               comprate=int((t["lato"] > 0).sum()), vendute=int((t["lato"] < 0).sum()), protezioni=int((t["motivo"] == "protezione").sum()), chiuse_a_fine=int((t["motivo"] == "fine").sum()),
               durata_media_giorni=float(giorni.mean()), notti_medie=float(t["notti"].mean()), vincenti_su_100=float((t["netto"] > 0).mean() * 100),
               lordo_medio=float(t["lordo"].mean()), dopo_differenza_medio=float(t["prezzo"].mean()), netto_medio=float(t["netto"].mean()),
               lordo_anno=float((q * t["lordo"]).sum() / anni), differenza_scarto_anno=float((q * (t["lordo"] - t["prezzo"])).sum() / anni),
               interessi_pagati_anno=float((q * t["pagati"]).sum() / anni), interessi_incassati_anno=float((q * t["incassati"]).sum() / anni), netto_anno_semplice=float((q * t["netto"]).sum() / anni),
               guadagno_dollari=float(dol.sum()), conto_finale=float(equity.iloc[-1] * (1 + serie.iloc[-1])), valute_dollari=valute,
               coppie_dollari={c: float(x) for c, x in dol.groupby(t["coppia"]).sum().items()},
               per_lato={int(l): {"n": int(len(g)), "lordo": float(g["lordo"].mean()), "netto": float(g["netto"].mean())} for l, g in t.groupby("lato")}, **info)
    return out


def dentro_il_giorno(scelte: dict, conto: K.Conto, coppie) -> dict:
    """scelte: etichetta -> (operazioni prese, conto alle 17 del giorno prima). Perdita peggiore minuto per minuto contro le 17:00 del giorno prima."""
    cal = conto.cal.values.astype("datetime64[D]"); base = np.datetime64("2016-01-01", "m")
    n = int((np.datetime64("2025-01-02", "m") - base).astype(int))
    griglie = {k: np.zeros(n, np.float32) for k in scelte}
    giorno0 = cal.astype("datetime64[m]")
    indice = ((giorno0 - base).astype("int64")) // 1440                     # la casella del giorno di scambio nella griglia
    for c in coppie:
        m = K.minuti(c, range(2016, 2025))
        x = (m["ny"] + 420 * K.MIN - base).astype("int64"); prezzi = m["c"]
        for k, (prese, _) in scelte.items():
            g = griglie[k]
            for p in prese:
                if p["coppia"] != c: continue
                i, u, N = p["gi"], p["u"], p["N"]
                entra = int((p["ny_entra"] + 420 * K.MIN - base).astype("int64")); esce = int((p["ny_esce"] + 420 * K.MIN - base).astype("int64"))
                ci = conto.cambio(c[3:]); c0 = ci[max(i - 1, 0)]
                cum = np.concatenate([[0.0], np.cumsum(conto.notti(c, p["lato"])[i:u])])
                for d in range(i, u + 1):
                    a = int(indice[d]) * 1440; b = a + 1440
                    minuto = np.arange(a, b)
                    j = np.maximum(np.searchsorted(x, minuto, side="right") - 1, 0)
                    val = N * (p["lato"] * (prezzi[j] / p["pe"] - 1) * ci[max(d - 1, 0)] / c0 + cum[d - i])
                    prima = N * p["v"][d - 1 - i] if d > i else 0.0
                    delta = val - prima
                    if d == i: delta[minuto < entra] = 0.0
                    if d == u and esce < b: delta[minuto >= esce] = N * p["v"][-1] - prima
                    g[a:b] += delta.astype(np.float32)
        del m; gc.collect()
    out = {}
    for k, (_, eq) in scelte.items():
        peggio = np.array([griglie[k][int(q) * 1440:int(q) * 1440 + 1440].min() for q in indice]) / eq.to_numpy()
        i = int(np.argmin(peggio))
        out[k] = {"perdita_dentro_il_giorno": float(min(peggio[i], 0)), "giorno": str(cal[i])}
    return out


def main() -> None:
    commit = subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    pieno = K.calendario("2015-01-01", "2024-12-31"); cal = K.calendario("2016-01-01", "2024-12-31")
    assert cal.equals(E.calendario())
    if "resto" in sys.argv:             # riprende dalle ultime due parti, se il primo lancio è stato fermato dal tempo massimo
        fuori = json.loads((QUI / "risultati.json").read_text()); righe = []
        vuota = {k: "" for k in pd.read_csv(QUI / "varianti.csv", nrows=0).columns}
        registra([dict(vuota, quando_utc=pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), commit=commit, versione="A", gruppo="tutti", conto="differenza doppia e 15 gennaio 2015",
                       nota="primo lancio fermato dal tempo massimo prima di queste due parti: rilanciate")])
    else:
        fuori = {"gruppi": {}}
        cand, chiusure, salt = K.prima_passata(K.GRUPPI["48"], range(2015, 2025), pieno, "2016-01-01")
        conto = K.Conto(cal, chiusure)
        pronte = {v: {c: [K.prepara(t, conto) for t in cand[v][c]] for c in cand[v]} for v in cand}
        print("candidate pronte", flush=True)
        righe, operazioni, scelte = [], {v: [] for v in K.VERSIONI}, {}
        for gruppo in K.GRUPPI:
            sim = gruppo_intero(pronte, conto, gruppo); es = esami(sim)
            for v in K.VERSIONI:
                serie, prese, equity, info = sim[v]
                fuori["gruppi"][f"{v}_{gruppo}"] = riassunto(serie, prese, equity, info, es[v])
                suff = "" if gruppo == "28" else f"_{gruppo}"
                serie.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}{suff}.csv", float_format="%.10g")
                scelte[f"{v}_{gruppo}"] = (prese, equity)
                operazioni[v] += [{"gruppo": gruppo, "entrata_utc": p["t_entra"], "uscita_utc": p["t_esce"], "coppia": p["coppia"], "lato": p["lato"], "uscita": p["motivo"],
                                   "lordo": p["lordo"], "differenza_e_scarto": p["lordo"] - p["prezzo"], "interessi_pagati": p["pagati"], "interessi_incassati": p["incassati"],
                                   "netto": p["netto"], "quota_del_conto": p["N"] / p["eq_entrata"]} for p in prese]
                righe.append(riga(v, gruppo, "principale", es[v], commit))
        registra(righe); righe = []
        for v in K.VERSIONI:
            pd.DataFrame(operazioni[v]).to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8g")
        print("gruppi fatti", flush=True)

        # coppie da sole, versione fissata
        sole = {c: K.simula(pronte["A"][c], conto, quota=1.0, limiti=False) for c in K.GRUPPI["48"]}
        sh = [E.sharpe(sole[c][0]) for c in sole]
        tab = []
        for c, (serie, prese, equity, info) in sole.items():
            r = E.esame(serie, sh)
            tab.append({"coppia": c, "nel_gruppo_giudicato": c in K.GRUPPI["28"], "operazioni": len(prese), "rendimento_annuo": r["rendimento_annuo"], "sharpe": r["sharpe"],
                        "t_robusto": r["t_robusto"], "probabilita": r["probabilita"], "discesa_max": r["discesa_max"], "mesi_in_guadagno": r["mesi_in_guadagno"],
                        "leva_max": info["leva_max"], "lordo_medio": float(np.mean([p["lordo"] for p in prese])) if prese else 0.0,
                        "netto_medio": float(np.mean([p["netto"] for p in prese])) if prese else 0.0, **{f"anno_{a}": x for a, x in r["per_anno"].items()}, "esame": r["scritta"]})
            righe.append(riga("A", c, "coppia da sola", r, commit))
        pd.DataFrame(tab).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
        pd.DataFrame({c: sole[c][0] for c in sole}).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g")
        registra(righe); righe = []
        print("coppie da sole fatte", flush=True)

        # lira turca: 20 punti l'anno in più a chi la vende
        lira = {v: dict(pronte[v]) for v in pronte}
        for v in lira:
            for c in ("USDTRY", "EURTRY"): lira[v][c] = [K.prepara(t, conto, extra=True) for t in cand[v][c]]
        for gruppo in ("altre20", "48"):
            sim = gruppo_intero(lira, conto, gruppo); es = esami(sim)
            for v in K.VERSIONI:
                fuori["gruppi"][f"{v}_{gruppo}"]["lira"] = es[v]
                righe.append(riga(v, gruppo, "lira turca +20 punti", es[v], commit))
        for c in ("USDTRY", "EURTRY"):
            s = K.simula(lira["A"][c], conto, quota=1.0, limiti=False); r = E.esame(s[0], sh)
            fuori.setdefault("lira_sole", {})[c] = {"rendimento_annuo": r["rendimento_annuo"], "esame": r["scritta"]}
            righe.append(riga("A", c, "coppia da sola, lira turca +20 punti", r, commit))
        registra(righe); righe = []

        fuori["saltati"] = {g: {k: {int(a): int(x) for a, x in sum(salt[c] for c in K.GRUPPI[g])[k].items()} for k in ("senza_prezzo", "segnale_senza_entrata")} for g in K.GRUPPI}
        interi = dentro_il_giorno({k: v for k, v in scelte.items()}, conto, K.GRUPPI["48"])
        for k, x in interi.items(): fuori["gruppi"][k].update(x)
        for k, g in fuori["gruppi"].items():
            s = pd.read_csv(QUI / (f"serie_{k.split('_')[0]}" + ("" if k.endswith("_28") else "_" + k.split("_", 1)[1]) + ".csv"), index_col=0, parse_dates=True)["netto"]
            g["giorni_scelti"] = {d: float(s.loc[d]) for d in STRESS}
        (QUI / "risultati.json").write_text(json.dumps(fuori, indent=1, default=float) + "\n")
        print("dentro il giorno fatto", flush=True)
        del scelte, sole, operazioni, cand, pronte, lira; gc.collect()

    # differenza doppia
    cand2, chiusure2, _ = K.prima_passata(K.GRUPPI["48"], range(2015, 2025), pieno, "2016-01-01", versioni=("A",), doppia=2.0)
    conto2 = K.Conto(cal, chiusure2)
    pr2 = {"A": {c: [K.prepara(t, conto2) for t in cand2["A"][c]] for c in cand2["A"]}}
    for gruppo in K.GRUPPI:
        s = gruppo_intero(pr2, conto2, gruppo)["A"][0]
        base = fuori["gruppi"]
        r = E.esame(s, [E.sharpe(s) if v == "A" else base[f"{v}_{gruppo}"]["sharpe"] for v in K.VERSIONI])
        fuori["gruppi"][f"A_{gruppo}"]["differenza_doppia"] = r
        righe.append(riga("A", gruppo, "differenza doppia", r, commit))
    registra(righe); righe = []
    (QUI / "risultati.json").write_text(json.dumps(fuori, indent=1, default=float) + "\n")
    del cand2, pr2; gc.collect()
    print("differenza doppia fatta", flush=True)

    # 15 gennaio 2015: storia dal 2014, senza interessi, differenze di gennaio 2016
    c15 = K.calendario("2014-01-01", "2015-01-30")
    cand3, chiusure3, _ = K.prima_passata(K.GRUPPI["48"], range(2014, 2016), c15, "2014-01-01")
    conto3 = K.Conto(c15, chiusure3, interessi=False)
    pr3 = {v: {c: [K.prepara(t, conto3) for t in cand3[v][c]] for c in cand3[v]} for v in cand3}
    for gruppo in K.GRUPPI:
        sim = gruppo_intero(pr3, conto3, gruppo)
        for v in K.VERSIONI:
            fuori["gruppi"][f"{v}_{gruppo}"]["giorni_scelti"]["2015-01-15"] = float(sim[v][0].loc["2015-01-15"])
    (QUI / "risultati.json").write_text(json.dumps(fuori, indent=1, default=float) + "\n")
    print("fine", flush=True)


if __name__ == "__main__":
    main()
