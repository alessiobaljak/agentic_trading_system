"""Prova 22: i segnali con i dati che i prezzi non hanno (regole: REGOLE.md; letture: VERIFICA.md e RISULTATI.md).
Ogni segnale e' una matrice giorni x titoli (come prova_018/fabbrica.py), costruita SOLO con dati gia' pubblici alla chiusura del giorno t:
un valore entra alla chiusura del primo giorno di borsa DOPO la data di deposito (`filed`) e vale al massimo 400 giorni di calendario
(i segnali dopo gli utili: 63 giorni di borsa). Il controllo `controlla_deposito` verifica a campione che nessun valore compaia prima."""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[3]
SEC = RADICE / "stock/ricerca/dati/p22_sec"
FINRA = RADICE / "stock/ricerca/dati/p22_finra"
VALIDITA_GIORNI = 400
VALIDITA_EAR = 63
RITARDO_FINRA = 9          # giorni di borsa dopo la data di liquidazione


# ------------------------------------------------------------------------------------------------ lettura
def carica(pann):
    """Per ogni colonna j del pannello con CIK: (comunicati 2.02, fatti). Restituisce dict j -> (sub, DataFrame fatti)."""
    sc = json.loads((SEC / "simboli_cik.json").read_text())
    out = {}
    for j, s in enumerate(pann.simboli):
        c = sc.get(s)
        if c is None:
            continue
        fs, ff = SEC / f"sub_{c:010d}.json.gz", SEC / f"fatti_{c:010d}.json.gz"
        if not (fs.exists() and ff.exists()):
            continue
        with gzip.open(fs, "rt") as f:
            sub = json.load(f)
        with gzip.open(ff, "rt") as f:
            ft = pd.DataFrame(json.load(f), columns=["c", "start", "end", "val", "filed", "form", "unit"])
        out[j] = (sub, ft)
    return out


# ------------------------------------------------------------------------------------------------ matrici da eventi
class Eventi:
    """Eventi (riga di ingresso, riga di scadenza esclusa, valore, data di deposito) per titolo j."""

    def __init__(self, pann):
        self.date = pann.date.to_numpy("datetime64[D]")
        self.T, self.N = pann.T, len(pann.simboli)
        self.ev: dict[int, list] = {}

    def riga_dopo(self, giorno) -> int:
        """Primo giorno di borsa strettamente dopo `giorno` (np.datetime64 D)."""
        return int(np.searchsorted(self.date, giorno, side="right"))

    def aggiungi_deposito(self, j: int, filed: str, valore: float, validita_giorni: int = VALIDITA_GIORNI) -> None:
        d = np.datetime64(filed, "D")
        r = self.riga_dopo(d)
        if r >= self.T or not np.isfinite(valore):
            return
        assert self.date[r] > d, "un valore entra prima o nel giorno del deposito"
        scad = int(np.searchsorted(self.date, d + np.timedelta64(validita_giorni, "D"), side="right"))
        self.ev.setdefault(j, []).append((r, scad, float(valore), d))

    def aggiungi_riga(self, j: int, riga: int, durata: int, valore: float, data_min: np.datetime64) -> None:
        """Segnale che entra alla chiusura di `riga` (EAR: giorno di reazione)."""
        if riga < 0 or riga >= self.T or not np.isfinite(valore):
            return
        assert self.date[riga] >= data_min
        self.ev.setdefault(j, []).append((riga, min(self.T, riga + durata), float(valore), data_min))

    def matrice(self) -> np.ndarray:
        M = np.full((self.T, self.N), np.nan)
        for j, lst in self.ev.items():
            lst = sorted(lst, key=lambda e: (e[0], e[3]))
            for k, (r, scad, v, _) in enumerate(lst):
                fine = scad if k + 1 == len(lst) else min(scad, lst[k + 1][0])
                if fine > r:
                    M[r:fine, j] = v
        return M


