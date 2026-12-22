"""Controlli della prova 129. Dalla radice (dopo prova.py):
    PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_129.verifiche_prova129
Scrive risultati/verifiche.json, risultati/quadratura_casi.txt e risultati/contributo_episodi.csv. Non registra varianti e non ne prova di nuove."""
from __future__ import annotations

import json
import warnings

import numpy as np
import pandas as pd

from stock.ricerca.prova_129 import prova as P

warnings.filterwarnings("ignore")
ESITI: dict = {}
YAHOO = P.QUI.parent / "dati"


def controllo(nome, ok, nota=""):
    ESITI[nome] = {"ok": bool(ok), "nota": str(nota)}
    print(("ok   " if ok else "NO   ") + nome, nota)


def main():
    m = P.mercato()
    g = P.segnale(m)
    d = P.decisioni(g)
    cal = m.index
    ser = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    acq, ven = P.righe("P"), P.righe("S")

    # 1 periodo, colonne, completezza
    controllo("niente dopo il 31/12/2024", max(ser.index.max(), acq["giorno"].max(), ven["giorno"].max(), cal.max()) < pd.Timestamp("2025-01-01"),
              ser.index.max().date())
    controllo("periodo chiuso non aperto", not P.vault.aperta(129))
    col = set()
    for f in list(P.DATI.glob("openinsider_*.csv.gz")) + [P.DATI128 / "openinsider_P_2015_2024.csv.gz"]:
        col |= set(pd.read_csv(f, nrows=1).columns)
    controllo("nessuna colonna di rendimenti futuri salvata", not {"1d", "1w", "1m", "6m"} & col, sorted(col))
    c = pd.read_csv(P.DATI / "completezza_20_giorni.csv")
    controllo("completezza 20 giorni", c["identici"].all(), f"{int(c['identici'].sum())} di {len(c)}")
    for nome, r in (("acquisti", acq), ("vendite", ven)):
        date = pd.DatetimeIndex(np.sort(r["giorno"].unique()))
        buco = int(max(len(cal[(cal > a) & (cal < b)]) for a, b in zip(date[:-1], date[1:])))
        controllo(f"copertura continua {nome}", buco <= 1, f"buco più lungo {buco} giorni di borsa, dal {date[0].date()}")

    # 2 serie dei prezzi
    for s in ("SPY", "SSO"):
        y = pd.read_csv(YAHOO / f"yahoo_{s}.csv", index_col=0, parse_dates=True)
        y = y[(y.index >= "2006-07-01") & (y.index <= "2024-12-31")]
        sp = y["AdjClose"].pct_change().abs().max()
        controllo(f"{s}: nessun buco né valore mancante", y.notna().all().all() and len(y) == len(cal[cal >= "2006-07-01"]),
                  f"{len(y)} giorni, salto massimo {sp:.3f}")
    due = (m["SSO_cc"] - 2 * m["SPY_cc"]).loc["2006-10-30":]
    controllo("SSO coerente con due volte lo SPY (nessun frazionamento non rettificato)", due.abs().max() < 0.08,
              f"scarto massimo {due.abs().max():.3f} il {due.abs().idxmax().date()}")

    # 3 segnale rifatto a forza bruta su 25 giorni a caso
    rng = np.random.default_rng(1)
    diversi = 0
    for i in rng.choice(np.arange(900, len(cal)), 25, replace=False):
        n = acq[(acq["giorno"] > cal[i - 63]) & (acq["giorno"] <= cal[i])]["simbolo"].nunique()
        s = ven[(ven["giorno"] > cal[i - 63]) & (ven["giorno"] <= cal[i])]["simbolo"].nunique()
        prima = g["N"].iloc[i - 756:i]
        rk = 100 * ((prima < n).sum() + 0.5 * (prima == n).sum()) / 756
        diversi += int(n != g["N"].iloc[i] or s != g["N_vendono"].iloc[i] or abs(rk - g["rango_N"].iloc[i]) > 1e-9)
    controllo("N, vendite e rango rifatti a mano su 25 giorni", diversi == 0, f"diversi {diversi}")

    # 4 nessuno sguardo avanti: tagliando i depositi dopo una data, gli stati prima non cambiano
    for taglio in ("2018-12-31", "2020-03-13", "2022-05-13"):
        t = pd.Timestamp(taglio)
        uguali = True
        for r, col_ in ((acq, "N"), (ven, "N_vendono")):
            n = P.conta(cal, r[r["giorno"] <= t])
            uguali &= np.allclose(n[cal <= t], g[col_][cal <= t], equal_nan=True)
        controllo(f"segnale uguale senza i depositi dopo il {taglio}", uguali)
    controllo("l'ordine è sempre il giorno di borsa dopo la decisione",
              all(cal.get_loc(o) == cal.get_loc(x) + 1 for x, o in zip(d.index, d["ordine"])), f"{len(d)} settimane")

    # 5 il conto: stato sempre zero = SPY
    zero = np.zeros(len(d), np.int8)
    x, *_ = P.periodo(m, d, zero, "V1", P.INIZIO, P.vault.FINE_SVILUPPO)
    controllo("senza mai «di più» il conto è lo SPY", np.abs(x - m["SPY_cc"].reindex(x.index)).max() < 1e-9,
              f"scarto massimo {np.abs(x - m['SPY_cc'].reindex(x.index)).max():.1e}")

    # 6 quadratura a mano di casi veri, dai prezzi Yahoo grezzi e dalle righe di OpenInsider
    Y = {s: pd.read_csv(YAHOO / f"yahoo_{s}.csv", index_col=0, parse_dates=True) for s in ("SPY", "SSO")}
    tb = pd.read_csv(YAHOO / "p61_fred_DTB3.csv", index_col=0, parse_dates=True).iloc[:, 0]
    tb = pd.to_numeric(tb, errors="coerce").dropna()

    def pezzi(s, oggi, ieri):
        a, b = Y[s].loc[oggi], Y[s].loc[ieri]
        adj_open = a["Open"] * a["AdjClose"] / a["Close"]
        return adj_open / b["AdjClose"] - 1, a["AdjClose"] / adj_open - 1

    testo, scarti = [], []

    def caso(titolo, v, giorno):
        giorno = pd.Timestamp(giorno)
        i = Y["SPY"].index.get_loc(giorno)
        ieri = Y["SPY"].index[i - 1]
        _, pesi, _, _, _, idx = P.periodo(m, d, P.stati(d, v), v, P.INIZIO, P.vault.FINE_SVILUPPO)
        w = pesi[idx.get_loc(ieri)]
        cassa = 1 - w.sum()
        ng = (giorno - ieri).days
        tasso = tb[tb.index < giorno].iloc[-1]
        interessi = cassa * 0.0675 / 360 * ng if cassa < 0 else cassa * tasso / 100 / 252
        p = [w[k] * (1 + pezzi(s, giorno, ieri)[0]) for k, s in enumerate(("SPY", "SSO"))]
        conto = p[0] + p[1] + cassa + interessi
        righe = [f"== {titolo}: {v}, {giorno.date()} (giorno prima {ieri.date()})",
                 f"pesi alla chiusura prima: SPY {w[0]:.5f} SSO {w[1]:.5f} cassa {cassa:.5f}; {ng} giorni di calendario; interessi {interessi:.7f}",
                 f"dopo la notte: SPY {p[0]:.6f} SSO {p[1]:.6f} conto {conto:.6f}"]
        cassa2 = cassa + interessi
        if giorno in set(d["ordine"]):
            dec = d.index[d["ordine"] == giorno][0]
            j = cal.get_loc(dec)
            n = acq[(acq["giorno"] > cal[j - 63]) & (acq["giorno"] <= dec)]["simbolo"].nunique()
            prima = g["N"].iloc[j - 756:j]
            rk = 100 * ((prima < n).sum() + 0.5 * (prima == n).sum()) / 756
            st = P.stati(d, v)[d.index.get_loc(dec)]
            obiettivo = P.bersagli(np.array([st]), v)[0]
            new = [obiettivo[k] * conto for k in range(2)]
            delta = [new[k] - p[k] for k in range(2)]
            costo = abs(delta[0]) * 0.0002 + abs(delta[1]) * 0.0005 + sum(max(0, -x_) for x_ in delta) * 0.0000206
            cassa2 = conto - sum(new) - costo
            p = new
            righe.append(f"decisione {dec.date()}: società che comprano {n}, rango {rk:.1f}, stato {st:+d}; obiettivo SPY {obiettivo[0]} SSO {obiettivo[1]}; "
                         f"scambiato SPY {delta[0]:+.6f} SSO {delta[1]:+.6f}, costo {costo:.7f}")
        p = [p[k] * (1 + pezzi(s, giorno, ieri)[1]) for k, s in enumerate(("SPY", "SSO"))]
        r = p[0] + p[1] + cassa2 - 1
        atteso = ser.loc[giorno, v]
        righe.append(f"rendimento a mano {r:.8f}; nel file {atteso:.8f}; SPY {ser.loc[giorno, 'SPY']:.8f}")
        testo.extend(righe)
        scarti.append(abs(r - atteso))

    caso("entrata al 150% dopo il crollo", "V1", "2020-03-16")
    caso("fine settimana con debito (3 giorni)", "V1", "2020-03-23")
    caso("passaggio a SSO", "V3", "2018-12-10")
    caso("entrata al 200% la vigilia di Natale", "V2", "2018-12-24")
    caso("discesa al 50% con la cassa che rende", "V6", "2016-08-01")
    caso("ritorno al 100%", "V1", "2020-07-20")
    controllo("quadratura a mano di 6 casi", max(scarti) < 1e-7, f"scarto massimo {max(scarti):.1e}")
    (P.RIS / "quadratura_casi.txt").write_text("\n".join(testo) + "\n", encoding="utf-8")

    # 7 da quali episodi viene la differenza con lo SPY (somma dei rendimenti in più, non composta)
    righe = []
    for v in P.VARIANTI:
        st = pd.Series(P.stati(d, v), index=d["ordine"])
        st = st.reindex(ser.index).ffill()
        st = st.fillna(P.stati(d, v)[(d["ordine"] < P.INIZIO).sum() - 1])
        diff = ser[v] - ser["SPY"]
        for _, b in st.groupby((st != st.shift()).cumsum()):
            righe.append({"variante": v, "stato": int(b.iloc[0]), "dal": b.index[0].date(), "al": b.index[-1].date(), "giorni": len(b),
                          "differenza_con_spy": float(diff.loc[b.index].sum())})
    pd.DataFrame(righe).to_csv(P.RIS / "contributo_episodi.csv", index=False)

    # 8 registro
    reg = pd.read_csv(P.REGISTRO)
    controllo("registro: tutte le varianti e i controlli, nessun errore", set(P.VARIANTI) <= set(reg["variante"]) and (reg["esito"] == "ok").all(),
              f"{len(reg)} righe")
    (P.RIS / "verifiche.json").write_text(json.dumps(ESITI, indent=1, ensure_ascii=False), encoding="utf-8")
    print("controlli superati", sum(v["ok"] for v in ESITI.values()), "di", len(ESITI))


if __name__ == "__main__":
    main()
