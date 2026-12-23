"""Prova 156: sconto dei fondi obbligazionari sopra uno SPY intero. Regole: REGOLE.md; letture: AMBIGUITA.md.

    PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_156.prova porta     # solo il conto degli eventi
    ... prova varianti      # le 6 varianti e le misure accanto
    ... prova caso          # rimescolamenti (a pezzi: rilanciare finché dice «finito»)
    ... prova riassunto     # lettura fissata
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_156.scarica import COPPIE, DATI, FONDI, TUTTI

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
TEMP = Path("/tmp/claude-0/s/783908924507/scratchpad/p156")
SEME, ESTRAZIONI = 156, 1000
SEC = 0.0000206
C_FONDO, C_ALTRO = 0.0005, 0.0002
DEBITO, PRESTITO = 0.0675, 0.005
TENUTA, FINESTRA = 20, 60
NF, N = len(FONDI), len(TUTTI)
ISPY = TUTTI.index("SPY")
PAIA = [TUTTI.index(COPPIE[f]) for f in FONDI]
# soglia, verso (+1 sconto, -1 premio), posti, copertura, apertura, uscita specchiata
VAR = {"V1": dict(soglia=0.005, verso=1, posti=5, coperta=True, apertura=False),
       "V2": dict(soglia=0.010, verso=1, posti=5, coperta=True, apertura=False),
       "V3": dict(soglia=0.005, verso=1, posti=10, coperta=False, apertura=False),
       "V4": dict(soglia=0.005, verso=1, posti=5, coperta=True, apertura=True),
       "V5": dict(settimanale=True, posti=4, coperta=True, apertura=False),
       "V6": dict(soglia=0.005, verso=-1, posti=5, coperta=True, apertura=False),
       "V6 lettera": dict(soglia=0.005, verso=-1, posti=5, coperta=True, apertura=False, uscita_lettera=True)}
INIZIO, FINE = "2008-01-02", "2024-12-31"
PERIODI = {"2016-2024": ("2016-01-01", "2024-12-31"), "2009-2015": ("2009-01-01", "2015-12-31")}


# ------------------------------------------------------------------ dati e segnale
def leggi(nome: str) -> pd.DataFrame:
    return vault.taglia(pd.read_csv(DATI / nome, index_col=0, parse_dates=True))


def carica() -> dict:
    cal = pd.DatetimeIndex(leggi("yahoo_SPY.csv").index)
    splits = json.loads((DATI / "splits.json").read_text())
    T = len(cal)
    adj, aperto, grezzo, vol = (np.full((T, N), np.nan) for _ in range(4))
    for i, s in enumerate(TUTTI):
        p = leggi(f"yahoo_{s}.csv").reindex(cal)
        adj[:, i] = p["AdjClose"].ffill().to_numpy()
        aperto[:, i] = (p["Open"] * p["AdjClose"] / p["Close"]).to_numpy()
        aperto[:, i] = np.where(np.isfinite(aperto[:, i]) & (aperto[:, i] > 0), aperto[:, i], adj[:, i])
        f = pd.Series(1.0, cal)
        for g, r in splits[s].items():
            f[cal < pd.Timestamp(g)] *= r
        grezzo[:, i] = (p["Close"].ffill() * f).to_numpy()
        vol[:, i] = p["Volume"].to_numpy()
    d, s_ = np.full((T, NF), np.nan), np.full((T, NF), np.nan)
    for j, f_ in enumerate(FONDI):
        p = leggi(f"yahoo_{f_}.csv")
        n = leggi(f"nav_{f_}.csv")["nav"]
        n = n[~n.index.duplicated()]
        k = pd.Series(1.0, n.index)
        for g, r in splits[f_].items():
            k[n.index < pd.Timestamp(g)] *= r
        nav = (n / k).where(n > 0)
        dd = (p["Close"].reindex(cal) / nav.reindex(cal) - 1)
        v = dd.dropna()
        med = v.rolling(FINESTRA, min_periods=FINESTRA).median().shift(1)
        sc = (v - med).reindex(cal)
        coppia_ok = pd.Series(adj[:, PAIA[j]], cal).notna().cumsum().shift(1) >= FINESTRA
        d[:, j], s_[:, j] = dd.to_numpy(), sc.where(coppia_ok).to_numpy()
    gg = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    chiave = cal.to_period("W-SUN").asi8
    venerdi = [i for i in range(T - 1) if chiave[i] != chiave[i + 1]]
    pre = pd.read_csv(DATI / "prestabili.csv").set_index("simbolo")
    return {"cal": cal, "adj": adj, "aperto": aperto, "grezzo": grezzo, "vol": vol, "d": d, "s": s_, "gg": gg, "venerdi": venerdi,
            "i0": int(cal.searchsorted(pd.Timestamp(INIZIO))), "prestabile": pre["easy_to_borrow"].astype(bool).to_dict(),
            "spy": pd.Series(np.r_[0.0, adj[1:, ISPY] / adj[:-1, ISPY] - 1], cal)}


def eventi(D: dict, v: str, sposta: int = 0) -> list[tuple[int, int, int]]:
    """Lista di (fondo, indice seduta di entrata, indice seduta di uscita). `sposta` = sedute di ritardo in più sull'entrata."""
    p, s, T = VAR[v], D["s"], len(D["cal"])
    out = []
    if p.get("settimanale"):
        ven = D["venerdi"]
        for a, b in zip(ven, ven[1:] + [T - 1]):
            if a < D["i0"]:
                continue
            x = s[a - 1]
            ok = sorted((float(x[j]), FONDI[j], j) for j in range(NF) if np.isfinite(x[j]))
            out += [(j, a, b) for _, _, j in ok[: p["posti"]]]
        return out
    verso, soglia = p["verso"], p["soglia"]
    aperte: dict[int, list] = {}  # fondo -> [entrata, uscita o None]
    fatte = []
    for t in range(D["i0"] - 1, T - 1):
        # la sera di t: uscite decise per la chiusura di t+1
        for j, pos in aperte.items():
            e = pos[0]
            if pos[1] is None:
                v_ = s[t, j] * verso
                if p.get("uscita_lettera"):
                    esce = t >= e and s[t, j] >= 0
                else:
                    esce = t >= e - 0 and np.isfinite(v_) and v_ >= 0
                if esce or t + 1 >= e + TENUTA:
                    pos[1] = t + 1
        occupati = sum(1 for pos in aperte.values() if pos[1] is None or p["apertura"] or pos[1] > t + 1)
        cand = sorted((float(s[t, j] * verso), FONDI[j], j) for j in range(NF)
                      if j not in aperte and np.isfinite(s[t, j]) and s[t, j] * verso <= -soglia + 1e-12)
        nuovi = cand[: max(0, p["posti"] - occupati)]
        for j in [k for k, pos in aperte.items() if pos[1] == t + 1]:
            fatte.append((j, aperte[j][0], aperte[j][1])); del aperte[j]
        for _, _, j in nuovi:
            if t + 1 + sposta <= T - 1:
                aperte[j] = [t + 1 + sposta, None]
    fatte += [(j, pos[0], T - 1) for j, pos in aperte.items()]
    return sorted(fatte, key=lambda x: (x[1], x[0]))