def controlla_deposito(ev: Eventi, M: np.ndarray, n: int = 3000, seme: int = 22) -> None:
    """Rilegge a campione celle (giorno, titolo) con un calcolo indipendente: il valore della cella e' quello dell'ultimo evento con
    ingresso <= giorno < scadenza, e tutti gli ingressi sono dopo la data di deposito (gia' asserito alla creazione). Errore se una
    cella ha un valore senza evento valido, o un evento valido non compare."""
    rng = np.random.default_rng(seme)
    js = [j for j in ev.ev if ev.ev[j]]
    if not js:
        return
    for _ in range(n):
        j = js[rng.integers(len(js))]
        r0 = ev.ev[j][rng.integers(len(ev.ev[j]))][0]
        t = int(np.clip(r0 + rng.integers(-5, 70), 0, ev.T - 1))
        validi = [e for e in ev.ev[j] if e[0] <= t < e[1]]
        atteso = sorted(validi, key=lambda e: (e[0], e[3]))[-1][2] if validi else np.nan
        v = M[t, j]
        assert (np.isnan(atteso) and np.isnan(v)) or np.isclose(atteso, v), f"cella {t},{j}: {v} contro {atteso}"
    # nessuna cella con valore prima del primo ingresso di ogni titolo
    for j in js:
        primo = min(e[0] for e in ev.ev[j])
        assert not np.isfinite(M[:primo, j]).any(), "valore prima del primo deposito"


# ------------------------------------------------------------------------------------------------ A: dopo gli utili
def data_reazione(accettato: str, filed: str | None = None) -> np.datetime64:
    """Data del giorno di reazione: comunicato prima delle 16:00 (New York) in giorno feriale = quel giorno; dopo le 16:00 o nel fine settimana =
    il giorno feriale dopo (le feste si risolvono dopo, con le date di borsa del pannello; per gli anni prima del pannello si ignorano)."""
    t = pd.Timestamp(accettato)
    t = t.tz_localize("UTC") if t.tzinfo is None else t
    t = t.tz_convert("America/New_York")
    g = np.datetime64(t.date(), "D")
    if (t.hour, t.minute) >= (16, 0):
        g = g + np.timedelta64(1, "D")
    if filed is not None:      # 4 casi su 43.915: la data di deposito e' piu' tarda dell'accettazione -> si usa la piu' tarda (prudente)
        g = max(g, np.datetime64(filed, "D"))
    while (g.astype("datetime64[D]").astype(int) + 3) % 7 >= 5:      # 0 = lunedi' (1970-01-01 era giovedi')
        g = g + np.timedelta64(1, "D")
    return g


def reazioni(dati: dict, pann, tutte: bool = False) -> dict[int, list[tuple[int, np.datetime64]]]:
    """Per titolo, i giorni di reazione senza doppioni: (riga nel pannello, data di deposito). Con tutte=True anche quelli prima del pannello
    (riga = -1 + data come secondo elemento), per le date attese del premio."""
    date = pann.date.to_numpy("datetime64[D]")
    out = {}
    for j, (sub, _) in dati.items():
        viste = {}
        for modulo, items, filed, acc, num in sub:
            g = data_reazione(acc, filed)
            if g < date[0] or g > date[-1]:
                continue
            r = int(np.searchsorted(date, g, side="left"))
            if r < len(date) and r not in viste:
                viste[r] = np.datetime64(filed, "D")
        out[j] = sorted(viste.items())
    return out


def date_reazione_tutte(dati: dict) -> dict[int, list[np.datetime64]]:
    out = {}
    for j, (sub, _) in dati.items():
        out[j] = sorted({data_reazione(acc, filed) for modulo, items, filed, acc, num in sub})
    return out


