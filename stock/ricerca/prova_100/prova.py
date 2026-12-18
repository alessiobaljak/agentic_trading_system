"""Prova 100: dopo i conti (prima delle 9:30) la prima mezz'ora conferma il balzo; si entra alle 10:00 e si esce alle 15:30 o alla chiusura.
Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_100.prova --copertura   # solo controllo dei dati (nessun rendimento), scrive risultati/controllo_dati.md
    python3 -m stock.ricerca.prova_100.prova               # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_100.prova --prova       # come sopra senza registrare
    python3 -m stock.ricerca.prova_100.prova --poche       # solo per provare: 20 estrazioni, senza registrare

Periodo di sviluppo: nessun dato dopo il 31/12/2024. Seme 7 (controllo a caso).
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "(da REGOLE.md del 18/12/2026)"
INIZIO = "2016-01-04"
GIORNI = 252
COMM_M, COMM_L, COMM_01 = 0.0005, 0.0002, 0.0001
SLIP_T, SLIP_S = 0.0002, 0.0001
SEC = 0.0000206
PREST = {"2%": 0.02, "0%": 0.0, "3%": 0.03}
PESO = 0.05
TETTO = 1.0
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 10, {"N=6": 6, "N=99": 99}
CATENA_GIORNI = 20
SOGLIA_COPERTURA, MIN_ANNO = 0.60, 150
SCALA = "giorni di borsa (righe di SPY.csv); conto prima delle 9:30, entrata Open barra 10:00, uscita Open 15:30 o chiusura dello stesso giorno; conto su 252 giorni"
# nome: (T, conferma, |C| minimo, uscita)  uscita: "A" = Open slot 12 (15:30), "B" = Close slot 12
VARIANTI = {"V1": (0.05, True, 0.0, "A"), "V2": (0.05, True, 0.0, "B"), "V3": (0.05, True, 0.005, "B"), "V4": (0.03, True, 0.0, "B"),
            "V5": (0.05, False, 0.0, "B"), "V6": (0.05, True, 0.0, "B")}
DESC = {"V1": "T=5%, conferma di segno, uscita 15:30", "V2": "T=5%, conferma di segno, uscita alla chiusura",
        "V3": "T=5%, conferma di segno e |C|>=0,5%, uscita alla chiusura", "V4": "T=3%, conferma di segno, uscita alla chiusura",
        "V5": "T=5%, senza conferma, uscita alla chiusura", "V6": "controllo a caso: come la 2, azione a caso dello stesso giorno e verso, 1000 estrazioni, seme 7"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto10", "prob_N6", "prob_N99",
           "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ comunicati
def _ny(accettato: str) -> pd.Timestamp:
    t = pd.Timestamp(accettato)
    t = t.tz_localize("UTC") if t.tzinfo is None else t
    return t.tz_convert("America/New_York").tz_localize(None)


def giorno_reazione_16(t: pd.Timestamp, filed: str, cal: pd.DatetimeIndex) -> int:
    """Riga del calendario del giorno di reazione con la regola delle 16:00 della 22/91 (solo per la catena). -1 se oltre il calendario."""
    g = t.normalize() + (pd.Timedelta(days=1) if (t.hour, t.minute) >= (16, 0) else pd.Timedelta(days=0))
    g = max(g, pd.Timestamp(filed))
    i = int(cal.searchsorted(g))
    return i if i < len(cal) else -1


def giorno_conto(t: pd.Timestamp, filed: str, cal: pd.DatetimeIndex) -> int:
    """Riga R del conto se accettato dalle 16:00 del giorno di borsa prima di R fino alle 9:30 di R; altrimenti -1.
    R = primo giorno di borsa con apertura (9:30) dopo l'accettazione."""
    g = t.normalize()
    i = int(cal.searchsorted(g))                 # primo giorno di borsa >= giorno di accettazione
    if i >= len(cal):
        return -1
    if cal[i] == g and t >= g + pd.Timedelta(hours=9, minutes=30):
        i += 1                                   # accettato a seduta iniziata (o dopo): la prima apertura dopo e' il giorno di borsa seguente
    if i >= len(cal) or i < 1:
        return -1
    if t < cal[i - 1] + pd.Timedelta(hours=16):  # accettato prima delle 16:00 del giorno di borsa prima di R: durante la seduta o prima, fuori
        return -1
    if t >= cal[i] + pd.Timedelta(hours=9, minutes=30):
        return -1
    if pd.Timestamp(filed) > cal[i]:             # data di deposito piu' tarda di R: incoerente, fuori (prudente)
        return -1
    return i


