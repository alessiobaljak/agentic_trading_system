"""Prova 312 (idea 344): ordine in attesa dove scatta la liquidazione dei compratori a leva appena entrati.

Regole: ``research/programma7/TRECENTODODICESIMA.md`` (compresa la sezione «Chiuso prima del calcolo», 13 punti). Solo 2022-2024
(periodo di sviluppo). I dati si leggono da dentro questo codice: pannello da ``research.src.vault``, candele orarie con un caricatore
della prova (stesse fonti di ``esecuzione.ore_di`` piu' ``p312ore`` e il volume, tagliato al rilancio: punto 1), interesse aperto a
5 minuti in ``research/data/p312oi``.

Uso: python3 -m research.programma7.trecentododicesima [scarico|calcola]     (senza argomenti: calcola)
"""
from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import sys
import warnings
import zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma5.strumenti.scarico import BASE, _prendi
from research.programma6 import asticella as ast
from research.programma6 import dati as d6
from research.programma6 import seconda as sc
from research.programma6 import terza as te
from research.programma6.motore import MAKER, TAKER
from research.src import prove, vault
from research.src.dati import leggi_checksum

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_trecentododicesima"
OI = RADICE / "research" / "data" / "p312oi"
ORE = RADICE / "research" / "data" / "p312ore"
P6H = RADICE / "research" / "data" / "p6h"
ID = "trecentododicesima"
SEME = 312                                              # nessun sorteggio: il conto e' deterministico
STABILI = {"USDCUSDT", "BUSDUSDT", "TUSDUSDT", "FDUSDUSDT", "USDPUSDT", "DAIUSDT", "EURUSDT", "GBPUSDT"}
FUORI = STABILI | {"BTCDOMUSDT", "DEFIUSDT"}
A = sc.giorno(2022, 1, 1)
B = vault.GIORNO_FINE
H0 = sc.giorno(2021, 11, 1) * 24
NH = (B + 1) * 24 - H0
LUNEDI = np.arange(sc.giorno(2022, 1, 3), sc.giorno(2024, 12, 23) + 1, 7)
ANNI = (2022, 2023, 2024)
VARIANTI = {"A": 0.10, "B": 0.05}
QUOTA, TETTO, DURATA, TENUTA, STOP = 0.05, 20, 72, 24, 0.10
COLONNE = ["open", "high", "low", "close", "volume"]
Op, Hi, Lo, Cl, Vo = range(5)


def anno(g: int) -> int:
    return pd.Timestamp(int(g) * 86400, unit="s").year


# ---------------------------------------------------------------------------
# universo e dati
# ---------------------------------------------------------------------------
def universo(pan: dict) -> np.ndarray:
    V, C, t0, sym = pan["quote_volume"], pan["close"], pan["t0"], pan["simboli"]
    escl = np.array([s.split(sc.SUFFISSO_VECCHIO)[0] in FUORI for s in sym])
    U = np.zeros((C.shape[0], len(sym)), bool)
    for i in range(A - t0, B - t0 + 1):
        m = np.nanmean(V[i - 30:i], axis=0)                        # 30 giorni fino a ieri (punto 3: quelli che ci sono)
        m[escl | ~np.isfinite(C[i - 1])] = np.nan
        c = np.flatnonzero(np.isfinite(m) & (m > 0))
        U[i, c[np.argsort(-m[c], kind="stable")][:100]] = True
    return U


