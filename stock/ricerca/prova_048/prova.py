"""Prova 48: le «migliori idee» dei gestori dai 13F (regole: REGOLE.md; letture: VERIFICA.md).
Lancio (dalla radice del repo):
    python3 -m stock.ricerca.prova_048.prova cusip     # prepara l'elenco dei CUSIP da mappare con OpenFIGI
    python3 -m stock.ricerca.prova_048.prova esegui    # le 6 varianti + controlli, scrive risultati/ e varianti.csv
Niente dopo il 31 dicembre 2024 (vault)."""
from __future__ import annotations

import csv
import glob
import json
import math
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_048 import p48_esame as pe

QUI = Path(__file__).parent
RADICE = QUI.parents[2]
DATI = RADICE / "stock/ricerca/dati"
D13 = DATI / "p48_13f"
FIGI = DATI / "p48_figi.csv"
RIS = QUI / "risultati"
COSTI = RADICE / "stock/ricerca/prova_030/risultati/costi_per_fascia.csv"
UNIVERSO_NPZ = RADICE / "stock/ricerca/prova_031/risultati/universo.npz"
FINE = vault.FINE_SVILUPPO
GIORNI_ATTESA = 46
N_AMMESSO = (10, 150)
VALORE_MIN = 100e6
TRIM_MIN = 8
FINESTRA = 252
GIORNI_MIN = 20
N_UNIVERSO = 1000
QUOTA_MIN = 0.85
SPY_BP = 1.5e-4
MESI_MIN = 105
SCALA = "mesi (rendimento mensile di fine mese del portafoglio coperto con lo SPY, ordini ogni trimestre dopo il 46° giorno, 2016-2024)"
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "mesi", "sharpe_netto", "t_robusto",
         "probabilita", "p_batte_spy", "anni_negativi", "esito", "note"]
NOMI = {1: "V1 20 idee", 2: "V2 50 idee", 3: "V3 20 idee nuove", 4: "V4 20 idee dei bravi", 5: "V5 50 idee dei bravi", 6: "V6 20 acquisti dei bravi"}
PARAMETRI = {1: dict(n=20, filtro="tutti"), 2: dict(n=50, filtro="tutti"), 3: dict(n=20, filtro="nuove"),
             4: dict(n=20, filtro="bravi"), 5: dict(n=50, filtro="bravi"), 6: dict(n=20, filtro="acquisti_bravi")}


# ------------------------------------------------------------------------------------------------ dati 13F
def fine_trimestre(x) -> pd.Series:
    return pd.to_datetime(x).dt.to_period("Q").dt.end_time.dt.normalize()


def carica_13f():
    dep = pd.concat([pd.read_csv(f, dtype={"CIK": str, "ACCESSION_NUMBER": str}, parse_dates=["FILING_DATE", "PERIODOFREPORT"])
                     for f in sorted(glob.glob(str(D13 / "dep_*.csv.gz")))], ignore_index=True)
    dep = dep.drop_duplicates("ACCESSION_NUMBER")
    dep = dep[dep["SUBMISSION_TYPE"].isin(["13F-HR", "13F-HR/A"]) & dep["PERIODOFREPORT"].notna()]
    dep["q"] = fine_trimestre(dep["PERIODOFREPORT"])
    red = pd.concat([pd.read_csv(f, dtype={"ACCESSION_NUMBER": str, "CUSIP": str}) for f in sorted(glob.glob(str(D13 / "red_*.csv.gz")))],
                    ignore_index=True)
    red = red.drop_duplicates(["ACCESSION_NUMBER", "CUSIP"])
    red = red[(red["VALORE_USD"] > 0) & (red["SSHPRNAMT"] > 0)]
    return dep, red