def carica_conti(cal: pd.DatetimeIndex, ciks: set) -> dict:
    """{cik: [(riga R, accettazione NY)]} dei soli conti prima delle 9:30 (dopo la catena a 20 giorni sul primo comunicato)."""
    out = {}
    for cik in ciks:
        f = dc.DATI / "p22_sec" / f"sub_{cik:010d}.json.gz"
        if not f.exists():
            continue
        righe = json.loads(gzip.open(f, "rt").read())
        lista = []
        for modulo, voci, filed, acc, _n in righe:
            if modulo != "8-K" or "2.02" not in voci.split(",") or filed > "2024-12-31":
                continue
            t = _ny(acc)
            r16 = giorno_reazione_16(t, filed, cal)
            if r16 < 0:
                continue
            lista.append((cal[r16], t, filed))
        lista.sort(key=lambda x: (x[0], x[1]))
        ultimo = None
        for d16, t, filed in lista:
            if ultimo is not None and (d16 - ultimo).days < CATENA_GIORNI:
                continue
            ultimo = d16
            r = giorno_conto(t, filed, cal)
            if r >= 0:
                out.setdefault(cik, []).append((r, t))
    return out


# ------------------------------------------------------------------ dati
class Mondo:
    def __init__(self):
        spy = pd.read_csv(dc.DATI / "SPY.csv", index_col=0, parse_dates=True)
        vault.controlla_serie(spy)
        spy = vault.taglia(spy)
        spy = spy[spy.index >= INIZIO]
        self.cal = spy.index
        cal = self.cal
        self.n = len(cal)
        self.spy_r = spy["Adj Close"].pct_change()
        parti = []
        for pre, slots in (("p14", (1, 12)), ("p97", (0,))):
            for f in sorted(dc.DATI.glob(f"{pre}_20??-??.csv.gz")):
                if int(f.name[4:8]) > 2024:
                    continue
                d = pd.read_csv(f, parse_dates=["giorno"], dtype={"simbolo": str}, keep_default_na=False)
                parti.append(d[d["slot"].isin(slots)])
        d = pd.concat(parti, ignore_index=True).drop_duplicates(["simbolo", "giorno", "slot"])
        vault.controlla_serie(d.set_index("giorno"))
        d = vault.taglia(d.set_index("giorno")).reset_index()
        g = dc.giornalieri_universo(500)
        vault.controlla_serie(g.set_index("ora"))
        g = vault.taglia(g.set_index("ora")).reset_index()
        self.simboli = sorted(set(d["simbolo"].unique()) | set(g["simbolo"].unique()))
        pv = lambda x, col: x.pivot(index="giorno", columns="simbolo", values=col).reindex(index=cal, columns=self.simboli).to_numpy(float)
        s0, s1, s12 = d[d["slot"] == 0], d[d["slot"] == 1], d[d["slot"] == 12]
        self.O0, self.C0, self.O1 = pv(s0, "Open"), pv(s0, "Close"), pv(s1, "Open")
        self.O12, self.C12 = pv(s12, "Open"), pv(s12, "Close")
        cl = g.pivot(index="ora", columns="simbolo", values="Close").reindex(index=cal, columns=self.simboli)
        self.PREV = cl.shift(1).to_numpy(float)
        self.OD = g.pivot(index="ora", columns="simbolo", values="Open").reindex(index=cal, columns=self.simboli).to_numpy(float)
        u = dc.universo_mensile(500)
        u = u[u["mese"] <= vault.FINE_SVILUPPO]
        mese = pd.PeriodIndex(cal, freq="M").to_timestamp()
        col = {s: i for i, s in enumerate(self.simboli)}
        ins = np.zeros((len(cal), len(self.simboli)), bool)
        for m, gr in u.groupby("mese"):
            rr = np.flatnonzero(mese == m)
            ii = [col[s] for s in gr["simbolo"] if s in col]
            if len(rr) and ii:
                ins[np.ix_(rr, ii)] = True
        self.INS = ins
        tit = dc.elenco_titoli().set_index("simbolo")
        self.VEND = np.array([bool(tit["vendibile_scoperto"].get(s, False)) for s in self.simboli])
        # SPY a 30 minuti e giornaliero
        sp = dc.barre_alpaca("SPY", "30Min", "2016-01-01", "2024-12-31")
        minuti = sp.index.hour * 60 + sp.index.minute - 570
        giorno = sp.index.tz_localize(None).normalize()
        pick = lambda slot, c: pd.Series(sp[c].to_numpy()[minuti == slot * 30], index=giorno[minuti == slot * 30]).reindex(cal).to_numpy(float)
        self.sp_O0, self.sp_C0, self.sp_O1 = pick(0, "Open"), pick(0, "Close"), pick(1, "Open")
        self.sp_O12, self.sp_C12 = pick(12, "Open"), pick(12, "Close")
        sd = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
        sd.index = sd.index.tz_localize(None).normalize()
        self.sp_prev = sd["Close"].reindex(cal).shift(1).to_numpy(float)
        # conti prima delle 9:30
        sc = {k: int(v) for k, v in json.loads((dc.DATI / "p22_sec" / "simboli_cik.json").read_text()).items()}
        self.cik = {j: sc[s] for s, j in col.items() if s in sc}
        self.conti = carica_conti(cal, set(self.cik.values()))
        self.col = col
        self.u_mese = u