def scarica(pan: dict, U: np.ndarray) -> None:
    """Scarica cio' che manca: interesse aperto (giorno-2 .. giorno+3 di ogni giorno d'universo) e le candele orarie mensili delle
    monete senza nessuna candela nelle fonti ufficiali. Tutto fino al 31 dicembre 2024, con il CHECKSUM."""
    servono = {}
    for i in range(A - pan["t0"], B - pan["t0"] + 1):
        for j in np.flatnonzero(U[i]):
            base, dal, al = sc.simbolo_base(pan["simboli"][j], pan.get("rilanci"))
            for g in range(i + pan["t0"] - 2, min(i + pan["t0"] + 4, B + 1)):
                if (dal is None or g >= dal) and (al is None or g < al):
                    servono.setdefault(base, set()).add(g)

    def verificato(chiave):
        raw = _prendi(BASE + chiave)
        if raw is None:
            return None, None
        somma = _prendi(BASE + chiave + ".CHECKSUM")
        imp = hashlib.sha256(raw).hexdigest()
        if somma is not None and leggi_checksum(somma, chiave) != imp:
            raise RuntimeError(f"CHECKSUM diverso per {chiave}")
        return raw, imp

    def giorno_oi(a):
        s, g = a
        nome = f"{s}-metrics-{sc.data(g)}.zip"
        raw, imp = verificato(f"data/futures/um/daily/metrics/{s}/{nome}")
        if raw is None:
            return g, None, None
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
        r = np.empty(len(d), dtype=[("sec", "i8"), ("oi", "f8"), ("val", "f8")])
        r["sec"] = (pd.to_datetime(d.create_time) - pd.Timestamp("1970-01-01")).dt.total_seconds().astype("int64")
        r["oi"] = pd.to_numeric(d.sum_open_interest, errors="coerce")
        r["val"] = pd.to_numeric(d.sum_open_interest_value, errors="coerce")
        r.sort(order="sec", kind="stable")                          # l'archivio spesso non e' in ordine
        return g, r, f"{nome} {imp}"

    OI.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(32) as ex:
        for s in sorted(servono):
            f = OI / f"{s}.pkl"
            v = pd.read_pickle(f) if f.exists() else {"g": {}, "404": set(), "imp": []}
            todo = [(s, g) for g in sorted(servono[s]) if g not in v["g"] and g not in v["404"]]
            for g, r, imp in ex.map(giorno_oi, todo):
                if r is None:
                    v["404"].add(g)
                else:
                    v["g"][g] = r
                    v["imp"].append(imp)
            if todo:
                pd.to_pickle(v, f)
    mesi = [str(m) for m in pd.period_range("2021-12", "2024-12", freq="M")]
    senza = sorted({sc.simbolo_base(pan["simboli"][j])[0] for j in np.flatnonzero(U.any(0))
                    if candele(sc.simbolo_base(pan["simboli"][j])[0], solo_ufficiali=True) is None})

    def mese(a):
        s, m = a
        nome = f"{s}-1h-{m}.zip"
        f = ORE / s / nome
        if f.exists():
            return
        raw, _ = verificato(f"data/futures/um/monthly/klines/{s}/1h/{nome}")
        if raw is not None:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(raw)

    with ThreadPoolExecutor(8) as ex:
        list(ex.map(mese, [(s, m) for s in senza for m in mesi]))