def ear(dati: dict, pann, finestra: int) -> tuple[np.ndarray, Eventi]:
    spy_r = np.concatenate([[np.nan], pann.spy[1:] / pann.spy[:-1] - 1])
    ecc = pann.r() - spy_r[:, None]
    ev = Eventi(pann)
    for j, lst in reazioni(dati, pann).items():
        for r, filed in lst:
            if r < 1:
                continue
            if finestra == 1:
                v, riga = ecc[r, j], r
            else:
                if r + 1 >= pann.T:
                    continue
                v, riga = ecc[r - 1:r + 2, j].sum(), r + 1
            ev.aggiungi_riga(j, riga, VALIDITA_EAR, v, filed)
    M = ev.matrice()
    controlla_deposito(ev, M)
    return M, ev


# ------------------------------------------------------------------------------------------------ B: sorpresa degli utili
def _durata(f: pd.DataFrame) -> pd.Series:
    return (pd.to_datetime(f["end"]) - pd.to_datetime(f["start"])).dt.days


def trimestri_eps(ft: pd.DataFrame) -> pd.DataFrame:
    """EPS diluito del trimestre (end, val, filed): 10-Q a tre mesi; quarto trimestre = annuale meno somma dei tre (approssimazione dichiarata)."""
    f = ft[(ft["c"] == "EarningsPerShareDiluted") & (ft["start"] != "")].copy()
    if f.empty:
        return pd.DataFrame(columns=["end", "val", "filed"])
    f["d"] = _durata(f)
    q = f[(f["d"] >= 70) & (f["d"] <= 110)][["start", "end", "val", "filed"]]
    righe = [{"end": x.end, "val": float(x.val), "filed": x.filed} for x in q.itertuples(index=False)]
    qs, qe = pd.to_datetime(q["start"]), pd.to_datetime(q["end"])
    for a in f[(f["d"] >= 350) & (f["d"] <= 380)].itertuples(index=False):
        m = (qs >= pd.Timestamp(a.start) - pd.Timedelta(days=3)) & (qe < pd.Timestamp(a.end) - pd.Timedelta(days=30))
        dentro = q[m].drop_duplicates("end")
        if len(dentro) == 3:
            righe.append({"end": a.end, "val": float(a.val - dentro["val"].sum()), "filed": a.filed})
    r = pd.DataFrame(righe)
    if r.empty:
        return pd.DataFrame(columns=["end", "val", "filed"])
    r = r.sort_values("filed").drop_duplicates("end", keep="first").sort_values("end").reset_index(drop=True)
    return r


def differenze_eps(tr: pd.DataFrame) -> pd.DataFrame:
    """Per ogni trimestre con il suo gemello di un anno prima (fine entro 365 +- 20 giorni): differenza, e SUE stagionale con le ultime 8 differenze."""
    if tr.empty:
        return pd.DataFrame(columns=["end", "filed", "diff", "sue"])
    e = pd.to_datetime(tr["end"]).to_numpy("datetime64[D]")
    righe = []
    for i in range(len(tr)):
        dist = (e[i] - e).astype(int)
        cand = np.flatnonzero((dist >= 345) & (dist <= 385))
        if len(cand) == 0:
            continue
        j = cand[np.argmin(np.abs(dist[cand] - 365))]
        righe.append({"end": tr["end"][i], "filed": tr["filed"][i], "diff": tr["val"][i] - tr["val"][j]})
    d = pd.DataFrame(righe)
    if d.empty:
        return pd.DataFrame(columns=["end", "filed", "diff", "sue"])
    sd = d["diff"].rolling(8, min_periods=8).std(ddof=1)
    d["sue"] = d["diff"] / sd.where(sd > 0)
    return d


def sue(dati: dict, pann, tipo: str) -> tuple[np.ndarray, Eventi]:
    ev = Eventi(pann)
    for j, (_, ft) in dati.items():
        d = differenze_eps(trimestri_eps(ft))
        for r in d.itertuples(index=False):
            ev.aggiungi_deposito(j, r.filed, r.sue if tipo == "stagionale" else r.diff)
    M = ev.matrice()
    controlla_deposito(ev, M)
    if tipo == "su_prezzo":
        M = M / np.where(np.isfinite(pann.C) & (pann.C > 0), pann.C, np.nan)
    return M, ev


