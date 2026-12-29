"""Correzione (AMBIGUITA.md): 0,0043 $ per azione per lato (stock/README.md) sulle serie 13 e 176; controllo che lo scarto delle altre la copra.

    python3 -W ignore -m stock.ricerca.prova_217.commissione
"""
import numpy as np
import pandas as pd
import requests


def _no(*a, **k):
    raise RuntimeError("rete vietata")


requests.get = _no
requests.Session.request = _no

from stock.ricerca import aste, dati_comuni as dc, vault  # noqa: E402
from stock.ricerca.prova_217 import dati  # noqa: E402

AZIONE = 0.0043
PREZZO_PRUDENTE = 5.0


def tredici() -> tuple[pd.Series, dict]:
    from stock.ricerca.prova_013 import prova as P13
    P, spy, notte, elig, scambi, cal, sg, el, sc = P13.segnale_e_gruppi()
    s, _ = P13.serie_notte(P13.tassi_da_costi()["1 C_posizioni"], notte, elig, scambi)
    vecchia = dati.leggi(dati.RIC / "prova_013/risultati/serie_1.csv", "netto")
    scarto = dati._confronta("13", vault.taglia(s["netto"]), vecchia)
    pos = {i: P13.posizioni_di(i, el, sc, sg) for i in range(len(cal) - 1)}
    nomi = np.array(notte.columns)
    usati = sorted({nomi[j] for p in pos.values() if p for gruppo in p for j in gruppo})
    grezze = {}
    for n in usati:
        f = dc.DATI / f"alpaca_{n}_1Day_2015-01-01_2024-12-31_raw.csv.gz"
        if f.exists():
            d = dc._leggi(f)
            d.index = d.index.tz_localize(None).normalize()
            grezze[n] = vault.taglia(d)["Close"]
    G = pd.DataFrame(grezze).reindex(index=cal, columns=nomi).to_numpy(float)
    asta = aste.leggi(("aste500",))["ch"].reindex(index=cal, columns=nomi).to_numpy(float)
    com, n_asta, n_prud, n_tot, prezzi = {}, 0, 0, 0, []
    for i, p in pos.items():
        if p is None:
            continue
        j = np.array(sorted(p[0]) + sorted(p[1]))
        x = G[i, j].copy()
        m = ~(x > 0)
        x[m] = asta[i, j][m]
        m2 = ~(x > 0)
        x[m2] = PREZZO_PRUDENTE
        n_asta += int(m.sum() - m2.sum())
        n_prud += int(m2.sum())
        n_tot += len(j)
        prezzi.append(x)
        com[cal[i + 1]] = P13.PESO * float((2 * AZIONE / x).sum())
    nuova = vecchia - pd.Series(com).reindex(vecchia.index).fillna(0.0)
    info = {"strategia": "13", "scarto_riproduzione": scarto, "posizioni": n_tot, "prezzo_dall_asta": n_asta, "prezzo_prudente_5": n_prud,
            "prezzo_mediano": float(np.median(np.concatenate(prezzi))), "commissione_punti_l_anno": float(pd.Series(com).mean() * 252 * 100)}
    return nuova, info


def centosettantasei() -> tuple[pd.Series, dict]:
    from stock.ricerca.prova_172 import prova as Q
    f = pd.read_parquet(dati.RIC / "dati/p176d/posizioni.parquet")
    f = f[f.g <= "2024-12-31"]
    col = dati.SERIE_ORIGINE_176[1]
    vecchia = dati.leggi(dati.RIC / dati.SERIE_ORIGINE_176[0], col)
    scarto = dati._confronta("176", vault.taglia(Q.rend(f, 25, extra=1e-4)), vecchia)
    manca = ~(f.ch > 0)
    lontana = ~manca & ((f.ch / f.P1 - 1).abs() > 0.15)
    x = f.ch.where(~manca, f.P1).where(~lontana, np.minimum(f.ch, f.P1))
    if not (x > 0).all():
        raise SystemExit("176: prezzi mancanti anche alle 15:45: mi fermo")
    com = (0.5 / 25 * 2 * AZIONE / x).groupby(f.g).sum()
    nuova = vecchia - com.reindex(vecchia.index).fillna(0.0)
    info = {"strategia": "176", "scarto_riproduzione": scarto, "posizioni": len(f), "asta_mancante": int(manca.sum()), "asta_lontana_oltre_15": int(lontana.sum()),
            "prezzo_mediano": float(x.median()), "commissione_punti_l_anno": float(com.mean() * 252 * 100)}
    return nuova, info


def altre() -> pd.DataFrame:
    """Commissione in punti base sul prezzo non aggiustato piu' basso dal 2016, contro lo scarto per lato gia' dentro le serie che usano il fondo."""
    D = dati.RIC / "dati"
    fondi = {"SPY": ("SPY.csv", 1.0, "20, 50, 56, 60, 96, 116, 153"), "QQQ": ("QQQ.csv", 2.0, "35"), "IEF": ("p28_yahoo_IEF.csv", 1.0, "88, 153"),
             "TLT": ("p61_yahoo_TLT.csv", 5.0, "61"), "GLD": ("p61_yahoo_GLD.csv", 5.0, "61"), "DBC": ("p61_yahoo_DBC.csv", 5.0, "61"), "UUP": ("p61_yahoo_UUP.csv", 5.0, "61")}
    out = []
    for s, (f, scarto, chi) in fondi.items():
        d = vault.taglia(pd.read_csv(D / f, index_col=0, parse_dates=True))
        c = d["Close"][d.index >= "2016-01-01"].dropna()
        out.append({"fondo": s, "serie": chi, "prezzo_minimo": float(c.min()), "prezzo_mediano": float(c.median()), "commissione_pb_al_prezzo_minimo": AZIONE / c.min() * 1e4,
                    "scarto_minimo_nelle_serie_pb": scarto, "coperta": bool(AZIONE / c.min() * 1e4 <= scarto)})
    return pd.DataFrame(out)


if __name__ == "__main__":
    dati.USCITA.mkdir(parents=True, exist_ok=True)
    info = []
    for k, fun in (("13", tredici), ("176", centosettantasei)):
        nuova, i = fun()
        nuova.rename(dati.SERIE[k][1]).to_csv(dati.USCITA / f"serie_{k}.csv", index_label="data")
        info.append(i)
        print(i)
    pd.DataFrame(info).to_csv(dati.QUI / "risultati" / "commissione_13_176.csv", index=False)
    t = altre()
    t.to_csv(dati.QUI / "risultati" / "commissione_etf.csv", index=False)
    print(t.round(2).to_string(index=False))
