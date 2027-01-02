"""Prova 1, versione B, come scritto in APERTURA_B.md: un programma solo per il 2016-2024 (controllo) e per il 2025-2026 (solo a prova aperta).
  PYTHONPATH=. python3 -m forex.ricerca.prova_001.apertura_b sviluppo
  PYTHONPATH=. python3 -m forex.ricerca.prova_001.apertura_b scarica     # si ferma se la prova 1 non è aperta
  PYTHONPATH=. python3 -m forex.ricerca.prova_001.apertura_b chiuso      # si ferma se la prova 1 non è aperta
Scritto il 2 gennaio 2027, prima di scaricare o guardare qualsiasi prezzo dopo il 31 dicembre 2024."""
from __future__ import annotations
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as E, spese as S, vault
from forex.ricerca.prova_001.dati_controllo import indietro, lavorativo, utc

QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; PROVA, LEVA, SCARTO = 1, 5, 0.00002
PERIODI = {"sviluppo": ("2016-01-01", "2024-12-31"), "chiuso": ("2025-01-01", str(vault.FINE_CHIUSO.date()))}


def scadenze(inizio: str, fine: str) -> pd.DatetimeIndex:
    """5, 10, 15, 20, 25 e ultimo giorno del mese, anticipati al giorno lavorativo giapponese prima."""
    s = set()
    for m in pd.date_range(pd.Timestamp(inizio).replace(day=1), pd.Timestamp(fine) + pd.Timedelta(days=40), freq="MS"):
        s |= {indietro(m.replace(day=k)) for k in (5, 10, 15, 20, 25)} | {indietro(m + pd.offsets.MonthEnd(0))}
    return pd.DatetimeIndex(sorted(g for g in s if pd.Timestamp(inizio) <= g <= pd.Timestamp(fine)))


def _cartella(periodo: str) -> Path: return DATI / ("seconda/usdjpy" if periodo == "sviluppo" else "chiuso/fxcm_usdjpy")


def _ferma() -> None:
    if not vault.aperta(PROVA): raise vault.PeriodoChiuso("la prova 1 non è aperta (forex/VAULT.md)")


def scarica() -> None:
    _ferma(); q = _cartella("chiuso"); q.mkdir(parents=True, exist_ok=True)
    def una(x):
        a, w = x; f = q / f"{a}_{w:02d}.csv.gz"
        if not f.exists(): subprocess.run(["curl", "-s", "-f", "--retry", "3", "--max-time", "60", "-o", str(f), f"https://candledata.fxcorporate.com/m1/USDJPY/{a}/{w}.csv.gz"])
        return f.exists()
    with ThreadPoolExecutor(6) as p: r = list(p.map(una, [(a, w) for a in (2025, 2026) for w in range(1, 54)]))
    print(sum(r), "settimane di FXCM; HistData: python3 -m forex.ricerca.scarica chiuso 1 USDJPY")


def prezzi_fxcm(periodo: str) -> pd.DataFrame:
    d = pd.concat([pd.read_csv(f, usecols=["DateTime", "BidOpen", "AskOpen"]) for f in sorted(_cartella(periodo).glob("*.csv.gz"))])
    d.index = pd.to_datetime(d.DateTime, format="%m/%d/%Y %H:%M:%S.%f"); d = d[~d.index.duplicated()].sort_index()
    return d[PERIODI[periodo][0] + " 00:00":PERIODI[periodo][1] + " 23:59"] if periodo == "chiuso" else d[:PERIODI[periodo][1] + " 23:59"]


def giorno(g, F, H, scarto: float, fonte: str) -> dict | None:
    """I due giri della scadenza g. Prezzi di FXCM se ci sono tutti e tre gli istanti, altrimenti HistData con la tabella delle differenze; None se non si entra."""
    t = [utc(g, o) for o in ("08:00", "09:55", "11:00")]; m = 3.0 if g.is_month_end else 1.0
    if fonte == "fxcm" and all(x in F.index for x in t):
        a8, v955, a11 = F.AskOpen[t[0]], F.BidOpen[t[1]], F.AskOpen[t[2]]; usata = "fxcm"
    else:
        i = [H.index.searchsorted(x) for x in t]
        if i[2] >= len(H) or H.index[i[0]] - t[0] > pd.Timedelta(minutes=5): return None
        q = [H.index[k] for k in i]; p = [float(H.o.iloc[k]) for k in i]; d8, d11 = (float(S.differenza("USDJPY", [q[k]])[0]) - S.RICARICO for k in (0, 2))
        a8, v955, a11 = p[0] * (1 + d8), p[1], p[2] * (1 + d11); usata = "histdata"
    c = S.RICARICO + scarto * (1 + m)
    return {"giorno": g, "fonte": usata, "compra": v955 / a8 - 1 - c, "vende": 1 - a11 / v955 - c}


