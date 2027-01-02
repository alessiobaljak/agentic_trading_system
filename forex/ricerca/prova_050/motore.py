"""Prova 50: il motore. Una coppia alla volta, regole di forex/ricerca/prova_050/REGOLE.md e ambiguità di forex/ricerca/prova_050/AMBIGUITA.md.
Tempi in minuti interi dall'origine, ora di Greenwich. Prezzi di vendita."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

QUI = Path(__file__).parent
SESSIONI = (("londra", "Europe/London", 16 * 60), ("newyork", "America/New_York", 15 * 60))
VERSIONI = {"A": 60, "B": 30, "C": 30}
ZONE_BANCHE = {"BCE": "Europe/Berlin", "FED": "America/New_York", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
               "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}


def in_minuti(i) -> np.ndarray:
    return np.asarray(pd.DatetimeIndex(i).as_unit("s").asi8 // 60)


def istanti(m) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(np.asarray(m, dtype="int64").astype("datetime64[m]").astype("datetime64[s]"))


@lru_cache(None)
def riunioni() -> np.ndarray:
    r = pd.read_csv(QUI.parent / "banche_centrali.csv")
    t = [pd.Timestamp(f"{d} {o}").tz_localize(ZONE_BANCHE[b]).tz_convert("UTC").tz_localize(None) for b, d, o in zip(r.banca, r.data, r.ora_locale)]
    return np.sort(in_minuti(t))


def forti(m) -> np.ndarray:
    """Vero dove la differenza del mercato e lo scarto vanno per 3."""
    m = np.asarray(m, dtype="int64")
    if not len(m): return np.zeros(0, bool)
    u = istanti(m).tz_localize("UTC")
    def ora(z):
        x = u.tz_convert(z); return np.asarray(x.hour * 60 + x.minute), x
    ny, _ = ora("America/New_York"); lo, xl = ora("Europe/London"); be, xb = ora("Europe/Berlin")
    def dentro(v, h): return (v >= h) & (v < h + 5)
    f = dentro(ny, 510) | dentro(ny, 600) | dentro(ny, 840) | dentro(lo, 720)
    f |= np.where(np.asarray(xl.year) >= 2020, dentro(lo, 420), dentro(lo, 570))
    prima = np.asarray(xb.tz_localize(None) < pd.Timestamp("2022-07-01"))
    f |= np.where(prima, dentro(be, 825), dentro(be, 855))
    r = riunioni(); k = np.searchsorted(r, m - 5)
    f |= (k < len(r)) & (r[np.minimum(k, len(r) - 1)] <= m + 5)
    return f


class Coppia:
    def __init__(self, nome: str, barre: pd.DataFrame, giornalieri: pd.DataFrame):
        self.nome = nome; self.t = in_minuti(barre.index)
        self.o, self.h, self.l, self.c = (barre[k].to_numpy(float) for k in "ohlc")
        ampiezza = (giornalieri["h"] - giornalieri["l"]).rolling(10).mean()      # fino al giorno compreso
        self.gg = in_minuti(giornalieri.index); self.media = ampiezza.to_numpy()

    def d_di(self, giorno_min: int) -> float:
        k = np.searchsorted(self.gg, giorno_min) - 1                              # ultimo giorno PRIMA della sessione
        return 0.1 * self.media[k] if k >= 0 else np.nan


def orari(giorni: pd.DatetimeIndex, zona: str, minuto: int) -> np.ndarray:
    x = (giorni + pd.Timedelta(minutes=minuto)).tz_localize(zona).tz_convert("UTC").tz_localize(None)
    return in_minuti(x)


def operazioni(cp: Coppia, versione: str, giorni: pd.DatetimeIndex):
    """Restituisce le operazioni (tempi, prezzi di vendita, lato, motivo) e le sessioni saltate (giorno, sessione)."""
    t, o, h, l, c = cp.t, cp.o, cp.h, cp.l, cp.c
    lungo = VERSIONI[versione]; ops, saltate = [], []
    gm = in_minuti(giorni)
    for s, (nome, zona, fine) in enumerate(SESSIONI):
        t8 = orari(giorni, zona, 480); tf = t8 + lungo; t12 = t8 + 240; tu = t8 + (fine - 480)
        i8, jf, j12, ju = (np.searchsorted(t, x) for x in (t8, tf, t12, tu))
        for g in range(len(giorni)):
            a, b, z, u = i8[g], jf[g], j12[g], ju[g]
            if b - a < lungo // 2: saltate.append((giorni[g], nome)); continue
            H, L = h[a:b].max(), l[a:b].min()
            if versione != "C":
                if z <= b: continue
                su, giu = h[b:z] > H, l[b:z] < L
                q = su | giu
                if not q.any(): continue
                k = int(q.argmax()); i = b + k
                if su[k] and giu[k]:
                    ops.append((s, 1, t[i], t[i], max(H, o[i]), min(L, o[i]), "due")); continue
                lato = 1 if su[k] else -1
                E = max(H, o[i]) if lato > 0 else min(L, o[i])
            else:
                d = cp.d_di(gm[g])
                if not np.isfinite(d): saltate.append((giorni[g], nome)); continue
                if z <= b: continue
                n = int(t12[g] - tf[g]); pos = (t[b:z] - tf[g]).astype(int); cl = c[b:z]
                pres = np.zeros(n); pres[pos] = 1
                P = np.concatenate([[0], np.cumsum(pres)]); conta = P[15:] - P[:-15]
                prima = None
                for lato_p, ok in ((1, cl > H + d), (-1, cl < L - d)):
                    no = np.zeros(n); no[pos[~ok]] = 1
                    N = np.concatenate([[0], np.cumsum(no)]); v = (conta >= 10) & ((N[15:] - N[:-15]) == 0)
                    if v.any():
                        fine_f = int(v.argmax()) + 15                              # minuto di orologio dopo i 15
                        if prima is None or fine_f < prima[0]: prima = (fine_f, lato_p)
                if prima is None: continue
                quando = tf[g] + prima[0]; i = int(np.searchsorted(t, quando))
                if i >= len(t) or t[i] >= quando + 5 or t[i] >= t12[g]: continue
                lato = prima[1]; E = o[i]
            # protezione dal minuto dell'entrata fino a prima dell'ora di uscita
            tocca = (l[i:u] <= L) if lato > 0 else (h[i:u] >= H)
            if tocca.any():
                j = i + int(tocca.argmax())
                X = min(L, o[j]) if lato > 0 else max(H, o[j]); motivo = "protezione"
            elif u < len(t):
                j = u; X = o[j]; motivo = "tempo"
            else:
                j = len(t) - 1; X = c[j]; motivo = "fine dati"
            ops.append((s, lato, t[i], t[j], E, X, motivo))
    df = pd.DataFrame(ops, columns=["sessione", "lato", "te", "tu", "E", "X", "motivo"])
    return df.sort_values(["te", "sessione"], ignore_index=True), saltate


def giorno_di_scambio(m) -> pd.DatetimeIndex:
    x = istanti(m).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    return (x + pd.Timedelta(hours=7)).normalize()


def chiusura_di(giorno: pd.Timestamp) -> int:
    return int(in_minuti((pd.DatetimeIndex([giorno]) + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None))[0])


def spese_di(cp: Coppia, df: pd.DataFrame, doppia: float = 1.0, cambio: pd.Series | None = None) -> pd.DataFrame:
    """Aggiunge lordo, costo della differenza, dello scarto, interessi e netto (frazioni della posizione). cambio = dollari per unità della seconda valuta."""
    df = df.copy(); lato = df.lato.to_numpy(); E = df.E.to_numpy(float); X = df.X.to_numpy(float)
    compra = np.where(lato > 0, df.te, df.tu)
    f_e, f_x = forti(df.te), forti(df.tu)
    d = spese.differenza(cp.nome, istanti(compra), forti(compra)) * doppia
    s = spese.scarto(cp.nome); s1 = s * np.where(f_e, 3, 1); s2 = s * np.where(f_x, 3, 1)
    df["d"], df["s1"], df["s2"] = d, s1, s2
    lordo = lato * (X / E - 1)
    con_d = np.where(lato > 0, X / (E * (1 + d)) - 1, 1 - X * (1 + d) / E)
    con_tutto = np.where(lato > 0, X * (1 - s2) / (E * (1 + d) * (1 + s1)) - 1, 1 - X * (1 + d) * (1 + s2) / (E * (1 - s1)))
    ge = giorno_di_scambio(df.te); gu = giorno_di_scambio(df.tu)
    fx = np.ones(len(df)); notte = np.zeros(len(df)); senza_tassi = 0
    for k in np.flatnonzero(ge != gu):
        notti = pd.date_range(ge[k], gu[k] - pd.Timedelta(days=1))
        if notti[0] < pd.Timestamp("2016-01-01"): senza_tassi += 1
        else: notte[k] = spese.notte(cp.nome, notti, int(lato[k])).sum()
        if cambio is not None:
            pe, pu = cambio[cambio.index < ge[k]], cambio[cambio.index < gu[k]]
            if len(pe) and len(pu): fx[k] = pu.iloc[-1] / pe.iloc[-1]
    df["giorno"], df["giorno_uscita"], df["fx"] = ge, gu, fx
    df["lordo"] = lordo * fx; df["c_diff"] = (lordo - con_d) * fx; df["c_scarto"] = (con_d - con_tutto) * fx
    df["notte"] = notte; df["netto"] = con_tutto * fx + notte
    df.attrs["senza_tassi"] = senza_tassi
    return df


def valore(riga, prezzo):
    """Valore di una posizione aperta, in frazione, al prezzo di vendita dato (spese di entrata comprese)."""
    if riga.lato > 0: return prezzo / (riga.E * (1 + riga.d) * (1 + riga.s1)) - 1
    return 1 - prezzo * (1 + riga.d) / (riga.E * (1 - riga.s1))


def tratti(cp: Coppia, r):
    """Per un'operazione che passa le 17:00: [(giorno, inizio, fine del tratto, valore di partenza, valore di chiusura del tratto, interessi)]."""
    out = []; inizio = int(r.te); base = 0.0
    for g in pd.date_range(r.giorno, r.giorno_uscita):
        if g == r.giorno_uscita:
            out.append((g, inizio, int(r.tu), base, r.netto - r.notte, 0.0)); break
        fine = chiusura_di(g); k = np.searchsorted(cp.t, fine) - 1
        v = valore(r, cp.c[k]) * r.fx
        n = float(spese.notte(cp.nome, [g], int(r.lato))[0]) if g >= pd.Timestamp("2016-01-01") else 0.0
        if g.dayofweek < 5: out.append((g, inizio, fine, base, v, n)); base = v
        inizio = fine
    return out


def giornaliero(cp: Coppia, df: pd.DataFrame) -> pd.Series:
    """Netto della coppia per giorno di scambio (somma delle frazioni di posizione)."""
    stesso = df.giorno == df.giorno_uscita
    pezzi = [df[stesso].groupby("giorno")["netto"].sum()]
    extra = [(g, v1 - v0 + n) for r in df[~stesso].itertuples() for g, _, _, v0, v1, n in tratti(cp, r)]
    if extra: pezzi.append(pd.DataFrame(extra, columns=["giorno", "netto"]).groupby("giorno")["netto"].sum())
    return pd.concat(pezzi).groupby(level=0).sum()


def sul_calendario(s: pd.Series, cal: pd.DatetimeIndex) -> pd.Series:
    """I giorni fuori calendario si sommano al successivo."""
    k = np.minimum(np.searchsorted(cal.values, s.index.values), len(cal) - 1)
    out = np.zeros(len(cal)); np.add.at(out, k, s.to_numpy())
    return pd.Series(out, index=cal)


def carica(nome: str):
    return Coppia(nome, dati.minuti(nome), dati.giorni(nome))