# ------------------------------------------------------------------------------------------------ C: qualita' dei bilanci
def bilanci(dati: dict, pann, nome: str) -> tuple[np.ndarray, Eventi]:
    ev = Eventi(pann)
    for j, (_, ft) in dati.items():
        k = ft[ft["form"] == "10-K"]
        att = k[(k["c"] == "Assets") & (k["start"] == "")][["end", "val", "filed"]].drop_duplicates("end").set_index("end")
        if att.empty:
            continue
        ann = {}
        for c in ("NetIncomeLoss", "NetCashProvidedByUsedInOperatingActivities", "GrossProfit"):
            f = k[(k["c"] == c) & (k["start"] != "")].copy()
            if f.empty:
                ann[c] = pd.DataFrame(columns=["val", "filed"]).rename_axis("end")
                continue
            f = f[(_durata(f) >= 350) & (_durata(f) <= 380)]
            ann[c] = f.drop_duplicates("end").set_index("end")[["val", "filed"]]
        ends = pd.to_datetime(pd.Series(att.index))
        for e, a in att.iterrows():
            ed = pd.Timestamp(e)
            prima = att[(ends.values >= (ed - pd.Timedelta(days=395)).to_datetime64()) & (ends.values <= (ed - pd.Timedelta(days=335)).to_datetime64())]
            ap = prima["val"].iloc[0] if len(prima) else np.nan
            if nome == "ACCANTONAMENTI":
                if e not in ann["NetIncomeLoss"].index or e not in ann["NetCashProvidedByUsedInOperatingActivities"].index or not np.isfinite(ap):
                    continue
                ni, cf = ann["NetIncomeLoss"].loc[e], ann["NetCashProvidedByUsedInOperatingActivities"].loc[e]
                v = -(ni["val"] - cf["val"]) / ((a["val"] + ap) / 2)
                filed = max(a["filed"], ni["filed"], cf["filed"])
            elif nome == "CRESCITA_ATTIVO":
                if not np.isfinite(ap) or ap <= 0:
                    continue
                v, filed = -(a["val"] / ap - 1), a["filed"]
            else:   # REDDITIVITA
                if e not in ann["GrossProfit"].index or a["val"] <= 0:
                    continue
                gp = ann["GrossProfit"].loc[e]
                v, filed = gp["val"] / a["val"], max(a["filed"], gp["filed"])
            ev.aggiungi_deposito(j, filed, v)
    M = ev.matrice()
    controlla_deposito(ev, M)
    return M, ev


# ------------------------------------------------------------------------------------------------ D: riacquisti ed emissioni
def azioni_eventi(ft: pd.DataFrame) -> pd.DataFrame:
    f = ft[ft["c"] == "EntityCommonStockSharesOutstanding"][["end", "val", "filed"]]
    f = f[f["val"] > 0].sort_values("filed").drop_duplicates("end", keep="first").sort_values("end").reset_index(drop=True)
    return f


def azioni_matrice(dati: dict, pann) -> tuple[np.ndarray, Eventi]:
    ev = Eventi(pann)
    for j, (_, ft) in dati.items():
        for r in azioni_eventi(ft).itertuples(index=False):
            ev.aggiungi_deposito(j, r.filed, r.val)
    M = ev.matrice()
    controlla_deposito(ev, M)
    return M, ev


def azioni_12m(dati: dict, pann) -> tuple[np.ndarray, Eventi]:
    ev = Eventi(pann)
    for j, (_, ft) in dati.items():
        a = azioni_eventi(ft)
        if a.empty:
            continue
        e = pd.to_datetime(a["end"]).to_numpy("datetime64[D]")
        for i in range(len(a)):
            dist = (e[i] - e).astype(int)
            cand = np.flatnonzero((dist >= 320) & (dist <= 410))
            if len(cand) == 0:
                continue
            p = cand[np.argmin(np.abs(dist[cand] - 365))]
            ev.aggiungi_deposito(j, a["filed"][i], -(a["val"][i] / a["val"][p] - 1))
    M = ev.matrice()
    controlla_deposito(ev, M)
    return M, ev