# ------------------------------------------------------------------ conto
def simula(D: dict, ev: list, coperta=True, apertura=False, dal: int | None = None, c_fondo=C_FONDO, prestito=PRESTITO,
           senza_costi=False, compensa=False, intere: float | None = None, regolamento=1) -> pd.DataFrame:
    cal, adj, gg, grezzo = D["cal"], D["adj"], D["gg"], D["grezzo"]
    T = len(cal)
    i0 = D["i0"] if dal is None else dal
    adj0 = np.nan_to_num(adj)
    entra, esce = {}, {}
    for k, (j, e, x) in enumerate(ev):
        entra.setdefault(e, []).append(k)
        esce.setdefault(x, []).append(k)
    costo = np.full(N, C_ALTRO)
    costo[:NF] = c_fondo
    quote = np.zeros(N)
    aperti: dict[int, tuple] = {}
    valore = 1.0
    quote[ISPY] = valore / adj0[i0 - 1, ISPY]
    saldi = [0.0, 0.0]  # debito secondo la data dello scambio, alla chiusura di t-2 e t-1
    righe = []

    def spese(delta_dollari):
        if senza_costi:
            return 0.0
        return float((np.abs(delta_dollari) * costo).sum() + (-np.minimum(delta_dollari, 0.0)).sum() * SEC)

    def apri(k, prezzo, base):
        j = ev[k][0]
        imp = 0.10 * base
        u = np.zeros(N)
        u[j] = imp / prezzo[j]
        if coperta:
            p = PAIA[j]
            corto = imp
            if intere is not None:
                t = ev[k][1]
                pg = grezzo[t, p]
                corto = np.floor(imp * intere / pg) * pg / intere
            u[p] = -corto / prezzo[p]
        return u

    for t in range(i0, T):
        prima = quote * adj0[t - 1]
        lunghi = float(prima[prima > 0].sum())
        corti = float(-prima[prima < 0].sum())
        base_debito = saldi[0] if regolamento else saldi[1]
        deb = 0.0 if senza_costi else base_debito * DEBITO / 360 * gg[t]
        pre = 0.0 if senza_costi else corti * prestito / 360 * gg[t]
        utile = float((quote * (adj0[t] - adj0[t - 1])).sum())
        c = 0.0
        nuovi = entra.get(t, [])
        if apertura and nuovi:
            ap = D["aperto"][t]
            for k in nuovi:
                u = apri(k, ap, valore)
                aperti[k] = u
                quote = quote + u
                c += spese(np.nan_to_num(u * ap))
                utile += float(np.nansum(u * (adj0[t] - ap)))
        v1 = valore + utile - deb - pre - c
        pos = quote * adj0[t]
        fuori = esce.get(t, [])
        if fuori or nuovi:
            vecchie = quote.copy()
            for k in fuori:
                if k in aperti:
                    quote = quote - aperti.pop(k)
            if not apertura:
                for k in nuovi:
                    u = apri(k, adj0[t], v1)
                    aperti[k] = u
                    quote = quote + u
            quote[np.abs(quote) * adj0[t] < 1e-12] = 0.0
            quote[ISPY] = v1 / adj0[t, ISPY]
            cc = spese((quote - vecchie) * adj0[t])
            c += cc
            v1 -= cc
            pos = quote * adj0[t]
        L = float(pos[pos > 0].sum())
        S = float(-pos[pos < 0].sum())
        debito = max(0.0, L - v1 - (S if compensa else 0.0))
        saldi = [saldi[1], debito]
        righe.append((v1 / valore - 1, c / valore, deb / valore, pre / valore, (L + S) / v1, len(aperti)))
        valore = v1
    return pd.DataFrame(righe, index=cal[i0:], columns=["netto", "costi", "debito", "prestito", "esposto", "aperte"])