def candele(base: str, solo_ufficiali: bool = False):
    """Candele orarie fino al 2024 con il volume in monete: le barre del programma 6 dove ci sono, poi i file mensili (p6h, p312ore)."""
    parti = []
    b = d6.barre(base, "1h")
    if len(b):
        x = b[COLONNE].astype(float).copy()
        x.index = (b["minuto"].to_numpy() // 60).astype(np.int64)
        parti.append(x)
    ff = sorted((P6H / base / "ore").glob("*.zip")) + ([] if solo_ufficiali else sorted((ORE / base).glob("*.zip")))
    ff = [f for f in ff if f.name.split("-1h-")[1][:7] <= "2024-12"]
    if ff:
        d = pd.concat([m5._csv_da_zip(f, m5.KLINE) for f in ff], ignore_index=True)
        d["ora"] = m5._ms(d["open_time"]) // 3_600_000
        parti.append(d.drop_duplicates("ora", keep="last").set_index("ora").sort_index()[COLONNE].astype(float))
    if not parti:
        return None
    o = parti[0]
    for q in parti[1:]:
        o = o.combine_first(q)
    return o[o.index < vault.ORA_FINE]


def orario(sec: np.ndarray, val: np.ndarray, taglio: int) -> np.ndarray:
    """Valore di ogni ora = ultima riga entro ``taglio`` secondi dall'inizio dell'ora (3599 = prima della fine; 3000 = le :50)."""
    out = np.full(NH, np.nan)
    k = (sec % 3600) <= taglio
    h = sec[k] // 3600
    v = val[k]
    if len(h):
        u = np.r_[h[1:] != h[:-1], True]
        out[h[u] - H0] = v[u]
    return out


def carica(pan: dict, U: np.ndarray) -> dict:
    D = {}
    fine_ms = (B + 1) * 86_400_000
    for j in np.flatnonzero(U.any(0)):
        s = pan["simboli"][j]
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        lo = H0 if dal is None else max(H0, dal * 24)
        hi = H0 + NH if al is None else min(H0 + NH, al * 24)
        M = np.full((5, NH), np.nan)
        o = candele(base)
        if o is not None:
            o = o[(o.index >= lo) & (o.index < hi)]
            M[:, o.index.to_numpy() - H0] = o[COLONNE].to_numpy().T
        oi = oi50 = np.full(NH, np.nan)
        f = OI / f"{base}.pkl"
        if f.exists():
            g = pd.read_pickle(f)["g"]
            if g:
                r = np.concatenate([g[k] for k in sorted(g)])
                r = r[np.argsort(r["sec"], kind="stable")]
                h = r["sec"] // 3600
                r = r[(h >= lo) & (h < hi) & np.isfinite(r["oi"]) & (r["oi"] > 0)]
                if len(r):
                    oi, oi50 = orario(r["sec"], r["oi"], 3599), orario(r["sec"], r["oi"], 3000)
        # funding: somma dei tassi dei regolamenti al confine k (inizio dell'ora k), solo prima del periodo chiuso
        fund = np.zeros(NH + 1)
        a, n, _, _ = sc._regolamenti(base)
        x = pd.concat([a, n]) if len(n) else a
        ts = x["ts"].to_numpy(np.int64)
        k = np.rint(ts / 3_600_000).astype(np.int64) - H0
        ok = (ts < fine_ms) & (k >= 0) & (k < NH) & (k + H0 >= lo) & (k + H0 < hi)
        np.add.at(fund, k[ok], x["tasso"].to_numpy(float)[ok])
        con = np.flatnonzero(np.isfinite(M[Cl]))
        chiude = pd.Series(M[Cl]).ffill().to_numpy()
        regol = np.sort(k[(ts < fine_ms) & (k >= 0)])
        primo = np.flatnonzero(np.isfinite(pan["close"][:, j]))[0] + pan["t0"]
        D[j] = dict(s=s, base=base, M=M, oi=oi, oi50=oi50, fund=fund, C=chiude, ultima=int(con[-1]) if len(con) else -1,
                    primo=int(primo), scarto=m5.scarto(base), regol=regol)
    return D


# ---------------------------------------------------------------------------
# segnali
# ---------------------------------------------------------------------------
def segnali(pan: dict, U: np.ndarray, D: dict, campo: str = "oi"):
    """{giorno: [(moneta, forza, E, livello di partenza, giovane, salto)]} della prova e del controllo 1, e i conteggi."""
    SEG, CTR, cop = {}, {}, Counter()
    for g in range(A, B + 1):
        y, seg, ctr = anno(g), [], []
        e = g * 24 - H0
        for j in np.flatnonzero(U[g - pan["t0"]]):
            d = D[j]
            cop[y, "universo"] += 1
            oi, M = d[campo][e - 25:e], d["M"][:, e - 25:e]         # ora 23 di due giorni prima + le 24 ore di ieri
            if not (np.isfinite(oi[0]) and np.isfinite(oi[-1])):
                cop[y, "senza_oi"] += 1
                continue
            if not (np.isfinite(M[Cl, 0]) and np.isfinite(M[Cl, -1])):
                cop[y, "senza_prezzo"] += 1
                continue
            cop[y, "usabili"] += 1
            doi, dp = oi[-1] / oi[0] - 1, M[Cl, -1] / M[Cl, 0] - 1
            if dp < 0.05:
                continue
            oo = pd.Series(oi).ffill().to_numpy()
            inc = np.maximum(np.diff(oo), 0)
            tip = (M[Hi, 1:] + M[Lo, 1:] + M[Cl, 1:]) / 3
            ok = np.isfinite(tip)
            giovane = g - d["primo"] < 30
            salto = bool((oo[1:] / oo[:-1] - 1 > 0.5).any())
            if doi >= 0.20 and inc[ok].sum() > 0:
                seg.append((j, doi, float((tip[ok] * inc[ok]).sum() / inc[ok].sum()), oo[0], giovane, salto))
            if doi <= 0.05:
                vol = np.nan_to_num(M[Vo, 1:])
                if vol[ok].sum() > 0:
                    ctr.append((j, dp, float((tip[ok] * vol[ok]).sum() / vol[ok].sum()), oo[0], giovane, salto))
        SEG[g], CTR[g] = seg, ctr
    return SEG, CTR, cop


# ---------------------------------------------------------------------------
# il conto ora per ora
# ---------------------------------------------------------------------------
def simula(D: dict, SIG: dict, k: float, campo: str = "oi", ritiro: bool = True, oltre: float = 0.0, tetto: int | None = TETTO):
    """Un conto. Con ``tetto=None`` (controllo senza tetto) la posizione e' un milionesimo del conto: serve solo il netto per entrata."""
    quota = QUOTA if tetto is not None else 1e-6
    posti = tetto if tetto is not None else 10 ** 9
    cassa, ordini, pos, trade, C = 1.0, {}, {}, [], Counter()
    h_a, h_b = A * 24 - H0, (B + 1) * 24 - H0
    n = h_b - h_a
    fine = np.zeros(n)                        # conto alla chiusura di ogni ora
    minimo = np.zeros(n)                      # conto con le posizioni al minimo dell'ora
    g_lordo, g_spese, g_fund = (np.zeros(B - A + 1) for _ in range(3))
    mx_pos = mx_tot = 0
    mx_esp = 0.0
    gl = dict(lordo=0.0, spese=0.0, fund=0.0)  # realizzato cumulato

    def chiudi(j, prezzo, h, motivo):
        nonlocal cassa
        p, d = pos.pop(j), D[j]
        lordo = p["qta"] * (prezzo - p["P"])
        spesa = p["qta"] * prezzo * (TAKER + d["scarto"])
        cassa += lordo - spesa
        gl["lordo"] += lordo
        gl["spese"] -= spesa
        nozionale = p["qta"] * p["P"]
        netto = lordo - spesa - p["spesa_in"] + p["fund"]
        oiv, he = d[campo], p["h"]
        calo = np.nan
        if he - 1 >= 0 and he + 2 < NH and np.isfinite(oiv[he - 1]) and np.isfinite(oiv[he + 2]):
            calo = oiv[he + 2] / oiv[he - 1] - 1
        trade.append(dict(moneta=d["s"], giorno_segnale=p["g_seg"], ora_entrata=p["h"] + H0, ora_uscita=h + H0, entrata=p["P"],
                          uscita=prezzo, motivo=motivo, nozionale=nozionale, lordo=lordo / nozionale,
                          spese=-(spesa + p["spesa_in"]) / nozionale, funding=p["fund"] / nozionale, netto=netto / nozionale,
                          conto=netto / p["conto"], giovane=p["giovane"], salto=p["salto"], calo_oi=calo,
                          senza_regolamenti=p["senza_reg"]))

    for h in range(h_a, h_b):
        ora_g = (h + H0) % 24
        g = (h + H0) // 24
        y = anno(g) if ora_g == 0 else y
        # 1. funding al confine d'inizio ora (posizioni entrate in ore precedenti, uscita compresa)
        for j, p in pos.items():
            tasso = D[j]["fund"][h]
            if tasso:
                paga = p["qta"] * D[j]["C"][h - 1] * tasso
                cassa -= paga
                p["fund"] -= paga
                gl["fund"] -= paga
        # 2. uscite alla 24a ora
        for j in [j for j, p in pos.items() if h >= p["esce"]]:
            d = D[j]
            ap = d["M"][Op, h]
            if np.isfinite(ap):
                chiudi(j, ap, h, "tempo")
            elif h > d["ultima"]:
                chiudi(j, d["C"][d["ultima"]], h, "senza dati")
        # 3. alle 00:00 scadenze e segnali
        if ora_g == 0:
            for j in [j for j, o in ordini.items() if o["fine"] <= h]:
                C[y, "scaduti"] += 1
                del ordini[j]
            conto = cassa + sum(p["qta"] * (D[j]["C"][h - 1] - p["P"]) for j, p in pos.items())
            sig = sorted(SIG[g], key=lambda x: (-x[1], D[x[0]]["s"]))
            C[y, "segnali"] += len(sig)
            nuovi = []
            for j, forza, E, liv, giovane, salto in sig:
                if j in pos:
                    C[y, "gia_in_posizione"] += 1
                    continue
                P = E * (1 - k)
                ap = D[j]["M"][Op, h]
                if not np.isfinite(ap):
                    C[y, "senza_candela_alle_00"] += 1
                    continue
                if ap <= P:
                    C[y, "prezzo_gia_a_P"] += 1
                    ordini.pop(j, None)
                    continue
                o = dict(P=P, liv=liv, fine=h + DURATA, qta=quota * conto / P, conto=conto, g_seg=g, giovane=giovane, salto=salto)
                if j in ordini:
                    C[y, "sostituzioni"] += 1
                    ordini[j] = o
                else:
                    nuovi.append((j, o))
            liberi = max(posti - len(ordini) - len(pos), 0)
            C[y, "esclusi_dal_tetto"] += max(len(nuovi) - liberi, 0)
            for j, o in nuovi[:liberi]:
                ordini[j] = o
                C[y, "ordini"] += 1
        # 4. stop delle posizioni gia' aperte
        for j in list(pos):
            p, d = pos[j], D[j]
            lo = d["M"][Lo, h]
            if h < p["esce"] and lo <= p["stop"]:
                chiudi(j, min(p["stop"], d["M"][Op, h]), h, "stop")
        # 5. riempimenti (e stop nella stessa ora), poi ritiro
        for j in list(ordini):
            o, d = ordini[j], D[j]
            if h >= o["fine"]:
                C[y, "scaduti"] += 1
                del ordini[j]
                continue
            lo = d["M"][Lo, h]
            if lo < o["P"] * (1 - oltre):
                del ordini[j]
                spesa = o["qta"] * o["P"] * MAKER
                cassa -= spesa
                gl["spese"] -= spesa
                reg = d["regol"]
                i0 = np.searchsorted(reg, h - 24)
                senza = not (i0 < len(reg) and reg[i0] <= h + 48)
                pos[j] = dict(P=o["P"], qta=o["qta"], conto=o["conto"], h=h, esce=h + TENUTA, stop=o["P"] * (1 - STOP), spesa_in=spesa,
                              fund=0.0, g_seg=o["g_seg"], giovane=o["giovane"], salto=o["salto"], senza_reg=senza)
                C[y, "entrate"] += 1
                if lo <= pos[j]["stop"]:
                    chiudi(j, min(pos[j]["stop"], d["M"][Op, h]), h, "stop")
                continue
            if ritiro and d[campo][h] <= o["liv"]:
                C[y, "ritirati"] += 1
                del ordini[j]
        # 6. l'ultimo giorno si chiude tutto alla chiusura
        if h == h_b - 1:
            for j in list(pos):
                chiudi(j, D[j]["C"][h], h, "fine periodo")
            ordini.clear()
        mtm = sum(p["qta"] * (D[j]["C"][h] - p["P"]) for j, p in pos.items())
        basso = sum(p["qta"] * ((D[j]["M"][Lo, h] if np.isfinite(D[j]["M"][Lo, h]) else D[j]["C"][h]) - p["P"]) for j, p in pos.items())
        i = h - h_a
        fine[i], minimo[i] = cassa + mtm, cassa + basso
        mx_pos, mx_tot = max(mx_pos, len(pos)), max(mx_tot, len(pos) + len(ordini))
        if pos:
            mx_esp = max(mx_esp, sum(p["qta"] * D[j]["C"][h] for j, p in pos.items()) / fine[i])
        if ora_g == 23:
            q = g - A
            g_lordo[q], g_spese[q], g_fund[q] = gl["lordo"] + mtm, gl["spese"], gl["fund"]
    return dict(trade=pd.DataFrame(trade), conteggi=C, fine=fine, minimo=minimo, cum=(g_lordo, g_spese, g_fund),
                max_posizioni=mx_pos, max_ordini_e_posizioni=mx_tot, max_esposizione=mx_esp)


# ---------------------------------------------------------------------------
# misure
# ---------------------------------------------------------------------------
def serie_di(R: dict):
    """Giorni (indice dall'epoca) e settimane: netto composto, e lordo/spese/funding come somma dei contributi giornalieri."""
    giorni = np.arange(A, B + 1)
    E = R["fine"][23::24]
    prima = np.r_[1.0, E[:-1]]
    d = pd.DataFrame({"netto": E / prima - 1}, index=giorni)
    for nome, cum in zip(("lordo", "spese", "funding"), R["cum"]):
        d[nome] = np.diff(np.r_[0.0, cum]) / prima
    n_entr = Counter((R["trade"]["ora_entrata"] // 24).tolist()) if len(R["trade"]) else {}
    d["entrate"] = [n_entr.get(g, 0) for g in giorni]
    sett = []
    for l in LUNEDI:
        x = d.loc[l:l + 6]
        sett.append(dict(netto=float((1 + x["netto"]).prod() - 1), lordo=float(x["lordo"].sum()), spese=float(x["spese"].sum()),
                         funding=float(x["funding"].sum()), entrate=int(x["entrate"].sum())))
    w = pd.DataFrame(sett, index=pd.Index(LUNEDI, name="lunedi"))
    fuori = {sc.data(int(g)): float(d["netto"][g]) for g in (A, A + 1, B - 1, B)}
    return d, w, fuori


def conto_minimo(R: dict, d: pd.DataFrame) -> dict:
    f, m = R["fine"], R["minimo"]
    prima = np.r_[1.0, f[:-1]]
    picco = np.maximum.accumulate(prima)
    ora = lambda i: str(pd.Timestamp((int(i) + A * 24) * 3600, unit="s"))[:16]
    E = np.r_[1.0, f[23::24]]
    g_min = np.minimum.reduceat(m, np.arange(0, len(m), 24)) / E[:-1] - 1
    return dict(conto_minimo=float(m.min()), quando_minimo=ora(m.argmin()), peggiore_ora=float((m / prima - 1).min()),
                quando_peggiore_ora=ora((m / prima - 1).argmin()), peggiore_giorno=float(d["netto"].min()),
                quando_peggiore_giorno=sc.data(int(d["netto"].idxmin())), peggiore_giorno_ai_minimi=float(g_min.min()),
                discesa_max_ai_minimi=float((m / picco - 1).min()), discesa_max_chiusure=float((E / np.maximum.accumulate(E) - 1).min()),
                conto_finale=float(f[-1]), max_posizioni=R["max_posizioni"], max_ordini_e_posizioni=R["max_ordini_e_posizioni"],
                max_esposizione=R["max_esposizione"])


def per_entrata(t: pd.DataFrame) -> dict:
    if not len(t):
        return dict(n=0)
    x = t["netto"]
    return dict(n=int(len(t)), netto=float(x.mean()), lordo=float(t["lordo"].mean()), spese=float(t["spese"].mean()),
                funding=float(t["funding"].mean()), vinte=float((x > 0).mean()),
                vincita_media=float(x[x > 0].mean()) if (x > 0).any() else 0.0,
                perdita_media=float(x[x <= 0].mean()) if (x <= 0).any() else 0.0, stop=int((t["motivo"] == "stop").sum()),
                ore_medie=float((t["ora_uscita"] - t["ora_entrata"]).mean()), somma_sul_conto=float(t["conto"].sum()))


def per_anno_entrate(t: pd.DataFrame, filtro=None) -> dict:
    if not len(t):
        return {}
    anni = pd.to_datetime(t["ora_entrata"] * 3600, unit="s").dt.year
    s = t if filtro is None else t[filtro]
    out = {str(y): per_entrata(s[anni.reindex(s.index) == y]) for y in ANNI}
    out["tre_anni"] = per_entrata(s)
    return out


def descrivi(R: dict) -> dict:
    d, w, fuori = serie_di(R)
    t = R["trade"]
    annuale = {}
    anni_w = pd.to_datetime(w.index.to_numpy() * 86400, unit="s").year
    for y in ANNI:
        x = w[anni_w == y]
        annuale[str(y)] = dict(netto_media_per_52=float(x["netto"].mean() * 52), netto_composto=float((1 + x["netto"]).prod() - 1),
                               lordo=float(x["lordo"].sum()), spese=float(x["spese"].sum()), funding=float(x["funding"].sum()),
                               settimane=int(len(x)))
    out = dict(settimane=te.numeri_settimana(w["netto"]), anni=annuale, fuori_serie=fuori, conto=conto_minimo(R, d),
               entrate=per_anno_entrate(t), conteggi={str(y): {k: int(v) for (a, k), v in R["conteggi"].items() if a == y} for y in ANNI})
    if len(t):
        out["peggiori"] = [dict(moneta=r.moneta, quando=str(pd.Timestamp(r.ora_entrata * 3600, unit="s"))[:16], netto=r.netto,
                                sul_conto=r.conto, motivo=r.motivo) for r in t.nsmallest(5, "netto").itertuples()]
        out["giovani_meno_di_30_giorni"] = per_anno_entrate(t, t["giovane"])
        out["non_giovani"] = per_anno_entrate(t, ~t["giovane"])
        out["con_salto_oltre_50"] = per_anno_entrate(t, t["salto"])
        out["senza_salto"] = per_anno_entrate(t, ~t["salto"])
        c = t["calo_oi"].dropna()
        out["controllo3"] = dict(entrate_misurate=int(len(c)), con_calo_di_almeno_5=int((c <= -0.05).sum()), quota=float((c <= -0.05).mean()))
        out["motivi"] = {k: int(v) for k, v in t["motivo"].value_counts().items()}
        out["senza_regolamenti"] = int(t["senza_regolamenti"].sum())
    return out


def impronta_oi() -> dict:
    righe = []
    for f in sorted(OI.glob("*.pkl")):
        righe += pd.read_pickle(f)["imp"]
    ore = [f"{f.name} {hashlib.sha256(f.read_bytes()).hexdigest()}" for f in sorted(ORE.glob("*/*.zip"))]
    return {"interesse_aperto": {"file": len(righe), "sha256_elenco": hashlib.sha256("\n".join(sorted(righe)).encode()).hexdigest()},
            "ore_aggiunte": {"file": len(ore), "sha256_elenco": hashlib.sha256("\n".join(sorted(ore)).encode()).hexdigest()}}


def calcola() -> int:
    warnings.simplefilter("ignore")
    RIS.mkdir(parents=True, exist_ok=True)
    pan = vault.pannello_sviluppo()
    U = universo(pan)
    D = carica(pan, U)
    SEG, CTR, cop = segnali(pan, U, D)
    SEG50, _, _ = segnali(pan, U, D, "oi50")
    tutto = {"copertura": {str(y): {k: int(v) for (a, k), v in cop.items() if a == y} for y in ANNI}, "dati": impronta_oi()}
    for v, k in VARIANTI.items():
        R = simula(D, SEG, k)
        r = descrivi(R)
        d, w, _ = serie_di(R)
        vault.controlla_serie(w["netto"], "settimane")
        w.to_csv(RIS / f"settimane_{v}.csv.gz")
        R["trade"].to_csv(RIS / f"entrate_{v}.csv.gz", index=False)
        nome = f"312{v}"
        r["esame"] = ast.esame(nuove={nome: w["netto"]}, candidate=[nome])["candidate"][nome]["in_vigore"]     # punto 12
        # descrittivi e controlli
        R2 = simula(D, SEG, k, ritiro=False)
        r["senza_ritiro"] = descrivi(R2)
        r["coda_010"] = descrivi(simula(D, SEG, k, oltre=0.001))
        RC = simula(D, CTR, k, ritiro=False)
        r["controllo1"] = descrivi(RC)
        r["controllo1_senza_tetto"] = per_anno_entrate(simula(D, CTR, k, ritiro=False, tetto=None)["trade"])
        r["ultimo_dato_2350"] = descrivi(simula(D, SEG50, k, campo="oi50"))
        for kk in ("senza_ritiro", "coda_010", "controllo1", "ultimo_dato_2350"):
            for voce in ("giovani_meno_di_30_giorni", "non_giovani", "con_salto_oltre_50", "senza_salto", "peggiori"):
                r[kk].pop(voce, None)
        tutto[v] = r
        esito = r["esame"]["esito"]
        if any(r["conteggi"][str(y)].get("entrate", 0) < 30 for y in ANNI):
            esito = "non giudicabile (meno di 30 entrate in un anno)"
        misure = {"netto_annuo": r["settimane"]["annuo"], "sharpe": r["settimane"]["sharpe"], "t_robusto": r["esame"]["t"],
                  "probabilita": r["esame"]["probabilita"], "discesa_max": r["settimane"]["discesa_max"],
                  "per_anno": r["esame"]["per_anno"], "conto_minimo": r["conto"]["conto_minimo"],
                  "netto_per_entrata": r["entrate"]["tre_anni"].get("netto")}
        prove.registra(ID, v, {"k": k, "oi_salita": 0.20, "prezzo_salita": 0.05, "durata_ore": DURATA, "tenuta_ore": TENUTA,
                               "stop": STOP, "quota": QUOTA, "tetto": TETTO, "dal": "2022-01-01", "al": "2024-12-31"},
                       "1h", int(r["entrate"]["tre_anni"]["n"]), misure, esito,
                       note="prova 312; codice non ancora committato al momento del calcolo", seme=SEME)
    (RIS / "misure.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=float))
    for v in VARIANTI:
        r = tutto[v]
        e = r["esame"]
        print(v, e["esito"], "| t", round(e["t"], 2), "prob", round(e["probabilita"], 2), "| anni",
              {a: round(x, 4) for a, x in e["per_anno"].items()}, "| entrate", r["entrate"]["tre_anni"]["n"],
              "| conto minimo", round(r["conto"]["conto_minimo"], 4))
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["scarico"]:
        pan = vault.pannello_sviluppo()
        scarica(pan, universo(pan))
        return 0
    return calcola()


if __name__ == "__main__":
    raise SystemExit(main())