def eventi_grezzi(M: Mondo) -> pd.DataFrame:
    """Un evento per conto prima delle 9:30 di un titolo dell'universo del mese di R (un solo simbolo per CIK: il primo in ordine alfabetico)."""
    righe = []
    per_cik = {}
    for j, c in M.cik.items():
        per_cik.setdefault(c, []).append(j)
    for c, lst in per_cik.items():
        for r, t in M.conti.get(c, []):
            vivi = sorted(j for j in lst if M.INS[r, j])
            if not vivi:
                continue
            righe.append((r, vivi[0], t))
    ev = pd.DataFrame(righe, columns=["r", "j", "accettato"]).sort_values(["r", "j"]).reset_index(drop=True)
    r, j = ev["r"].to_numpy(), ev["j"].to_numpy()
    ev["gap_giornaliero"] = M.OD[r, j] / M.PREV[r, j] - 1.0
    ev["ha_0930"] = np.isfinite(M.O0[r, j]) & (M.O0[r, j] > 0) & np.isfinite(M.C0[r, j])
    ev["ha_1000"] = np.isfinite(M.O1[r, j]) & (M.O1[r, j] > 0)
    ev["anno"] = M.cal[r].year
    return ev


def copertura(M: Mondo, ev: pd.DataFrame) -> dict:
    cal = M.cal
    ok_ora = [(t < cal[r] + pd.Timedelta(hours=9, minutes=30)) and (t >= cal[r - 1] + pd.Timedelta(hours=16)) for r, t in zip(ev["r"], ev["accettato"])]
    ev = ev.assign(ok_ora=ok_ora, entrambe=ev["ha_0930"] & ev["ha_1000"])
    big = ev[np.abs(ev["gap_giornaliero"]) >= 0.05]
    out = {"eventi": len(ev), "ora_non_prima_9_30": int((~ev["ok_ora"]).sum()), "con_barre": int(ev["entrambe"].sum()),
           "quota": float(ev["entrambe"].mean()), "per_anno": {int(a): int(g["entrambe"].sum()) for a, g in ev.groupby("anno")},
           "quota_per_anno": {int(a): float(g["entrambe"].mean()) for a, g in ev.groupby("anno")},
           "eventi_gap5": len(big), "con_barre_gap5": int(big["entrambe"].sum()), "quota_gap5": float(big["entrambe"].mean()),
           "per_anno_gap5": {int(a): int(g["entrambe"].sum()) for a, g in big.groupby("anno")},
           "quota_per_anno_gap5": {int(a): float(g["entrambe"].mean()) for a, g in big.groupby("anno")},
           "gap_oltre_40": int((np.abs(ev["gap_giornaliero"]) > 0.40).sum()),
           "ora_min": str(ev["accettato"].dt.time.min()), "ora_max": str(ev["accettato"].dt.time.max())}
    anni = range(2016, 2025)
    out["anni_sotto_150"] = [a for a in anni if out["per_anno"].get(a, 0) < MIN_ANNO]
    out["anni_sotto_150_gap5"] = [a for a in anni if out["per_anno_gap5"].get(a, 0) < MIN_ANNO]
    # 2016: il primo mese (gennaio) non ha universo: l'anno ha 11 mesi; si conta cosi' com'e'
    out["misurabile"] = bool(out["quota"] >= SOGLIA_COPERTURA and out["quota_gap5"] >= SOGLIA_COPERTURA
                             and not out["anni_sotto_150"] and not out["anni_sotto_150_gap5"] and out["ora_non_prima_9_30"] == 0)
    return out


