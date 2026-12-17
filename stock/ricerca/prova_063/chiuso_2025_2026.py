"""Prova 63, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo la variante 4 (serie_4: zombie con cassa operativa
negativa + SPY in dollari), stesso codice di prova.py / motore63.py (importato, non modificato). Cambia solo la fine dei dati (11 dicembre 2026) e
le fonti dei file comuni, estese con le stesse fonti: Alpaca (barre giornaliere e non aggiustate), data.sec.gov (3 al secondo, mai www.sec.gov),
Yahoo SPY, FRED DTB3. Le coorti sono quelle di sempre (1 maggio di ogni anno); si aggiungono il 2025 e il 2026; la coorte del 2024, che nella
prova si fermava al 31/12/2024, ora continua fino al 1 maggio 2025.
Fasi:  python3 -m stock.ricerca.prova_063.chiuso_2025_2026 scarica   (fatti SEC, in dati/chiuso_p63_sec)
       python3 -m stock.ricerca.prova_063.chiuso_2025_2026 prepara   (fondamentali 2016-2026 e prezzi non aggiustati)
       python3 -m stock.ricerca.prova_063.chiuso_2025_2026 calcola   (serie_4 e misure sul 2025-2026)"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.prova_063 import motore63 as m
from stock.ricerca.prova_063 import prova as P
from stock.ricerca.prova_063 import scarica as S

PROVA, V = 63, 4
DATI = dc.DATI
OUT = DATI / "chiuso_p63_sec"
RIS = P.RIS
ANNI = list(range(2016, 2027))


def _mappa_cik() -> dict:
    t = json.loads((DATI / "sec_company_tickers.json").read_text())
    tk = {}
    for v in t.values():
        tk.setdefault(v["ticker"].upper(), int(v["cik_str"]))
    kw = dict(usecols=["simbolo"], dtype={"simbolo": str}, keep_default_na=False)
    simboli = sorted(set(pd.read_csv(DATI / "chiuso_giornalieri_universo_500.csv.gz", **kw)["simbolo"])
                     | set(pd.read_csv(DATI / "chiuso_p21_giornalieri_nuove.csv.gz", **kw)["simbolo"]))
    out = {}
    for s in simboli:
        c = tk.get(s) or tk.get(s.replace(".", "-"))
        if c:
            out[s] = c
    return out


def scarica() -> None:
    A.apri(PROVA)
    S.FINE = "2026-12-11"; S.OUT = OUT
    OUT.mkdir(parents=True, exist_ok=True)
    mp = _mappa_cik()
    (OUT / "simboli_cik.json").write_text(json.dumps(mp))
    ciks = sorted(set(mp.values()))
    print(len(mp), "simboli con CIK,", len(ciks), "CIK", flush=True)
    fatti = 0
    with ThreadPoolExecutor(3) as ex:
        for c, st in ex.map(S.un_cik, ciks):
            fatti += 1
            if fatti % 200 == 0:
                print(fatti, "/", len(ciks), time.strftime("%H:%M:%S"), flush=True)
    print("FINITO", fatti, flush=True)


def prepara() -> None:
    A.apri(PROVA)
    cg.attiva()
    sc = json.loads((OUT / "simboli_cik.json").read_text())
    per_cik: dict = {}
    for s, c in sc.items():
        per_cik.setdefault(c, []).append(s)
    righe = []
    for c, simboli in sorted(per_cik.items()):
        f = OUT / f"fatti_{c:010d}.json.gz"
        if not f.exists():
            continue
        d = m.carica_fatti(f)
        if d.get("404"):
            continue
        for a in ANNI:
            D = pd.Timestamp(a, 4, 30)
            c3 = m.copertura(d["annuali"], D, 3)
            c2 = m.copertura(d["annuali"], D, 2)
            if c2 is None:
                continue
            eta = m.eta_anni(d["eta"], D)
            az = m.azioni_copertina(d["azioni"], D)
            ocf = m.cassa_ultimo_anno(d["annuali"], D, c2[1][0])
            for s in simboli:
                righe.append({"anno": a, "simbolo": s, "cik": c, "c1": c2[0][0], "c2": c2[0][1], "c3": c3[0][2] if c3 else None,
                              "fine_ultimo": c2[1][0].date(), "ocf": ocf, "eta": eta, "azioni": az})
    t = pd.DataFrame(righe)
    t.to_csv(RIS / "chiuso_fondamentali.csv.gz", index=False)
    z = t[(t["c1"] < 1.5) & (t["c2"] < 1.5) & (t["c3"] < 1.5)]
    h = t[(t["c1"] > 5) & (t["c2"] > 5) & (t["c3"] > 5)]
    z2 = t[(t["c1"] < 1) & (t["c2"] < 1)]
    p20 = set(pd.read_csv(DATI / "chiuso_p20_raw_universo.csv.gz", usecols=["simbolo"], dtype={"simbolo": str}, keep_default_na=False)["simbolo"])
    serve = sorted((set(z["simbolo"]) | set(z2["simbolo"]) | set(h["simbolo"])) - p20)
    print("righe", len(t), "simboli per cui servono i prezzi non aggiustati", len(serve), flush=True)
    out = []

    def uno(s):
        for _ in range(4):
            try:
                d = dc.barre_alpaca(s, "1Day", "2015-01-01", "2026-12-12", "raw")
                if d is None or len(d) == 0:
                    return None
                x = d[["Close"]].copy()
                x.index = x.index.tz_localize(None).normalize()
                x["simbolo"] = s
                return x.reset_index().set_axis(["ora", "Close", "simbolo"], axis=1)
            except Exception as e:  # noqa: BLE001
                print("errore", s, str(e)[:100], flush=True); time.sleep(10)
        return None
    with ThreadPoolExecutor(3) as ex:
        for k, x in enumerate(ex.map(uno, serve)):
            if x is not None:
                out.append(x)
            if k % 200 == 0:
                print(k, "/", len(serve), time.strftime("%H:%M:%S"), flush=True)
    pd.concat(out).to_csv(DATI / "chiuso_p63_raw_chiusure.csv.gz", index=False)
    print("prezzi non aggiustati scaricati", len(out), "senza barre", len(serve) - len(out), flush=True)


class DatiChiuso(P.Dati):
    """Come prova.Dati (stesse operazioni), con i file estesi al 11/12/2026. Copia di __init__ con i soli percorsi e la fine dei dati cambiati."""

    def __init__(self):
        kw = dict(parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
        cols = ["simbolo", "ora", "Open", "Close", "Volume", "PrezzoMedio"]
        d = pd.concat([pd.read_csv(DATI / "chiuso_giornalieri_universo_500.csv.gz", usecols=cols, **kw),
                       pd.read_csv(DATI / "chiuso_p21_giornalieri_nuove.csv.gz", usecols=cols, **kw)]).drop_duplicates(["simbolo", "ora"])
        d = vault.taglia(d.set_index("ora")).reset_index()
        d["V"] = d["Volume"] * d["PrezzoMedio"].fillna(d["Close"])
        spy = pd.read_csv(DATI / "chiuso_yahoo_SPY.csv", parse_dates=["Date"]).set_index("Date")
        spy = vault.taglia(spy)
        spy = spy[spy.index >= "2015-01-01"]
        self.cal = spy.index[spy.index >= "2016-01-04"]
        C = d.pivot(index="ora", columns="simbolo", values="Close").reindex(self.cal)
        O = d.pivot(index="ora", columns="simbolo", values="Open").reindex(self.cal, columns=C.columns)
        Vv = d.pivot(index="ora", columns="simbolo", values="V").reindex(self.cal, columns=C.columns)
        C["__SPY__"] = spy["AdjClose"].reindex(self.cal)
        O["__SPY__"] = (spy["Open"] * spy["AdjClose"] / spy["Close"]).reindex(self.cal)
        Vv["__SPY__"] = np.nan
        vault.controlla_serie(C)
        self.simboli = list(C.columns)
        self.col = {s: i for i, s in enumerate(self.simboli)}
        self.C, self.O = C.to_numpy(float), O.to_numpy(float)
        self.V60 = Vv.rolling(60, min_periods=40).mean().to_numpy(float)
        ok = np.isfinite(self.C)
        self.ultimo = np.where(ok, np.arange(len(self.cal))[:, None], -1).max(0)
        self.ret = pd.DataFrame(self.C, index=self.cal).pct_change(fill_method=None).to_numpy(float)
        r = pd.read_csv(DATI / "chiuso_p20_raw_universo.csv.gz", usecols=["simbolo", "ora", "Close"], parse_dates=["ora"], dtype={"simbolo": str},
                        keep_default_na=False)
        f2 = DATI / "chiuso_p63_raw_chiusure.csv.gz"
        if f2.exists():
            r = pd.concat([r, pd.read_csv(f2, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False)]).drop_duplicates(["simbolo", "ora"])
        r = vault.taglia(r.set_index("ora")).reset_index()
        self.raw = r.pivot(index="ora", columns="simbolo", values="Close").reindex(self.cal).ffill(limit=10)
        el = dc.elenco_titoli().set_index("simbolo")
        self.stato, self.vendibile = el["stato"].to_dict(), el["vendibile_scoperto"].to_dict()
        t = pd.read_csv(DATI / "p61_fred_DTB3.csv")
        t["DTB3"] = pd.to_numeric(t["DTB3"], errors="coerce")
        s = t.set_index(pd.to_datetime(t["Date"]))["DTB3"]
        nuovo = pd.read_csv(DATI / "chiuso_fred_DTB3.csv"); nuovo.columns = ["Date", "DTB3"]
        nuovo = pd.to_numeric(nuovo["DTB3"], errors="coerce").set_axis(pd.to_datetime(nuovo["Date"]))
        s = pd.concat([s[s.index <= "2024-12-31"], nuovo[nuovo.index > "2024-12-31"]]).dropna().sort_index()
        s = s[~s.index.duplicated()].ffill()
        self.dtb3 = s.reindex(pd.date_range(s.index.min(), A.FINE)).ffill().reindex(self.cal)
        self.fond = pd.read_csv(RIS / "chiuso_fondamentali.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
        for c in ("c1", "c2", "c3", "ocf", "eta", "azioni"):
            self.fond[c] = pd.to_numeric(self.fond[c], errors="coerce")


def calcola() -> None:
    A.apri(PROVA)
    cg.attiva()
    P.ANNI = ANNI
    D = DatiChiuso()
    r = P.esegui_variante(D, V, P.VARIANTI[V])
    s = r["serie"]
    s.to_csv(RIS / "chiuso_serie_4_2016_2026.csv")
    spy = pd.Series(D.C[:, D.col["__SPY__"]], index=D.cal).pct_change()
    x = s["netto"]
    # controllo di lettura sul 2016-2024: serie_4 salvata contro ELENCO_PROVE.md (-0,35? vedi riga 63: serie_4 -0,35 / -14,9% / -90,0% / 50,3%)
    sv = pd.read_csv(RIS / "serie_4.csv", index_col=0, parse_dates=True)["netto"]
    cs = B.controllo_sviluppo(sv, spy, "C", posizione=pd.read_csv(RIS / "serie_4.csv", index_col=0, parse_dates=True)["prestito5"] > 0)
    print("sviluppo (lettura C, salvata)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1),
          round(cs["giorni_in_guadagno"] * 100, 1), cs["giorni_con_posizione"])
    com = sv.index.intersection(x[x.index <= "2024-12-31"].index)
    scarto = float((sv.reindex(com) - x.reindex(com)).abs().max())
    # giorni con posizione aperta: prestito pagato (corto aperto) nel giorno
    pos = s["prestito5"] > 0
    mm = B.misura(x, spy, PROVA, "serie_4 (V4: zombie con cassa operativa negativa + SPY in dollari)", "C", posizione=pos)
    zom = {a: r["anni"][a]["zombie"] for a in r["anni"]}
    B.salva(mm, P.QUI, "Serie rifatta con `prova.esegui_variante(D, 4, ...)` con coorti 2016-2026 (netto di costi e prestito al 5%, contanti DTB3 sulla parte non investita gia' dentro la serie).",
            f"Zombie scelte per coorte (anno: numero): {zom}. Controllo: sul 2016-2024 la serie rifatta differisce dalla salvata al massimo di {scarto:.5f} al giorno "
            f"(prezzi Alpaca riscaricati con un'altra base di aggiustamento; la coorte 2024 ora continua dopo il 31/12/2024). Giorni con posizione = giorni in cui il corto e' aperto (prestito pagato).")


if __name__ == "__main__":
    {"scarica": scarica, "prepara": prepara, "calcola": calcola}[sys.argv[1]]()
