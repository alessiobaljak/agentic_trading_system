"""Prova 353: il tasso dei prestiti in dollari digitali come misura della leva (idea 401).

Regole: TRECENTOCINQUANTATREESIMA.md (con «Chiuso prima del calcolo»). Uso: python3 -m research.programma7.trecentocinquantatreesima [--registra]
Per il periodo chiuso, solo a prova aperta: `le.apri(353)` e le date nuove come parametri di `Dati` e `decisioni`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import terza as te
from research.src import lettori as le
from research.src.prove import registra

QUI = Path(__file__).parent / "risultati_trecentocinquantatreesima"
MONETE = ("BTCUSDT", "ETHUSDT")
PASSO, MINIMO = (0.001, 0.001), (50.0, 20.0)
SPESA = 0.0005 + 0.0001          # commissione a mercato piu' scarto, per lato
SEME, ESTRAZIONI = 353, 200
VERSIONI = ("A", "B", "C")


def g(data: str) -> int:
    return int(pd.Timestamp(data).value // 86_400_000_000_000)


def stati(tassi: pd.DataFrame, monete=("USDC", "USDT")) -> pd.DataFrame:
    """Per ogni giorno: valido, alto, basso."""
    t = tassi[[c for c in tassi.columns if c.endswith(monete)]].copy()
    t.index = pd.to_datetime(t.index)
    t = t.asfreq("D")
    m = t.median(axis=1).rolling(7, min_periods=7).mean()
    r = m.rolling(90, min_periods=60)
    q8, q2 = r.quantile(0.8), r.quantile(0.2)
    valido = m.notna() & q8.notna()
    return pd.DataFrame({"valido": valido, "alto": valido & (m > q8), "basso": valido & (m < q2)})


def decisioni(s: pd.DataFrame, primo="2021-01-04", ultimo="2024-12-23") -> pd.DataFrame:
    return s.loc[pd.date_range(primo, ultimo, freq="W-MON")]


def lati(s: pd.DataFrame, v: str) -> np.ndarray:
    a, b, ok = (s[k].to_numpy(bool) for k in ("alto", "basso", "valido"))
    if v == "A":
        return np.where(a, -1, 0)
    if v == "B":
        return np.where(a, -1, np.where(b, 1, 0))
    if v == "C":
        return np.where(ok & ~a, 1, 0)
    return np.ones(len(a), int)      # comprato sempre


class Dati:
    def __init__(self, dal="2021-01-01", al="2024-12-31", chiusura="2024-12-30"):
        self.d0, self.d1, self.chiusura = g(dal), g(al), g(chiusura)
        ore = np.arange(self.d0 * 24, (self.d1 + 1) * 24)
        self.h0 = ore[0]
        self.ore, self.senza_ore = [], 0
        self.eventi = [[] for _ in range(self.d1 - self.d0 + 1)]   # (ora, ordine, moneta, tasso, prezzo)
        self.mancanti = []
        for j, m in enumerate(MONETE):
            o = le.ore(m)
            x = o.reindex(ore)
            manca = x["close"].isna()
            self.senza_ore += int(manca.sum())
            c = o["close"].reindex(np.union1d(o.index, ore)).ffill().reindex(ore)
            for k in ("open", "high", "low"):
                x[k] = x[k].where(~manca, c)
            x["close"] = c
            x["vera"] = ~manca
            self.ore.append({k: x[k].to_numpy() for k in x.columns})
            f = le.funding(m)
            for ts, tasso in zip(f["ts"], f["tasso"]):
                minuto = int(round(ts / 60_000))
                giorno, ora = (minuto - 1) // 1440, minuto // 60
                if not (self.d0 <= giorno <= self.d1):
                    continue
                i = ora - self.h0
                p = self.ore[j]["open"][i] if i < len(ore) and self.ore[j]["vera"][i] else c.iloc[min(i, len(ore)) - 1]
                self.eventi[giorno - self.d0].append((ora, 0, j, float(tasso), float(p)))
            giorni = {(int(round(ts / 60_000)) - 1) // 1440 for ts in f["ts"]}
            self.mancanti += [(m, d) for d in range(self.d0, self.d1) if d not in giorni]


def simula(D: Dati, lun: list, lato: np.ndarray, dettaglio=False) -> dict:
    """lun: giorni (interi) delle decisioni; lato: -1, 0, 1 per decisione, uguale per le due monete."""
    piano = dict(zip(lun, lato))
    piano[D.chiusura] = 0
    cassa, q = 1000.0, [0.0, 0.0]
    aperte, operazioni = [None, None], []
    conto = {"saltati": 0, "max_lordo": 0.0}
    righe, cambi = [], [(0, cassa, 0.0, 0.0)]
    prima = cassa

    def ordine(j, dq, p, giorno, equity, motivo):
        nonlocal cassa
        spesa = abs(dq) * p * SPESA
        cassa -= dq * p + spesa
        if aperte[j] is None:
            aperte[j] = {"moneta": MONETE[j], "lato": 1 if dq > 0 else -1, "entrata": giorno, "conto": equity, "flusso": 0.0, "spese": 0.0, "funding": 0.0}
        t = aperte[j]
        t["flusso"] -= dq * p + spesa
        t["spese"] += spesa
        q[j] = round((q[j] + dq) / PASSO[j]) * PASSO[j]
        if q[j] == 0:
            t.update(uscita=giorno, motivo=motivo, netto=t["flusso"])
            operazioni.append(t)
            aperte[j] = None
        return spesa

    for i, ev in enumerate(D.eventi):
        d = D.d0 + i
        spese = fondo = 0.0
        lista = list(ev)
        if d in piano:
            lista.append((d * 24 + 1, 1, -1, 0.0, 0.0))
        for ora, tipo, j, tasso, p in sorted(lista):
            if tipo == 0:
                if q[j]:
                    paga = q[j] * p * tasso
                    cassa -= paga
                    aperte[j]["flusso"] -= paga
                    aperte[j]["funding"] += paga
                    fondo += paga
                    cambi.append((ora - D.h0, cassa, q[0], q[1]))
                continue
            k = ora - D.h0
            px = [D.ore[m]["open"][k] for m in (0, 1)]
            equity = cassa + q[0] * px[0] + q[1] * px[1]
            if equity <= 0:
                raise RuntimeError(f"conto a zero il giorno {d}")
            s = int(piano[d])
            voluta = [s * np.floor(0.5 * equity / px[m] / PASSO[m] + 1e-9) * PASSO[m] for m in (0, 1)]
            for m in (0, 1):                                   # prima chiusure e riduzioni
                if q[m] and (np.sign(voluta[m]) != np.sign(q[m])):
                    motivo = "fine periodo" if d == D.chiusura else ("cambio di lato" if voluta[m] else "cambio di segnale")
                    spese += ordine(m, -q[m], px[m], d, equity, motivo)
            for m in sorted((0, 1), key=lambda m: abs(voluta[m]) > abs(q[m])):
                dq = round((voluta[m] - q[m]) / PASSO[m]) * PASSO[m]
                if dq == 0:
                    continue
                if abs(dq) * px[m] < MINIMO[m] or not D.ore[m]["vera"][k]:
                    conto["saltati"] += 1
                    continue
                spese += ordine(m, dq, px[m], d, equity, "ritocco")
            conto["max_lordo"] = max(conto["max_lordo"], (abs(q[0]) * px[0] + abs(q[1]) * px[1]) / equity)
            cambi.append((k, cassa, q[0], q[1]))
        fine = (i + 1) * 24 - 1
        eq = cassa + q[0] * D.ore[0]["close"][fine] + q[1] * D.ore[1]["close"][fine]
        righe.append((d, eq / prima - 1, (eq - prima + spese + fondo) / prima, spese / prima, fondo / prima, spese, fondo, eq))
        prima = eq
    assert not any(q)
    out = {"giorni": pd.DataFrame(righe, columns=["giorno", "netto", "lordo", "spese_q", "funding_q", "spese", "funding", "conto"]).set_index("giorno"),
           "operazioni": operazioni, **conto}
    if dettaglio:                                              # conto ai prezzi peggiori, ora per ora
        n = len(D.ore[0]["open"])
        c = pd.DataFrame(cambi, columns=["k", "cassa", "q0", "q1"]).drop_duplicates("k", keep="last").set_index("k").reindex(range(n)).ffill()
        peggio = c["cassa"].to_numpy().copy()
        for m in (0, 1):
            qq = c[f"q{m}"].to_numpy()
            peggio += qq * np.where(qq > 0, D.ore[m]["low"], D.ore[m]["high"])
        picco = np.maximum.accumulate(np.concatenate([[1000.0], out["giorni"]["conto"].to_numpy()]))[:-1]
        out["peggio_giorno"] = pd.Series(peggio.reshape(-1, 24).min(1) / picco - 1, index=out["giorni"].index)
    return out


def settimane(r: pd.Series, dal="2021-01-04", al="2024-12-29") -> pd.Series:
    r = r[(r.index >= g(dal)) & (r.index <= g(al))]
    lun = r.index - (r.index + 3) % 7
    return (1 + r).groupby(lun).prod() - 1


def composto(r) -> float:
    return float(np.prod(1 + np.asarray(r)) - 1)


def discesa(r) -> float:
    e = np.concatenate([[1.0], np.cumprod(1 + np.asarray(r))])
    return float((e / np.maximum.accumulate(e) - 1).min())


def misure(x: dict) -> dict:
    gi, op = x["giorni"], x["operazioni"]
    r, w = gi["netto"], settimane(gi["netto"])
    anni = pd.to_datetime(gi.index.to_numpy() * 86400, unit="s").year
    wa = pd.to_datetime(w.index.to_numpy() * 86400, unit="s").year
    aop = [pd.Timestamp(t["entrata"] * 86400, unit="s").year for t in op]

    def blocco(mg, mw, ops):
        s = gi[mg]
        netti = [t["netto"] / t["conto"] for t in ops]
        vinte, perse = [v for v in netti if v > 0], [v for v in netti if v <= 0]
        return {"netto_composto": composto(s["netto"]), "somma_settimane": float(w[mw].sum()), "lordo_composto": composto(s["lordo"]),
                "spese_sul_conto": float(s["spese_q"].sum()), "funding_pagato_sul_conto": float(s["funding_q"].sum()),
                "spese_usdt": float(s["spese"].sum()), "funding_pagato_usdt": float(s["funding"].sum()), "discesa": discesa(s["netto"]),
                "entrate": len(ops), "durata_media_giorni": float(np.mean([t["uscita"] - t["entrata"] for t in ops])) if ops else None,
                "quota_vinte": len(vinte) / len(netti) if netti else None, "vincita_media": float(np.mean(vinte)) if vinte else None,
                "perdita_media": float(np.mean(perse)) if perse else None, "peggiori": sorted(netti)[:3]}

    tutto = blocco(np.ones(len(gi), bool), np.ones(len(w), bool), op)
    sd = r.std(ddof=1)
    tutto.update(sharpe_giorni=float(r.mean() / sd * np.sqrt(365)) if sd > 0 else 0.0,
                 sharpe_settimane=float(w.mean() / w.std(ddof=1) * np.sqrt(52)) if w.std() > 0 else 0.0,
                 senza_5_migliori=composto(r.where(~r.index.isin(r.nlargest(5).index), 0.0)),
                 giorni_in_posizione=int((gi[["netto", "spese", "funding"]].abs().sum(axis=1) > 0).sum()),
                 ordini_saltati=x["saltati"], esposizione_massima_all_ordine=x["max_lordo"],
                 spesa_media_per_operazione=float(np.mean([t["spese"] / t["conto"] for t in op])) if op else None,
                 uscite=pd.Series([t["motivo"] for t in op]).value_counts().to_dict(),
                 fuori_esame=composto(r[(r.index < g("2021-01-04")) | (r.index > g("2024-12-29"))]))
    if "peggio_giorno" in x:
        tutto["discesa_prezzi_peggiori"] = float(x["peggio_giorno"].min())
    anno = {int(a): blocco(anni == a, wa == a, [t for t, y in zip(op, aop) if y == a]) for a in sorted(set(anni))}
    return {"tutto": tutto, "anni": anno}


def t_robusto(w: pd.Series) -> float:
    x = ast.periodo(w)
    if len(x) < 3 or x.std() == 0:
        return 0.0
    n = te.numeri_settimana(x)
    return float(ast._robusto(x, n["settimane"], n["sharpe"], ast.RITARDI)["t"])


def main():
    QUI.mkdir(exist_ok=True)
    D, tassi = Dati(), le.tassi_ethereum()
    ris = {"ore_mancanti": D.senza_ore, "giorni_senza_funding": D.mancanti}
    serie, prove = {}, {}
    for nome, monete in (("", ("USDC", "USDT")), ("_USDC", ("USDC",))):
        s = stati(tassi, monete)
        dec = decisioni(s)
        lun = [g(str(x.date())) for x in dec.index]
        if not nome:
            # nessuno sguardo nel futuro: lo stato rifatto con i tassi tagliati al lunedi' e' lo stesso
            diversi = sum(not stati(tassi[tassi.index <= str(x.date())], monete).iloc[-1].equals(dec.loc[x]) for x in dec.index)
            ingr = dec["alto"] & ~dec["alto"].shift(1, fill_value=False)
            a = dec.index.year
            ris["conteggi"] = {"alto": [int(dec["alto"][a == y].sum()) for y in range(2021, 2025)], "basso": [int(dec["basso"][a == y].sum()) for y in range(2021, 2025)],
                               "ingressi_alto": [int(ingr[a == y].sum()) for y in range(2021, 2025)], "non_calcolabili": int((~dec["valido"]).sum()), "stati_diversi_col_taglio": int(diversi)}
        for v in VERSIONI + (() if nome else ("sempre",)):
            x = simula(D, lun, lati(dec, v), dettaglio=True)
            prove[v + nome] = x
            ris[v + nome] = misure(x)
            serie[v + nome] = settimane(x["giorni"]["netto"])
    nomi = [f"t353_{v}" for v in VERSIONI]
    es = ast.esame({f"t353_{v}": serie[v] for v in VERSIONI}, nomi, base=({}, []))["candidate"]
    ris["esame"] = {v: es[f"t353_{v}"]["in_vigore"] for v in VERSIONI}
    es_u = ast.esame({f"t353_{v}_u": serie[v + "_USDC"] for v in VERSIONI}, [f"t353_{v}_u" for v in VERSIONI], base=({}, []))["candidate"]
    ris["esame_solo_USDC"] = {v: es_u[f"t353_{v}_u"]["in_vigore"] for v in VERSIONI}
    # 200 estrazioni: gli stati dei lunedi' ruotati, stessa rotazione per le due monete
    dec = decisioni(stati(tassi))
    lun = [g(str(x.date())) for x in dec.index]
    salti = np.random.default_rng(SEME).integers(1, len(lun), ESTRAZIONI)
    for v in VERSIONI:
        vero_n, vero_t = composto(prove[v]["giorni"]["netto"]), t_robusto(serie[v])
        nn, tt = [], []
        for k in salti:
            x = simula(D, lun, np.roll(lati(dec, v), int(k)))
            nn.append(composto(x["giorni"]["netto"]))
            tt.append(t_robusto(settimane(x["giorni"]["netto"])))
        ris[f"caso_{v}"] = {"netto_vero": vero_n, "t_vero": vero_t, "quota_netto_almeno_vero": float(np.mean(np.array(nn) >= vero_n)), "quota_t_almeno_vero": float(np.mean(np.array(tt) >= vero_t)),
                            "netto_caso": [float(q) for q in np.quantile(nn, [0.05, 0.5, 0.95])], "t_caso": [float(q) for q in np.quantile(tt, [0.05, 0.5, 0.95])]}
    # file
    pd.DataFrame(serie).rename_axis("giorno").to_csv(QUI / "settimane.csv", float_format="%.10f")
    pd.concat({k: x["giorni"]["netto"] for k, x in prove.items()}, axis=1).rename_axis("giorno").to_csv(QUI / "giorni.csv", float_format="%.10f")
    op = pd.DataFrame([{"uscita": t["uscita"], "versione": k, **{c: t[c] for c in ("moneta", "lato", "entrata", "conto", "netto", "spese", "funding", "motivo")}} for k, x in prove.items() for t in x["operazioni"]])
    op[["uscita"] + [c for c in op.columns if c != "uscita"]].to_csv(QUI / "operazioni.csv", index=False, float_format="%.6f")
    (QUI / "riassunto.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    if "--registra" in sys.argv:
        for v in VERSIONI:
            e, m = ris["esame"][v], ris[v]["tutto"]
            registra("trecentocinquantatreesima", v, {"versione": v, "colonne": "USDC e USDT", "media_giorni": 7, "finestra": 90, "validi": 60, "percentili": [0.2, 0.8], "quota_per_moneta": 0.5},
                     "settimane", len(prove[v]["operazioni"]), {"netto_composto": m["netto_composto"], "t_robusto": e["t"], "probabilita": e["probabilita"], "sharpe_settimane": m["sharpe_settimane"], "discesa": m["discesa"]},
                     e["esito"], "prova 353, 2021-2024", seme=SEME)
    print("conteggi", ris["conteggi"], "ore mancanti", D.senza_ore, "giorni senza funding", len(D.mancanti))
    for v in VERSIONI + ("sempre",):
        m, e = ris[v]["tutto"], ris["esame"].get(v)
        print(v, f"netto {m['netto_composto']:.3f} lordo {m['lordo_composto']:.3f} dd {m['discesa']:.3f} sh {m['sharpe_settimane']:.2f} anni", {a: round(z['netto_composto'], 3) for a, z in ris[v]['anni'].items()},
              "" if not e else f"t {e['t']:.2f} p {e['probabilita']:.3f} {e['esito']}")


if __name__ == "__main__":
    main()
