"""Prova 19: i segnali delle famiglie 1-10 (la 11 sta in auto.py). Ogni funzione restituisce un «piano»: le operazioni del segnale, uguali per la versione a mercato
e per la copia con ordine limite. Regole: REGOLE.md; letture: VERIFICA.md. Il segnale usa solo le barre fino a e-1; l'entrata e' all'apertura di e."""
from __future__ import annotations

import numpy as np

from stock.ricerca.prova_019.motore import AR, FINE, prima_vera

MIN_AZIONI = 20
QUOTA = 5


def _piano(r, e, lato, x=None, stop=None, target=None, target_add=None, peso=None, P=None, singolo=True):
    r = np.asarray(r)
    if peso is None:
        peso = 1.0 / P.Nu[P.day[r]] if singolo else 0.1
    return {"r": r, "e": np.asarray(e).astype(int), "lato": np.asarray(lato).astype(float), "x": None if x is None else np.asarray(x).astype(int),
            "stop": stop, "target": target, "target_add": target_add, "peso": peso}


def _sel(piano, ok):
    """Tiene solo le operazioni con ok vero."""
    out = {}
    for k, v in piano.items():
        out[k] = v[ok] if isinstance(v, np.ndarray) and v.shape == ok.shape else v
    return out


def classifica(P, val, quanti=QUOTA, minimo=MIN_AZIONI):
    """Le sole azioni: per ogni giorno con almeno `minimo` valori, le righe dei `quanti` valori piu' alti e dei `quanti` piu' bassi."""
    idx = np.flatnonzero(P.azione & np.isfinite(val))
    d = P.day[idx]; v = val[idx]
    cnt = np.bincount(d, minlength=P.nd)
    o = np.lexsort((v, d))
    io, do = idx[o], d[o]
    start = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    pos = np.arange(len(io)) - start[do]
    c = cnt[do]
    ok = c >= minimo
    return io[ok & (pos >= c - quanti)], io[ok & (pos < quanti)]


def _gambe(alto, basso, verso_alto, e, x, P):
    """verso_alto: lato delle righe 'alto' (-1 = si vendono)."""
    r = np.concatenate([alto, basso])
    lato = np.concatenate([np.full(len(alto), verso_alto), np.full(len(basso), -verso_alto)])
    return _piano(r, np.full(len(r), e), lato, x=None if x is None else np.full(len(r), x), peso=0.1, P=P, singolo=False)


# ---------------------------------------------------------------- 1. rottura dell'apertura
def _rottura(P, R, j_max):
    hi = P.H[:, :R].max(1).astype(float); lo = P.L[:, :R].min(1).astype(float)
    ampio = (hi - lo) / P.O[:, 0] >= 0.001
    scatto = (P.C > hi[:, None]) | (P.C < lo[:, None])
    j = prima_vera(scatto, R, j_max)
    jj = np.maximum(j, 0)
    su = P.C[np.arange(P.n), jj] > hi
    return hi, lo, ampio, j, su


def orb(P, v):
    R = v["R"]
    hi, lo, ampio, j, su = _rottura(P, R, 329)
    lato = np.where(su, 1.0, -1.0)
    ok = ampio & (j >= 0)
    if v["filtro"] == "volume":
        ok &= P.rho(0, R - 1) >= 1.5
    if v["direz"] == "con_salto":
        ok &= np.sign(P.g) == lato
    r = np.flatnonzero(ok)
    e = j[r] + 1
    lt = lato[r]
    h, l = hi[r], lo[r]
    u = v["uscita"]
    if u == "fine":
        return _piano(r, e, lt, P=P)
    stop = np.where(lt > 0, l, h)
    if u == "stop_centro":
        stop = (h + l) / 2
    if u == "stop_estremo_obiettivo2":
        return _piano(r, e, lt, stop=stop, target_add=2 * (h - l), P=P)
    return _piano(r, e, lt, stop=stop, P=P)


# ---------------------------------------------------------------- 2. falsa rottura
def falsa(P, v):
    R, F = v["R"], v["F"]
    hi, lo, ampio, j, su = _rottura(P, R, 300)
    dentro = (P.C <= hi[:, None]) & (P.C >= lo[:, None])
    m = prima_vera(dentro, np.where(j >= 0, j + 1, 0), np.where(j >= 0, np.minimum(j + F, 388), -1))
    ok = ampio & (j >= 0) & (m >= 0)
    r = np.flatnonzero(ok)
    j, m, su, hi, lo = j[r], m[r], su[r], hi[r], lo[r]
    nm = (AR[None, :] >= j[:, None]) & (AR[None, :] <= m[:, None])
    estremo = np.where(su, np.where(nm, P.H[r], -np.inf).max(1), np.where(nm, P.L[r], np.inf).min(1))
    lato = np.where(su, -1.0, 1.0)
    e = m + 1
    b = v["bersaglio"]
    if b == "fine":
        return _piano(r, e, lato, stop=estremo, P=P)
    tg = (hi + lo) / 2 if b == "centro" else np.where(su, lo, hi)
    chiusura = P.C[r, m]       # ultima chiusura nota prima dell'entrata: se ha gia' raggiunto l'obiettivo non si opera (VERIFICA A6)
    gia = np.where(lato > 0, chiusura >= tg, chiusura <= tg)
    p = _piano(r, e, lato, stop=estremo, target=tg, P=P)
    return _sel(p, ~gia)