def gira(D, v, ev=None, **kw):
    p = VAR[v]
    ev = eventi(D, v) if ev is None else ev
    return simula(D, ev, coperta=p["coperta"], apertura=p["apertura"], **kw)


# ------------------------------------------------------------------ misure
def composto(x) -> float:
    x = np.asarray(x)
    return float(np.prod(1 + x) ** (252 / len(x)) - 1)


def discesa(x) -> float:
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def senza_marzo_aprile(x: pd.Series) -> pd.Series:
    return x[~((x.index.year == 2020) & x.index.month.isin([3, 4]))]


def breve(D, x: pd.Series) -> dict:
    spy = D["spy"].reindex(x.index)
    out = {"annuo_conto": composto(x), "annuo_spy": composto(spy), "discesa_conto": discesa(x), "discesa_spy": discesa(spy)}
    out["parte_aggiunta"] = out["annuo_conto"] - out["annuo_spy"]
    out["aggiunta_senza_mar_apr_2020"] = composto(senza_marzo_aprile(x)) - composto(senza_marzo_aprile(spy))
    out["criterio"] = bool(out["annuo_conto"] > out["annuo_spy"] and out["discesa_conto"] >= out["discesa_spy"] - 1e-9)
    return out


def misura(D, d: pd.DataFrame) -> dict:
    x = d["netto"]
    spy = D["spy"].reindex(x.index)
    cont = contanti_giornalieri(x.index)
    r = E.esame(x, confronto=spy, contanti=cont)
    iv, an = r["in_vigore"], len(x) / 252
    out = {**breve(D, x), "giorni": len(x), "sharpe_oltre_contanti": r["misure"]["sharpe"],
           "sharpe_spy": r["confronto_spy"]["misure"]["sharpe"], "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"],
           "probabilita_non_fortuna": iv["probabilita"], "prob_battere_spy": r["confronto_spy"]["probabilita_di_battere_lo_spy"],
           "anni_non_positivi": ",".join(map(str, r["esame"]["anni_non_positivi"])),
           "passa_esame": bool(r["esame"]["passa_esame_e_confronto"]), "motivi": "; ".join(r["esame"]["motivi"]),
           "costi_annui": float(d["costi"].sum() / an), "debito_annuo": float(d["debito"].sum() / an),
           "prestito_annuo": float(d["prestito"].sum() / an), "esposto_massimo": float(d["esposto"].max()),
           "giorni_oltre_200": int((d["esposto"] > 2.0 + 1e-9).sum()), "giorni_con_posizioni": int((d["aperte"] > 0).sum()),
           "per_anno": {int(a): float((1 + z).prod() - 1) for a, z in x.groupby(x.index.year)},
           "per_anno_aggiunta": {int(a): float((1 + z).prod() - (1 + spy.reindex(z.index)).prod()) for a, z in x.groupby(x.index.year)}}
    return out


