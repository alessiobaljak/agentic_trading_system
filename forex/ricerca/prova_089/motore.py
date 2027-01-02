"""Prezzi per coppia sugli istanti, regola di entrata e uscita, spese, serie giornaliera del conto."""
from functools import lru_cache
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import INCROCI, PRINCIPALI, TUTTE
from forex.ricerca.prova_089 import comune as C

SCELTE = PRINCIPALI + INCROCI + ["EURSEK", "EURNOK", "USDSEK", "USDNOK", "USDSGD", "SGDJPY", "USDMXN", "USDZAR", "ZARJPY"]
UNDICI = [c for c in TUTTE if c not in SCELTE]
RITARDI = (0, 1, 5)


def spesa_stimata(c: str) -> tuple:
    """Punto 8 delle regole: (dalle 3:00 alle 15:40, dalle 18:00 alle 3:00) di New York, in frazione."""
    if c in PRINCIPALI: v = (.018, .020)
    elif c in INCROCI: v = (.025, .030)
    elif c in ("EURSEK", "EURNOK", "USDSEK", "USDNOK"): v = (.040, .110)
    elif c in ("USDSGD", "SGDJPY"): v = (.050, .060)
    elif c == "USDMXN": v = (.055, .080)
    elif c == "USDZAR": v = (.075, .200)
    elif c == "ZARJPY": v = (.100, .330)
    else: v = (.080, .200)
    return v[0] / 100, v[1] / 100


def lati(c: str) -> tuple:
    def i(v): return C.DOLLARO if v == "USD" else C.VALUTE.index(v)
    return i(c[:3]), i(c[3:])


def prepara(coppia: str, T: np.ndarray, fine17: np.ndarray) -> dict:
    f = C.DOVE / "griglia" / f"{coppia}.npz"
    if f.exists():
        return dict(np.load(f))
    d = dati.minuti(coppia, C.ANNI)
    ini, o, c = C.minuti_int(d.index), d["o"].to_numpy(float), d["c"].to_numpy(float)
    n = len(ini)

    def dopo(t, limite=None):
        i = np.searchsorted(ini, t, "left")
        j = np.minimum(i, n - 1)
        ok = i < n
        if limite:
            ok &= ini[j] < t + limite
        return np.where(ok, o[j], np.nan), np.where(ok, ini[j], -1)

    out = {}
    I = T[:, :43]
    for r in RITARDI:
        out[f"pin{r}"], out[f"tin{r}"] = dopo(I + r, 5)
        out[f"pou{r}"], out[f"tou{r}"] = dopo(I + r)
    out["p40"], out["t40"] = dopo(T[:, C.K40])
    out["p17"] = C.prezzo((ini, c), fine17, 60 * 24 * 4)
    f.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f, **out)
    return out


def prezzi(coppie: list, g: pd.DatetimeIndex, T: np.ndarray) -> dict:
    fine17 = C.da_locale(g, 17, C.NY)
    return {c: prepara(c, T, fine17) for c in coppie}