def elenco_cusip():
    """CUSIP delle posizioni dei depositi con 10-150 CUSIP (candidati all'ammissione), in ordine di valore decrescente."""
    dep, red = carica_13f()
    n = red.groupby("ACCESSION_NUMBER")["CUSIP"].transform("size")
    r = red[(n >= N_AMMESSO[0]) & (n <= N_AMMESSO[1]) & red["ACCESSION_NUMBER"].isin(dep["ACCESSION_NUMBER"])]
    tot = r.groupby("CUSIP")["VALORE_USD"].sum().sort_values(ascending=False)
    (D13 / "cusip_da_mappare.txt").write_text("\n".join(tot.index))
    print(len(tot), "CUSIP da mappare;", len(r), "righe")


def leggi_figi() -> pd.DataFrame:
    f = pd.read_csv(FIGI, dtype=str, keep_default_na=False)
    return f.drop_duplicates("cusip").set_index("cusip")


# ------------------------------------------------------------------------------------------------ pannello e dati di mercato
def pannello():
    from stock.ricerca.prova_018 import fabbrica as fb
    p = fb.Pannello.da_dati()
    z = np.load(UNIVERSO_NPZ, allow_pickle=True)
    assert list(z["simboli"]) == list(p.simboli) and (pd.DatetimeIndex(z["date"]) == p.date).all()
    p.extra["valore"] = z["valore"]
    return p


def raw_chiusure(simboli, date):
    raw = pd.read_csv(DATI / "p20_raw_universo.csv.gz", usecols=["simbolo", "ora", "Close"], keep_default_na=False, dtype={"simbolo": str})
    R = raw.pivot(index="ora", columns="simbolo", values="Close").reindex(columns=list(simboli))
    R.index = pd.DatetimeIndex(R.index)
    return R.reindex(date).to_numpy(float)


def ultimo_giorno(date: pd.DatetimeIndex, d) -> int:
    """Indice dell'ultimo giorno di borsa a o prima di d (-1 se nessuno)."""
    return int(np.searchsorted(date.to_numpy("datetime64[ns]"), np.datetime64(pd.Timestamp(d)), side="right")) - 1


def primo_dopo(date: pd.DatetimeIndex, d) -> int:
    """Indice del primo giorno di borsa strettamente dopo d."""
    return int(np.searchsorted(date.to_numpy("datetime64[ns]"), np.datetime64(pd.Timestamp(d)), side="right"))


# ------------------------------------------------------------------------------------------------ costi
def tabella_costi() -> dict:
    d = pd.read_csv(COSTI)
    d = d[d["finestra"] == "15:59:50"]
    return {(r.fascia, int(r.anno)): (float(r.mezzo_scarto), float(r.tassa_sec_vendita)) for r in d.itertuples()}


def fascia(rango: int) -> str:
    """rango 1-based per scambi in dollari; oltre il 500 si usa la fascia 251-500 (VERIFICA punto 20)."""
    return "rango 1-25" if rango <= 25 else "rango 26-100" if rango <= 100 else "rango 101-250" if rango <= 250 else "rango 251-500"


def costo_azione(rango: int, anno: int, vendita: bool, tab: dict) -> float:
    ms, tassa = tab[(fascia(rango), anno)]
    return ms + (tassa if vendita else 0.0)