def scrivi_controllo(c: dict) -> None:
    RIS.mkdir(exist_ok=True)
    L = ["# Controllo dei dati della prova 100 (scritto prima di ogni rendimento)", "",
         f"Conti 8-K voce 2.02 accettati prima delle 9:30 di R (e dopo le 16:00 del giorno di borsa prima), titoli dell'universo del mese, 2016-2024: **{c['eventi']}**.",
         f"Con l'orario non valido (dopo le 9:30 di R o prima delle 16:00 di R-1): {c['ora_non_prima_9_30']}. Orario di accettazione piu' presto {c['ora_min']}, piu' tardi {c['ora_max']} (ora di New York; il piu' tardi puo' essere il giorno prima dopo le 16:00).",
         f"Con barre 9:30 e 10:00: **{c['con_barre']}** = {c['quota']*100:.1f}% (soglia 60%).",
         f"Eventi con salto giornaliero di almeno 5%: {c['eventi_gap5']}, con barre 9:30 e 10:00 {c['con_barre_gap5']} = {c['quota_gap5']*100:.1f}%.",
         f"Eventi con salto giornaliero oltre il 40% (divisioni di azioni o errori possibili, non tolti): {c['gap_oltre_40']}.", "",
         "| anno | eventi con barre | quota | con salto >= 5%: con barre | quota |", "|---|---|---|---|---|"]
    for a in range(2016, 2025):
        L.append(f"| {a} | {c['per_anno'].get(a, 0)} | {c['quota_per_anno'].get(a, float('nan'))*100:.0f}% | {c['per_anno_gap5'].get(a, 0)} | {c['quota_per_anno_gap5'].get(a, float('nan'))*100:.0f}% |")
    L += ["", f"Anni sotto 150 eventi con barre: {c['anni_sotto_150']} (con salto >= 5%: {c['anni_sotto_150_gap5']}). Il 2016 non ha gennaio (nessun universo).",
          f"**Esito: {'misurabile, la prova prosegue' if c['misurabile'] else 'NON misurabile (soglia di arresto)'}.**"]
    (RIS / "controllo_dati.md").write_text("\n".join(L) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ eventi di una variante
def matrici_ritorno(M: Mondo, uscita: str):
    ex = M.O12 if uscita == "A" else M.C12
    sp_ex = M.sp_O12 if uscita == "A" else M.sp_C12
    with np.errstate(divide="ignore", invalid="ignore"):
        ret = ex / M.O1 - 1.0
        rspy = sp_ex / M.sp_O1 - 1.0
    valido = np.isfinite(ret) & (M.O1 > 0) & (ex > 0)
    return ret, rspy, valido


def segnali(M: Mondo, ev: pd.DataFrame):
    """S e C di ogni evento (stesso ordine di ev)."""
    r, j = ev["r"].to_numpy(), ev["j"].to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        S = (M.O0[r, j] / M.PREV[r, j] - 1.0) - (M.sp_O0[r] / M.sp_prev[r] - 1.0)
        Cc = (M.C0[r, j] / M.O0[r, j] - 1.0) - (M.sp_C0[r] / M.sp_O0[r] - 1.0)
    return S, Cc


def scegli(M: Mondo, ev: pd.DataFrame, S, Cc, v: str) -> pd.DataFrame:
    T, conf, cmin, usc = VARIANTI[v]
    ret, rspy, valido = matrici_ritorno(M, usc)
    r, j = ev["r"].to_numpy(), ev["j"].to_numpy()
    dire = np.sign(S)
    ok = np.isfinite(S) & np.isfinite(Cc) & (np.abs(S) >= T) & (dire != 0) & M.INS[r, j] & valido[r, j] & np.isfinite(rspy[r])
    ok &= (dire > 0) | M.VEND[j]
    if conf:
        ok &= (np.sign(Cc) == dire) & (np.abs(Cc) >= cmin)
    x = pd.DataFrame({"r": r, "j": j, "d": dire, "S": S, "C": Cc})[ok].reset_index(drop=True)
    return x


def conti_giorno(M: Mondo, r, d, ret, rspy_giorno, comm=COMM_M) -> pd.DataFrame:
    """Dagli eventi (giorno r, verso d, rendimento ret del titolo) ai conti giornalieri. Tetti 100% per lato, SPY = opposto della somma con segno."""
    n = M.n
    lungo, corto = (d > 0), (d < 0)
    Lw = np.bincount(r, PESO * lungo, n)
    Sw = np.bincount(r, PESO * corto, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        fl = np.where(Lw > TETTO, TETTO / Lw, 1.0)
        fs = np.where(Sw > TETTO, TETTO / Sw, 1.0)
    w = PESO * np.where(lungo, fl[r], fs[r])
    lordo_t = np.bincount(r, w * d * ret, n)
    esp = np.bincount(r, w * d, n)
    h = -esp
    lordo_spy = h * np.nan_to_num(rspy_giorno)
    vt = np.bincount(r, w, n)
    wc = np.bincount(r, w * corto, n)
    costo = {}
    for nome, c in (("m", comm), ("l", COMM_L), ("1", COMM_01)):
        costo[nome] = 2 * (c + SLIP_T) * vt + SEC * vt + np.abs(h) * (2 * (c + SLIP_S) + SEC)
    pres = {k: (wc + np.where(h < 0, -h, 0.0)) * v / GIORNI for k, v in PREST.items()}
    return pd.DataFrame({"lordo": lordo_t + lordo_spy, "lordo_titoli": lordo_t, "lordo_spy": lordo_spy, "costo_m": costo["m"], "costo_l": costo["l"],
                         "costo_01": costo["1"], "prest_2": pres["2%"], "prest_0": pres["0%"], "prest_3": pres["3%"],
                         "n_lunghi": np.bincount(r, lungo, n), "n_corti": np.bincount(r, corto, n), "valore": vt, "esp": esp}, index=M.cal)


def serie_variante(M: Mondo, ev: pd.DataFrame, S, Cc, v: str):
    x = scegli(M, ev, S, Cc, v)
    ret, rspy, _ = matrici_ritorno(M, VARIANTI[v][3])
    rr = ret[x["r"].to_numpy(), x["j"].to_numpy()]
    d = conti_giorno(M, x["r"].to_numpy(), x["d"].to_numpy(), rr, rspy)
    return d.iloc[1:], x.assign(ret=rr)


# ------------------------------------------------------------------ controllo a caso
def prepara_caso(M: Mondo, x: pd.DataFrame):
    """Per ogni giorno, elenco dei titoli validi lunghi e corti (universo, barre, vendibile se corto)."""
    ret, rspy, valido = matrici_ritorno(M, "B")
    base = M.INS & valido
    lunghi = [np.flatnonzero(base[i]) for i in range(M.n)]
    corti = [np.flatnonzero(base[i] & M.VEND) for i in range(M.n)]
    return ret, rspy, lunghi, corti


def sharpe_netto(d: pd.DataFrame) -> float:
    return E.sharpe(d["lordo"] - d["costo_m"] - d["prest_2"])


def controllo_a_caso(M: Mondo, x: pd.DataFrame, n: int):
    ret, rspy, lunghi, corti = prepara_caso(M, x)
    rng = np.random.default_rng(SEME)
    r, d = x["r"].to_numpy(), x["d"].to_numpy()
    out = np.empty(n)
    liste = [(lunghi[i] if dd > 0 else corti[i]) for i, dd in zip(r, d)]
    ok = np.array([len(l) > 0 for l in liste])
    r, d, liste = r[ok], d[ok], [l for l, o in zip(liste, ok) if o]
    cnt = np.array([len(l) for l in liste])
    for k in range(n):
        idx = np.minimum((rng.random(len(r)) * cnt).astype(int), cnt - 1)
        j = np.array([liste[i][idx[i]] for i in range(len(r))])
        dd = conti_giorno(M, r, d, ret[r, j], rspy).iloc[1:]
        out[k] = sharpe_netto(dd)
    return out, int((~ok).sum())


# ------------------------------------------------------------------ esame (come la 97)
def sconto_e_confronto(nome, x, c, spy_r, tutti) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p10 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    sconto = C.soglia_sharpe(sr_prove, N_SCONTO)
    p_spy_s = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=msp["sharpe"] + sconto)
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p10 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=10 {p10:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f}; con sconto {p_spy_s:.2f})")
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    xo, so = x - c.reindex(x.index), spy_r.reindex(x.index) - c.reindex(x.index)
    beta = float(np.cov(xo, so)[0, 1] / np.var(so, ddof=1))
    corr = float(np.corrcoef(xo, so)[0, 1])
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "volatilita": m["volatilita"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto10": p10, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "prob_battere_spy": p_spy,
            "prob_battere_spy_con_sconto": p_spy_s, "soglia_sconto": sconto, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_oltre": msp["annuo_composto"],
            "discesa_spy": msp["discesa_max"], "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg,
            "beta_spy": beta, "corr_spy": corr, "motivi": motivi, "passa": not motivi}