COLONNE = ["ora_utc", "prova", "variante", "periodo", "giro", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme",
           "giorni", "eventi", "annuo_conto", "annuo_spy", "parte_aggiunta", "aggiunta_senza_mar_apr_2020", "discesa_conto",
           "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "prob_battere_spy", "costi_annui", "debito_annuo", "prestito_annuo",
           "anni_non_positivi", "esito", "note"]


def registra(v: str, periodo: str, giro: str, valori: dict, esito: str, note: str = "", par_extra: dict | None = None, seme="nessuno"):
    par = {**VAR.get(v, {}), "c_fondo": C_FONDO, "c_coppia_spy": C_ALTRO, "debito": DEBITO, "prestito": PRESTITO, "sec": SEC,
           **(par_extra or {})}
    riga = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 156, "variante": v, "periodo": periodo,
            "giro": giro, "parametri": json.dumps(par), "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10],
            "scala_di_tempo": "giorni di borsa", "commit": "regole 74de0c5; codice non ancora salvato", "seme": seme,
            "esito": esito, "note": note}
    for k in COLONNE:
        if k not in riga and k in valori:
            riga[k] = round(valori[k], 5) if isinstance(valori[k], float) else valori[k]
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def nel_periodo(D, ev, per):
    a, b = (pd.Timestamp(x) for x in PERIODI[per])
    return [x for x in ev if a <= D["cal"][x[1]] <= b]