# ------------------------------------------------------------------------------------------------ il segnale
class Dati:
    def __init__(self):
        self.dep, self.red = carica_13f()
        self.figi = leggi_figi()
        self.p = pannello()
        self.date = self.p.date
        self.col = {s: j for j, s in enumerate(self.p.simboli)}
        self.Cf = pd.DataFrame(self.p.C).ffill().to_numpy()
        self.spyf = pd.Series(self.p.spy).ffill().to_numpy()
        self.valore = self.p.extra["valore"]
        self.raw = raw_chiusure(self.p.simboli, self.date)
        tk = self.figi["ticker"].reindex(self.red["CUSIP"]).fillna("").to_numpy()
        self.red["figi"] = tk != ""
        self.red["sym"] = [self.col.get(t.replace("/", "."), -1) if t else -1 for t in tk]
        self.red = self.red.sort_values("ACCESSION_NUMBER", kind="stable").reset_index(drop=True)
        acc = self.red["ACCESSION_NUMBER"].to_numpy()
        ini = np.flatnonzero(np.r_[True, acc[1:] != acc[:-1]])
        fin = np.r_[ini[1:], len(acc)]
        self.fetta = {acc[i]: (i, f) for i, f in zip(ini, fin)}
        self.unita_corrette = self._controllo_unita()
        self.tab_costi = tabella_costi()

    def righe(self, accn):
        i, f = self.fetta[accn]
        return self.red.iloc[i:f]

    def _controllo_unita(self) -> int:
        """VERIFICA punto 6: se il rapporto mediano fra prezzo implicito e chiusura non aggiustata e' ~1000 o ~0,001, corregge il deposito."""
        dq = self.dep.set_index("ACCESSION_NUMBER")["q"]
        corretti = 0
        sym, val, sh = self.red["sym"].to_numpy(), self.red["VALORE_USD"].to_numpy().copy(), self.red["SSHPRNAMT"].to_numpy()
        for accn, (i, f) in self.fetta.items():
            if accn not in dq.index:
                continue
            k = ultimo_giorno(self.date, dq[accn])
            s = sym[i:f]
            if k < 0:
                continue
            ok = s >= 0
            if ok.sum() < 3:
                continue
            raw = self.raw[k, s[ok]]
            r = (val[i:f][ok] / sh[i:f][ok]) / raw
            r = r[np.isfinite(r) & (r > 0)]
            if len(r) < 3:
                continue
            m = float(np.median(r))
            if 300 <= m <= 3000:
                val[i:f] /= 1000.0
                corretti += 1
            elif 0.0003 <= m <= 0.003:
                val[i:f] *= 1000.0
                corretti += 1
        self.red["VALORE_USD"] = val
        return corretti


def quarti(dal, al):
    return pd.date_range(dal, al, freq="QE")


def scelta_depositi(d: Dati, noto) -> tuple[dict, set]:
    """Per il giorno noto: {(cik, q): accession scelto} (originale o RESTATEMENT, ultimo entro il giorno) e l'insieme (cik, q) depositati."""
    x = d.dep[d.dep["FILING_DATE"] <= noto]
    depositati = set(zip(x["CIK"], x["q"]))
    el = x[(x["SUBMISSION_TYPE"] == "13F-HR") | (x["AMENDMENTTYPE"] == "RESTATEMENT")]
    el = el.sort_values(["FILING_DATE", "ACCESSION_NUMBER"]).groupby(["CIK", "q"]).tail(1)
    return {(c, q): a for c, q, a in zip(el["CIK"], el["q"], el["ACCESSION_NUMBER"])}, depositati


def trimestre_precedente(T, k: int):
    return (T - pd.offsets.QuarterEnd(k)).normalize()


def segnale(d: Dati, T) -> dict:
    """Tutto cio' che e' noto per il trimestre T: gestori ammessi, 3 idee di ognuno, quote mappate."""
    noto = T + pd.Timedelta(days=GIORNI_ATTESA)
    scelti, depositati = scelta_depositi(d, noto)
    ciks = sorted({c for (c, q) in scelti if q == T})
    ammessi, idee, acquisti = {}, {}, {}
    i_riga = primo_dopo(d.date, T)
    val_m = d.valore[i_riga] if i_riga < len(d.date) else np.full(d.valore.shape[1], np.nan)
    totale = np.nansum(val_m)
    tr = [trimestre_precedente(T, k) for k in range(1, 13)]
    for c in ciks:
        accn = scelti[(c, T)]
        if accn not in d.fetta:
            continue
        r = d.righe(accn)
        n, tot = len(r), float(r["VALORE_USD"].sum())
        if not (N_AMMESSO[0] <= n <= N_AMMESSO[1]) or tot < VALORE_MIN:
            continue
        if sum((c, q) in depositati for q in tr) < TRIM_MIN:
            continue
        ammessi[c] = (accn, n, tot)
        s = r["sym"].to_numpy()
        w = r["VALORE_USD"].to_numpy() / tot
        ok = (s >= 0)
        wm = np.full(len(r), np.nan)
        wm[ok] = val_m[s[ok]] / totale
        ecc = w - wm
        cand = [(-ecc[k], str(d.p.simboli[s[k]]), int(s[k])) for k in range(len(r)) if ok[k] and np.isfinite(ecc[k])]
        cand.sort()
        idee[c] = [(x[2], -x[0]) for x in cand[:3]]
    # quote mappate (solo i gestori ammessi)
    vt = vf = vp = 0.0
    for c, (accn, n, tot) in ammessi.items():
        r = d.righe(accn)
        vt += r["VALORE_USD"].sum()
        vf += r.loc[r["figi"], "VALORE_USD"].sum()
        s = r["sym"].to_numpy()
        ok = s >= 0
        okv = np.zeros(len(r), bool)
        okv[ok] = np.isfinite(val_m[s[ok]])
        vp += r.loc[okv, "VALORE_USD"].sum()
    return {"T": T, "noto": noto, "scelti": scelti, "depositati": depositati, "ammessi": ammessi, "idee": idee, "val_m": val_m,
            "quota_figi": vf / vt if vt else float("nan"), "quota_pannello": vp / vt if vt else float("nan"), "valore_ammessi": vt}