# ---------------------------------------------------------------- 3. salto d'apertura
def salto(P, v):
    e, u = v["entrata"], v["uscita"]
    x = np.full(P.n, FINE) if u in ("fine", "riempimento") else np.full(P.n, e + 60)
    if v["forma"] == "classifica":
        alto, basso = classifica(P, P.g / P.U)
        va = -1.0 if v["verso"] == "contro" else 1.0
        return _gambe(alto, basso, va, e, FINE if u == "fine" else e + 60, P)
    ok = np.abs(P.g) >= v["soglia"] * P.U
    r = np.flatnonzero(ok)
    sg = np.sign(P.g[r])
    lato = -sg if v["verso"] == "contro" else sg
    if u == "riempimento":
        tg = P.PDC[r].astype(float)
        chiusura = P.C[r, e - 1]
        gia = np.where(lato > 0, chiusura >= tg, chiusura <= tg)    # salto gia' riempito: non si opera (VERIFICA A6)
        p = _piano(r, np.full(len(r), e), lato, target=tg, P=P)
        return _sel(p, ~gia)
    return _piano(r, np.full(len(r), e), lato, x=x[r], P=P)


# ---------------------------------------------------------------- 4. volume dei primi minuti
def volapert(P, v):
    M = v["M"]
    rho = P.rho(0, M - 1)
    x = P.C[:, M - 1] / P.O[:, 0] - 1
    ok = (rho >= v["rho"]) & (np.abs(x) >= 0.2 * P.U)
    r = np.flatnonzero(ok)
    lato = np.sign(x[r]) * (1.0 if v["verso"] == "con" else -1.0)
    xx = np.full(len(r), FINE if v["uscita"] == "fine" else M + 60)
    return _piano(r, np.full(len(r), M), lato, x=xx, P=P)


# ---------------------------------------------------------------- 5. prezzo medio del giorno (VWAP)
def _xvwap(P):
    def f():
        out = np.full((P.n, 390), np.nan, np.float32)
        out[:, 1:] = (P.C[:, :389] - P.vwap[:, :389]) / (P.U[:, None] * P.C[:, :389])
        return out
    return P._c("xvwap", f)


def vwap(P, v):
    if v["forma"] == "fondi_sempre_dentro":
        return _fondi(P, v["decisione"])
    xm = _xvwap(P)
    k = prima_vera(np.abs(xm) >= v["soglia"], 30, 330)
    r = np.flatnonzero(k >= 0)
    k = k[r]
    xs = xm[r, k]
    lato = np.sign(xs) * (1.0 if v["verso"] == "con" else -1.0)
    u = v["uscita"]
    if u == "fine":
        x = np.full(len(r), FINE)
    elif u == "30":
        x = k + 30
    else:       # rientro / incrocio: prima chiusura dall'altra parte del VWAP; si esce all'apertura della barra dopo
        altra = ((P.C[r] - P.vwap[r]) * np.sign(xs)[:, None]) < 0
        m = prima_vera(altra, k, 388)
        x = np.where(m >= 0, np.minimum(m + 1, FINE), FINE)
    return _piano(r, k, lato, x=x, P=P)


def _fondi(P, d):
    rf = np.flatnonzero(P.fondo)
    cur = np.zeros(len(rf)); eb = np.zeros(len(rf), int)
    R, E, X, Lt = [], [], [], []
    for k in range(30, 361, d):
        s = np.sign(P.C[rf, k - 1].astype(float) - P.vwap[rf, k - 1])
        cambia = (s != 0) & (s != cur)
        chiudi = cambia & (cur != 0)
        R.append(rf[chiudi]); E.append(eb[chiudi]); X.append(np.full(chiudi.sum(), k)); Lt.append(cur[chiudi])
        eb = np.where(cambia, k, eb); cur = np.where(cambia, s, cur)
    ap = cur != 0
    R.append(rf[ap]); E.append(eb[ap]); X.append(np.full(ap.sum(), FINE)); Lt.append(cur[ap])
    return _piano(np.concatenate(R), np.concatenate(E), np.concatenate(Lt), x=np.concatenate(X), peso=1 / 3, P=P)


# ---------------------------------------------------------------- 6. inizio e fine della seduta
def coda(P, v):
    s1 = P.C[:, 29] / P.O[:, 0] - 1
    s2 = P.C[:, 359] / P.O[:, 330] - 1
    s = {"prima_mezz_ora": s1, "penultima_mezz_ora": s2, "somma": s1 + s2}[v["segnale"]]
    ok = np.isfinite(s) & (s != 0)
    if v["filtro"] == "grandi":
        ok &= np.abs(s) >= 0.25 * P.U
    r = np.flatnonzero(ok)
    lato = np.sign(s[r]) * (1.0 if v["verso"] == "con" else -1.0)
    return _piano(r, np.full(len(r), v["entrata"]), lato, P=P)