def simula(F, valida, P: dict, coppie: list, g, soglia=1.5, ritardo=1, posti=10, quota=0.5, tetto=2.0, da="2016-01-01", a="2024-12-31") -> pd.DataFrame:
    """Le operazioni (senza spese): coppia, giorno, casella e minuto di entrata e uscita, prezzi di vendita, lato, distanza che ha deciso."""
    D, n = len(g), len(coppie)
    ia, ib = np.array([lati(c)[0] for c in coppie]), np.array([lati(c)[1] for c in coppie])
    costo = np.zeros((43, n))
    for p, c in enumerate(coppie):
        giorno, notte_ = spesa_stimata(c)
        costo[:, p] = np.where(np.arange(43) >= 18, giorno, notte_)
    giorni = np.nonzero((g >= pd.Timestamp(da)) & (g <= pd.Timestamp(a)))[0]
    pin = np.stack([P[c][f"pin{ritardo}"] for c in coppie], -1)
    tin = np.stack([P[c][f"tin{ritardo}"] for c in coppie], -1)
    pou = np.stack([P[c]["pou1"] for c in coppie], -1)
    tou = np.stack([P[c]["tou1"] for c in coppie], -1)
    p40 = np.stack([P[c]["p40"] for c in coppie], -1)
    t40 = np.stack([P[c]["t40"] for c in coppie], -1)
    vt = [(c[:3], c[3:]) for c in coppie]
    fatte = []
    for d in giorni:
        f = F[d][:, ia] - F[d][:, ib]                               # [istante, coppia, distanza]
        buona = valida[d][:, ia] & valida[d][:, ib]
        r = f / costo[:, :, None]
        su, giu = (r >= soglia).any(2), (r <= -soglia).any(2)
        cand = (su ^ giu) & buona
        aperte = {}

        def chiudi(p, k, prezzo, istante):
            x = aperte.pop(p)
            fatte.append((coppie[p], d, x[1], x[2], x[3], k, istante, prezzo, x[0], x[4]))

        for k in range(43):
            if not aperte and not cand[k].any():
                continue
            for p in list(aperte):
                lato = aperte[p][0]
                if buona[k, p] and f[k, p, 0] * lato <= 0 and f[k, p, 1] * lato <= 0 and np.isfinite(pou[d, k, p]):
                    chiudi(p, k, pou[d, k, p], tou[d, k, p])
            nuove = []
            for p in np.nonzero(cand[k])[0]:
                if p in aperte:
                    continue
                lato = 1 if su[k, p] else -1
                rr = lato * r[k, p]
                h = int(np.argmax(rr))
                nuove.append((-rr[h], int(p), lato, h))
            for _, p, lato, h in sorted(nuove):
                if len(aperte) >= posti:
                    break
                esp = {}
                for q, x in aperte.items():
                    b, s = vt[q]
                    esp[b] = esp.get(b, 0) + quota * x[0]
                    esp[s] = esp.get(s, 0) - quota * x[0]
                b, s = vt[p]
                if abs(esp.get(b, 0) + quota * lato) > tetto + 1e-9 or abs(esp.get(s, 0) - quota * lato) > tetto + 1e-9:
                    continue
                if not np.isfinite(pin[d, k, p]):
                    continue
                aperte[p] = (lato, k, tin[d, k, p], pin[d, k, p], h)
        for p in list(aperte):
            chiudi(p, C.K40, p40[d, p], t40[d, p])
    return pd.DataFrame(fatte, columns=["coppia", "d", "k_in", "t_in", "p_in", "k_out", "t_out", "p_out", "lato", "h"])


@lru_cache(None)
def riunioni() -> np.ndarray:
    fusi = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": C.NY, "NORGES": "Europe/Oslo",
            "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
    d = pd.read_csv(C.QUI.parent / "banche_centrali.csv")
    d = d[d["data"] <= "2024-12-31"]
    out = []
    for r in d.itertuples():
        t = pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(fusi[r.banca]).tz_convert("UTC").tz_localize(None)
        out.append(t)
    return np.sort(C.minuti_int(pd.DatetimeIndex(out)))


def vicino_riunione(t: np.ndarray) -> np.ndarray:
    m = riunioni()
    i = np.searchsorted(m, t)
    a, b = m[np.minimum(i, len(m) - 1)], m[np.maximum(i - 1, 0)]
    return np.minimum(np.abs(a - t), np.abs(b - t)) <= 5


def ore_fisse(t: np.ndarray) -> np.ndarray:
    """Le ore di ogni giorno in cui la spesa va per 3, per 5 minuti."""
    u = pd.to_datetime(np.asarray(t) * 60, unit="s", utc=True)
    out = np.zeros(len(u), bool)
    for fuso, ore, da, a in ((C.NY, (8, 30), "2000", "2099"), (C.NY, (10, 0), "2000", "2099"), (C.NY, (14, 0), "2000", "2099"),
                             ("Europe/London", (7, 0), "2020-01-01", "2099"), ("Europe/London", (9, 30), "2000", "2019-12-31"),
                             ("Europe/London", (12, 0), "2000", "2099"), ("Europe/Berlin", (13, 45), "2000", "2022-06-30"),
                             ("Europe/Berlin", (14, 15), "2022-07-01", "2099")):
        x = u.tz_convert(fuso)
        m = np.asarray(x.hour * 60 + x.minute) - (ore[0] * 60 + ore[1])
        giorno = x.tz_localize(None).normalize()
        out |= (m >= 0) & (m < 5) & np.asarray((giorno >= pd.Timestamp(da)) & (giorno <= pd.Timestamp(a)))
    return out


