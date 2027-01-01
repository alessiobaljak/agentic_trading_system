"""Prova 033: estratti dai prezzi, segnale, conti del gruppo e della coppia sola. Regole e letture in /home/user/agentic_trading_system/forex/ricerca/prova_033/."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

QUI = Path(__file__).parent
TMP = QUI.parent / "dati" / "p033" / "tmp"
NY = "America/New_York"
NOVE = "EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()
ALTRE = "MXN ZAR TRY PLN HUF CZK SGD".split()
CAL = dati.calendario()                                   # 2016-2024
g = pd.bdate_range("2015-07-01", "2015-12-31"); g = g[~((g.month == 12) & (g.day == 25))]
GIORNI = g.append(CAL)                                    # giorni di decisione, con la fine del 2015 per la prima finestra
N0 = len(g)                                               # indice del primo giorno del 2016
FINESTRA, CONTO, QUOTA, TETTO, SCADENZA = 60, 10000.0, 0.5, 4.0, 20
MAI = np.iinfo(np.int64).max


def coppia_di(v: str):
    return (v + "USD", False) if v + "USD" in TUTTE else ("USD" + v, True)


def _ns(x) -> np.ndarray:
    return pd.DatetimeIndex(x).as_unit("ns").asi8


def ore_ny(ore: int, minuti: int) -> np.ndarray:
    return _ns((GIORNI + pd.Timedelta(hours=ore, minutes=minuti)).tz_localize(NY).tz_convert("UTC").tz_localize(None))


def giorno_di_scambio(indice: pd.DatetimeIndex) -> np.ndarray:
    return _ns((indice.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize())


ORA_1205 = ore_ny(12, 5)


def estratti(c: str) -> pd.DataFrame:
    """Per ogni giorno di GIORNI: prezzo del segnale, primo prezzo dalle 12:05 (istante e valore), ultima chiusura entro le 17:00."""
    f = TMP / f"estratti_{c}.parquet"
    if f.exists(): return pd.read_parquet(f)
    d = dati.minuti(c, range(2015, 2025))
    t, o, cl = _ns(d.index), d["o"].to_numpy(), d["c"].to_numpy()
    mezzo, minimo = ore_ny(12, 0), ore_ny(11, 30)
    i = np.searchsorted(t, mezzo) - 1
    sig = np.where((i >= 0) & (t[i] >= minimo), cl[i], np.nan)
    j = np.searchsorted(t, ORA_1205); ok = j < len(t); j = np.minimum(j, len(t) - 1)
    chiusure = pd.Series(cl, index=giorno_di_scambio(d.index)).groupby(level=0).last()
    chiusura = chiusure.reindex(_ns(GIORNI), method="ffill").to_numpy()
    out = pd.DataFrame({"sig": sig, "t_es": np.where(ok, t[j], MAI), "p_es": np.where(ok, o[j], np.nan), "chiusura": chiusura}, index=GIORNI)
    out["entro5"] = out["t_es"].to_numpy() < ore_ny(12, 10)
    out.to_parquet(f); return out


# ---------------------------------------------------------------- spese
def _eventi() -> np.ndarray:
    d = pd.date_range("2015-07-01", "2025-01-10")
    fuso = {"BCE": "Europe/Berlin", "FED": NY, "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
            "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
    pezzi = []

    def aggiungi(giorni, h, m, zona):
        x = (giorni + pd.Timedelta(hours=h, minutes=m)).tz_localize(zona, ambiguous="NaT", nonexistent="NaT").tz_convert("UTC").tz_localize(None)
        pezzi.append(_ns(x.dropna()))
    for h, m in ((8, 30), (10, 0), (14, 0)): aggiungi(d, h, m, NY)
    aggiungi(d[d.year >= 2020], 7, 0, "Europe/London"); aggiungi(d[d.year < 2020], 9, 30, "Europe/London"); aggiungi(d, 12, 0, "Europe/London")
    aggiungi(d[d < "2022-07-01"], 13, 45, "Europe/Berlin"); aggiungi(d[d >= "2022-07-01"], 14, 15, "Europe/Berlin")
    for _, r in pd.read_csv(QUI.parent / "banche_centrali.csv").iterrows():
        h, m = str(r["ora_locale"]).split(":")
        aggiungi(pd.DatetimeIndex([r["data"]]), int(h), int(m), fuso[r["banca"]])
    return np.unique(np.concatenate(pezzi))


EVENTI = _eventi()
_cache_d: dict = {}


def vicino_a_notizia(t_ns: int) -> bool:
    i = np.searchsorted(EVENTI, t_ns)
    return any(0 <= x < len(EVENTI) and abs(EVENTI[x] - t_ns) <= 300e9 for x in (i - 1, i))


def costo_ordine(c: str, t_ns: int, compra: bool, molt: float = 1.0) -> float:
    """Spesa in frazione del valore di un ordine sulla coppia: differenza (solo se si compra la coppia) più scarto, per 3 vicino alle notizie."""
    k = (c, t_ns)
    if k not in _cache_d: _cache_d[k] = float(spese.differenza(c, pd.DatetimeIndex([t_ns]))[0])
    return ((_cache_d[k] * molt if compra else 0.0) + spese.scarto(c)) * (3 if vicino_a_notizia(t_ns) else 1)


def notti(c: str, extra_lire: bool = False):
    """Interessi di ogni notte in frazione del valore, per chi ha comprato e per chi ha venduto la coppia."""
    lunga, corta = spese.notte(c, GIORNI, 1), spese.notte(c, GIORNI, -1)
    if extra_lire and c == "USDTRY":      # chi compra USDTRY è venduto in lire
        lunga = lunga - 0.20 / 360 * np.where(GIORNI.dayofweek == 3, 3, 1)
    return lunga, corta


# ---------------------------------------------------------------- segnale
def punteggi(R: np.ndarray, Y: np.ndarray, nfac: int):
    """R = finestra (60 x n) dei rendimenti delle valute; Y = rendimenti da spiegare (60 x m). Torna s (m) e le coperture (m x n)."""
    if nfac == 1:
        W = np.full((1, R.shape[1]), 1.0 / R.shape[1])
    else:
        dev = R.std(axis=0, ddof=1)
        _, vec = np.linalg.eigh(np.corrcoef(R / dev, rowvar=False))
        W = vec[:, ::-1][:, :nfac].T / dev
    A = np.column_stack([np.ones(len(R)), R @ W.T])
    coef = np.linalg.lstsq(A, Y, rcond=None)[0]
    X = np.cumsum(Y - A @ coef, axis=0)
    x0, x1 = X[:-1], X[1:]
    mx0, mx1 = x0.mean(axis=0), x1.mean(axis=0)
    b = ((x0 - mx0) * (x1 - mx1)).sum(axis=0) / ((x0 - mx0) ** 2).sum(axis=0)
    a = mx1 - b * mx0
    z = x1 - a - b * x0
    s = np.full(Y.shape[1], np.nan)
    ok = (b > 0) & (b < 0.967)
    q = np.sqrt(z.var(axis=0, ddof=1)[ok] / (1 - b[ok] ** 2))
    s[ok] = (X[-1][ok] - a[ok] / (1 - b[ok])) / q
    return s, coef[1:].T @ W


def segnali_gruppo(valute, nfac: int):
    E = [estratti(coppia_di(v)[0]) for v in valute]
    inv = np.array([coppia_di(v)[1] for v in valute])
    P = np.column_stack([e["sig"].to_numpy() for e in E])
    V = np.where(inv, 1 / P, P)
    validi = np.flatnonzero(~np.isnan(V).any(axis=1))
    R = np.diff(np.log(V[validi]), axis=0)          # R[k] finisce nel giorno validi[k+1]
    n = len(valute)
    S = np.full((len(GIORNI), n), np.nan); H = np.zeros((len(GIORNI), n, n)); valido = np.zeros(len(GIORNI), bool)
    for k in range(FINESTRA - 1, len(R)):
        t = validi[k + 1]; w = R[k - FINESTRA + 1:k + 1]
        S[t], H[t] = punteggi(w, w, nfac); valido[t] = True
    return S, H, valido


# ---------------------------------------------------------------- conto del gruppo
def gruppo(valute, nfac=2, soglia=1.25, molt=1.0, extra_lire=False, segnali=None):
    n = len(valute)
    S, H, valido = segnali if segnali is not None else segnali_gruppo(valute, nfac)
    nomi = [coppia_di(v)[0] for v in valute]; inv = np.array([coppia_di(v)[1] for v in valute])
    E = [estratti(c) for c in nomi]
    val = lambda p: np.where(inv, 1 / p, p)
    TES = np.column_stack([e["t_es"].to_numpy() for e in E]); PES = val(np.column_stack([e["p_es"].to_numpy() for e in E]))
    ENTRO = np.column_stack([e["entro5"].to_numpy() for e in E]); CH = val(np.column_stack([e["chiusura"].to_numpy() for e in E]))
    GDS = np.column_stack([giorno_di_scambio(pd.DatetimeIndex(np.where(TES[:, j] < MAI, TES[:, j], 0))) for j in range(n)])
    NL = [notti(c, extra_lire) for c in nomi]
    diff = np.column_stack([(l - c) / 2 for l, c in NL]); marg = np.column_stack([-(l + c) / 2 for l, c in NL])
    verso_coppia = np.where(inv, -1.0, 1.0)
    gid = _ns(GIORNI)

    eq = CONTO; tenute = np.zeros(n); aperte: dict = {}; attesa: list = []; tutte: list = []
    in_attesa = np.full(n, -1)                      # giorno della decisione dell'ordine non ancora eseguito
    righe = []; per_coppia = []; ordini = []
    salti = {"giorni_senza_segnale": 0, "giorni_aperture_saltate": 0, "ordini_in_ritardo": 0, "aperture_saltate_tetto": 0}
    max_lordo = 0.0; max_lordo_apertura = 0.0; max_netta = np.zeros(n + 1)

    def esegui(j, k, t, pnl_j, esec):
        """Esegue la differenza della coppia j al primo prezzo del giorno di decisione k; il guadagno va nel giorno t."""
        v, ts = PES[k, j], TES[k, j]
        contributi = []
        for p in aperte.values():
            if np.isnan(p["entrata"][j]): contributi.append((p, p["u"][j])); p["entrata"][j] = v
        for p in attesa:
            if np.isnan(p["uscita"][j]):
                contributi.append((p, -p["u"][j])); p["uscita"][j] = v
                p["t_uscita"] = max(p["t_uscita"], int(ts))
        du = float(sum(x for _, x in contributi))
        tenute[j] += du
        costo = 0.0
        if abs(du) * v > 1e-7:
            costo = abs(du) * v * costo_ordine(nomi[j], int(ts), bool(du * verso_coppia[j] > 0), molt)
            tot = sum(abs(x) for _, x in contributi)
            for p, x in contributi: p["costo"] += costo * abs(x) / tot
        pnl_j[j] += du * (CH[t, j] - v) - costo
        esec.append((int(ts), j, du, v, costo))
        attesa[:] = [p for p in attesa if np.isnan(p["uscita"]).any()]
        in_attesa[j] = -1
        return costo

    for t in range(N0, len(GIORNI)):
        prima = tenute.copy()
        pnl_j = prima * (CH[t] - CH[t - 1]); esec: list = []; spesa = 0.0
        for j in range(n):                          # ordini rimasti da giorni prima, eseguiti prima di oggi alle 12:05
            k = in_attesa[j]
            if 0 <= k < t and TES[k, j] < ORA_1205[t] and GDS[k, j] <= gid[t]:
                spesa += esegui(j, k, t, pnl_j, esec); salti["ordini_in_ritardo"] += 1
        if not valido[t]:
            salti["giorni_senza_segnale"] += 1
        else:
            s = S[t]; chiuse_oggi = set()
            for i, p in list(aperte.items()):
                torna = not np.isnan(s[i]) and ((p["verso"] > 0 and s[i] > -0.5) or (p["verso"] < 0 and s[i] < 0.75))
                if torna or t - p["t0"] >= SCADENZA:
                    p["motivo"] = "scadenza" if t - p["t0"] >= SCADENZA else "ritorno"; p["t1"] = t
                    attesa.append(p); del aperte[i]; chiuse_oggi.add(i)
            cand = [i for i in range(n) if not np.isnan(s[i]) and abs(s[i]) > soglia and i not in aperte and i not in chiuse_oggi]
            if cand and not ENTRO[t].all():
                salti["giorni_aperture_saltate"] += 1
            elif cand:
                v = PES[t]
                for i in sorted(cand, key=lambda x: -abs(s[x])):
                    verso = 1.0 if s[i] < 0 else -1.0
                    Q = QUOTA * eq
                    dollari = -verso * Q * H[t][i]; dollari[i] += verso * Q
                    u = dollari / v
                    obiettivo = u + sum((p["u"] for p in aperte.values()), np.zeros(n))
                    lordo = float(np.abs(obiettivo * v).sum() / eq)
                    if lordo > TETTO: salti["aperture_saltate_tetto"] += 1; continue
                    max_lordo_apertura = max(max_lordo_apertura, lordo)
                    p = {"i": i, "verso": verso, "Q": Q, "u": u, "t0": t, "t1": None, "entrata": np.full(n, np.nan), "uscita": np.full(n, np.nan),
                         "costo": 0.0, "pagati": 0.0, "incassati": 0.0, "t_entrata": int(TES[t, i]), "t_uscita": 0, "motivo": "aperta"}
                    aperte[i] = p; tutte.append(p)
        # esecuzione di oggi
        obiettivo = sum((p["u"] for p in aperte.values()), np.zeros(n))
        serve = np.abs(obiettivo - tenute) > 1e-12
        for p in attesa: serve |= np.isnan(p["uscita"])
        for p in aperte.values(): serve |= np.isnan(p["entrata"])
        for j in range(n):
            if not serve[j]: continue
            if in_attesa[j] < 0: in_attesa[j] = t
            k = in_attesa[j]
            if GDS[k, j] <= gid[t] and TES[k, j] < MAI:
                spesa += esegui(j, k, t, pnl_j, esec)
        # notte
        gl = list(aperte.values()) + attesa; pagati_j = np.zeros(n); incassati_j = np.zeros(n)
        if gl:
            U = np.array([np.where(np.isnan(p["entrata"]) | ~np.isnan(p["uscita"]), 0.0, p["u"]) for p in gl])
            netto = U.sum(axis=0); lordo_g = np.abs(U).sum(axis=0)
            quanto = netto * verso_coppia * diff[t] * CH[t] - np.abs(netto) * CH[t] * marg[t]
            pagati_j = np.minimum(quanto, 0); incassati_j = np.maximum(quanto, 0)
            parti = np.divide(np.abs(U), lordo_g, out=np.zeros_like(U), where=lordo_g > 0)
            per_pos = U * verso_coppia * diff[t] * CH[t] - parti * (np.abs(netto) * CH[t] * marg[t])
            for p, riga in zip(gl, per_pos):
                x = float(riga.sum()); p["pagati"] += min(x, 0); p["incassati"] += max(x, 0)
            pnl_j = pnl_j + quanto
        pnl = float(pnl_j.sum())
        espos = tenute * CH[t]
        max_lordo = max(max_lordo, float(np.abs(espos).sum() / (eq + pnl)))
        netta = np.append(espos, -espos.sum()) / (eq + pnl)
        max_netta = np.where(np.abs(netta) > np.abs(max_netta), netta, max_netta)
        righe.append((GIORNI[t], pnl / eq, eq, float(pagati_j.sum()) / eq, float(incassati_j.sum()) / eq, spesa / eq))
        per_coppia.append(pnl_j / eq)
        ordini.append((prima, esec, eq))
        eq += pnl

    fine = len(GIORNI) - 1
    ops = []
    for p in tutte:
        uscita = np.where(np.isnan(p["uscita"]), CH[fine], p["uscita"])
        entrata = np.where(np.isnan(p["entrata"]), uscita, p["entrata"])
        lordo = float((p["u"] * (uscita - entrata)).sum())
        chiusa = p["t1"] is not None
        i = p["i"]
        totale = lordo - p["costo"] + p["pagati"] + p["incassati"]
        ops.append({"valuta": valute[i], "coppia": nomi[i], "lato": int(p["verso"] * verso_coppia[i]),
                    "aperta_utc": pd.Timestamp(p["t_entrata"]), "chiusa_utc": pd.Timestamp(p["t_uscita"]) if chiusa and p["t_uscita"] else pd.NaT,
                    "giorni": (p["t1"] if chiusa else fine) - p["t0"], "motivo": p["motivo"],
                    "lordo": lordo / p["Q"], "spese_prezzo": p["costo"] / p["Q"], "notte_pagata": p["pagati"] / p["Q"], "notte_incassata": p["incassati"] / p["Q"],
                    "netto": totale / p["Q"], "netto_dollari": totale})
    r = pd.DataFrame(righe, columns=["giorno", "netto", "conto", "notte_pagata", "notte_incassata", "spese_prezzo"]).set_index("giorno")
    pc = pd.DataFrame(per_coppia, index=r.index, columns=nomi)
    return {"serie": r["netto"], "righe": r, "per_coppia": pc, "ops": pd.DataFrame(ops), "salti": salti, "max_lordo": max_lordo,
            "max_lordo_apertura": max_lordo_apertura, "max_netta": {k: round(float(x), 3) for k, x in zip(valute + ["USD"], max_netta)},
            "fine": eq, "ordini": ordini, "nomi": nomi, "inv": inv, "CH": CH, "posizioni": tutte}


def dentro_il_giorno(res) -> pd.Series:
    """Perdita peggiore dentro ogni giorno, minuto per minuto, contro il conto della sera prima."""
    serie = []
    for j, c in enumerate(res["nomi"]):
        d = dati.minuti(c, range(2016, 2025))["c"]
        serie.append((1 / d if res["inv"][j] else d).rename(j))
    V = pd.concat(serie, axis=1).sort_index().ffill()
    t = _ns(V.index); M = V.to_numpy()
    idx = np.searchsorted(_ns(CAL), giorno_di_scambio(V.index))          # le feste vanno al giorno dopo
    CH = res["CH"]; out = np.zeros(len(CAL))
    inizio = np.searchsorted(idx, np.arange(len(CAL))); fine = np.searchsorted(idx, np.arange(len(CAL)), side="right")
    for k, (prima, esec, eq) in enumerate(res["ordini"]):
        a, b = inizio[k], fine[k]
        if a == b or (not esec and not np.any(prima)): continue
        x = np.nan_to_num(M[a:b] - CH[N0 + k - 1]) @ prima
        for ts, j, du, v, costo in esec:
            x += np.where(t[a:b] >= ts, du * np.nan_to_num(M[a:b, j] - v) - costo, 0.0)
        out[k] = min(0.0, float(x.min()) / eq)
    return pd.Series(out, index=CAL)


# ---------------------------------------------------------------- coppia sola
def sola(c: str, molt: float = 1.0):
    E9 = [estratti(coppia_di(v)[0]) for v in NOVE]; inv = np.array([coppia_di(v)[1] for v in NOVE])
    P = np.column_stack([e["sig"].to_numpy() for e in E9]); V = np.where(inv, 1 / P, P)
    e = estratti(c); sig = e["sig"].to_numpy()
    validi = np.flatnonzero(~np.isnan(V).any(axis=1) & ~np.isnan(sig))
    R = np.diff(np.log(V[validi]), axis=0); y = np.diff(np.log(sig[validi]))[:, None]
    S = np.full(len(GIORNI), np.nan); valido = np.zeros(len(GIORNI), bool)
    for k in range(FINESTRA - 1, len(R)):
        t = validi[k + 1]
        S[t] = punteggi(R[k - FINESTRA + 1:k + 1], y[k - FINESTRA + 1:k + 1], 2)[0][0]; valido[t] = True
    val = c[3:]
    if val == "USD": fx = np.ones(len(GIORNI))
    else:
        cc, i = coppia_di(val); x = estratti(cc)["chiusura"].to_numpy(); fx = 1 / x if i else x
    fx = np.concatenate([[fx[0]], fx[:-1]])                   # cambio del giorno prima
    TES, PES, ENTRO, CH = e["t_es"].to_numpy(), e["p_es"].to_numpy(), e["entro5"].to_numpy(), e["chiusura"].to_numpy()
    GDS = giorno_di_scambio(pd.DatetimeIndex(np.where(TES < MAI, TES, 0))); gid = _ns(GIORNI)
    lunga, corta = notti(c)
    eq = CONTO; pos = None; uscita = None; serie = []; ops = []; saltate = 0
    for t in range(N0, len(GIORNI)):
        u0 = pos["u"] if pos else 0.0
        pnl = u0 * (CH[t] - CH[t - 1]) * fx[t]
        if uscita is not None and TES[uscita] < ORA_1205[t] and GDS[uscita] <= gid[t]:
            pnl += _chiudi(c, pos, uscita, t, TES, PES, CH, fx, molt, ops); pos = None; uscita = None
        if valido[t]:
            s = S[t]
            if pos:
                if uscita is None and ((not np.isnan(s) and ((pos["lato"] > 0 and s > -0.5) or (pos["lato"] < 0 and s < 0.75))) or t - pos["t0"] >= SCADENZA):
                    uscita = t; pos["t1"] = t
            elif not np.isnan(s) and abs(s) > 1.25:
                if not ENTRO[t]: saltate += 1
                else:
                    lato = 1 if s < 0 else -1; v = PES[t]; u = lato * eq / (v * fx[t])
                    costo = abs(u) * v * fx[t] * costo_ordine(c, int(TES[t]), lato > 0, molt)
                    pos = {"u": u, "lato": lato, "t0": t, "t1": None, "Q": eq, "costo": costo, "notte_p": 0.0, "notte_i": 0.0, "lordo": 0.0,
                           "t_entrata": int(TES[t]), "segnato": v}
                    pnl += u * (CH[t] - v) * fx[t] - costo
        if pos and uscita is not None and GDS[uscita] <= gid[t] and TES[uscita] < MAI:
            pnl += _chiudi(c, pos, uscita, t, TES, PES, CH, fx, molt, ops); pos = None; uscita = None
        if pos:
            pos["lordo"] += pos["u"] * (CH[t] - pos["segnato"]) * fx[t]; pos["segnato"] = CH[t]
            q = abs(pos["u"]) * CH[t] * fx[t] * (lunga[t] if pos["u"] > 0 else corta[t])
            pnl += q; pos["notte_p"] += min(q, 0); pos["notte_i"] += max(q, 0)
        serie.append(pnl / eq); eq += pnl
    if pos: ops.append(_riga(c, pos, pd.NaT, pos["t1"] if pos["t1"] is not None else len(GIORNI) - 1, "aperta"))
    return pd.Series(serie, index=CAL), pd.DataFrame(ops), saltate


def _chiudi(c, pos, k, t, TES, PES, CH, fx, molt, ops) -> float:
    """Chiude al primo prezzo dalle 12:05 del giorno k; torna il guadagno da aggiungere al giorno t (oltre alla valutazione già fatta)."""
    v = PES[k]
    costo = abs(pos["u"]) * v * fx[t] * costo_ordine(c, int(TES[k]), pos["u"] < 0, molt)
    pnl = -pos["u"] * (CH[t] - v) * fx[t] - costo
    pos["lordo"] += pos["u"] * (v - pos["segnato"]) * fx[t]; pos["costo"] += costo
    ops.append(_riga(c, pos, pd.Timestamp(int(TES[k])), pos["t1"], "chiusa"))
    return pnl


def _riga(c, p, chiusa, t1, motivo):
    netto = p["lordo"] - p["costo"] + p["notte_p"] + p["notte_i"]
    return {"coppia": c, "lato": p["lato"], "aperta_utc": pd.Timestamp(p["t_entrata"]), "chiusa_utc": chiusa, "giorni": t1 - p["t0"], "motivo": motivo,
            "lordo": p["lordo"] / p["Q"], "spese_prezzo": p["costo"] / p["Q"], "notte_pagata": p["notte_p"] / p["Q"], "notte_incassata": p["notte_i"] / p["Q"],
            "netto": netto / p["Q"], "netto_dollari": netto}