# ---------------------------------------------------------------- 7. impulso con volume
def impulso(P, v):
    L = v["L"]
    xm = P.rend_finestra(L)
    k = prima_vera(np.abs(xm) >= v["soglia"] * P.U[:, None], 30, 330)
    ok = k >= 0
    if v["volume"] == "si":
        kk = np.maximum(k, L)
        ok &= P.rho(kk - L, kk - 1) >= 3
    r = np.flatnonzero(ok)
    k = k[r]
    lato = np.sign(xm[r, k]) * (1.0 if v["verso"] == "con" else -1.0)
    return _piano(r, k, lato, x=k + v["tenuta"], P=P)


# ---------------------------------------------------------------- 8. scarto dall'indice
def _z_finestra(P, L):
    def f():
        rl = P.rend_finestra(L)
        sp = P.riga_spy[P.day]
        z = rl - np.where((sp >= 0)[:, None], rl[np.maximum(sp, 0)], np.nan)
        z[P.spy] = np.nan
        return z
    return P._c(("z", L), f)


def scarto(P, v):
    if v["forma"] == "classifica":
        t = v["tempo"]
        rs = P.C[:, t - 1] / P.O[:, 0] - 1
        sp = P.riga_spy[P.day]
        z = rs - np.where(sp >= 0, rs[np.maximum(sp, 0)], np.nan)
        z[P.spy] = np.nan
        alto, basso = classifica(P, z)
        va = -1.0 if v["verso"] == "contro" else 1.0
        return _gambe(alto, basso, va, t, FINE if v["uscita"] == "fine" else t + 60, P)
    L = v["L"]
    z = _z_finestra(P, L)
    k = prima_vera(np.abs(z) >= v["soglia"] * P.U[:, None], max(30, L), 330)
    r = np.flatnonzero(k >= 0)
    k = k[r]
    lato = -np.sign(z[r, k])
    return _piano(r, k, lato, x=k + v["tenuta"], P=P)


# ---------------------------------------------------------------- 9. salto di un minuto
def minuto(P, v):
    mov = P.C / P.O - 1
    j = prima_vera(np.abs(mov) >= v["soglia"] * P.U[:, None], 10, 329)
    r = np.flatnonzero(j >= 0)
    j = j[r]
    vv = P.V[r, j]; nv = P.NV[r, j]
    rho = np.where(nv > 0, vv / np.where(nv > 0, nv, 1), np.nan)
    caso = v["caso"]
    notizia = rho >= 5 if caso.startswith("notizia") else rho < 2
    sg = np.sign(mov[r, j])
    lato = sg if caso.endswith("_con") else -sg
    ok = notizia & np.isfinite(rho) & (sg != 0)
    p = _piano(r, j + 1, lato, x=j + 1 + v["tenuta"], P=P)
    return _sel(p, ok)


# ---------------------------------------------------------------- 10. livelli di ieri
def livelli(P, v):
    ini = v["inizio"]
    C = P.C
    prec = np.concatenate([np.full((P.n, 1), np.nan, np.float32), C[:, :-1]], axis=1)
    if v["livello"] == "massimo_minimo":
        su = (prec <= P.PDH[:, None]) & (C > P.PDH[:, None])
        giu = (prec >= P.PDL[:, None]) & (C < P.PDL[:, None])
        sc = su | giu
        j = prima_vera(sc, ini, 329)
        r = np.flatnonzero(j >= 0)
        j = j[r]
        dir_ = np.where(su[r, j], 1.0, -1.0)
    else:
        sopra = P.O[:, 0] > P.PDC
        sotto = P.O[:, 0] < P.PDC
        lv = P.PDC[:, None]
        cross_giu = sopra[:, None] & (prec > lv) & (C < lv)      # parte vecchia = sopra (strettamente), nuova = sotto
        cross_su = sotto[:, None] & (prec < lv) & (C > lv)
        j = prima_vera(cross_giu | cross_su, ini, 329)
        r = np.flatnonzero(j >= 0)
        j = j[r]
        dir_ = np.where(cross_su[r, j], 1.0, -1.0)
    lato = dir_ * (1.0 if v["verso"] == "con" else -1.0)
    x = np.full(len(r), FINE) if v["uscita"] == "fine" else j + 1 + 60
    return _piano(r, j + 1, lato, x=x, P=P)


FAMIGLIE = {"ORB": orb, "FALSA": falsa, "SALTO": salto, "VOLAPERT": volapert, "VWAP": vwap, "CODA": coda, "IMPULSO": impulso, "SCARTO": scarto,
            "MINUTO": minuto, "LIVELLI": livelli}


def nome_base(nome: str) -> str:
    return nome[:-len("|LIMITE")] if nome.endswith("|LIMITE") else nome


def piano(P, v: dict) -> dict:
    sigla = v["nome"].split("|", 1)[0]
    return FAMIGLIE[sigla](P, v)
