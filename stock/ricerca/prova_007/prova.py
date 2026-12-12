"""Prova 7: quotazioni nuove vendute allo scoperto, coperte con SPY (regole: REGOLE.md, scelte: VERIFICA.md). Tre varianti.
Uso, dalla radice del repo:  python3 -m stock.ricerca.prova_007.prova            (nessun caso: ripetibile dal commit)"""
from __future__ import annotations
import datetime
import json
import math
import re
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_001 import esame as es

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
RADICE = Path(__file__).resolve().parents[3]
INIZIO, FINE = pd.Timestamp("2016-02-01"), pd.Timestamp("2024-06-30")
MAX_POS, PESO = 20, 1 / 20
NOMI_FUORI = re.compile(r"\b(Acquisitions?|Capital Corp|Trusts?|Funds?|ETFs?|Warrants?|Rights?|Units?)\b", re.I)
SEC = 0.0000206
# costi (VERIFICA 1): lettura scritta nel calcolo esatto; la «leggera» solo come controllo
COSTI = {"scritti": dict(nuova=0.0010, vecchia=0.0005, spy=0.0002, prestito=0.10),
         "leggeri": dict(nuova=0.0005, vecchia=0.00025, spy=0.0001, prestito=0.03)}
VARIANTI = {1: ("1 entrata giorno 21 chiusura, uscita giorno 250 chiusura", 21, "C", 250),
            2: ("2 entrata giorno 120 chiusura, uscita giorno 130 chiusura", 120, "C", 130),
            3: ("3 entrata giorno 2 apertura, uscita giorno 21 chiusura", 2, "O", 21)}
SEME = 0  # nessun caso nel calcolo


def commit():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RADICE, capture_output=True, text=True).stdout.strip()


def registra(variante, costi, giorni, sh, annuo, esito, note=""):
    f = QUI / "varianti.csv"
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 7,
                       "variante": variante, "costi": costi, "scala": "giornaliera", "commit": commit(), "seme": SEME,
                       "giorni": giorni, "sharpe": sh, "annuo": annuo, "esito": esito, "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


# ------------------------------------------------------------------ scelta delle quotazioni
def candidati() -> pd.DataFrame:
    """Titoli NYSE/Nasdaq, nome senza le parole escluse, primo mese di barra fra feb 2016 e giu 2024 (da barre mensili)."""
    t = dc.elenco_titoli()
    t = t[t["borsa"].isin(["NYSE", "NASDAQ"])]
    t = t[~t["nome"].astype(str).str.contains(NOMI_FUORI)]
    m = dc.mensili_tutti()
    primo = m.groupby("simbolo")["ora"].min().rename("primo_mese")
    t = t.merge(primo, left_on="simbolo", right_index=True)
    return t[(t["primo_mese"] >= INIZIO) & (t["primo_mese"] <= FINE)].reset_index(drop=True)