def conto(periodo: str, scarto: float = SCARTO, fonte: str = "fxcm", altri: bool = False) -> tuple[pd.Series, pd.DataFrame]:
    if periodo == "chiuso": _ferma()
    k = {} if periodo == "sviluppo" else {"prova": PROVA}; anni = range(2016, 2025) if periodo == "sviluppo" else range(2025, 2027)
    F, H = prezzi_fxcm(periodo), dati.minuti("USDJPY", anni, **k); g = scadenze(*PERIODI[periodo])
    if altri: g = pd.DatetimeIndex([x for x in pd.date_range(*PERIODI[periodo]) if lavorativo(x) and x not in g])
    o = pd.DataFrame([r for r in (giorno(x, F, H, scarto, fonte) for x in g) if r]); cal = dati.calendario(**k); cal = cal[cal >= PERIODI[periodo][0]]
    r = pd.Series(((1 + LEVA * o.compra) * (1 + LEVA * o.vende) - 1).to_numpy(), index=o.giorno); dove = cal[np.minimum(cal.searchsorted(r.index), len(cal) - 1)]
    return ((1 + r).groupby(dove).prod() - 1).reindex(cal, fill_value=0.0), o


def main(periodo: str) -> None:
    righe = []
    for nome, a in {"decide": {}, "scarto 0,001%": {"scarto": .00001}, "scarto 0,004%": {"scarto": .00004}, "HistData da solo": {"fonte": "histdata"}, "altri giorni lavorativi": {"altri": True}}.items():
        x, o = conto(periodo, **a); e = E.esame(x, [E.sharpe(x)], periodo_di_sviluppo=periodo == "sviluppo", prova=PROVA if periodo == "chiuso" else None)
        top = np.sort(np.log1p(x[x != 0]))[::-1]; tot = np.log1p(x).sum()
        righe.append({"conto": nome, "giorni": len(o), "con_fxcm": int((o.fonte == "fxcm").sum()), "l_anno": round(e["rendimento_annuo"] * 100, 2), "totale": round(float((1 + x).prod() - 1) * 100, 2), "sharpe": round(e["sharpe"], 3),
                      "t": round(e["t_robusto"], 2), "discesa": round(e["discesa_max"] * 100, 2), "per_anno": {k: round(v * 100, 1) for k, v in e["per_anno"].items()}, "mesi_su_100": round(e["mesi_in_guadagno"], 1),
                      "senza_i_5_migliori": round((np.exp(tot - top[:5].sum()) - 1) * 100, 2)})
        if nome == "decide": x.rename("netto").rename_axis("giorno").to_csv(QUI / f"apertura_b_serie_{periodo}.csv", float_format="%.8f"); o.to_csv(QUI / f"apertura_b_operazioni_{periodo}.csv", index=False, float_format="%.8f")
    t = pd.DataFrame(righe); t.to_csv(QUI / f"apertura_b_{periodo}.csv", index=False); print(t.T.to_string())
    if periodo == "chiuso":
        s = pd.read_csv(QUI / "apertura_b_sviluppo.csv").iloc[0]; d = t.iloc[0]
        esito = {"guadagno netto positivo": bool(d.totale > 0), "Sharpe almeno la metà": bool(d.sharpe >= s.sharpe / 2), "discesa non oltre 1,5 volte": bool(abs(d.discesa) <= 1.5 * abs(s.discesa))}
        print(json.dumps(esito | {"tutte e tre": all(esito.values())}, ensure_ascii=False))


if __name__ == "__main__": scarica() if sys.argv[1] == "scarica" else main(sys.argv[1])