def trimestri_flusso(ft: pd.DataFrame, concetto: str) -> pd.DataFrame:
    """Flusso del trimestre da valori progressivi dall'inizio dell'anno fiscale (3, 6, 9, 12 mesi): differenza fra progressivi con lo stesso inizio."""
    f = ft[(ft["c"] == concetto) & (ft["start"] != "")].copy()
    if f.empty:
        return pd.DataFrame(columns=["end", "val", "filed"])
    f["d"] = _durata(f)
    righe = []
    for s, g in f.groupby("start"):
        g = g.sort_values("end")
        prev = None
        for r in g.itertuples(index=False):
            mesi = round(r.d / 30.4)
            if mesi == 3:
                righe.append({"end": r.end, "val": r.val, "filed": r.filed})
            elif mesi in (6, 9, 12) and prev is not None and prev[0] == mesi - 3:
                righe.append({"end": r.end, "val": r.val - prev[1], "filed": r.filed})
            if mesi in (3, 6, 9, 12):
                prev = (mesi, r.val)
    q = pd.DataFrame(righe)
    if q.empty:
        return pd.DataFrame(columns=["end", "val", "filed"])
    return q.sort_values("filed").drop_duplicates("end", keep="first").sort_values("end").reset_index(drop=True)


def riacquisti(dati: dict, pann, azioni_M: np.ndarray) -> tuple[np.ndarray, Eventi]:
    """Somma degli ultimi 4 trimestri consecutivi di riacquisti / (azioni x prezzo del giorno t)."""
    ev = Eventi(pann)
    for j, (_, ft) in dati.items():
        q = trimestri_flusso(ft, "PaymentsForRepurchaseOfCommonStock")
        if len(q) < 4:
            continue
        e = pd.to_datetime(q["end"]).to_numpy("datetime64[D]")
        for i in range(3, len(q)):
            passi = np.diff(e[i - 3:i + 1]).astype(int)
            if passi.min() >= 70 and passi.max() <= 115:
                ev.aggiungi_deposito(j, q["filed"][i], q["val"][i - 3:i + 1].sum())
    M = ev.matrice()
    controlla_deposito(ev, M)
    cap = azioni_M * pann.C
    return M / np.where(cap > 0, cap, np.nan), ev


# ------------------------------------------------------------------------------------------------ E: FINRA
def finra(pann, quale: str, azioni_M: np.ndarray | None) -> tuple[np.ndarray, dict]:
    date = pann.date.to_numpy("datetime64[D]")
    idx = {s: j for j, s in enumerate(pann.simboli)}
    file = sorted(FINRA.glob("shrt*.csv.gz"))
    T, N = pann.T, len(pann.simboli)
    M = np.full((T, N), np.nan)
    righe_in = []
    abbinati, totali = 0, 0
    for f in file:
        d = pd.read_csv(f, dtype={"symbolCode": str})
        liq = np.datetime64(pd.Timestamp(str(d["settlementDate"].iloc[0])).date(), "D")
        pos = int(np.searchsorted(date, liq, side="right")) - 1
        riga = pos + RITARDO_FINRA
        assert date[riga] > liq if riga < T else True, "dato usato prima della sua pubblicazione"
        righe_in.append((riga, d))
    righe_in.sort(key=lambda x: x[0])
    for k, (riga, d) in enumerate(righe_in):
        if riga >= T:
            continue
        fine = min(T, righe_in[k + 1][0] if k + 1 < len(righe_in) else T)
        scad = int(np.searchsorted(date, date[riga] + np.timedelta64(VALIDITA_GIORNI, "D"), side="right"))
        fine = min(fine, scad)
        d = d.drop_duplicates("symbolCode")
        d = d[d["symbolCode"].isin(idx)]
        abbinati += len(d)
        totali += len(d)
        js = d["symbolCode"].map(idx).to_numpy()
        if quale == "GIORNI_COPERTURA":
            v = -d["daysToCoverQuantity"].to_numpy(float)
        elif quale == "CORTO_VARIAZIONE":
            v = -d["changePercent"].to_numpy(float)
        else:   # CORTO_SU_AZIONI: dipende dalle azioni del giorno, si lascia la posizione corta
            v = d["currentShortPositionQuantity"].to_numpy(float)
        v = np.where(np.isfinite(v), v, np.nan)
        M[riga:fine, js] = v[None, :]
    info = {"file": len(file), "primo": str(righe_in[0][0]), "titoli_abbinati_media_per_file": abbinati / max(1, len(righe_in))}
    if quale == "CORTO_SU_AZIONI":
        M = -M / np.where(azioni_M > 0, azioni_M, np.nan)
    return M, info


