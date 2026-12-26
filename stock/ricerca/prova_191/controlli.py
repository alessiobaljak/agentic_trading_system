"""Prova 191: controlli 2 e 3 (conteggi, copertura, entrate dopo l'annuncio, niente dal 2025). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_191.controlli"""
import json
import numpy as np
import pandas as pd
from stock.ricerca.prova_191 import dati as B
from stock.ricerca.prova_191.scarica import D, QUI

RIS = QUI / "risultati"
FESTE_2025_26 = ["2025-01-01", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01",
                 "2025-11-27", "2025-12-25", "2026-01-01", "2026-01-19", "2026-02-16"]


def calendario() -> pd.DatetimeIndex:
    """Sedute 2016-2024 (dallo SPY) più le sedute future già note in anticipo (solo date, nessun prezzo)."""
    s = pd.read_csv(B.D.parent / "alpaca_SPY_1Day_2015-01-01_2024-12-31_all.csv.gz", usecols=["ora"])
    a = pd.DatetimeIndex(pd.to_datetime(s.ora.str[:10])); assert a.max() <= pd.Timestamp("2024-12-31")
    f = pd.bdate_range("2025-01-01", "2026-03-31"); return a.append(f[~f.isin(pd.to_datetime(FESTE_2025_26))])


def seduta_nota(cal, ora: pd.Timestamp) -> int:
    """Prima seduta alla cui chiusura l'annuncio si può usare (accettato prima delle 15:30 di New York)."""
    g = ora.normalize(); i = int(cal.searchsorted(g))
    return i + 1 if i < len(cal) and cal[i] == g and ora >= g + pd.Timedelta(hours=15, minutes=30) else i


def entrata(cal, storia, N: int):
    """storia = [(ora di accettazione, data annunciata)] in ordine. Torna (seduta di entrata, seduta di uscita prevista) o None."""
    s = [(seduta_nota(cal, pd.Timestamp(a)), int(cal.searchsorted(pd.Timestamp(b)))) for a, b in storia]
    ultima = max(i for _, i in s)
    for t in range(s[0][0], min(ultima, len(cal))):
        i = [x for k, x in s if k <= t][-1]
        if t >= i - N and i - t >= 5:
            return t, i - 2
    return None


def conteggi():
    cal = calendario(); t = B.con_simbolo(); ch = B.chiavi().set_index(["cik", "simbolo"])["asof"]; R = []
    assert t.noto.max() < pd.Timestamp("2025-01-01"), "documento del 2025"
    ultimo_giorno = []
    for x in t[(t.data >= "2016-01-01") & (t.data <= "2024-12-31")].itertuples():
        r = {"id": x.id, "anno": x.data.year, "cik": x.cik, "simbolo": x.simbolo, "con_simbolo": x.simbolo != "", "con_prezzo": False,
             "entrata": "", "nell_universo": False, "sotto_20m": False, "uscita_dalla_borsa": False}
        e = entrata(cal, json.loads(x.storia), 30)
        r["entrata_possibile"] = e is not None
        if x.simbolo:
            p = pd.read_csv(B.B / f"{x.simbolo}_{ch[(x.cik, x.simbolo)]}_raw.csv.gz", parse_dates=["g"])
            assert not len(p) or p.g.max() <= pd.Timestamp("2024-12-31")
            if len(p):
                r["uscita_dalla_borsa"] = bool(p.g.max() < pd.Timestamp("2024-12-20"))
                i = e[0] if e else int(cal.searchsorted(x.data)) - 30
                vicino = p[(p.g >= cal[max(0, i - 5)]) & (p.g <= cal[min(len(cal) - 1, i + 5)])]
                r["con_prezzo"] = bool(len(vicino))
                if e:
                    prima = p[p.g < cal[e[0]]].tail(20)
                    r["entrata"] = str(cal[e[0]].date())
                    assert cal[e[0]] + pd.Timedelta(hours=16) > x.noto, "entrata prima dell'annuncio"
                    if len(prima) == 20 and prima.g.iloc[-1] == cal[e[0] - 1] and (p.g == cal[e[0]]).any():
                        med = float(np.median(prima.c * prima.v))
                        r["nell_universo"] = bool(prima.c.iloc[-1] >= 5 and med >= 2e6); r["sotto_20m"] = bool(r["nell_universo"] and med < 2e7)
        R.append(r)
    r = pd.DataFrame(R); r.to_csv(RIS / "controllo2_decisioni.csv", index=False)
    a = r.groupby("anno").agg(decisioni=("id", "size"), senza_simbolo=("con_simbolo", lambda s: int((~s).sum())), con_prezzo=("con_prezzo", "sum"),
                              nell_universo=("nell_universo", "sum"), sotto_20m=("sotto_20m", "sum"), di_societa_uscite=("uscita_dalla_borsa", "sum"))
    a["senza_prezzo"] = a.decisioni - a.con_prezzo; a.to_csv(RIS / "controllo2_per_anno.csv")
    print(a.to_string())
    print("con prezzo", int(r.con_prezzo.sum()), "su", len(r), f"= {r.con_prezzo.mean():.1%}; nell'universo {int(r.nell_universo.sum())}; anni sotto 40:", list(a.index[a.nell_universo < 40]))
    print("controllo 3: entrate calcolate", int((r.entrata != "").sum()), "tutte dopo l'accettazione; ultimo annuncio", t.noto.max(), "; entrata più tarda", r.entrata.max())


if __name__ == "__main__":
    conteggi()