def rendimento_gestore(d: Dati, scelti: dict, c: str, T) -> float:
    """Rendimento composto dei 4 periodi (T-4 -> T-3, ..., T-1 -> T): pesi 13F di inizio periodo, prezzi aggiustati del pannello."""
    tot = 1.0
    for k in range(4, 0, -1):
        q0, q1 = trimestre_precedente(T, k), trimestre_precedente(T, k - 1)
        accn = scelti.get((c, q0))
        if accn is None or accn not in d.fetta:
            return float("nan")
        i0, i1 = ultimo_giorno(d.date, q0), ultimo_giorno(d.date, q1)
        if i0 < 0 or i1 < 0 or d.date[i0] > q0 or (q0 - d.date[i0]).days > 7:
            return float("nan")
        r = d.righe(accn)
        s = r["sym"].to_numpy()
        ok = s >= 0
        if not ok.any():
            return float("nan")
        p0, p1 = d.Cf[i0, s[ok]], d.Cf[i1, s[ok]]
        w = r["VALORE_USD"].to_numpy()[ok]
        v = np.isfinite(p0) & np.isfinite(p1) & (p0 > 0)
        if not v.any():
            return float("nan")
        tot *= 1.0 + float((w[v] * (p1[v] / p0[v] - 1)).sum() / w[v].sum())
    return tot - 1.0


def bravi(d: Dati, sg: dict) -> set:
    rend = {c: rendimento_gestore(d, sg["scelti"], c, sg["T"]) for c in sg["ammessi"]}
    rend = {c: r for c, r in rend.items() if np.isfinite(r)}
    if not rend:
        return set()
    n_top = math.ceil(len(rend) / 3)
    ordine = sorted(rend, key=lambda c: (-rend[c], c))
    return set(ordine[:n_top])


def universo_scambi(d: Dati, i_ord: int):
    """(rango per scambi 1-based, -1 se escluso) sui 252 giorni prima dell'ordine; None se meno di 20 giorni."""
    a = max(0, i_ord - FINESTRA)
    if i_ord - a < GIORNI_MIN:
        return None
    s = np.nansum(d.p.V[a:i_ord], axis=0)
    ok = np.isfinite(d.p.C[i_ord]) & (s > 0)
    ordine = sorted(np.flatnonzero(ok), key=lambda j: (-s[j], str(d.p.simboli[j])))
    rango = np.full(len(s), -1, int)
    for k, j in enumerate(ordine):
        rango[j] = k + 1
    return rango