def barre_giornaliere(simboli: list[str]) -> pd.DataFrame:
    f = dc.DATI / "prova007_giornalieri_candidati.csv.gz"
    if f.exists():
        return pd.read_csv(f, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    righe = []
    for i in range(0, len(simboli), 50):
        righe += dc._barre_molti(simboli[i:i + 50], "1Day", "2016-01-01", "2024-12-31")
    d = pd.DataFrame(righe)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
    d = d[d["ora"] <= vault.FINE_SVILUPPO]
    d.to_csv(f, index=False)
    return d


def primo_giorno_raw(simbolo: str, giorno: pd.Timestamp):
    """Barra NON aggiustata del primo giorno (Close, Volume, PrezzoMedio)."""
    g = giorno.strftime("%Y-%m-%d"); g2 = (giorno + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    b = dc.barre_alpaca(simbolo, "1Day", g, g2, aggiustamento="raw")
    if b is None or b.empty:
        return None
    return b.iloc[0]


def quotazioni(d: pd.DataFrame) -> pd.DataFrame:
    """Primo giorno di barra per simbolo e filtri (chiusura raw >= 5, valore >= 20 milioni, finestra del primo giorno)."""
    prime = d.sort_values(["simbolo", "ora"]).groupby("simbolo").first().reset_index()
    prime["dollari"] = prime["Volume"] * prime["PrezzoMedio"].fillna(prime["Close"])
    prime = prime[(prime["ora"] >= INIZIO) & (prime["ora"] <= FINE) & (prime["dollari"] >= 20e6)]
    righe = []
    for _, r in prime.iterrows():
        raw = primo_giorno_raw(r["simbolo"], r["ora"])
        if raw is None:
            righe.append({**r.to_dict(), "close_raw": np.nan}); continue
        righe.append({**r.to_dict(), "close_raw": float(raw["Close"])})
    q = pd.DataFrame(righe)
    return q[q["close_raw"] >= 5].sort_values(["ora", "simbolo"]).reset_index(drop=True)


# ------------------------------------------------------------------ calcolo
def spy_giornaliero() -> pd.DataFrame:
    s = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2025-01-01")
    s.index = pd.DatetimeIndex(s.index.tz_localize(None) if s.index.tz is not None else s.index).normalize()
    return vault.taglia(s)


def posizioni(q, cal, op, cl, ingresso, tipo, uscita):
    """Elenco delle posizioni accettate: simbolo, indici di entrata/uscita nel calendario. Limite 20 aperte, ordine per data poi simbolo."""
    out, aperte = [], []
    for _, r in q.iterrows():
        s = r["simbolo"]
        if r["ora"] not in cal.index:
            continue
        i1 = cal.index.get_loc(r["ora"]); ie, iu = i1 + ingresso - 1, i1 + uscita - 1
        if iu >= len(cal) or s not in cl.columns:
            if ie >= len(cal):
                continue
        if ie >= len(cal):
            continue
        serie = (op if tipo == "O" else cl)[s]
        if np.isnan(serie.iloc[ie]):
            continue                              # manca la barra di entrata: si salta
        iu_eff = min(iu, len(cal) - 1)
        c = cl[s].iloc[:iu_eff + 1]
        if np.isnan(c.iloc[iu_eff]):              # uscito dalla borsa: ultima chiusura disponibile
            ok = np.flatnonzero(~np.isnan(c.to_numpy()))
            iu_eff = int(ok[-1])
            if iu_eff <= ie:
                continue
        aperte = [(a, b) for (a, b) in aperte if b > ie]       # chiuse prima dell'entrata
        if len(aperte) >= MAX_POS:
            continue
        aperte.append((ie, iu_eff))
        out.append((s, i1, ie, iu_eff))
    return out


def serie(pos, cal, op, cl, spy_op, spy_cl, tipo, c):
    """Rendimento giornaliero netto del portafoglio, sul calendario cal. Ritorna (serie, conteggio posizioni, costo totale medio)."""
    n = len(cal); r = np.zeros(n); costo = np.zeros(n); attive = np.zeros(n)
    giorni_cal = np.r_[1, np.diff(cal.index.values).astype("timedelta64[D]").astype(int)]
    for s, i1, ie, iu in pos:
        cs, os_ = cl[s].to_numpy(), op[s].to_numpy()
        for t in range(ie, iu + 1):
            if t == ie and tipo == "O":
                rt, rs = cs[t] / os_[t] - 1, spy_cl[t] / spy_op[t] - 1
                gg = 1
            elif t == ie:
                continue                         # entrata alla chiusura: il rendimento comincia il giorno dopo
            else:
                prev = t - 1
                while np.isnan(cs[prev]):
                    prev -= 1
                rt = cs[t] / cs[prev] - 1; rs = spy_cl[t] / spy_cl[t - 1] - 1; gg = giorni_cal[t]
            if np.isnan(rt):
                continue
            r[t] += PESO * (rs - rt)
            costo[t] += PESO * c["prestito"] * gg / 365
            attive[t] += 1
        vita = lambda t: c["nuova"] if (t - i1) < 30 else c["vecchia"]
        # entrata: vendita titolo allo scoperto (tassa SEC) e acquisto SPY
        costo[ie] += PESO * (vita(ie) + c["spy"] + SEC)
        # uscita: riacquisto titolo e vendita SPY (tassa SEC)
        costo[iu] += PESO * (vita(iu) + c["spy"] + SEC)
    costo_tot = pd.Series(costo, index=cal.index)
    return pd.Series(r - costo, index=cal.index), pd.Series(attive, index=cal.index), costo_tot


def regressione(x: pd.Series, spy: pd.Series, ritardi=20) -> dict:
    y = x.to_numpy(float); m = spy.reindex(x.index).to_numpy(float)
    X = np.c_[np.ones(len(m)), m]
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    XtXi = np.linalg.inv(X.T @ X)
    S = (X * e[:, None]).T @ (X * e[:, None])
    for k in range(1, ritardi + 1):
        w = 1 - k / (ritardi + 1.0)
        G = (X[k:] * e[k:, None]).T @ (X[:-k] * e[:-k, None])
        S += w * (G + G.T)
    cov = XtXi @ S @ XtXi
    return {"beta": float(b[1]), "alfa_annuo": float(b[0] * es.GIORNI), "t_alfa": float(b[0] / math.sqrt(cov[0, 0])),
            "t_beta": float(b[1] / math.sqrt(cov[1, 1]))}


def sharpe_dieci_famiglie(x: pd.Series, famiglie=10) -> float:
    """Non ufficiale (VERIFICA 12): sconto di Bailey e Lopez de Prado con V = 1/(n_eff-1)."""
    from scipy import stats
    m = es.misure(x); r = es.rapporto_robusto(x, es.RITARDI); n_eff = max(3, int(round(len(x) * r)))
    g = 0.5772156649
    sr0 = math.sqrt(1 / (n_eff - 1)) * ((1 - g) * stats.norm.ppf(1 - 1 / famiglie) + g * stats.norm.ppf(1 - 1 / (famiglie * math.e)))
    sr0_annuo = sr0 * math.sqrt(es.GIORNI)
    return es.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=sr0_annuo)


def valuta(x: pd.Series, spy_ret: pd.Series) -> dict:
    sp = spy_ret.reindex(x.index)
    out = es.esame(x, sp)
    out["regressione"] = regressione(x, sp)
    reg = out["regressione"]
    out["beta_ok"] = bool(-0.3 <= reg["beta"] <= 0.3)
    out["esame"]["passa_tutto"] = bool(out["esame"]["passa_esame_e_confronto"] and out["esame"]["passa_esame_e_confronto"]
                                       and out["beta_ok"]
                                       and out["confronto_spy"]["probabilita_di_battere_lo_spy"] >= es.SOGLIA_PROBABILITA)
    a = out["per_anno"]
    out["cinque_anni_peggiori"] = dict(sorted(a.items(), key=lambda kv: kv[1])[:5])
    u = x[x.index.year >= 2020]
    mu = es.misure(u); ru = es.rapporto_robusto(u, es.RITARDI); ne = max(3, int(round(len(u) * ru)))
    out["ultimi5"] = {"annuo": mu["annuo_somma"], "sharpe": mu["sharpe"], "t_robusto": mu["sharpe"] * math.sqrt(ne / es.GIORNI)}
    out["prob_dieci_famiglie_non_ufficiale"] = sharpe_dieci_famiglie(x)
    return out


def principale():
    cand = candidati()
    print("candidati dopo borsa, nome, primo mese:", len(cand))
    d = barre_giornaliere(sorted(cand["simbolo"]))
    print("barre giornaliere:", len(d), "simboli:", d["simbolo"].nunique())
    q = quotazioni(d)
    q.to_csv(RIS / "quotazioni_prese.csv", index=False)
    print("quotazioni che passano i filtri:", len(q))
    spy = spy_giornaliero()
    vault.controlla_serie(spy, prova=7)
    cal = spy
    pv = lambda c: d.pivot_table(index="ora", columns="simbolo", values=c, aggfunc="last").reindex(cal.index)
    cl_all, op_all = pv("Close"), pv("Open")
    cl = cl_all[q["simbolo"].unique()]; op = op_all[q["simbolo"].unique()]
    spy_cl, spy_op = spy["Close"].to_numpy(float), spy["Open"].to_numpy(float)
    spy_ret = spy["Close"].pct_change()
    # controlli dei dati: buchi, aperture a zero, salti oltre il 40%
    salti = (cl.pct_change().abs() > 0.40).sum().sum(); zeri = (op == 0).sum().sum()
    print("controlli: salti >40%:", int(salti), "aperture a zero:", int(zeri))
    risultati = {}
    for k, (nome, ing, tipo, usc) in VARIANTI.items():
        for lettura, c in COSTI.items():
            try:
                pos = posizioni(q, cal, op, cl, ing, tipo, usc)
                if not pos:
                    raise RuntimeError("nessuna posizione")
                x, att, costo = serie(pos, cal, op, cl, spy_op, spy_cl, tipo, c)
                inizio = x.index[min(p[2] for p in pos)]
                x = x[x.index >= inizio]
                x.to_csv(RIS / f"serie_v{k}_{lettura}.csv", header=["rendimento_netto"])
                v = valuta(x, spy_ret)
                v["posizioni"] = len(pos); v["posizioni_medie_aperte"] = float(att[att.index >= inizio].mean())
                v["costo_medio_annuo"] = float(costo[costo.index >= inizio].mean() * es.GIORNI)
                v["costo_per_posizione"] = float(costo.sum() / len(pos))
                v["inizio"] = str(inizio.date())
                risultati[f"{k}_{lettura}"] = v
                e = v["esame"]
                registra(nome, lettura, v["misure"]["giorni"], round(v["misure"]["sharpe"], 3), round(v["misure"]["annuo_somma"], 4),
                         "PASSA" if e["passa_tutto"] else "NON PASSA: " + "; ".join(e["motivi"] + ([] if v["beta_ok"] else [f"beta {v['regressione']['beta']:.2f}"])
                                                                                                + ([] if v["confronto_spy"]["sharpe_piu_alto"] else ["Sharpe non più alto dello SPY"])),
                         note=f"{len(pos)} posizioni" + (" (controllo, non per il verdetto)" if lettura == "leggeri" else ""))
            except Exception:
                traceback.print_exc()
                registra(nome, lettura, 0, np.nan, np.nan, "ERRORE: " + traceback.format_exc().splitlines()[-1])
    (RIS / "risultati.json").write_text(json.dumps(risultati, indent=1, default=float), encoding="utf-8")
    for k, v in risultati.items():
        m = v["misure"]
        print(f"v{k}: pos {v['posizioni']} giorni {m['giorni']} annuo {m['annuo_somma']:.3%} sharpe {m['sharpe']:.2f} dd {m['discesa_max']:.1%} "
              f"t {v['in_vigore']['t_robusto']:.2f} beta {v['regressione']['beta']:.2f} passa {v['esame']['passa_tutto']}")


if __name__ == "__main__":
    principale()
