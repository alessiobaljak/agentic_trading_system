"""Prova 315: ordine in attesa attorno al pagamento del funding, quando il funding è estremo (idea 348).

Regole: research/programma7/TRECENTOQUINDICESIMA.md, con la sezione «Chiuso prima del calcolo». Periodo: solo 2021-2024.

Uso:
    python3 -m research.programma7.trecentoquindicesima scarica   # candele al minuto e cancello (nessun rendimento)
    python3 -m research.programma7.trecentoquindicesima calcola   # tre varianti, controlli, esame, registro
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import sys
import threading
import time
from collections import Counter

import numpy as np
import pandas as pd
import requests

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast
from research.programma6 import seconda as sc
from research.programma6 import terza as te
from research.programma6.esclusi import ESCLUSI
from research.src import prove, vault

ID = "trecentoquindicesima"
RIS = sc.RADICE / "research" / "programma7" / f"risultati_{ID}"
DEST = sc.RADICE / "research" / "data" / "p315"
URL = "https://data.binance.vision/data/futures/um/daily/klines/{s}/1m/{s}-1m-{d}.zip"

SOGLIA, MONETE, TETTO, QUOTA, CAPITALE = 0.001, 100, 5, 0.20, 1000.0
MAKER, TAKER = 0.0002, 0.0005
SEVERO = 0.0005
STABILI = {b + "USDT" for b in ("USDC", "BUSD", "TUSD", "FDUSD", "USDP")}
GRANDI = {"BTCUSDT", "ETHUSDT", "SOLUSDT"}
MINIMI = {"BTCUSDT": 100.0, "ETHUSDT": 20.0}
G0 = sc.giorno(2021, 1, 1)
ULTIMO_GIORNO = vault.GIORNO_FINE
FINE_MIN = (ULTIMO_GIORNO + 1) * 1440 - 1          # minuto di apertura delle 23:59 del 31 dicembre 2024
# finestra [a, z) sui minuti di apertura rispetto a T, uscita a tempo x
FINESTRE = {"A": (-60, 0, 60), "B": (1, 60, 120), "C": (-60, -5, -3)}
FINESTRE_RITARDO = {"A": (-59, 1, 61), "B": (2, 61, 121), "C": (-59, -4, -2)}
P0_REL = {"A": -61, "B": -1, "C": -61}             # minuto di apertura della candela di riferimento
SPOSTAMENTO = 120
ANNI = (2021, 2022, 2023, 2024)

ATTESI = {"AC_eventi": (12269, 1406, 1108, 1073), "AC_tetto": (2091, 1275, 1107, 824), "B_tetto": (2087, 1277, 1105, 810)}


# ---------------------------------------------------------------------------
# eventi
# ---------------------------------------------------------------------------

def eventi():
    """Gli eventi di A e C (giorno di T-60) e di B (giorno di T), con il tetto di 5 per regolamento, e i regolamenti."""
    pan = vault.pannello_sviluppo()
    t0, C, V, nomi = pan["t0"], pan["close"], pan["quote_volume"], pan["simboli"]
    T, S = C.shape
    base = [sc.simbolo_base(n, pan.get("rilanci")) for n in nomi]
    vdf = pd.DataFrame(V)
    med = vdf.where(vdf > 0).rolling(30, min_periods=30).median().shift(1).to_numpy()
    ok = np.isfinite(med)
    for j, (b, _, _) in enumerate(base):
        if b in ESCLUSI or b in STABILI or b in ("BTCDOMUSDT", "DEFIUSDT"):
            ok[:, j] = False
    U = np.zeros((T, S), bool)
    for i in range(T):
        c = np.flatnonzero(ok[i])
        U[i, c[np.argsort(-med[i, c], kind="stable")][:MONETE]] = True
    with np.errstate(all="ignore"):
        lr = pd.DataFrame(np.log(C)).diff()
    s = (lr.rolling(30, min_periods=30).std().shift(1) / np.sqrt(24)).to_numpy()

    fine_ms = (ULTIMO_GIORNO + 1) * 86_400_000
    reg, righe = {}, []
    for j, (b, dal, al) in enumerate(base):
        a = sc._regolamenti(b, api=False)[0]
        a = a[a.ts < fine_ms].sort_values("ts")
        h = np.rint(a.ts.to_numpy() / 3_600_000).astype(np.int64)
        f = a.tasso.to_numpy()
        reg.setdefault(b, dict(zip(h.tolist(), f.tolist())))
        for k in range(1, len(h)):
            g = h[k] // 24
            if (dal is not None and g < dal) or (al is not None and g >= al):
                continue
            nxt = h[k + 1] - h[k] if k + 1 < len(h) else 0
            righe.append((int(h[k]), j, b, float(f[k - 1]), float(f[k]), int(h[k] - h[k - 1]), int(nxt)))
    E = pd.DataFrame(righe, columns="h j sym fp ft gap dopo".split())
    E = E[E.h >= G0 * 24]

    out = {}
    for nome, anticipo, campo in (("AC", 3600, "fp"), ("B", 0, "ft")):
        d = ((E.h * 3600 - anticipo) // 86400 - t0).to_numpy()
        j = E.j.to_numpy()
        m = (d >= 0) & (d < T)
        sel = np.zeros(len(E), bool)
        sel[m] = U[d[m], j[m]]
        sel &= E[campo].abs().to_numpy() >= SOGLIA - 1e-12
        X = E[sel].copy()
        d2 = d[sel]
        X["F"] = X[campo]
        X["vol"] = med[d2, X.j.to_numpy()]
        X["s"] = s[d2, X.j.to_numpy()]
        X["anno"] = pd.to_datetime(X.h * 3600, unit="s").dt.year
        X["ab"] = X.F.abs()
        cap = X.sort_values(["h", "ab", "vol"], ascending=[True, False, False]).groupby("h").head(TETTO)
        out[nome] = (X, cap.reset_index(drop=True))
    return out, reg


# ---------------------------------------------------------------------------
# candele al minuto
# ---------------------------------------------------------------------------

def coppie(cap: pd.DataFrame, a: int, b: int) -> set:
    o = set()
    for sym, h in zip(cap.sym, cap.h):
        for m in range((h * 60 + a) // 1440, (h * 60 + b) // 1440 + 1):
            if G0 - 1 <= m <= ULTIMO_GIORNO:
                o.add((sym, int(m)))
    return o


def necessarie(ev) -> list:
    A, B = ev["AC"][1], ev["B"][1]
    o = coppie(A, -61, 61) | coppie(B, -1, 121)
    o |= coppie(A, -61 + SPOSTAMENTO, 61 + SPOSTAMENTO) | coppie(B, -1 + SPOSTAMENTO, 121 + SPOSTAMENTO)
    return sorted(o)


def percorso(s: str, g: int):
    return DEST / s / f"{s}-1m-{sc.data(g)}.zip"


_loc = threading.local()


def scarica_uno(x) -> int:
    s, g = x
    assert g <= ULTIMO_GIORNO
    p = percorso(s, g)
    if p.exists():
        return 200
    sess = getattr(_loc, "s", None) or requests.Session()
    _loc.s = sess
    for _ in range(4):
        try:
            r = sess.get(URL.format(s=s, d=sc.data(g)), timeout=60)
            if r.status_code == 404:
                return 404
            if r.status_code == 200 and len(r.content) == int(r.headers.get("content-length", len(r.content))):
                p.parent.mkdir(parents=True, exist_ok=True)
                tmp = p.with_suffix(".parte")
                tmp.write_bytes(r.content)
                tmp.replace(p)
                return 200
        except requests.RequestException:
            pass
        time.sleep(3)
    return -1


class Minuti:
    """Le candele al minuto dai file scaricati: array di 1.440 righe (apertura, massimo, minimo, chiusura, volume) per giorno."""

    def __init__(self):
        self.cache = {}
        self.fuori_elenco = 0

    def giorno(self, s: str, g: int):
        k = (s, g)
        if k not in self.cache:
            p = percorso(s, g)
            if not p.exists():
                self.cache[k] = None
            else:
                df = m5._csv_da_zip(p, m5.KLINE)
                ms = m5._ms(df["open_time"]).to_numpy(np.int64)
                i = ms // 60_000 - g * 1440
                m = (i >= 0) & (i < 1440)
                a = np.full((1440, 5), np.nan)
                a[i[m]] = df[["open", "high", "low", "close", "volume"]].to_numpy(float)[m]
                self.cache[k] = a
        return self.cache[k]

    def candela(self, s: str, m: int):
        """La candela che apre al minuto m (dall'epoca), solo se esiste e ha volume; altrimenti None."""
        if m > FINE_MIN:
            return None
        a = self.giorno(s, m // 1440)
        if a is None:
            return None
        r = a[m % 1440]
        return r if r[4] > 0 else None

    def chiusura_fino_a(self, s: str, m: int):
        """L'ultima chiusura con volume fino al minuto m compreso."""
        m = min(m, FINE_MIN)
        for k in range(m, m - 2880, -1):
            r = self.candela(s, k)
            if r is not None:
                return r[3]
        return None


# ---------------------------------------------------------------------------
# un ordine
# ---------------------------------------------------------------------------

def simula(M: Minuti, reg: dict, ev, var: str, ritardo=False, severo=False, sposta=0, note: Counter | None = None):
    """Un ordine: None se i dati dell'evento mancano, {'riempito': False} se non si riempie, altrimenti l'operazione per
    unità di valore dell'ordine (lordo, spese, funding pagato, minimo non realizzato)."""
    s, T = ev.sym, ev.h * 60 + sposta
    r0 = M.candela(s, T + P0_REL[var])
    if not np.isfinite(ev.s) or r0 is None:
        return None
    lato = (1 if ev.F > 0 else -1) * (-1 if var == "B" else 1)
    d = abs(ev.F) + ev.s
    P0 = r0[3]
    L = P0 * (1 - lato * d)
    a, z, x = (FINESTRE_RITARDO if ritardo else FINESTRE)[var]
    a, z, x = T + a, T + z, T + x
    marg = SEVERO if severo else 0.0

    def oltre(prezzo, livello, verso):
        """verso -1: il prezzo passa sotto il livello; +1: sopra. Severo: di almeno lo 0,05%."""
        if severo:
            return prezzo <= livello * (1 - marg) if verso < 0 else prezzo >= livello * (1 + marg)
        return prezzo < livello if verso < 0 else prezzo > livello

    m_in = None
    for m in range(a, z):
        c = M.candela(s, m)
        if c is not None and oltre(c[2] if lato > 0 else c[1], L, -lato):
            m_in, c_in = m, c
            break
    base = {"evento": ev.h, "sym": s, "var": var, "lato": lato, "F": ev.F, "d": d, "messo": a}
    if m_in is None:
        return {**base, "riempito": False}
    E = L
    stop = E * (1 - lato * d)

    def toccato_stop(c):
        return c[2] <= stop if lato > 0 else c[1] >= stop

    def oltre_stop(p):
        return p <= stop if lato > 0 else p >= stop

    peggiore = E
    uscita = tipo = m_out = None
    if not ritardo:
        peggiore = c_in[2] if lato > 0 else c_in[1]
        if toccato_stop(c_in):
            uscita, tipo, m_out = (c_in[0] if oltre_stop(c_in[0]) else stop), "stop", m_in
    primo_attivo = m_in + (2 if ritardo else 1)
    if uscita is None:
        for m in range(m_in + 1, x):
            c = M.candela(s, m)
            if c is None:
                continue
            estremo = c[2] if lato > 0 else c[1]
            if m >= primo_attivo:
                if toccato_stop(c):
                    uscita, tipo, m_out = (c[0] if oltre_stop(c[0]) else stop), "stop", m
                elif oltre(c[1] if lato > 0 else c[2], P0, lato):
                    uscita, tipo, m_out = P0, "obiettivo", m
            peggiore = min(peggiore, estremo) if lato > 0 else max(peggiore, estremo)
            if uscita is not None:
                break
    if uscita is None:
        for m in range(x, min(x + 1440, FINE_MIN + 1)):
            c = M.candela(s, m)
            if c is not None:
                m_out = m
                if oltre(c[0], P0, lato):
                    uscita, tipo = P0, "obiettivo"
                else:
                    uscita, tipo = c[0], "tempo"
                if m > x and note is not None:
                    note["uscita a tempo rimandata (minuto senza volume)"] += 1
                break
        if uscita is None:
            uscita, tipo, m_out = M.chiusura_fino_a(s, x), "ultima chiusura", min(x, FINE_MIN)
            if note is not None:
                note["chiusura sull'ultimo prezzo"] += 1
    if tipo == "stop":
        # oltre lo stop non si è più in posizione
        peggiore = uscita
    else:
        peggiore = min(peggiore, uscita) if lato > 0 else max(peggiore, uscita)

    q = 1.0 / E                                     # quantità per unità di valore
    if tipo == "obiettivo":
        x_eff, spese = uscita, MAKER + MAKER * q * uscita
    else:
        scarto = 0.0001 if s in GRANDI else 0.0002
        x_eff = uscita * (1 - lato * scarto)
        spese = MAKER + TAKER * q * x_eff + q * abs(x_eff - uscita)
    lordo = lato * (uscita - E) * q

    T_h = T // 60
    fund, n_reg = 0.0, 0
    if var == "A" and not sposta:
        ore = [T_h] if (m_in < T <= m_out) else []
    else:
        istante_escluso = tipo != "stop"            # uscita a tempo (o obiettivo) all'apertura dell'istante
        ore = [h for h in range(m_in // 60, m_out // 60 + 1)
               if h in reg[s] and m_in < h * 60 and (h * 60 < m_out or (h * 60 == m_out and not (m_out == x and istante_escluso)))]
    for h in ore:
        c = M.candela(s, h * 60)
        p = c[0] if c is not None else M.chiusura_fino_a(s, h * 60 - 1)
        fund += lato * reg[s][h] * q * p            # positivo = pagato
        n_reg += 1
    return {**base, "riempito": True, "entrata": m_in, "uscita": m_out, "tipo": tipo, "E": E, "X": uscita, "P0": P0,
            "lordo": lordo, "spese": spese, "funding": -fund, "regolamenti": n_reg,
            "netto": lordo - spese - fund,
            "peggio": lato * (peggiore - E) * q - MAKER}


# ---------------------------------------------------------------------------
# il conto
# ---------------------------------------------------------------------------

def conto(ordini: list):
    """Gli ordini in ordine di tempo sul conto da 1.000 USDT: capitale del momento solo sul guadagno chiuso."""
    ordini = sorted(ordini, key=lambda o: (o["messo"], o["evento"]))
    aperte, chiuso, ops = [], CAPITALE, []
    conta = Counter()
    esposizione = 0.0
    for o in ordini:
        t = o["messo"]
        restano = []
        for p in aperte:
            if p["uscita"] < t or (p["uscita"] == t and p["tipo"] != "stop"):
                chiuso += p["usdt_netto"]
            else:
                restano.append(p)
        aperte = restano
        valore = QUOTA * chiuso
        if valore < MINIMI.get(o["sym"], 5.0):
            conta["sotto il minimo"] += 1
            continue
        conta["messi"] += 1
        if not o["riempito"]:
            continue
        o = dict(o, valore=valore, usdt_netto=valore * o["netto"], usdt_lordo=valore * o["lordo"],
                 usdt_spese=valore * o["spese"], usdt_funding=valore * o["funding"])
        aperte.append(o)
        ops.append(o)
        esposizione = max(esposizione, sum(p["valore"] for p in aperte if p["uscita"] >= o["entrata"]) / chiuso)
    return pd.DataFrame(ops), conta, esposizione


def serie(ops: pd.DataFrame):
    """Giorni (guadagno nel giorno di uscita sul capitale a inizio giorno) e settimane composte dal 4 gennaio 2021."""
    idx = np.arange(G0 - 1, ULTIMO_GIORNO + 1)
    d = pd.DataFrame(0.0, index=idx, columns=["netto", "lordo", "spese", "funding"])
    usdt = pd.DataFrame(0.0, index=idx, columns=["netto", "lordo", "spese", "funding"])
    if len(ops):
        g = ops.assign(giorno=ops.uscita // 1440).groupby("giorno")[["usdt_netto", "usdt_lordo", "usdt_spese", "usdt_funding"]].sum()
        usdt.loc[g.index] = g.to_numpy()
    inizio = CAPITALE + usdt.netto.cumsum().shift(1, fill_value=0.0)
    d = usdt.div(inizio, axis=0)
    lun = sc.giorno(2021, 1, 4)
    fine = sc.giorno(2024, 12, 29)
    w = d[(d.index >= lun) & (d.index <= fine)]
    chiave = lun + (w.index - lun) // 7 * 7
    sett = pd.DataFrame({"netto": (1 + w.netto).groupby(chiave).prod() - 1,
                         "lordo": w.lordo.groupby(chiave).sum(), "spese": w.spese.groupby(chiave).sum(),
                         "funding": w.funding.groupby(chiave).sum()})
    sett.index.name = "lunedi"
    d.index.name = "giorno"
    return d, sett


def discesa_peggiori(ops: pd.DataFrame) -> float:
    """La discesa più grande contando, per ogni regolamento, tutte le posizioni insieme al loro prezzo peggiore."""
    if not len(ops):
        return 0.0
    eq = picco = CAPITALE
    peggio = 0.0
    for _, g in ops.sort_values("evento").groupby("evento"):
        giu = float((g.valore * np.minimum(g.peggio, g.netto)).sum())
        peggio = min(peggio, (eq + giu) / picco - 1)
        eq += float(g.usdt_netto.sum())
        picco = max(picco, eq)
        peggio = min(peggio, eq / picco - 1)
    return float(peggio)


def riassunto_ops(ops: pd.DataFrame) -> dict:
    if not len(ops):
        return {"riempiti": 0}
    v, p = ops[ops.netto > 0], ops[ops.netto <= 0]
    return {"riempiti": int(len(ops)), "durata_media_minuti": float((ops.uscita - ops.entrata).mean()),
            "quota_vinte": float(len(v) / len(ops)),
            "vincita_media": float(v.netto.mean()) if len(v) else 0.0, "perdita_media": float(p.netto.mean()) if len(p) else 0.0,
            "netto_medio": float(ops.netto.mean()), "costo_medio": float(ops.spese.mean()),
            "uscite": {k: int(n) for k, n in ops.tipo.value_counts().items()},
            "regolamenti_attraversati": int(ops.regolamenti.sum()),
            "peggiori": [dict(sym=r.sym, ora=str(pd.to_datetime(r.entrata * 60, unit="s")), netto=float(r.netto),
                              sul_conto=float(r.netto * QUOTA), tipo=r.tipo) for r in ops.nsmallest(5, "netto").itertuples()]}


def misura(ops, conta, esposizione, saltati: Counter, per_anno_saltati) -> tuple:
    d, w = serie(ops)
    anno_g = pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year
    anno_o = pd.to_datetime(ops.uscita * 60, unit="s").dt.year if len(ops) else pd.Series(dtype=int)
    anni = {}
    for a in ANNI:
        g = d[anno_g == a]
        anni[a] = dict(netto_composto=float((1 + g.netto).prod() - 1), netto=float(g.netto.sum()), lordo=float(g.lordo.sum()),
                       spese=float(g.spese.sum()), funding=float(g.funding.sum()),
                       netto_esame=ast.per_anno(w.netto).get(a), **riassunto_ops(ops[anno_o == a] if len(ops) else ops))
    eq = np.r_[1.0, np.cumprod(1 + d.netto.to_numpy())]
    r = dict(totale=riassunto_ops(ops), anni=anni, settimane=te.numeri_settimana(w.netto),
             netto_composto=float(eq[-1] - 1), discesa_giorni=float((eq / np.maximum.accumulate(eq) - 1).min()),
             discesa_prezzi_peggiori=discesa_peggiori(ops), ordini_messi=int(conta["messi"]),
             sotto_minimo=int(conta["sotto il minimo"]), saltati=dict(saltati), saltati_per_anno=per_anno_saltati,
             esposizione_massima=float(esposizione))
    if len(ops):
        r["per_segno_funding"] = {("positivo" if k else "negativo"):
                                  dict(n=int(len(g)), netto=float((g.netto * QUOTA).sum()), lato="comprato" if g.lato.iloc[0] > 0 else "venduto")
                                  for k, g in ops.groupby(ops.F > 0)}
    return r, d, w


def giro(M, reg, cap, var, **kw):
    note, saltati, per_anno = Counter(), Counter(), Counter()
    sposta = kw.get("sposta", 0)
    ordini = []
    for ev in cap.itertuples():
        if sposta and (ev.gap == 2 or ev.dopo == 2):
            saltati["moneta a 2 ore tolta dal riferimento"] += 1
            continue
        o = simula(M, reg, ev, var, note=note, **kw)
        if o is None:
            saltati["manca s" if not np.isfinite(ev.s) else "manca il minuto di riferimento"] += 1
            per_anno[int(ev.anno)] += 1
            continue
        ordini.append(o)
    saltati.update(note)
    return ordini, saltati, dict(per_anno)


# ---------------------------------------------------------------------------
# cancello e calcolo
# ---------------------------------------------------------------------------

def cancello(ev, M) -> dict:
    out, ok = {}, True
    for nome, attesi in ATTESI.items():
        X, cap = ev[nome.split("_")[0]]
        df = X if nome.endswith("eventi") else cap
        c = df.anno.value_counts().to_dict()
        righe = []
        for a, att in zip(ANNI, attesi):
            sc_ = c.get(a, 0) / att - 1
            ok &= abs(sc_) <= 0.01
            righe.append((a, int(c.get(a, 0)), att, round(sc_, 4)))
        out[nome] = righe
    for var in "ABC":
        cap = ev["B" if var == "B" else "AC"][1]
        a, _, x = FINESTRE[var]
        manca = Counter()
        for e in cap.itertuples():
            T = e.h * 60
            file_manca = any(M.giorno(e.sym, g) is None for g in range((T + a) // 1440, min((T + x) // 1440, ULTIMO_GIORNO) + 1))
            if file_manca or M.candela(e.sym, T + P0_REL[var]) is None:
                manca[int(e.anno)] += 1
        n = cap.anno.value_counts().to_dict()
        out[f"{var}_senza_candele"] = {a: (int(manca[a]), round(manca[a] / n[a], 4)) for a in ANNI}
        ok &= all(manca[a] / n[a] <= 0.05 for a in ANNI)
    out["passa"] = bool(ok)
    return out


def scarica():
    ev, _ = eventi()
    lista = necessarie(ev)
    print("file necessari", len(lista), flush=True)
    esiti = Counter()
    mancanti = []
    with cf.ThreadPoolExecutor(4) as ex:
        for i, (x, r) in enumerate(zip(lista, ex.map(scarica_uno, lista))):
            esiti[r] += 1
            if r != 200:
                mancanti.append((x[0], sc.data(x[1]), r))
            if i % 500 == 0:
                print(i, dict(esiti), flush=True)
    print("esiti", dict(esiti), "mancanti", mancanti, flush=True)
    if esiti[-1]:
        raise SystemExit("scarico incompleto: rilanciare")
    c = cancello(ev, Minuti())
    c["file"] = dict(necessari=len(lista), mancanti=mancanti)
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "cancello.json").write_text(json.dumps(c, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(c, ensure_ascii=False))


def calcola():
    if not json.loads((RIS / "cancello.json").read_text())["passa"]:
        raise SystemExit("il cancello non passa")
    ev, reg = eventi()
    M = Minuti()
    da_fare = sys.argv[2] if len(sys.argv) > 2 else "ABC"      # per riprendere un giro interrotto
    tutto = json.loads((RIS / "misure.json").read_text()) if da_fare != "ABC" else {}
    for var in da_fare:
        cap = ev["B" if var == "B" else "AC"][1]
        r = {}
        for nome, kw in (("base", {}), ("ritardo", {"ritardo": True}), ("severo", {"severo": True}),
                         ("riferimento", {"sposta": SPOSTAMENTO})):
            ordini, saltati, pa = giro(M, reg, cap, var, **kw)
            ops, conta, esp = conto(ordini)
            mis, d, w = misura(ops, conta, esp, saltati, pa)
            r[nome] = mis
            if nome == "base":
                vault.controlla_serie(w.netto, "settimane")
                vault.controlla_serie(d.netto, "giorni")
                w.to_csv(RIS / f"settimane_{var}.csv.gz")
                d.to_csv(RIS / f"giorni_{var}.csv.gz")
                ops.to_csv(RIS / f"entrate_{var}.csv.gz", index=False)
                nomev = f"p315_{var}"
                es = ast.esame({nomev: w.netto}, [nomev])["candidate"][nomev]["in_vigore"]
                r["esame"] = es
            print(var, nome, "fatto", flush=True)
        tutto[var] = r
        (RIS / "misure.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=float) + "\n")
    registra_varianti()


def registra_varianti():
    """Le tre righe del registro dalle misure salvate."""
    tutto = json.loads((RIS / "misure.json").read_text())
    f = prove.CARTELLA / f"{ID}.csv"
    gia = set(pd.read_csv(f).id_variante) if f.exists() else set()      # il registro è in sola aggiunta: niente doppioni
    for var, r in tutto.items():
        if var in gia:
            continue
        b, es = r["base"], r["esame"]
        a, z, x = FINESTRE[var]
        prove.registra(ID, var,
                       dict(finestra=[a, z], uscita=x, soglia_funding=SOGLIA, monete=MONETE, tetto=TETTO, quota=QUOTA,
                            dal="2021-01-01", al="2024-12-31"),
                       "1m", b["totale"]["riempiti"],
                       dict(netto_composto=b["netto_composto"], netto_annuo=b["settimane"]["annuo"], sharpe=b["settimane"]["sharpe"],
                            discesa=b["discesa_giorni"], costo_medio=b["totale"].get("costo_medio"), esame=es),
                       "PROMETTENTE" if es.get("passerebbe", es.get("esito") == "PROMETTENTE") else "NON PROMETTENTE",
                       note="prova 315; codice non ancora committato al momento del calcolo", seme=0)


if __name__ == "__main__":
    {"scarica": scarica, "calcola": calcola, "registra": registra_varianti}[sys.argv[1]]()