def forti(t: np.ndarray) -> np.ndarray:
    return vicino_riunione(t) | ore_fisse(t)


def cambio(serie: dict, valuta: str, t: np.ndarray) -> np.ndarray:
    if valuta == "USD":
        return np.ones(len(t))
    x = C.prezzo(serie[C.PAIA[valuta]], t + 1, 60 * 24 * 5)
    assert np.isfinite(x).all(), valuta
    return x if C.PAIA[valuta].endswith("USD") else 1 / x


def spese_di(op: pd.DataFrame, serie: dict, P: dict, g, doppia=1.0, senza=False) -> pd.DataFrame:
    """Aggiunge a ogni operazione: prima (guadagno senza spese), netto, differenza, scarto, notte, parte del netto al giorno di entrata e dopo."""
    if not len(op):
        return op.assign(prima=[], netto=[], differenza=[], scarto=[], notte=[], netto_dopo=[], d_dopo=[], slittata=[])
    fine17 = C.da_locale(g, 17, C.NY)
    pezzi = []
    for c, x in op.groupby("coppia", sort=False):
        x = x.copy()
        ti, to, pi, po = x["t_in"].to_numpy(np.int64), x["t_out"].to_numpy(np.int64), x["p_in"].to_numpy(float), x["p_out"].to_numpy(float)
        lato, d = x["lato"].to_numpy(), x["d"].to_numpy()
        conv = cambio(serie, c[3:], to) / cambio(serie, c[3:], ti)
        x["prima"] = lato * (po - pi) / pi * conv
        slitta = to >= fine17[d]
        if senza:
            diff, sc = np.zeros(len(x)), np.zeros(len(x))
        else:
            compra = np.where(lato > 0, ti, to)
            quando = pd.to_datetime(compra * 60, unit="s")
            base = spese.differenza(c, quando, forti(compra)) * doppia
            diff = base * np.where(lato > 0, 1.0, po / pi) * conv
            sc = spese.scarto(c) * (np.where(forti(ti), 3, 1) + np.where(forti(to), 3, 1) * po / pi) * conv
        notte, extra = np.zeros(len(x)), np.zeros(len(x))
        d_dopo = d.copy()
        for i in np.nonzero(slitta)[0]:
            ultimo = max(int(np.searchsorted(fine17, to[i], "left")), d[i] + 1)
            notti = g[d[i]:ultimo]
            if not senza:
                notte[i] = spese.notte(c, notti, int(lato[i])).sum()
                if c in ("USDTRY", "EURTRY") and lato[i] > 0:
                    extra[i] = -0.20 / 360 * len(notti)
            d_dopo[i] = min(ultimo, len(g) - 1)
        netto = x["prima"].to_numpy() - diff - sc + notte
        p17 = P[c]["p17"][d]
        primo = np.where(slitta, lato * (p17 - pi) / pi - diff, netto)
        x["differenza"], x["scarto"], x["notte"], x["netto"], x["lira_in_piu"] = diff, sc, notte, netto, extra
        x["netto_dopo"] = netto - primo
        x["d_dopo"], x["slittata"] = d_dopo, slitta
        pezzi.append(x)
    return pd.concat(pezzi).sort_index()


def serie_giorno(op: pd.DataFrame, g, quota=0.5, colonna="netto") -> pd.Series:
    x = np.zeros(len(g))
    if len(op):
        if colonna == "netto":
            np.add.at(x, op["d"].to_numpy(), quota * (op["netto"] - op["netto_dopo"]).to_numpy())
            np.add.at(x, op["d_dopo"].to_numpy(), quota * op["netto_dopo"].to_numpy())
        else:
            np.add.at(x, op["d"].to_numpy(), quota * op[colonna].to_numpy())
    s = pd.Series(x, index=g, name="netto")
    return s[(s.index >= pd.Timestamp("2016-01-01")) & (s.index <= pd.Timestamp("2024-12-31"))]
