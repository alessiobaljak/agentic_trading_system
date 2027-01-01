"""Prova 040: operazioni candidate, coppia per coppia (regole in REGOLE.md, letture in AMBIGUITA.md).

python3 -m forex.ricerca.prova_040.motore K     K = moltiplicatore della differenza (1 o 2). Scrive in dati/p040/tmp/ (con i prezzi: mai nel repository)."""
from __future__ import annotations
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

QUI = Path(__file__).parent
TMP = QUI.parent / "dati" / "p040" / "tmp"
NY, LON, FRA = "America/New_York", "Europe/London", "Europe/Berlin"
FUSI = {"BCE": FRA, "BOE": LON, "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo", "RBA": "Australia/Sydney",
        "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
VERSIONI = {"A": (True, False), "B": (False, False), "C": (True, True)}      # (condizione di ieri, protezione spostata)
MIN = np.timedelta64(1, "m")


def eventi() -> np.ndarray:
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    t = [pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(FUSI[r.banca]).tz_convert("UTC").tz_localize(None) for r in b.itertuples()]
    return np.sort(np.array(t, dtype="datetime64[ns]"))


def notizie(idx: pd.DatetimeIndex) -> np.ndarray:
    u = idx.tz_localize("UTC")
    ny, lo, fr = u.tz_convert(NY), u.tz_convert(LON), u.tz_convert(FRA)
    m_ny, m_lo, m_fr = (np.asarray(x.hour) * 60 + np.asarray(x.minute) for x in (ny, lo, fr))
    vicino = lambda m, h: np.abs(m - h) <= 5
    n = vicino(m_ny, 510) | vicino(m_ny, 600) | vicino(m_ny, 840) | vicino(m_lo, 720)
    n |= np.where(np.asarray(lo.year) >= 2020, vicino(m_lo, 420), vicino(m_lo, 570))
    n |= np.where(np.asarray(idx < pd.Timestamp("2022-07-01")), vicino(m_fr, 825), vicino(m_fr, 855))
    t = idx.values.astype("datetime64[ns]")
    for e in eventi():
        n[np.searchsorted(t, e - 5 * MIN, "left"):np.searchsorted(t, e + 5 * MIN, "right")] = True
    return n


def carica(coppia: str, k: float):
    d = dati.minuti(coppia, range(2014, 2025))
    idx = d.index
    u = idx.tz_localize("UTC"); ny, lo = u.tz_convert(NY), u.tz_convert(LON)
    m = {"t": idx.values.astype("datetime64[ns]"), "o": d["o"].to_numpy(), "h": d["h"].to_numpy(), "l": d["l"].to_numpy(), "c": d["c"].to_numpy()}
    m["finestra"] = (np.asarray(lo.hour) >= 8) & (np.asarray(ny.hour) < 12)
    m["giorno"] = (ny.tz_localize(None) + pd.Timedelta(hours=7)).normalize().values.astype("datetime64[D]")
    molt = np.where(notizie(idx), 3.0, 1.0)
    base = spese.differenza(coppia, idx) * k
    m["d0"], m["d"], m["s"] = base, base * molt, spese.scarto(coppia) * molt
    return m


def primo(cond: np.ndarray) -> int:
    i = int(np.argmax(cond)) if len(cond) else 0
    return i if len(cond) and cond[i] else -1


def giornate(m) -> pd.DataFrame:
    g = m["giorno"]
    a = np.flatnonzero(np.r_[True, g[1:] != g[:-1]]); b = np.r_[a[1:], len(g)]
    t = pd.DataFrame({"a": a, "b": b, "data": pd.DatetimeIndex(g[a]),
                      "O": m["o"][a], "C": m["c"][b - 1], "H": np.maximum.reduceat(m["h"], a), "L": np.minimum.reduceat(m["l"], a)})
    t = t[(t["b"] - t["a"] >= 60) & (t["data"].dt.dayofweek < 5)].reset_index(drop=True)
    t["A20"] = (t["H"] - t["L"]).rolling(20).mean().shift(1)
    for c in ("O", "H", "L", "C"):
        t["i" + c] = t[c].shift(1)
    return t


def operazione(m, a, b, x, lato, livello, p, mobile):
    """Il primo segnale di un lato in una giornata: None se non c'è. a, b = la giornata; x = primo minuto dalle 15:55 di New York."""
    o, h, l, c = (m[k][a:b] for k in "ohlc")
    rotto = np.minimum.accumulate(l) <= livello - p if lato > 0 else np.maximum.accumulate(h) >= livello + p
    oltre = c < livello if lato > 0 else c > livello
    tocca = h >= livello if lato > 0 else l <= livello
    cand = np.r_[False, rotto[:-1] & oltre[:-1]] & m["finestra"][a:b] & tocca
    rel = primo(cand)
    if rel < 0:
        return None
    i = a + rel
    d, d0, s = m["d"], m["d0"], m["s"]
    x = min(x, len(m["t"]) - 1)
    oo, hh, ll = m["o"][i:x + 1], m["h"][i:x + 1], m["l"][i:x + 1]
    if lato > 0:
        grezzo_in = max(livello, m["o"][i])
        ask_in = grezzo_in * (1 + d[i])
        entrata = ask_in * (1 + s[i])
        S = m["l"][a:i].min()
    else:
        grezzo_in = min(livello, m["o"][i])
        entrata = grezzo_in * (1 - s[i])
        S = m["h"][a:i].max() * (1 + d0[i])
    askh = hh * (1 + d[i:x + 1])
    tocco_S = ll <= S if lato > 0 else askh >= S
    j, stop, tipo = primo(tocco_S), S, "protezione"
    if mobile:
        dist = abs(entrata - S)
        fav = hh >= entrata + dist if lato > 0 else ll * (1 + d[i:x + 1]) <= entrata - dist
        kk = primo(fav)
        if kk >= 0 and (j < 0 or j > kk):
            dopo = (ll[kk + 1:] <= entrata) if lato > 0 else (askh[kk + 1:] >= entrata)
            jj = primo(dopo)
            j, stop, tipo = (kk + 1 + jj if jj >= 0 else -1), entrata, "pari"
    if j >= 0:
        u = i + j
        if lato > 0:
            fuori = stop if j == 0 else min(stop, m["o"][u])
        else:
            fuori = stop if j == 0 else max(stop, m["o"][u] * (1 + d[u]))
    else:
        u, tipo = x, "tempo"
        fuori = m["o"][u] if lato > 0 else m["o"][u] * (1 + d[u])
    uscita = fuori * (1 - lato * s[u])
    bid_fuori = fuori if lato > 0 else fuori / (1 + d[u])
    lordo = lato * (bid_fuori / grezzo_in - 1)
    senza_scarto = lato * (fuori / (ask_in if lato > 0 else grezzo_in) - 1)
    netto_prezzo = lato * (uscita / entrata - 1)
    return {"i": i, "u": u, "lato": lato, "livello": livello, "S": S, "entrata": entrata, "uscita": uscita, "tipo": tipo, "lordo": lordo,
            "c_differenza": senza_scarto - lordo, "c_scarto": netto_prezzo - senza_scarto, "netto_prezzo": netto_prezzo}


def coppia_intera(arg):
    coppia, k = arg
    m = carica(coppia, k)
    t = giornate(m)
    usa = t[((t["data"] >= "2016-01-01") | (t["data"] == "2015-01-15")) & t["A20"].notna()]
    usc = (pd.DatetimeIndex(usa["data"]) + pd.Timedelta("15:55:00")).tz_localize(NY).tz_convert("UTC").tz_localize(None)
    xs = np.searchsorted(m["t"], usc.values.astype("datetime64[ns]"), "left")
    righe, conta = [], {"coppia": coppia, "giornate": len(usa), "senza_finestra": 0, "piatte": 0}
    for r, x, t_usc in zip(usa.itertuples(), xs, usc.values.astype("datetime64[ns]")):
        if r.iH == r.iL:
            conta["piatte"] += 1
            continue
        if not m["finestra"][r.a:r.b].any():
            conta["senza_finestra"] += 1
            continue
        p = 0.10 * r.A20
        pos_o, pos_c = (r.iO - r.iL) / (r.iH - r.iL), (r.iC - r.iL) / (r.iH - r.iL)
        compra, vende = pos_o >= 0.80 and pos_c <= 0.20, pos_o <= 0.20 and pos_c >= 0.80
        for v, (cond, mobile) in VERSIONI.items():
            cand = []
            for lato, ok, liv in ((1, compra, r.iL), (-1, vende, r.iH)):
                if ok or not cond:
                    z = operazione(m, r.a, r.b, x, lato, liv, p, mobile)
                    if z:
                        cand.append(z)
            if not cand:
                continue
            z = min(cand, key=lambda q: q["i"])
            i, u = z.pop("i"), z.pop("u")
            giorno_u = m["giorno"][u]
            notte = 0.0
            if giorno_u > r.data.to_datetime64():
                notti = pd.date_range(r.data, pd.Timestamp(giorno_u) - pd.Timedelta(days=1))
                notte = float(spese.notte(coppia, notti, z["lato"]).sum())
            righe.append({"coppia": coppia, "versione": v, "giorno": r.data, "t_entrata": m["t"][i], "t_uscita": m["t"][u], **z,
                          "interessi": notte, "netto": z["netto_prezzo"] + notte, "uscita_tardi": bool(m["t"][u] - t_usc > 5 * MIN) and z["tipo"] == "tempo",
                          "A20": r.A20, "iO": r.iO, "iH": r.iH, "iL": r.iL, "iC": r.iC})
    return pd.DataFrame(righe), conta


if __name__ == "__main__":
    k = float(sys.argv[1])
    TMP.mkdir(parents=True, exist_ok=True)
    with Pool(2) as pool:
        esiti = pool.map(coppia_intera, [(c, k) for c in TUTTE], chunksize=1)
    pd.concat([e[0] for e in esiti]).to_parquet(TMP / f"candidate_k{k:g}.parquet")
    pd.DataFrame([e[1] for e in esiti]).to_csv(TMP / f"conta_k{k:g}.csv", index=False)
    print("fatto", k)
