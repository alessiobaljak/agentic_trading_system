"""Il buco del 2022 (30 dicembre 2026, trovato dalla verifica della prova 316): nel pannello mancano le candele giornaliere del 26-28 febbraio 2022 (48 monete) e
dell'1-2 aprile 2022 (49 monete). Con la regola dei 30 giorni pieni quelle monete restano fuori dall'universo per circa due mesi. Qui si riempiono **in memoria** (stessa
candela, interfaccia pubblica di Binance) e si rifanno F5, G1 e G11 al 300% con lo stop, 2021-2024, con e senza il buco.
Scritto prima di vedere i numeri: è una correzione dei dati, non una variante; il risultato si riporta in qualunque verso; il pannello vero non cambia finché non si rifanno le
serie base tutte insieme (backlog P60, P71, P72). Uso: python3 -W ignore -m research.miglioramenti.misure_f5.buco_2022"""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from research.programma6 import seconda as sc

QUI = Path(__file__).resolve().parent
URL = "https://www.binance.com/fapi/v1/klines"
GIORNI = [sc.giorno(2022, 2, 26), sc.giorno(2022, 2, 27), sc.giorno(2022, 2, 28), sc.giorno(2022, 4, 1), sc.giorno(2022, 4, 2)]


def pieno(pan: dict) -> tuple:
    """Una copia del pannello con i cinque giorni riempiti, e l'elenco di quello che si è riempito."""
    p = dict(pan)
    for k in ("open", "high", "low", "close", "quote_volume", "volume", "taker_buy_quote_volume", "funding"):
        if k in p:
            p[k] = np.array(p[k], copy=True)
    t0, sim, C = pan["t0"], pan["simboli"], np.asarray(pan["close"], float)
    vuoti = [(g, j) for g in GIORNI for j in range(len(sim)) if not np.isfinite(C[g - t0, j]) and np.isfinite(C[g - t0 - 10:g - t0, j]).any() and np.isfinite(C[g - t0 + 1:g - t0 + 11, j]).any()]

    def chiedi(gj):
        g, j = gj
        s, _, _ = sc.simbolo_base(sim[j])
        for _ in range(3):
            try:
                r = requests.get(URL, params={"symbol": s, "interval": "1d", "startTime": g * 86_400_000, "endTime": g * 86_400_000 + 86_399_999, "limit": 1}, timeout=20)
                x = [k for k in r.json() if int(k[0]) == g * 86_400_000] if r.status_code == 200 else []
                return x[0] if x else None
            except (requests.RequestException, ValueError):
                continue
        return None
    with ThreadPoolExecutor(6) as ex:
        candele = list(ex.map(chiedi, vuoti))
    fatti, no, fund = [], [], {}
    for (g, j), k in zip(vuoti, candele):
        if k is None:
            no.append((sim[j], sc.data(g)))
            continue
        for nome, q in (("open", 1), ("high", 2), ("low", 3), ("close", 4), ("volume", 5), ("quote_volume", 7), ("taker_buy_quote_volume", 10)):
            if nome in p:
                p[nome][g - t0, j] = float(k[q])
        if j not in fund:
            fund[j] = sc.funding_giorni(sc.simbolo_base(sim[j])[0], api=False)
        if g in fund[j].index:
            p["funding"][g - t0, j] = float(fund[j][g])
        fatti.append((sim[j], sc.data(g)))
    return p, fatti, no


def main():
    from research.programma7 import duecentocinquantasettesima as c257
    vero = sc.pannello()
    nuovo, fatti, no = pieno(vero)
    print("giorni-moneta riempiti", len(fatti), "non trovati", len(no), "monete", len({s for s, _ in fatti}), flush=True)
    out, orig = {"riempiti": len(fatti), "non_trovati": no, "monete": sorted({s for s, _ in fatti})}, sc.pannello
    serie = {}
    for nome, pan in (("com'è", vero), ("pieno", nuovo)):
        sc.pannello = lambda *a, _p=pan, **k: _p
        try:
            cx = c257.contesto()
            for st, P in (("F5", c257.periodi_F5(cx)), ("G1", c257.periodi_G(cx, "G1")), ("G11", c257.periodi_G(cx, "G11"))):
                s = c257.simula(P, None, True)
                E = np.asarray(s["E"], float)
                g0 = int(P["day0"][0])
                serie[(st, nome)] = pd.Series(np.diff(np.concatenate([[1.0], E])) / np.concatenate([[1.0], E[:-1]]), index=range(g0, g0 + len(E)))
            print(nome, "fatto", flush=True)
        finally:
            sc.pannello = orig
    righe = {}
    for (st, nome), r in serie.items():
        a = pd.to_datetime(r.index.to_numpy() * 86400, unit="s")
        anni = (1 + r).groupby(a.year).prod() - 1
        w = (1 + r).groupby((r.index.to_numpy() + 3) // 7).prod() - 1
        E = (1 + r).cumprod()
        righe[f"{st} {nome}"] = {**{str(k): round(float(v), 4) for k, v in anni.items()}, "tutto": round(float(E.iloc[-1] - 1), 4),
                                 "Sharpe": round(float(w.mean() / w.std() * np.sqrt(52)), 3), "discesa": round(float((E / E.cummax() - 1).min()), 4)}
    mesi = {st: {m: [round(float((1 + serie[(st, n)][d]).prod() - 1), 4) for n in ("com'è", "pieno")]
                 for m in ("2022-03", "2022-04", "2022-05") for d in [[g for g in serie[(st, "pieno")].index if sc.data(g).startswith(m)]]} for st in ("F5", "G1", "G11")}
    out |= {"conti": righe, "mesi_com_e_e_pieno": mesi}
    (QUI / "buco_2022.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(pd.DataFrame(righe).T.to_string())
    print(mesi)


if __name__ == "__main__":
    main()
