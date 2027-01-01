"""Prova 364: i dollari digitali che entrano nei portafogli di Binance, e Bitcoin ed Ether.

Regole: TRECENTOSESSANTAQUATTRESIMA.md. Uso: python3 -m research.programma7.trecentosessantaquattresima [--registra]
Per il periodo chiuso (solo a prova aperta): lettori.apri(364) e le date nuove in `esegui`.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori, prove

OUT = Path(__file__).parent / "risultati_trecentosessantaquattresima"
MONETE = ("BTCUSDT", "ETHUSDT")
VERSIONI = ("A", "B", "C")
SEME = 364
CAPITALE = 1000.0
SALTO = 1e9
FILTRI = json.loads((Path(__file__).parents[1] / "src" / "minimi_binance.json").read_text())["filtri"]


def g(data: str) -> int:
    return int(pd.Timestamp(data).value // 86_400_000_000_000)


def anno(giorno) -> np.ndarray:
    return pd.to_datetime(np.atleast_1d(giorno) * 86400, unit="s").year.to_numpy()


def lunedi(d: int) -> bool:
    return (d + 3) % 7 == 0          # il giorno 0 è un giovedì


def saldi() -> pd.DataFrame:
    s = lettori.saldi_ethereum()[["USDT", "USDC"]]
    s.index = [g(x) for x in s.index]
    return s.reindex(range(s.index[0], s.index[-1] + 1))


def segnali(u: pd.DataFrame, fine: int, azzera: bool = True) -> dict:
    """{versione: Series lunedì -> 1 acceso, 0 spento}; solo i lunedì con il segnale. Usa le righe fino alla domenica."""
    d = u.diff()
    if azzera:
        d = d.mask(d.abs() > SALTO, 0.0)
    flusso = d.sum(axis=1, min_count=2)
    totale = u.sum(axis=1, min_count=2)
    lun = np.array([x for x in range(int(u.index[0]), fine + 1) if lunedi(x)])
    dom = lun - 1
    out = {}
    for nome, k in (("A", 7), ("B", 28)):
        x = pd.Series(flusso.rolling(k).sum().round(6).reindex(dom).to_numpy(), index=lun).dropna()
        out[nome] = (x > 0).astype(int)
    f7 = flusso.rolling(7).sum().reindex(dom).to_numpy()
    r = np.round(f7 / totale.reindex(dom - 7).to_numpy(), 12)
    c = {}
    for i in range(52, len(lun)):
        p = r[i - 52:i]
        if np.isfinite(p).all() and np.isfinite(r[i]):
            c[int(lun[i])] = int(r[i] > np.quantile(p, 2 / 3))
    out["C"] = pd.Series(c, dtype=int)
    return out


def dati_contratti(dal: int, al: int) -> dict:
    """Aperture, chiusure, minimi e funding per unità di moneta, giorno per giorno."""
    p = lettori.giornaliere()
    t0 = int(p["t0"])
    col = [p["simboli"].index(m) for m in MONETE]
    taglio = slice(dal - t0, al - t0 + 1)
    out = {k: p[v][taglio][:, col] for k, v in (("o", "open"), ("c", "close"), ("l", "low"))}
    assert all(np.isfinite(v).all() for v in out.values()), "giorni senza prezzo"
    fu = np.zeros_like(out["o"])
    mancanti = 0
    for j, m in enumerate(MONETE):
        f = lettori.funding(m)
        ore = lettori.ore(m)
        minuto = (f["ts"] + 30_000) // 60_000
        giorno = ((minuto - 1) // 1440).to_numpy()
        ora = (minuto // 60).to_numpy()
        prezzo = ore["open"].reindex(ora)
        senza = prezzo.isna().to_numpy()
        prezzo = prezzo.to_numpy().copy()
        # all'ora senza candela vale l'ultima chiusura
        if senza.any():
            prezzo[senza] = ore["close"].reindex(ora[senza] - 1, method="ffill").to_numpy()
        sel = (giorno >= dal) & (giorno <= al)
        mancanti += int(senza[sel].sum())
        np.add.at(fu[:, j], giorno[sel] - dal, (prezzo * f["tasso"].to_numpy())[sel])
    out.update(fu=fu, dal=dal, funding_senza_candela=mancanti,
               stimati=int(p["funding_stimato"][taglio][:, col].sum()))
    return out


def dati_pronti(dal: int, al: int) -> dict:
    p = lettori.pronti_2018_2020()
    col = [list(p["simboli"]).index(m) for m in MONETE]
    taglio = slice(dal - int(p["t0"]), al - int(p["t0"]) + 1)
    o, c = p["open"][taglio][:, col], p["close"][taglio][:, col]
    assert np.isfinite(o).all() and np.isfinite(c).all(), "giorni a pronti senza prezzo"
    return {"o": o, "c": c, "l": np.minimum(o, c), "fu": np.zeros_like(o), "dal": dal}


def conto(m: dict, segnale: dict, tasso: float, chiudi_alla_fine: bool = False, mai_dopo: int | None = None) -> dict:
    """segnale: {giorno di decisione: 0/1}. `mai_dopo`: da quel giorno si può solo chiudere."""
    n = len(m["o"])
    passo = [FILTRI[x]["passo"] for x in MONETE]
    minimo = [FILTRI[x]["valore_minimo"] for x in MONETE]
    E, q = CAPITALE, [0.0, 0.0]
    righe = np.zeros((n, 5))        # rendimento, lordo, spese, funding, minimo del giorno
    aperte, ops = [None, None], []
    saltati, liquidato = 0, None
    O, C, L, FU = (m[k].tolist() for k in ("o", "c", "l", "fu"))

    def scambia(j, nuova, prezzo, d, tipo):
        delta = nuova - q[j]
        costo = abs(delta) * prezzo * tasso
        if q[j] == 0:
            aperte[j] = {"entrata": d, "nozionale": nuova * prezzo, "pnl": 0.0, "lordo": 0.0, "spese": 0.0, "funding": 0.0, "moneta": MONETE[j]}
        aperte[j]["spese"] += costo
        aperte[j]["pnl"] -= costo
        q[j] = nuova
        if nuova == 0:
            ops.append({"uscita": d, **aperte[j], "tipo": tipo})
            aperte[j] = None
        return costo

    def segna(j, lordo=0.0, funding=0.0):
        if aperte[j]:
            aperte[j]["lordo"] += lordo
            aperte[j]["funding"] += funding
            aperte[j]["pnl"] += lordo - funding

    for i in range(n):
        d = m["dal"] + i
        E0, lordo, spese, fund = E, 0.0, 0.0, 0.0
        for j in (0, 1):
            if i and q[j]:
                x = q[j] * (O[i][j] - C[i - 1][j])
                segna(j, x)
                lordo += x
        E += lordo
        if d in segnale:
            acceso = segnale[d] and not (mai_dopo is not None and d >= mai_dopo)
            base = E
            for j in (0, 1):
                nuova = round(np.floor(0.5 * base / O[i][j] / passo[j] + 1e-9) * passo[j], 9) if acceso else 0.0
                if abs(nuova - q[j]) < 1e-9:
                    continue
                if nuova and abs(nuova - q[j]) * O[i][j] < minimo[j]:
                    saltati += 1
                    continue
                spese += scambia(j, nuova, O[i][j], d, "segnale spento")
            E -= spese
        minimo_giorno = E + sum(q[j] * (L[i][j] - O[i][j]) for j in (0, 1))
        intraday = 0.0
        for j in (0, 1):
            if q[j]:
                x, f = q[j] * (C[i][j] - O[i][j]), q[j] * FU[i][j]
                segna(j, x, f)
                intraday += x
                fund += f
        E += intraday - fund
        lordo += intraday
        if i == n - 1 and chiudi_alla_fine:
            for j in (0, 1):
                if q[j]:
                    c = scambia(j, 0.0, C[i][j], d, "fine del periodo")
                    spese += c
                    E -= c
        righe[i] = (E / E0 - 1, lordo / E0, spese / E0, fund / E0, minimo_giorno)
        if E <= 0:
            liquidato = d
            break
    assert not any(q) or not chiudi_alla_fine
    giorni = pd.DataFrame(righe, columns=["netto", "lordo", "spese", "funding", "minimo"], index=m["dal"] + np.arange(n))
    giorni["conto"] = CAPITALE * np.cumprod(1 + giorni["netto"])
    return {"giorni": giorni, "ops": ops, "saltati": saltati, "liquidato": liquidato, "aperte": sum(map(abs, q))}


def settimane(giorni: pd.DataFrame, primo: int, ultima: int) -> pd.Series:
    """Settimane intere dal lunedì `primo` al lunedì `ultima`: prodotto dei giorni."""
    return pd.Series({w: float(np.prod(1 + giorni["netto"].loc[w:w + 6].to_numpy()) - 1) for w in range(primo, ultima + 1, 7)})


def discesa(conto_: np.ndarray, minimi: np.ndarray | None = None) -> float:
    picco = np.maximum.accumulate(np.concatenate([[CAPITALE], conto_]))
    if minimi is None:
        return float((np.concatenate([[CAPITALE], conto_]) / picco - 1).min())
    return float(min(0.0, (minimi / picco[:-1] - 1).min()))


def sharpe(x, k) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(k)) if x.std(ddof=1) > 0 else 0.0


def misure_ops(ops: list) -> dict:
    r = np.array([o["pnl"] / o["nozionale"] for o in ops])
    if not len(r):
        return {"operazioni": 0}
    tipi = pd.Series([o["tipo"] for o in ops]).value_counts().to_dict()
    return {"operazioni": len(r), "ingressi": len({o["entrata"] for o in ops}),
            "durata_media_giorni": float(np.mean([o["uscita"] - o["entrata"] for o in ops])),
            "quota_vinte": float((r > 0).mean()), "rendimento_medio": float(r.mean()),
            "vincita_media": float(r[r > 0].mean()) if (r > 0).any() else 0.0,
            "perdita_media": float(r[r <= 0].mean()) if (r <= 0).any() else 0.0,
            "uscite": tipi, "peggiori_5": [round(float(v), 4) for v in np.sort(r)[:5]],
            "costo_medio_per_operazione": float(np.mean([(o["spese"] + o["funding"]) / o["nozionale"] for o in ops]))}


def riassunto(r: dict, primo: int, ultima: int) -> dict:
    d, w = r["giorni"], settimane(r["giorni"], primo, ultima)
    ad, aw = anno(d.index), anno(w.index)
    per_anno = {}
    for a in sorted(set(ad)):
        x = d[ad == a]
        per_anno[int(a)] = {"netto_composto": float(np.prod(1 + x["netto"]) - 1), "netto_somma": float(x["netto"].sum()),
                            "lordo_somma": float(x["lordo"].sum()), "spese": float(x["spese"].sum()), "funding": float(x["funding"].sum()),
                            "settimane_somma_esame": float(w[aw == a].sum()), "discesa": float((np.cumprod(1 + x["netto"]) / np.maximum(1, np.maximum.accumulate(np.cumprod(1 + x["netto"]))) - 1).min()),
                            **misure_ops([o for o in r["ops"] if anno(o["uscita"]) == a])}
    return {"netto_composto": float(d["conto"].iloc[-1] / CAPITALE - 1), "somma_settimane": float(w.sum()),
            "composto_settimane": float(np.prod(1 + w) - 1), "sharpe_52": sharpe(w, 52), "sharpe_365": sharpe(d["netto"], 365),
            "discesa_chiusure": discesa(d["conto"].to_numpy()), "discesa_prezzi_peggiori": discesa(d["conto"].to_numpy(), d["minimo"].to_numpy()),
            "spese": float(d["spese"].sum()), "funding": float(d["funding"].sum()), "lordo_somma": float(d["lordo"].sum()),
            "ordini_saltati_minimi": r["saltati"], "conto_a_zero": r["liquidato"], "per_anno": per_anno, **misure_ops(r["ops"])}


def esegui(dal=g("2021-01-01"), al=g("2024-12-31"), primo=g("2021-01-04"), ultima=g("2024-12-23"), chiusura=g("2024-12-30")):
    OUT.mkdir(exist_ok=True)
    u = saldi()
    u = u.loc[:al]
    sig, sig_nz = segnali(u, al), segnali(u, al, azzera=False)
    # sguardo nel futuro: ogni lunedì rifatto con i saldi tagliati alla domenica
    diversi = 0
    for w in range(primo - 7, chiusura + 1, 7):
        t = segnali(u.loc[:w - 1], w)
        diversi += sum(int(t[v].get(w, -1) != sig[v].get(w, -1)) for v in VERSIONI)
    assert diversi == 0, "sguardo nel futuro"
    m = dati_contratti(dal, al)
    lun = list(range(primo, chiusura + 1, 7))
    tasso = 0.0005 + 0.0001

    def decisioni(serie: pd.Series) -> dict:
        d = {w: int(serie[w]) for w in lun}
        d[dal] = int(serie[primo - 7])          # 1° gennaio: la decisione del lunedì prima
        return d

    def fai(dec):
        return conto(m, dec, tasso, chiudi_alla_fine=True, mai_dopo=chiusura)

    ris = {"funding_senza_candela": m["funding_senza_candela"], "funding_stimato": m["stimati"], "versioni": {}}
    rif = fai({w: 1 for w in [dal] + lun})
    ris["riferimento"] = riassunto(rif, primo, ultima)
    w_rif = settimane(rif["giorni"], primo, ultima)
    w_rif.rename_axis("settimana").rename("netto").to_csv(OUT / "riferimento_settimanale.csv")
    rng = np.random.default_rng(SEME)
    nuove = {}
    for v in VERSIONI:
        r = fai(decisioni(sig[v]))
        s = riassunto(r, primo, ultima)
        w = settimane(r["giorni"], primo, ultima)
        assert len(w) == (ultima - primo) // 7 + 1
        nuove["364_" + v] = w
        w.rename_axis("settimana").rename("netto").to_csv(OUT / f"settimane_{v}.csv")
        r["giorni"].rename_axis("giorno").to_csv(OUT / f"giorni_{v}.csv")
        pd.DataFrame(r["ops"]).to_csv(OUT / f"operazioni_{v}.csv", index=False)
        acceso = np.array([sig[v][x] for x in range(primo, ultima + 1, 7)])
        prima = np.array([sig[v][x - 7] for x in range(primo, ultima + 1, 7)])
        aw = anno(w.index)
        s["conteggi"] = {int(a): {"settimane_dentro": int(acceso[aw == a].sum()), "ingressi": int(((acceso == 1) & (prima == 0))[aw == a].sum())} for a in sorted(set(aw))}
        s["riferimento_nelle_settimane"] = {"accese_media": float(w_rif[acceso == 1].mean()), "spente_media": float(w_rif[acceso == 0].mean()),
                                            "accese_in_discesa": int(((acceso == 1) & (w_rif < 0).to_numpy()).sum()), "accese": int(acceso.sum()),
                                            "in_discesa_tutte": int((w_rif < 0).sum()), "tutte": len(w_rif)}
        s["fa_meglio_del_riferimento"] = bool(s["netto_composto"] > ris["riferimento"]["netto_composto"] and s["sharpe_52"] > ris["riferimento"]["sharpe_52"])
        s["senza_la_settimana_migliore_composto"] = float(np.prod(1 + w.drop(w.idxmax())) - 1)
        # segnale spostato a caso
        serie = np.array([sig[v][x] for x in range(primo, ultima + 1, 7)])
        caso = []
        for k in rng.integers(1, len(serie), 200):
            dec = dict(zip(range(primo, ultima + 1, 7), np.roll(serie, k).tolist()))
            dec.update({chiusura: 0, dal: int(sig[v][primo - 7])})
            x = settimane(fai(dec)["giorni"], primo, ultima)
            caso.append((float(np.prod(1 + x) - 1), sharpe(x, 52)))
        caso = np.array(caso)
        s["spostato_a_caso"] = {"composto_mediano": float(np.median(caso[:, 0])), "composto_95": float(np.quantile(caso[:, 0], 0.95)),
                                "quota_uguale_o_meglio_composto": float((caso[:, 0] >= s["composto_settimane"]).mean()),
                                "sharpe_mediano": float(np.median(caso[:, 1])), "quota_uguale_o_meglio_sharpe": float((caso[:, 1] >= s["sharpe_52"]).mean())}
        ris["versioni"][v] = s
    # A senza azzerare i salti
    r = fai(decisioni(sig_nz["A"]))
    s = riassunto(r, primo, ultima)
    s["lunedi_diversi_da_A"] = int(sum(sig_nz["A"][w] != sig["A"][w] for w in range(primo, ultima + 1, 7)))
    ris["A_senza_azzerare"] = s
    settimane(r["giorni"], primo, ultima).rename_axis("settimana").rename("netto").to_csv(OUT / "controllo_senza_azzerare.csv")
    # esame in vigore
    e = asticella.esame(nuove, list(nuove), base=({}, []))["candidate"]
    ris["esame"] = {v: e["364_" + v]["in_vigore"] for v in VERSIONI}
    return ris, sig


def pronti(sig: dict) -> dict:
    """2019-2020 a pronti: informa, non blocca. Fine alla chiusura del 27 dicembre 2020."""
    fine, out = g("2020-12-27"), {}
    for v in VERSIONI + ("riferimento",):
        primo = int(sig["A" if v == "riferimento" else v].index[0])
        m = dati_pronti(primo, fine)
        dec = {w: 1 if v == "riferimento" else int(sig[v][w]) for w in range(primo, fine + 1, 7)}
        r = conto(m, dec, 0.0015, chiudi_alla_fine=True)
        s = riassunto(r, primo, fine - 6)
        s["primo_lunedi"] = primo
        out[v] = s
    return out


def main() -> None:
    ris, sig = esegui()
    ris["pronti_2019_2020"] = pronti(sig)
    (OUT / "risultati.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False, default=lambda x: x.item()))
    for v in VERSIONI:
        s, e = ris["versioni"][v], ris["esame"][v]
        print(v, f"netto {s['netto_composto']:.3f} somma {s['somma_settimane']:.3f} sh {s['sharpe_52']:.2f} dd {s['discesa_chiusure']:.3f} op {s['operazioni']}",
              f"t {e['t']:.2f} p {e['probabilita']:.3f} {e['esito']}", {a: round(x, 3) for a, x in e["per_anno"].items()})
    s = ris["riferimento"]
    print("rif", f"netto {s['netto_composto']:.3f} sh {s['sharpe_52']:.2f} dd {s['discesa_chiusure']:.3f}")
    if "--registra" in sys.argv:
        for v, k in (("A", 7), ("B", 28), ("C", 7)):
            s, e = ris["versioni"][v], ris["esame"][v]
            parametri = {"versione": v, "giorni_flusso": k, "regola": "terzo_alto_52" if v == "C" else "sopra_zero", "salto_azzerato": SALTO}
            misure = {x: s[x] for x in ("netto_composto", "somma_settimane", "sharpe_52", "sharpe_365", "discesa_chiusure", "spese", "funding")}
            misure.update(t=e["t"], probabilita=e["probabilita"], per_anno=e["per_anno"])
            prove.registra("trecentosessantaquattresima", "trecentosessantaquattresima_" + v, parametri, "1w", s["operazioni"], misure, e["esito"],
                           "2021-2024", seme=SEME)


if __name__ == "__main__":
    main()