def scegli(d: Dati, sg: dict, prec: dict | None, v: int, rango: np.ndarray, brav: set) -> list:
    """I simboli (indici di colonna) della variante v al trimestre sg['T']."""
    n = PARAMETRI[v]["n"]
    filtro = PARAMETRI[v]["filtro"]
    if filtro == "acquisti_bravi":
        dollari = {}
        for c in brav:
            q1 = trimestre_precedente(sg["T"], 1)
            a1 = sg["scelti"].get((c, q1))
            if a1 is None or a1 not in d.fetta:
                continue
            prima = set(d.righe(a1)["CUSIP"])
            r = d.righe(sg["ammessi"][c][0])
            r = r[~r["CUSIP"].isin(prima) & (r["sym"] >= 0)]
            for s, val in zip(r["sym"], r["VALORE_USD"]):
                dollari[int(s)] = dollari.get(int(s), 0.0) + float(val)
        cand = [(-val, str(d.p.simboli[s]), s) for s, val in dollari.items() if rango[s] > 0 and rango[s] <= N_UNIVERSO]
        cand.sort()
        return [x[2] for x in cand[:n]]
    conta, somma = {}, {}
    for c, lista in sg["idee"].items():
        if filtro == "bravi" and c not in brav:
            continue
        if filtro == "nuove":
            if prec is None or c not in prec["idee"]:
                continue
            vecchie = {s for s, _ in prec["idee"][c]}
        else:
            vecchie = set()
        for s, e in lista:
            if s in vecchie:
                continue
            conta[s] = conta.get(s, 0) + 1
            somma[s] = somma.get(s, 0.0) + e
    cand = [(-conta[s], -somma[s], str(d.p.simboli[s]), s) for s in conta if 0 < rango[s] <= N_UNIVERSO]
    cand.sort()
    return [x[3] for x in cand[:n]]


# ------------------------------------------------------------------------------------------------ il portafoglio
def costruisci(d: Dati, periodi: list, coperto: bool = True, moltiplicatore: float = 1.0) -> tuple[pd.Series, dict]:
    """periodi = [(indice_inizio, indice_fine, [colonne] o None, rango)]. Restituisce il guadagno giornaliero (capitale 1 per periodo) e i conti."""
    T = len(d.date)
    pnl = np.zeros(T)
    attivo = np.zeros(T, bool)
    sh_old: dict = {}
    spy_old = 0.0
    costo_tot, giri, n_az = 0.0, 0.0, []
    for (s, e, cols, rango) in periodi:
        anno = int(d.date[s].year)
        # costi al giorno dell'ordine: si passa dal vecchio al nuovo portafoglio
        nuovo = {}
        if cols:
            for j in cols:
                nuovo[j] = (1.0 / len(cols)) / d.Cf[s, j]
        c = 0.0
        for j in set(sh_old) | set(nuovo):
            va = sh_old.get(j, 0.0) * d.Cf[s, j]
            vn = nuovo.get(j, 0.0) * d.Cf[s, j]
            diff = vn - va
            if diff == 0:
                continue
            r = int(rango[j]) if rango is not None and rango[j] > 0 else 251
            c += abs(diff) * costo_azione(r, anno, diff < 0, d.tab_costi) * moltiplicatore
            giri += abs(diff)
        spy_new = (1.0 / d.spyf[s]) if (cols and coperto) else 0.0
        c += abs(spy_new - spy_old) * d.spyf[s] * SPY_BP * moltiplicatore
        pnl[s] -= c
        costo_tot += c
        sh_old, spy_old = nuovo, spy_new
        n_az.append(len(nuovo))
        if cols:
            idx = list(nuovo)
            L = d.Cf[s:e + 1][:, idx] @ np.array([nuovo[j] for j in idx])
            S = d.spyf[s:e + 1] * spy_new
            pnl[s + 1:e + 1] += np.diff(L) - np.diff(S)
            attivo[s:e + 1] = True
        attivo[s] = attivo[s] or c > 0
    idx = d.date
    x = pd.Series(pnl, index=idx)
    mese = x.index.to_period("M")
    m = x.groupby(mese).sum()
    att = pd.Series(attivo, index=idx).groupby(mese).any()
    m = m[att]
    return m, {"costo_totale": costo_tot, "giri": giri, "azioni_medie": float(np.mean(n_az)) if n_az else 0.0}


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"regole 5727c66; HEAD {c} (codice della prova non ancora committato)"