def misure_xo(s: pd.Series) -> dict:
    m = E.misure(s)
    return {"sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"]}


# ------------------------------------------------------------------ registro
def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit() -> str:
    try:
        c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        c = "?"
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    for f in (REGISTRO, RIS / "varianti.csv"):
        nuovo = not f.exists()
        with f.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLONNE)
            if nuovo:
                w.writeheader()
            w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(nome, par, r, ops, seme="nessuno", errore=None, controllo=False, note="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 100, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]),
            "prob_sconto10": _f(r["prob_sconto10"]), "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N99": _f(r["prob_altri_N"]["N=99"]),
            "prob_battere_spy": _f(r["prob_battere_spy"]), "prob_battere_spy_con_sconto": _f(r["prob_battere_spy_con_sconto"]),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True, n_caso: int = N_CASO, solo_copertura: bool = False):
    RIS.mkdir(exist_ok=True)
    M = Mondo()
    ev = eventi_grezzi(M)
    cop = copertura(M, ev)
    scrivi_controllo(cop)
    print(f"eventi {cop['eventi']}, con barre {cop['con_barre']} ({cop['quota']*100:.0f}%), salto>=5%: {cop['eventi_gap5']} con barre {cop['quota_gap5']*100:.0f}%; "
          f"anni sotto 150: {cop['anni_sotto_150']}/{cop['anni_sotto_150_gap5']}; orario sbagliato {cop['ora_non_prima_9_30']}; misurabile {cop['misurabile']}")
    if solo_copertura:
        return
    if not cop["misurabile"]:
        print("NON misurabile: ci si ferma (soglia di arresto delle regole).")
        if registrare:
            for v in VARIANTI:
                registra(riga_da(v, {"descrizione": DESC[v]}, None, 0, errore="non misurabile: copertura sotto la soglia di arresto"))
        return
    S, Cc = segnali(M, ev)
    cal = M.cal
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    spy_r = M.spy_r.iloc[1:]
    sim, ope, errori = {}, {}, {}
    for v in ("V1", "V2", "V3", "V4", "V5"):
        try:
            sim[v], ope[v] = serie_variante(M, ev, S, Cc, v)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = list(sim)
    netto = lambda d, cost="m", pr="2": d["lordo"] - d["costo_" + cost] - d["prest_" + pr]
    caso = None
    try:
        sh_caso, saltati = controllo_a_caso(M, ope["V2"], n_caso)
        sh = {v: E.sharpe(netto(sim[v])) for v in fin}
        p95 = float(np.percentile(sh_caso, 95))
        m14 = [v for v in ("V1", "V2", "V3", "V4") if v in sh]
        caso = {"mediana": float(np.median(sh_caso)), "p5": float(np.percentile(sh_caso, 5)), "p95": p95, "min": float(sh_caso.min()), "max": float(sh_caso.max()),
                "sharpe": sh, "rango": {v: float((sh_caso < s).mean()) for v, s in sh.items()}, "estrazioni": n_caso, "eventi_senza_titoli": saltati,
                "migliore_1_4": max(m14, key=sh.get), "migliore_sopra_p95": bool(max(sh[v] for v in m14) > p95)}
        pd.DataFrame({"sharpe_oltre_contanti": sh_caso}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    except Exception as e:
        errori["V6"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(netto(sim[v])), "giorni": len(sim[v])} for v in fin]
    ris, accanto = {}, {}
    r0, j0 = None, None
    for v in fin:
        try:
            d, x = sim[v], ope[v]
            c_v = c_all.reindex(d.index)
            xx = c_v + netto(d)
            ris[v] = sconto_e_confronto(v, xx, c_v, spy_r, tutti)
            if caso and v == caso["migliore_1_4"] and not caso["migliore_sopra_p95"]:
                ris[v]["motivi"].append(f"la migliore fra 1 e 4 ({v}) non supera il 95 percentile del controllo ({ris[v]['sharpe']:.2f} contro {caso['p95']:.2f})")
                ris[v]["passa"] = False
            ris[v]["controllo_p95"] = caso["p95"] if caso else None
            ris[v]["rango_controllo"] = caso["rango"][v] if caso else None
            spy_o = spy_r.reindex(d.index) - c_v
            ann = lambda s: float(s.mean() * GIORNI)
            ne = len(x)
            r, j = x["r"].to_numpy(), x["j"].to_numpy()
            dd = x["d"].to_numpy()
            ret, rspy, _ = matrici_ritorno(M, VARIANTI[v][3])
            rs = rspy[r]
            eccesso = dd * (x["ret"].to_numpy() - rs)                       # per evento, un lato del titolo contro lo SPY
            # quota del movimento (da chiusura di ieri a uscita) gia' fatta alle 10:00
            usc = (M.O12 if VARIANTI[v][3] == "A" else M.C12)[r, j]
            mov_10 = dd * (M.O1[r, j] / M.PREV[r, j] - 1.0)
            mov_tot = dd * (usc / M.PREV[r, j] - 1.0)
            costo_tot = d["costo_m"] + d["prest_2"]
            accanto[v] = {
                "eventi": ne, "eventi_per_anno": {int(a): int((M.cal[r].year == a).sum()) for a in range(2016, 2025)},
                "lordo_titoli_bp_per_evento": float(np.mean(dd * x["ret"].to_numpy()) * 1e4), "lordo_contro_spy_bp_per_evento": float(np.mean(eccesso) * 1e4),
                "lordo_lunghi_bp": float(np.mean((dd * x["ret"].to_numpy())[dd > 0]) * 1e4) if (dd > 0).any() else float("nan"),
                "lordo_corti_bp": float(np.mean((dd * x["ret"].to_numpy())[dd < 0]) * 1e4) if (dd < 0).any() else float("nan"),
                "eventi_lunghi": int((dd > 0).sum()), "eventi_corti": int((dd < 0).sum()),
                "costo_bp_per_valore": float(d["costo_m"].sum() / d["valore"].sum() * 1e4), "prestito_bp_per_valore": float(d["prest_2"].sum() / d["valore"].sum() * 1e4),
                "lordo_bp_per_valore": float(d["lordo"].sum() / d["valore"].sum() * 1e4),
                "lordo_sharpe": E.sharpe(d["lordo"]), "lordo_annuo_somma": ann(d["lordo"]), "costo_annuo": ann(d["costo_m"]), "prestito_annuo": ann(d["prest_2"]),
                "limite": misure_xo(netto(d, "l")), "comm_001": misure_xo(netto(d, "01")), "prestito_0": misure_xo(netto(d, "m", "0")), "prestito_3": misure_xo(netto(d, "m", "3")),
                "per_anno": {int(a): {"lordo": float(g["lordo"].sum()), "costi": float((g["costo_m"] + g["prest_2"]).sum()), "netto": float(netto(g).sum())} for a, g in d.groupby(d.index.year)},
                "anni_2018_2020_2022": {y: {"variante": float((1 + netto(d)[d.index.year == y]).prod() - 1), "spy": float((1 + spy_o[spy_o.index.year == y]).prod() - 1)} for y in (2018, 2020, 2022)},
                "sharpe_2016_2019": E.sharpe(netto(d)[d.index.year <= 2019]), "sharpe_2020_2024": E.sharpe(netto(d)[d.index.year >= 2020]),
                "quota_movimento_fatta_alle_10": float(np.nanmean(mov_10) / np.nanmean(mov_tot)) if np.nanmean(mov_tot) != 0 else float("nan"),
                "movimento_medio_fino_alle_10_bp": float(np.nanmean(mov_10) * 1e4), "movimento_medio_totale_bp": float(np.nanmean(mov_tot) * 1e4),
                "giorni_operativi": int(((d["n_lunghi"] + d["n_corti"]) > 0).sum()), "costo_bp_giorno": float(costo_tot.mean() * 1e4)}
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    ser = pd.DataFrame(index=cal[1:])
    for v in fin:
        ser[f"oltre_contanti_{v}"] = netto(sim[v])
        ser[f"lordo_{v}"] = sim[v]["lordo"]
        ser[f"costo_{v}"] = sim[v]["costo_m"] + sim[v]["prest_2"]
    ser["SPY_tenuto_oltre_contanti"] = spy_r - c_all.reindex(spy_r.index)
    ser["contanti"] = c_all.reindex(spy_r.index)
    vault.controlla_serie(ser)
    ser.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    pd.concat([o.assign(variante=v) for v, o in ope.items()]).assign(data=lambda t: cal[t["r"].to_numpy()], simbolo=lambda t: [M.simboli[k] for k in t["j"]]) \
        .drop(columns=["r", "j"]).to_csv(RIS / "eventi_scelti.csv.gz", index=False)
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "accanto": accanto, "copertura": cop, "errori": errori}, indent=1, ensure_ascii=False, default=str),
                                       encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": DESC[v], "T": VARIANTI[v][0], "conferma": VARIANTI[v][1], "C_min": VARIANTI[v][2], "uscita": VARIANTI[v][3], "commissione": COMM_M, "scarto_titoli": SLIP_T,
               "scarto_spy": SLIP_S, "sec_vendite": SEC, "prestito": PREST["2%"], "peso": PESO, "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            if caso is None:
                if registrare:
                    registra(riga_da(v, par, None, 0, errore=errori.get("V6", "?")))
                continue
            rg = {"giorni": len(cal) - 1, "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                  "t_robusto": float("nan"), "prob_sconto10": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=99": float("nan")}, "prob_battere_spy": float("nan"),
                  "prob_battere_spy_con_sconto": float("nan"), "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = (f"Sharpe mediano delle {n_caso} estrazioni; p5 {caso['p5']:.3f}; p95 {caso['p95']:.3f}; min {caso['min']:.3f}; max {caso['max']:.3f}; "
                    + "; ".join(f"{k} rango {q:.3f}" for k, q in caso["rango"].items()))
            if registrare:
                registra(riga_da(v, par, rg, 0, seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            if registrare:
                a = accanto[v]
                note = (f"limite Sharpe {a['limite']['sharpe']:.2f}; commissione 0,01% {a['comm_001']['sharpe']:.2f}; prestito 0% {a['prestito_0']['sharpe']:.2f}, "
                        f"3% {a['prestito_3']['sharpe']:.2f}; lordo Sharpe {a['lordo_sharpe']:.2f}")
                registra(riga_da(v, par, ris[v], a["eventi"], note=note))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        a = accanto[v]
        print(f"{v}: ev {a['eventi']} sharpe {rs['sharpe']:.2f} (lordo {a['lordo_sharpe']:.2f}) annuo {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p10 {rs['prob_sconto10']:.2f} spy {rs['prob_battere_spy']:.2f} neg {rs['anni_non_positivi']} {'passa' if rs['passa'] else 'no'}")
    if ris:
        r_ = ris[next(iter(ris))]
        print(f"SPY: sharpe {r_['sharpe_spy']:.2f} annuo {r_['annuo_composto_spy_oltre']*100:.1f}% dd {r_['discesa_spy']*100:.0f}%")
    if caso:
        print(f"caso ({n_caso}): mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} rango {({k: round(q, 2) for k, q in caso['rango'].items()})}")
    print("errori", errori)


if __name__ == "__main__":
    poche = "--poche" in sys.argv
    principale(registrare=not ("--prova" in sys.argv or poche), n_caso=20 if poche else N_CASO, solo_copertura="--copertura" in sys.argv)