# ------------------------------------------------------------------------------------------------ F: combinazione
def rango_percentile(S: np.ndarray, ammessi: np.ndarray) -> np.ndarray:
    x = np.where(ammessi & np.isfinite(S), S, np.nan)
    return pd.DataFrame(x).rank(axis=1, pct=True).to_numpy()


def combinazione(parti: list[np.ndarray], pann) -> np.ndarray:
    R = np.stack([rango_percentile(p, pann.ammessi) for p in parti])
    n = np.isfinite(R).sum(0)
    m = np.nanmean(np.where(np.isfinite(R), R, np.nan), axis=0)
    return np.where(n >= 3, m, np.nan)


# ------------------------------------------------------------------------------------------------ G: premio prima degli utili
def premio_posizioni(dati: dict, pann, W: int, contro: str, minimo: int = 10):
    """P (T x N): azioni tenute dopo la chiusura di t (pesi uguali, 0,5 lungo sulle azioni con data attesa nei prossimi W giorni; il lato corto e' SPY
    oppure le altre azioni ammesse a pesi uguali, 0,5). Data attesa = giorno di reazione dello stesso trimestre dell'anno prima + 364 giorni
    (conosciuta un anno prima). Un titolo e' in portafoglio dopo le chiusure da e-W a e (guadagna i giorni da e-W+1 a e+1)."""
    date = pann.date.to_numpy("datetime64[D]")
    T, N = pann.T, len(pann.simboli)
    atteso = np.zeros((T, N), bool)
    for j, lst in date_reazione_tutte(dati).items():
        for g in lst:
            # il giorno di reazione dell'anno prima e' noto da allora; la data attesa e' quella +364 giorni (stesso giorno della settimana)
            e = int(np.searchsorted(date, g + np.timedelta64(364, "D"), side="left"))
            if 0 < e < T and g + np.timedelta64(364, "D") >= date[0]:
                atteso[max(0, e - W):e + 1, j] = True
    for_j = np.isfinite(pann.C)
    lungo = atteso & pann.ammessi & for_j
    n_l = lungo.sum(1)
    altre = pann.ammessi & ~atteso & for_j
    n_a = altre.sum(1)
    ok = (n_l >= minimo) & ((contro == "spy") | (n_a >= minimo))
    Cs = np.where(np.isfinite(pann.C), pann.C, 1.0)
    P = np.where(ok[:, None] & lungo, 0.5 / np.maximum(n_l, 1)[:, None] / Cs, 0.0)
    if contro == "altre":
        P = P - np.where(ok[:, None] & altre, 0.5 / np.maximum(n_a, 1)[:, None] / Cs, 0.0)
    prima = np.flatnonzero(ok)
    return P, ok, (int(prima[0]) if len(prima) else None)