def spy_mensile(d: Dati) -> pd.Series:
    s = pd.Series(d.spyf, index=d.date).groupby(d.date.to_period("M")).last()
    return s.pct_change().dropna()


def esegui():
    RIS.mkdir(exist_ok=True)
    d = Dati()
    Ts = list(quarti("2015-12-31", "2024-09-30"))
    segn, brav, ordini = {}, {}, {}
    quota_righe = []
    for T in Ts:
        sg = segnale(d, T)
        segn[T] = sg
        i_ord = primo_dopo(d.date, sg["noto"])
        ordini[T] = i_ord
        brav[T] = bravi(d, sg)
        giudicato = bool(sg["quota_figi"] >= QUOTA_MIN)
        quota_righe.append({"trimestre": T.date(), "noto": sg["noto"].date(), "ordine": d.date[i_ord].date() if i_ord < len(d.date) else "",
                            "gestori_ammessi": len(sg["ammessi"]), "gestori_bravi": len(brav[T]), "valore_ammessi": sg["valore_ammessi"],
                            "quota_mappata_figi": sg["quota_figi"], "quota_nel_pannello": sg["quota_pannello"], "giudicato": giudicato})
    quota = pd.DataFrame(quota_righe)
    quota.to_csv(QUI / "mappa_quota.csv", index=False)
    ultimo = len(d.date) - 1
    scelte = {v: {} for v in PARAMETRI}
    ranghi = {}
    for k, T in enumerate(Ts):
        i_ord = ordini[T]
        if i_ord > ultimo:
            continue
        rg = universo_scambi(d, i_ord)
        ranghi[T] = rg
        prec = segn[Ts[k - 1]] if k > 0 else None
        for v in PARAMETRI:
            scelte[v][T] = scegli(d, segn[T], prec, v, rg, brav[T]) if (rg is not None and quota.loc[k, "giudicato"]) else None

    def periodi(v, ritardo=0):
        out = []
        for k, T in enumerate(Ts):
            if k + ritardo >= len(Ts):
                continue
            s = ordini[Ts[k + ritardo]]
            if s > ultimo:
                continue
            fine = ordini[Ts[k + ritardo + 1]] if k + ritardo + 1 < len(Ts) and ordini[Ts[k + ritardo + 1]] <= ultimo else ultimo
            if ritardo:
                # il segnale di T viene eseguito all'ordine di T+ritardo; l'universo e i costi sono quelli di quel giorno
                rg = ranghi.get(Ts[k + ritardo])
                cols = scelte[v].get(T)
                cols = [j for j in cols if rg is not None and 0 < rg[j] <= N_UNIVERSO] if cols else None
            else:
                rg = ranghi.get(T)
                cols = scelte[v].get(T)
            out.append((s, fine, cols if cols else None, rg))
        return out

    spy_m = spy_mensile(d)
    serie, conti, ctr = {}, {}, {}
    for v in PARAMETRI:
        serie[v], conti[v] = costruisci(d, periodi(v))
        ctr[(v, "costi_doppi")] = costruisci(d, periodi(v), moltiplicatore=2.0)[0]
        ctr[(v, "ritardo_trimestre")] = costruisci(d, periodi(v, 1))[0]
    ctr[(1, "senza_copertura")] = costruisci(d, periodi(1), coperto=False)[0]
    mis = {v: pe.misure(serie[v], spy_m) for v in PARAMETRI}
    sr6 = [mis[v]["sharpe"] for v in PARAMETRI]
    v_ok = [m["sharpe"] for m in mis.values() if abs(m["t_semplice"]) <= 3.0]
    v_uso = v_ok if len(v_ok) >= 2 else sr6
    sr0 = pe.sr0(v_uso, 6)
    righe, rep = [], {}
    cm = commit()
    for v in PARAMETRI:
        m = mis[v]
        m["probabilita"] = pe.prob(m["sharpe"], m["mesi_efficaci"], m["asim"], m["curt"], sr0)
        mesi_ok = m["mesi"] >= MESI_MIN
        motivi = []
        if not mesi_ok:
            motivi.append(f"non giudicata: {m['mesi']} mesi sotto {MESI_MIN}")
        if not m["media_mensile"] > 0:
            motivi.append("netto non positivo")
        if m["anni_negativi"]:
            motivi.append("anni negativi " + ",".join(map(str, m["anni_negativi"])))
        if m["t_robusto"] < 3.0:
            motivi.append(f"t robusto {m['t_robusto']:.2f} sotto 3")
        if m["probabilita"] < 0.80:
            motivi.append(f"probabilita {m['probabilita']:.2f} sotto 0,80")
        if not (m.get("sharpe_piu_alto") and m.get("p_batte_spy", 0) >= 0.80):
            motivi.append(f"non batte lo SPY (p {m.get('p_batte_spy', float('nan')):.2f})")
        esito = "promettente" if not motivi else ("non giudicata; " if not mesi_ok else "non passa; ") + "; ".join(motivi)
        m["esito"], m["motivi"] = esito, motivi
        rep[v] = {**m, **conti[v]}
        righe.append({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 48, "variante": NOMI[v],
                      "parametri": json.dumps(PARAMETRI[v]), "scala_di_tempo": SCALA, "commit": cm, "seme": 0, "mesi": m["mesi"],
                      "sharpe_netto": m["sharpe"], "t_robusto": m["t_robusto"], "probabilita": m["probabilita"],
                      "p_batte_spy": m.get("p_batte_spy"), "anni_negativi": ",".join(map(str, m["anni_negativi"])), "esito": esito,
                      "note": f"costo_totale {conti[v]['costo_totale']:.4f}; giri {conti[v]['giri']:.2f}; azioni medie {conti[v]['azioni_medie']:.1f}; sr0 {sr0:.4f}"})
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with open(f, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, CAMPI)
        if nuovo:
            w.writeheader()
        w.writerows(righe)
    pd.DataFrame({NOMI[v]: serie[v] for v in PARAMETRI}).assign(SPY=spy_m).to_csv(RIS / "serie_mensili.csv")
    ctl = []
    for (v, nome), x in ctr.items():
        mm = pe.misure(x, spy_m)
        ctl.append({"variante": NOMI[v], "controllo": nome, "mesi": mm["mesi"], "sharpe": mm["sharpe"], "t_robusto": mm["t_robusto"],
                    "anni_negativi": ",".join(map(str, mm["anni_negativi"])), "p_batte_spy": mm.get("p_batte_spy")})
    pd.DataFrame(ctl).to_csv(RIS / "controlli.csv", index=False)
    # correlazione con la prova 47 (serie mensili) se leggibile
    try:
        s47 = pd.read_csv(RADICE / "stock/ricerca/prova_047/serie_mensili.csv", index_col=0, parse_dates=True)
        s47.index = s47.index.to_period("M")
        cor = {NOMI[v]: float(serie[v].corr(s47["M1|V-A"])) for v in PARAMETRI}
    except Exception as e:                                         # noqa: BLE001
        cor = {"errore": str(e)}
    (RIS / "riepilogo.json").write_text(json.dumps({"sr0": sr0, "v_uso": v_uso, "unita_corrette": d.unita_corrette, "varianti": rep,
                                                    "correlazione_prova47_M1_VA": cor, "spy": pe.misure(spy_m.reindex(serie[1].index).dropna())},
                                                   indent=1, default=str))
    print(quota[["trimestre", "gestori_ammessi", "gestori_bravi", "quota_mappata_figi", "quota_nel_pannello", "giudicato"]].round(3).to_string())
    for v in PARAMETRI:
        m = rep[v]
        print(NOMI[v], "mesi", m["mesi"], "sharpe", round(m["sharpe"], 2), "t", round(m["t_robusto"], 2), "p", round(m["probabilita"], 2),
              "batte spy", round(m.get("p_batte_spy", float("nan")), 2), "|", m["esito"])


if __name__ == "__main__":
    {"cusip": elenco_cusip, "esegui": esegui}[sys.argv[1]]()