# ------------------------------------------------------------------ passi
def porta(D):
    ev = nel_periodo(D, eventi(D, "V1"), "2016-2024")
    anni = pd.Series([D["cal"][e].year for _, e, _ in ev]).value_counts().sort_index()
    fuori = int(len(ev) - anni.get(2020, 0))
    out = {"eventi_V1_2016_2024": len(ev), "fuori_dal_2020": fuori, "passa": bool(len(ev) >= 100 and fuori >= 40),
           "per_anno": {int(k): int(v) for k, v in anni.items()},
           "per_fondo": {FONDI[j]: int(n) for j, n in pd.Series([x[0] for x in ev]).value_counts().items()},
           "entrate_in_giorni_senza_scambi": int(sum(D["vol"][e, j] == 0 for j, e, _ in ev)),
           "tenuta_media_sedute": float(np.mean([x - e for _, e, x in ev]))}
    (RIS / "porta.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "per_fondo"}))


def varianti(D, giro="1"):
    ris, serie = {}, {}
    for v in VAR:
        try:
            ev = eventi(D, v)
            d = gira(D, v, ev)
            vault.controlla_serie(d)
            for per, (a, b) in PERIODI.items():
                m = misura(D, d.loc[a:b])
                m["eventi"] = len(nel_periodo(D, ev, per))
                ris[f"{v} {per}"] = m
                serie[f"{v} {per}"] = d.loc[a:b, "netto"]
                esito = ("passa criterio" if m["criterio"] else "non passa criterio") + (
                    ", passa esame" if m["passa_esame"] else ", non passa esame")
                registra(v, per, giro, m, esito, m["motivi"])
        except Exception as ex:
            registra(v, "tutti", giro, {}, "errore", repr(ex)[:300])
            traceback.print_exc()
            raise
    tab = pd.DataFrame({k.split()[0] if "lettera" not in k else "V6 lettera": s for k, s in serie.items() if k.endswith("2016-2024")})
    vault.controlla_serie(tab)
    tab.round(7).to_csv(RIS / "serie_2016_2024.csv")
    (RIS / "riassunto.json").write_text(json.dumps(ris, indent=1, default=float))
    for k, m in ris.items():
        print(f"{k:22s} ev {m['eventi']:4d} conto {m['annuo_conto']:+.4f} spy {m['annuo_spy']:+.4f} +{m['parte_aggiunta']:+.4f} "
              f"noMA {m['aggiunta_senza_mar_apr_2020']:+.4f} dd {m['discesa_conto']:.3f}/{m['discesa_spy']:.3f} p {m['prob_battere_spy']:.2f} "
              f"crit {int(m['criterio'])} esame {int(m['passa_esame'])}")


def accanto(D, giro="1"):
    out = {}
    base = eventi(D, "V1")
    a, b = PERIODI["2016-2024"]
    casi = {"costo fondo 0,02%": dict(c_fondo=0.0002), "costo fondo 0,10%": dict(c_fondo=0.0010), "prestito 3%": dict(prestito=0.03),
            "senza costi ne' debito ne' prestito": dict(senza_costi=True), "debito compensato dal ricavato": dict(compensa=True),
            "scoperto a quote intere 10.000$": dict(intere=10000.0), "debito dalla data di scambio": dict(regolamento=0)}
    for v in VAR:
        ev = base if v == "V1" else eventi(D, v)
        for nome, kw in casi.items():
            x = gira(D, v, ev, **kw).loc[a:b, "netto"]
            m = breve(D, x)
            out[f"{v} | {nome}"] = m
            registra(v, "2016-2024", f"{giro} accanto: {nome}", {**m, "giorni": len(x)}, "sola informazione", par_extra=kw)
    # un giorno di ritardo in più (trappola 45), V1
    x = gira(D, "V1", eventi(D, "V1", sposta=1)).loc[a:b, "netto"]
    out["V1 | entrata un giorno dopo"] = m = breve(D, x)
    registra("V1", "2016-2024", f"{giro} accanto: entrata un giorno dopo", m, "sola informazione")
    # parte aggiunta per gruppo di fondi: solo gli eventi di V1 del gruppo (stessa scelta dei posti), lo SPY resta
    gruppi = {"societarie e alto rendimento": "JNK SJNK SPIB SPSB SPLB SPAB SPMB SRLN FLRN", "titoli di Stato e inflazione": "SPTL SPTI TIPX SPIP",
              "estere": "BWX BWZ IBND EBND WIP", "comuni": "TFI SHM HYMB", "convertibili e privilegiate": "CWB PSK"}
    solo_spy = gira(D, "V1", []).loc[a:b, "netto"]
    for nome, lista in gruppi.items():
        ev = [e for e in base if FONDI[e[0]] in lista.split()]
        x = gira(D, "V1", ev).loc[a:b, "netto"]
        out[f"gruppo {nome}"] = {"eventi": len(nel_periodo(D, ev, "2016-2024")), "annuo_meno_solo_spy": composto(x) - composto(solo_spy),
                                "senza_mar_apr": composto(senza_marzo_aprile(x)) - composto(senza_marzo_aprile(solo_spy))}
    out["solo SPY nel motore"] = breve(D, solo_spy)
    # media per evento, lorda, coperta
    righe = []
    for j, e, xx in nel_periodo(D, base, "2016-2024"):
        p = PAIA[j]
        rf, rp = D["adj"][xx, j] / D["adj"][e, j] - 1, D["adj"][xx, p] / D["adj"][e, p] - 1
        righe.append((FONDI[j], str(D["cal"][e].date()), str(D["cal"][xx].date()), xx - e, D["s"][e - 1, j], D["d"][e - 1, j], rf, rp, rf - rp))
    ev = pd.DataFrame(righe, columns=["fondo", "entrata", "uscita", "sedute", "s_segnale", "d_segnale", "rend_fondo", "rend_coppia", "differenza"])
    ev.round(6).to_csv(RIS / "eventi_V1.csv", index=False)
    anno = ev["entrata"].str[:4]
    out["per evento"] = {"tutti": [len(ev), float(ev["differenza"].mean()), float(ev["differenza"].median()), float((ev["differenza"] > 0).mean())],
                         "per_anno": {a_: [int(len(g)), float(g.mean())] for a_, g in ev.groupby(anno)["differenza"]},
                         "senza mar-apr 2020": [int((~ev["entrata"].str[:7].isin(["2020-03", "2020-04"])).sum()),
                                                float(ev.loc[~ev["entrata"].str[:7].isin(["2020-03", "2020-04"]), "differenza"].mean())]}
    (RIS / "accanto.json").write_text(json.dumps(out, indent=1, default=float))
    print("accanto fatto")


def mescola(D, ev_v1, ev_v6, rng):
    """Sposta in cerchio, fondo per fondo, le date di entrata dentro le sedute ammesse 2016-2024."""
    i16 = int(D["cal"].searchsorted(pd.Timestamp("2016-01-01")))
    T = len(D["cal"])
    primo = [max(i16, int(np.argmax(np.isfinite(D["s"][:, j]))) + 1) for j in range(NF)]
    off = [int(rng.integers(0, T - primo[j])) for j in range(NF)]

    def sposta(ev):
        out = []
        for j, e, x in ev:
            if e < i16:
                continue
            e2 = primo[j] + (e - primo[j] + off[j]) % (T - primo[j])
            out.append((j, e2, min(e2 + (x - e), T - 1)))
        return out

    return sposta(ev_v1), sposta(ev_v6), i16


def caso(D):
    TEMP.mkdir(parents=True, exist_ok=True)
    ev1, ev6 = eventi(D, "V1"), eventi(D, "V6")
    f = TEMP / "caso.csv"
    fatte = len(pd.read_csv(f)) if f.exists() else 0
    inizio = time.time()
    righe = []
    for k in range(fatte, ESTRAZIONI):
        if time.time() - inizio > 45:
            break
        rng = np.random.default_rng([SEME, k])
        a1, a6, i16 = mescola(D, ev1, ev6, rng)
        d1, d6 = simula(D, a1, dal=i16), simula(D, a6, dal=i16)
        m, m6 = breve(D, d1["netto"]), breve(D, d6["netto"])
        righe.append({"estrazione": k, "eventi_V1": len(a1), "parte_aggiunta": m["parte_aggiunta"], "senza_mar_apr": m["aggiunta_senza_mar_apr_2020"],
                      "criterio": int(m["criterio"]), "discesa": m["discesa_conto"], "v6_aggiunta": m6["parte_aggiunta"],
                      "massimo_aperte": int(d1["aperte"].max())})
    if righe:
        pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    print("fatte", fatte + len(righe), "finito" if fatte + len(righe) >= ESTRAZIONI else "rilanciare")


def riassunto(D, giro="1"):
    ris = json.loads((RIS / "riassunto.json").read_text())
    ss = pd.read_csv(TEMP / "caso.csv")
    assert len(ss) == ESTRAZIONI and ss["estrazione"].is_unique
    ss.round(6).to_csv(RIS / "sorteggi.csv", index=False)
    v1, v6 = ris["V1 2016-2024"], ris["V6 2016-2024"]
    # la V1 vera rifatta partendo dal 2016 senza posizioni, come i rimescolamenti
    i16 = int(D["cal"].searchsorted(pd.Timestamp("2016-01-01")))
    vera = breve(D, simula(D, [e for e in eventi(D, "V1") if e[1] >= i16], dal=i16)["netto"])
    q95 = float(ss["parte_aggiunta"].quantile(0.95))
    intera = (ss["criterio"] == 1) & (ss["senza_mar_apr"] > 0) & (ss["v6_aggiunta"] <= 0)
    lettura = {"V1_passa_criterio": v1["criterio"], "aggiunta_positiva": v1["parte_aggiunta"] > 0,
               "aggiunta_positiva_senza_mar_apr_2020": v1["aggiunta_senza_mar_apr_2020"] > 0,
               "sopra_95_percentile": bool(vera["parte_aggiunta"] > q95), "V6_non_guadagna": v6["parte_aggiunta"] <= 0}
    out = {"lettura": lettura, "interessante": bool(all(lettura.values())),
           "caso": {"vera_dal_2016": vera["parte_aggiunta"], "mediana": float(ss["parte_aggiunta"].median()),
                    "q05": float(ss["parte_aggiunta"].quantile(0.05)), "q95": q95,
                    "quota_sotto_il_vero": float((ss["parte_aggiunta"] < vera["parte_aggiunta"]).mean()),
                    "quota_criterio": float(ss["criterio"].mean()), "quota_v6_non_guadagna": float((ss["v6_aggiunta"] <= 0).mean()),
                    "quota_lettura_intera": float((intera & (ss["parte_aggiunta"] > q95)).mean()),
                    "quota_lettura_senza_percentile": float(intera.mean()),
                    "massimo_aperte_mediano": float(ss["massimo_aperte"].median())}}
    (RIS / "lettura.json").write_text(json.dumps(out, indent=1, default=float))
    registra("V1", "2016-2024", f"{giro} rimescolamenti (1000, V1 e V6)", vera,
             "interessante" if out["interessante"] else "non interessante", json.dumps(out["caso"]), seme=SEME)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    D = carica()
    passo = sys.argv[1]
    if passo == "porta":
        porta(D)
    else:
        assert json.loads((RIS / "porta.json").read_text())["passa"], "porta non superata"
        {"varianti": varianti, "accanto": accanto, "caso": caso, "riassunto": riassunto}[passo](D)
