"""Prova 306 (TRECENTOSEIESIMA.md con la sezione «Chiuso prima del calcolo», commit 5ddad09; le scelte per intero in
verifica_trecentoseiesima.md): ordini d'acquisto a mercato che scattano molto sopra il prezzo, sulle 100 monete di F5 senza Bitcoin,
eseguiti al minuto. AS-A (5 scarti, 4 ore), AS-B (8 scarti, 4 ore), AS-C (5 scarti, 24 ore). Niente dopo il 31 dicembre 2024.

Uso (la cartella dei minuti sta FUORI dal repository; quello che manca si scarica dall'archivio pubblico di Binance):
    python3 -I research/programma7/trecentoseiesima.py CARTELLA_MINUTI
"""
from __future__ import annotations

import io
import json
import sys
import time
import traceback
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE))

import numpy as np                                                                                     # noqa: E402
import pandas as pd                                                                                    # noqa: E402

from research.programma6 import asticella as ast, seconda as sc                                        # noqa: E402
from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as p305         # noqa: E402
from research.programma7.duecentocinquesima import quota                                               # noqa: E402
from research.programma7.duecentoventiquattresima import anni_neg, comp, disc, riferimento_g1, sharpe  # noqa: E402
from research.src import prove, vault                                                                  # noqa: E402

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentoseiesima"
ID = "trecentoseiesima"
SEME, GIRI, ESTRAZIONI = 306, 10_000, 1000
TAKER, LARGO, LARGHISSIMO, QUOTA, POSTI, STOP = 0.0005, 0.003, 0.005, 0.05, 40, -0.35
IDX, N, A0, B0, ANNO, ANNI, H0 = p305.IDX, p305.N, p305.A0, p305.B0, p305.ANNO, p305.ANNI, p305.H0
LUNEDI, PRIMO, ULTIMO = p305.LUNEDI, p305.PRIMO, p305.ULTIMO
VARIANTI = {"AS-A": (5, 4), "AS-B": (8, 4), "AS-C": (5, 24)}
SCALA = "ordine a scatto eseguito sulle candele a 1 minuto (4 o 24 ore dentro), conto alle chiusure orarie"
URL = "https://data.binance.vision/data/futures/um/daily/klines/{s}/1m/{s}-1m-{g}.zip"


def data_ora(h: int) -> str:
    return str(pd.Timestamp(int(IDX[h]) * 3600, unit="s").date())


# ------------------------------------------------------------------------------------------------------------------- minuti

def _scarica_uno(x):
    s, g, cart = x
    assert g <= "2024-12-31"
    f = cart / f"{s}-1m-{g}.zip"
    if f.exists() or f.with_suffix(".404").exists():
        return 0
    for k in range(5):
        try:
            with urllib.request.urlopen(URL.format(s=s.split("_prima_del_")[0], g=g), timeout=60) as r:
                b = r.read()
            assert zipfile.ZipFile(io.BytesIO(b)).testzip() is None
            f.write_bytes(b)
            return 1
        except urllib.error.HTTPError as e:
            if e.code == 404:
                f.with_suffix(".404").write_text("")
                return 0
        except Exception:                                   # noqa: BLE001
            pass
        time.sleep(1 + 2 * k)
    return -1


def _leggi(x):
    chiave, f = x
    if not f.exists():
        return chiave, None
    with zipfile.ZipFile(f) as z:
        righe = z.read(z.namelist()[0]).decode().strip().split("\n")
    if righe[0][0].isalpha():
        righe = righe[1:]
    a = np.array([[float(y) for y in r.split(",")[:5]] for r in righe])
    ot = a[:, 0].astype(np.int64)
    assert (ot < 1_735_689_600_000).all(), f"dati del periodo chiuso in {f.name}"
    out = np.full((1440, 4), np.nan)                        # apertura, massimo, minimo, chiusura
    out[(ot // 60_000) % 1440] = a[:, 1:]
    return chiave, out


class Minuti:
    def __init__(self, cart: Path):
        self.cart, self.m, self.falliti = cart, {}, 0
        cart.mkdir(parents=True, exist_ok=True)

    def carica(self, chiavi) -> None:
        nuove = sorted(set(chiavi) - set(self.m))
        if not nuove:
            return
        with ThreadPoolExecutor(32) as ex:
            self.falliti += list(ex.map(_scarica_uno, [(s, g, self.cart) for s, g in nuove])).count(-1)
        assert not self.falliti, f"{self.falliti} file non scaricati"
        with Pool(4) as pool:
            self.m.update(pool.map(_leggi, [((s, g), self.cart / f"{s}-1m-{g}.zip") for s, g in nuove], chunksize=40))

    def ora(self, d, j: int, h: int):
        """I 60 minuti dell'ora h (righe apertura, massimo, minimo, chiusura) o None. Fuori dai giorni del contratto (rilanci, candele
        orarie assenti) i minuti non si usano."""
        if not np.isfinite(d.C[h, j]):
            return None
        g = self.m.get((d.nomi[j], data_ora(h)))
        if g is None:
            return None
        o = int(IDX[h] % 24) * 60
        w = g[o:o + 60]
        return w if np.isfinite(w[:, 3]).any() else None


# ------------------------------------------------------------------------------------------------------------------- dati e scatti

def carica_dati():
    d = p305.Dati()                                        # stessi dati della 305 (solo vault), più il massimo orario
    d.HIGH = np.full(d.O.shape, np.nan)
    for k, s in enumerate(d.nomi):
        o = vault.ore_sviluppo(s)
        if not len(o):
            continue
        a = o["high"].reindex(IDX).to_numpy(float)
        _, dal, _ = sc.simbolo_base(s, d.pan.get("rilanci"))
        if dal is not None:
            a[IDX < dal * 24] = np.nan
        d.HIGH[:, k] = a
    d.BTC = d.nomi.index("BTCUSDT")
    return d


def candidati(d, k: int, H: int, con_btc: bool = False) -> dict:
    """{ora t: [(moneta, L)]} dove il massimo orario arriva a L."""
    L = d.CPREV * np.exp(k * d.S1)
    uni = d.uni.copy()
    if not con_btc:
        uni[:, d.BTC] = False
    with np.errstate(invalid="ignore"):
        x = uni & (d.HIGH >= L)
    x[:A0] = False
    x[B0 - H:] = False
    out = {}
    for t, j in zip(*np.nonzero(x)):
        out.setdefault(int(t), []).append((int(j), float(L[t, j])))
    return out


def file_di(d, cand: dict, H: int) -> set:
    return {(d.nomi[j], data_ora(h)) for t, l in cand.items() for j, _ in l for h in (t, t + H)}


def scatti(d, M: Minuti, cand: dict, H: int, dal_minuto: int = 1, inizio: int = A0) -> tuple:
    """Tutte le operazioni scattate (presa o saltata a conto pieno) e i conteggi delle ore scartate."""
    libero, aperte, out = {}, [], []
    c = dict(ore_candidate=sum(len(v) for t, v in cand.items() if t >= inizio), occupata=0, apertura_gia_sopra=0, senza_tocco=0,
             senza_minuti_no=0, uscita_senza_minuto=0)
    for t in sorted(cand):
        if t < inizio:
            continue
        eventi = []
        for j, L in cand[t]:
            if t < libero.get(j, 0):
                c["occupata"] += 1
                continue
            w = M.ora(d, j, t)
            if w is None:
                if d.O[t, j] < L:
                    eventi.append((59, d.nomi[j], j, L, max(L, float(d.C[t, j])), False))
                else:
                    c["senza_minuti_no"] += 1
                continue
            ok = np.flatnonzero(np.isfinite(w[dal_minuto:, 0])) + dal_minuto
            if not len(ok):
                c["senza_tocco"] += 1
                continue
            if w[ok[0], 0] >= L:
                c["apertura_gia_sopra"] += 1
                continue
            tocca = ok[w[ok, 1] >= L]
            if not len(tocca):
                c["senza_tocco"] += 1
                continue
            m = int(tocca[0])
            eventi.append((m, d.nomi[j], j, L, max(L, float(w[m, 3])), True))
        for m, nome, j, L, p, con in sorted(eventi):
            ora_min = t * 60 + m
            aperte = [u for u in aperte if u >= ora_min]
            presa = len(aperte) < POSTI
            pout = float(d.CF[t + H, j])
            if con:
                u = M.ora(d, j, t + H)
                if u is not None:
                    x = u[:m + 1, 3]
                    x = x[np.isfinite(x)]
                    if not np.isfinite(u[m, 3]):
                        c["uscita_senza_minuto"] += presa
                    pout = float(x[-1]) if len(x) else float(d.CF[t + H - 1, j])
                else:
                    c["uscita_senza_minuto"] += presa
            if presa:
                aperte.append((t + H) * 60 + m)
                libero[j] = t + H + 1
            out.append({"t": t, "j": j, "m": m, "L": L, "p": p, "pout": pout, "H": H, "presa": presa, "minuti": con})
    return out, c


def prezza(d, ops: list, scarto: float | None = None) -> list:
    """Costi e funding di ogni operazione, per valore d'acquisto 1."""
    out = []
    for o in ops:
        t, j, m, H, p = o["t"], o["j"], o["m"], o["H"], o["p"]
        c = TAKER + (float(d.scarto[j]) if scarto is None else scarto)
        ms, val, _ = d.F[j]
        a = np.searchsorted(ms, int(IDX[t]) * 60 + m, "right")
        b = np.searchsorted(ms, int(IDX[t + H]) * 60 + m, "right")
        fh = np.zeros(H + 1)
        for q in range(a, b):
            fh[min(max(int(ms[q] // 60 - IDX[t]), 0), H):] += val[q] / p
        lordo = o["pout"] / p - 1
        uscita = c * (1 + lordo)
        netto = lordo - c - uscita - fh[-1]
        v = d.CF[t:t + H + 1, j] / p - 1 - c - fh
        v[-1] = netto
        out.append(o | {"c": c, "fh": fh, "lordo": lordo, "spese": c + uscita, "funding": float(fh[-1]), "netto": float(netto), "valore": v})
    return out


# ------------------------------------------------------------------------------------------------------------------- conto

def conto(ops: list, inizio: int = A0, e0: float = 1.0) -> dict:
    """Conto composto alle chiusure orarie: ogni ordine preso vale il 5% del conto alla chiusura di t-1."""
    per_ora = {}
    for o in ops:
        per_ora.setdefault(o["t"], []).append(o)
    pieno, aperto, posti, noz = (np.zeros(N + 30) for _ in range(4))
    E, X = np.full(N, e0), {}
    reale, prima = 0.0, e0
    for t in range(inizio, B0):
        reale += pieno[t]
        for o in per_ora.get(t, ()):
            x, H = QUOTA * prima, o["H"]
            X[(o["t"], o["j"])] = x
            aperto[t:t + H] += x * o["valore"][:-1]
            pieno[t + H] += x * o["netto"]
            posti[t:t + H + 1] += 1
            noz[t:t + H + 1] += x
        E[t] = prima = e0 + reale + aperto[t]
    return {"E": E, "X": X, "posti": posti[:N], "noz": noz[:N]}


def riassunto(E: np.ndarray) -> dict:
    """Da E (conto ora per ora, pieno su [A0, B0)): giorni, settimane, composto, discesa oraria, anni."""
    e = E[A0:B0]
    assert np.isfinite(e).all() and (e > 0).all()
    eg = e[23::24]
    giorni = pd.Series(eg / np.concatenate([[1.0], eg[:-1]]) - 1, index=np.arange(PRIMO, ULTIMO + 1))
    w = ((1 + giorni).groupby(ast._lunedi(giorni.index)).prod() - 1).reindex(LUNEDI)
    Ev = np.concatenate([[1.0], e])
    dd = {}
    for a in ANNI:
        mm = ANNO[A0:B0] == a
        x = np.concatenate([[Ev[:-1][mm][0]], e[mm]])
        dd[a] = float((x / np.maximum.accumulate(x) - 1).min())
    assert abs(comp(w) - (e[-1] - 1)) < 1e-9
    return {"giorni": giorni, "w": w, "composto": float(e[-1] - 1), "discesa_oraria": float((Ev / np.maximum.accumulate(Ev) - 1).min()),
            "discesa_oraria_per_anno": dd, "sharpe_52": sharpe(w), "anni_negativi": anni_neg(w),
            "per_anno_composto": ast.per_anno_composto(w), "discesa_settimanale": disc(w)}


def breve(r: dict) -> dict:
    return {k: r[k] for k in ("composto", "discesa_oraria", "sharpe_52", "per_anno_composto", "anni_negativi")}


def al_minuto(d, M: Minuti, ops: list, c: dict) -> dict:
    """Conto minuto per minuto con tutte le posizioni aperte: discesa sulle chiusure e sui minimi dei minuti."""
    E, X = c["E"], c["X"]
    ore, reale = {}, np.zeros(N + 30)
    for o in ops:
        reale[o["t"] + o["H"] + 1] += X[(o["t"], o["j"])] * o["netto"]
        for h in range(o["t"], o["t"] + o["H"] + 1):
            ore.setdefault(h, []).append(o)
    reale = np.cumsum(reale)
    picco, peggio_c, peggio_l, rapporto, quando = 1.0, 0.0, 0.0, np.inf, None
    for h in range(A0, B0):
        if h not in ore:
            v = 1 + reale[h]
            peggio_c, peggio_l = min(peggio_c, v / picco - 1), min(peggio_l, v / picco - 1)
            picco = max(picco, v)
            continue
        val, bas, noz = np.full(60, 1 + reale[h]), np.full(60, 1 + reale[h]), 0.0
        for o in ore[h]:
            t, j, m, H, p = o["t"], o["j"], o["m"], o["H"], o["p"]
            x = X[(t, j)]
            noz += x
            w = M.ora(d, j, h)
            if w is None:
                cl = np.full(60, d.CF[h - 1, j])
                cl[59] = d.CF[h, j]
                lo = cl
            else:
                cl = pd.Series(w[:, 3]).ffill().fillna(d.CF[h - 1, j]).to_numpy()
                lo = np.where(np.isfinite(w[:, 2]), w[:, 2], cl)
            base = o["c"] + o["fh"][h - t]
            vc, vl = x * (cl / p - 1 - base), x * (lo / p - 1 - base)
            if h == t:
                vc[:m], vl[:m] = 0, 0
                vl[m] = vc[m]
            if h == t + H:
                vc[m:], vl[m:] = x * o["netto"], x * o["netto"]
            val += vc
            bas += vl
        prima = np.maximum.accumulate(np.concatenate([[picco], val[:-1]]))
        dc, dl = (val / np.maximum(prima, val) - 1).min(), (bas / prima - 1).min()
        if dc < peggio_c:
            peggio_c, quando = dc, str(pd.Timestamp(int(IDX[h]) * 3600, unit="s"))
        peggio_l = min(peggio_l, dl)
        rapporto = min(rapporto, float(bas.min()) / noz)
        picco = max(picco, float(val.max()))
    return {"discesa_minuto": float(peggio_c), "discesa_sui_minimi_dei_minuti": float(peggio_l), "ora_della_peggiore": quando,
            "minimo_conto_su_valore_posizioni": float(rapporto)}


def con_stop(d, M: Minuti, cand: dict, H: int) -> dict:
    """Stop a -35% dal massimo letto alle chiusure orarie: chiude tutto a quella chiusura, riparte il lunedì dopo (il massimo da lì)."""
    E = np.ones(N)
    inizio, e0, stop = A0, 1.0, []
    while inizio < B0:
        ops = prezza(d, [o for o in scatti(d, M, cand, H, inizio=inizio)[0] if o["presa"]])
        c = conto(ops, inizio, e0)
        e = c["E"][inizio:B0]
        dd = e / np.maximum.accumulate(np.concatenate([[e0], e]))[1:] - 1
        sotto = np.flatnonzero(dd <= STOP)
        if not len(sotto):
            E[inizio:B0] = e
            break
        h = inizio + int(sotto[0])
        v = c["E"][h]
        for o in ops:                                       # chiusura forzata: costo d'uscita sulle aperte
            if o["t"] <= h < o["t"] + o["H"]:
                v -= c["X"][(o["t"], o["j"])] * o["c"] * d.CF[h, o["j"]] / o["p"]
        E[inizio:h] = c["E"][inizio:h]
        E[h] = v
        stop.append(str(pd.Timestamp(int(IDX[h]) * 3600, unit="s")))
        g = int(IDX[h] // 24)
        nuovo = int(ast._lunedi([g])[0]) + 7                # il lunedì dopo
        r = nuovo * 24 - H0
        E[h + 1:min(r, B0)] = v
        inizio, e0 = r, v
    return riassunto(E) | {"stop": stop}


# ------------------------------------------------------------------------------------------------------------------- misure e controlli

def tabella(d, M: Minuti, ops: list) -> pd.DataFrame:
    df = pd.DataFrame({k: [o[k] for o in ops] for k in ("t", "j", "m", "L", "p", "pout", "lordo", "spese", "funding", "netto", "presa", "minuti")})
    df["giorno"] = IDX[df.t.to_numpy()] // 24
    df["anno"] = ANNO[df.t.to_numpy()]
    df["moneta"] = [d.nomi[j] for j in df.j]
    df["sopra_L"] = df.p / df.L - 1
    return df


def misure(x: pd.DataFrame) -> dict:
    return {"operazioni": int(len(x)), "giorni": int(x.giorno.nunique()), "media_lorda": float(x.lordo.mean()),
            "media_netta": float(x.netto.mean()), "mediana_netta": float(x.netto.median()), "quota_in_guadagno": float((x.netto > 0).mean()),
            "media_spese": float(x.spese.mean()), "media_funding": float(x.funding.mean()), "sopra_L_media": float(x.sopra_L.mean()),
            "sopra_L_mediana": float(x.sopra_L.median())}


def cinque_giorni(df: pd.DataFrame) -> tuple:
    g = df.groupby("giorno").netto.agg(["sum", "size"]).sort_values("sum", ascending=False, kind="stable")
    el = lambda x: [{"data": sc.data(int(i)), "somma_netta": float(v["sum"]), "operazioni": int(v["size"])} for i, v in x.iterrows()]
    return set(g.index[:5]), el(g.head(5)), el(g.tail(5).iloc[::-1])


def a_caso(d, df: pd.DataFrame, H: int) -> dict:
    """Controllo 1: per ogni ora con operazioni un'ora a caso dello stesso anno, stesse monete; apertura di t', chiusura di t'+H-1."""
    NET = np.full((N, len(d.nomi)), np.nan)
    for j in range(len(d.nomi)):
        p0 = d.O[:, j]
        px = np.r_[d.CF[H - 1:, j], np.full(H - 1, np.nan)]
        ms, _, S = d.F[j]
        ora = IDX.astype(np.int64)
        fund = (S[np.searchsorted(ms, (ora + H) * 60, "right")] - S[np.searchsorted(ms, ora * 60, "right")]) / p0
        c = TAKER + d.scarto[j]
        NET[:, j] = px / p0 - 1 - c * (1 + px / p0) - fund
    ok = np.zeros(N, bool)
    ok[A0:B0 - H] = True
    amm = {a: np.flatnonzero(ok & (ANNO == a)) for a in ANNI}
    rng = np.random.default_rng(SEME)
    somma, conta = np.zeros(ESTRAZIONI), np.zeros(ESTRAZIONI)
    for t, g in df.groupby("t", sort=True):
        ore = amm[ANNO[t]]
        v = NET[np.ix_(ore[rng.integers(0, len(ore), ESTRAZIONI)], g.j.to_numpy())]
        somma += np.nansum(v, axis=1)
        conta += np.isfinite(v).sum(axis=1)
    medie = somma / conta
    vero = float(df.netto.mean())
    return {"vero": vero, "media_caso": float(medie.mean()), "p95": float(np.percentile(medie, 95)),
            "percentile_del_vero": float((medie < vero).mean() * 100), "passa": bool(vero > np.percentile(medie, 95))}


def contro_btc(d, M: Minuti, df: pd.DataFrame, H: int) -> dict:
    """Controllo 2: netto meno il rendimento di BTCUSDT fra la chiusura del minuto dello scatto e quella del minuto d'uscita."""
    mancanti = 0

    def chiusura(h, m):
        nonlocal mancanti
        w = M.ora(d, d.BTC, h)
        if w is None or not np.isfinite(w[m, 3]):
            mancanti += 1
            x = np.array([]) if w is None else w[:m + 1, 3][np.isfinite(w[:m + 1, 3])]
            return float(x[-1]) if len(x) else float(d.CF[h - 1, d.BTC])
        return float(w[m, 3])

    b = np.array([chiusura(t + H, m) / chiusura(t, m) - 1 for t, m in zip(df.t, df.m)])
    diff = df.netto.to_numpy() - b
    return {"media_differenza": float(diff.mean()), "mediana_differenza": float(np.median(diff)), "media_btc": float(b.mean()),
            "per_anno": {a: float(diff[df.anno.to_numpy() == a].mean()) for a in ANNI}, "minuti_btc_mancanti": mancanti,
            "passa": bool(diff.mean() > 0)}


def operativo(d, M: Minuti, cand: dict, H: int, dal_minuto: int = 1) -> tuple:
    tutte, c = scatti(d, M, cand, H, dal_minuto)
    ops = prezza(d, [o for o in tutte if o["presa"]])
    cc = conto(ops)
    return tutte, c, ops, cc, riassunto(cc["E"]), tabella(d, M, ops)


def main() -> int:
    t_inizio = time.time()
    cart = Path(sys.argv[1]).resolve()
    assert RADICE not in cart.parents, "la cartella dei minuti deve stare fuori dal repository"
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    p305.SEME, p305.GIRI = SEME, GIRI                      # la compagna della 305 con 10.000 giri e seme 306 (file non modificato)
    d = carica_dati()
    M = Minuti(cart)
    cand = {v: candidati(d, k, H) for v, (k, H) in VARIANTI.items()}
    cand_btc = {v: candidati(d, k, H, con_btc=True) for v, (k, H) in VARIANTI.items()}
    chiavi = set()
    for v, (k, H) in VARIANTI.items():
        chiavi |= file_di(d, cand_btc[v], H)
        chiavi |= {(d.nomi[d.BTC], data_ora(h)) for t in cand[v] for h in (t, t + H)}
    M.carica(chiavi)
    print(f"minuti: {len(M.m)} file, assenti {sum(x is None for x in M.m.values())}, {time.time() - t_inizio:.0f}s", file=sys.stderr, flush=True)

    # controllo dei dati: i minuti contro le candele orarie (ore candidate)
    diverse_max = diverse_chius = ore_lette = 0
    for t, l in cand["AS-A"].items():
        for j, _ in l:
            w = M.ora(d, j, t)
            if w is None:
                continue
            ore_lette += 1
            diverse_max += abs(np.nanmax(w[:, 1]) / d.HIGH[t, j] - 1) > 0.001
            fin = w[:, 3][np.isfinite(w[:, 3])][-1]
            diverse_chius += abs(fin / d.C[t, j] - 1) > 0.001
    dati = {"ore_confrontate": ore_lette, "massimo_diverso_oltre_0,1%": int(diverse_max), "chiusura_diversa_oltre_0,1%": int(diverse_chius),
            "file": len(M.m), "file_assenti": sum(x is None for x in M.m.values())}

    basi_giorni = pd.read_csv(QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz").set_index("giorno")["rendimento"]
    vault.controlla_serie(basi_giorni)
    basi = {"F5": d295.base_settimane(QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz"),
            "F5T": d295.base_settimane(QUI / "risultati_duecentottantanovesima" / "confronto_T1s_F5.csv.gz")}
    q = quota(d.pan, pd.Index(LUNEDI), False)
    jb = d.sim.index("BTCUSDT")
    btc = pd.Series([d.pan["open"][x + 7 - d.t0, jb] / d.pan["open"][x - d.t0, jb] - 1 for x in LUNEDI], index=LUNEDI)
    oa = {f"305 {n}": pd.read_csv(QUI / "risultati_trecentocinquesima" / f"settimane_{n}.csv.gz", index_col=0).iloc[:, 0] for n in ("OA-B", "OA-C")}
    for s in oa.values():
        vault.controlla_serie(s, "settimane")

    ris, serie, descr = {}, {}, {}
    for v, (k, H) in VARIANTI.items():
        tutte, scartate, ops, c, r, df = operativo(d, M, cand[v], H)
        w = r["w"]
        serie[f"306 {v}"] = w
        vault.controlla_serie(r["giorni"])
        vault.controlla_serie(w, "settimane")
        r["giorni"].rename("netto").rename_axis("giorno").to_frame().to_csv(RIS / f"giorni_{v}.csv.gz")
        w.rename("netto").rename_axis("lunedi").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        tab = tabella(d, M, prezza(d, tutte))
        out = tab[["moneta", "m", "L", "p", "pout", "lordo", "spese", "funding", "netto", "presa", "minuti"]].copy()
        out.insert(0, "ora", pd.to_datetime(IDX[tab.t.to_numpy()] * 3600, unit="s").astype(str))
        out.to_csv(RIS / f"elenco_scatti_{v}.csv.gz", index=False, float_format="%.10g")

        x = misure(df) | breve(r) | {"discesa_oraria_per_anno": r["discesa_oraria_per_anno"], "discesa_settimanale": r["discesa_settimanale"]}
        per_anno_scatti = tab.groupby("anno").size().to_dict()
        giorni_anno = tab.groupby("anno").giorno.nunique().to_dict()
        x["scatti"], x["saltate_a_conto_pieno"], x["giorni_con_scatto"] = len(tab), int((~tab.presa).sum()), int(tab.giorno.nunique())
        x["per_anno"] = {a: misure(df[df.anno == a]) | {"scatti": int(per_anno_scatti.get(a, 0)), "saltate": int((~tab.presa & (tab.anno == a)).sum()),
                         "giorni_con_scatto": int(giorni_anno.get(a, 0)), "composto": r["per_anno_composto"][a],
                         "discesa_oraria": r["discesa_oraria_per_anno"][a]} for a in ANNI}
        copertura = float(tab.minuti.mean())
        x["cancello_0"] = {"giorni": int(tab.giorno.nunique()), "giorni_per_anno": giorni_anno, "copertura_minuti": copertura,
                           "passa": bool(tab.giorno.nunique() >= 40 and sum(n >= 5 for n in giorni_anno.values()) >= 3 and copertura >= 0.95)}
        x["ore_scartate"] = scartate
        esp = c["posti"][A0:B0] * QUOTA
        x["esposizione"] = {"massima": float(esp.max()), "media": float(esp.mean()), "media_quando_dentro": float(esp[esp > 0].mean()),
                            "quota_tempo_dentro": float((esp > 0).mean()), "valore_sul_conto_massimo": float((c["noz"][A0:B0] / c["E"][A0:B0]).max())}
        x["minuto"] = al_minuto(d, M, ops, c)
        migliori, x["cinque_giorni_migliori"], x["cinque_giorni_peggiori"] = cinque_giorni(df)
        resto = [o for o in ops if int(IDX[o["t"]] // 24) not in migliori]
        x["senza_5_giorni_migliori"] = misure(tabella(d, M, resto)) | breve(riassunto(conto(resto)["E"]))
        x["senza_5_giorni_migliori"]["passa"] = bool(x["senza_5_giorni_migliori"]["media_netta"] > 0)
        x["ore_a_caso"] = a_caso(d, df, H)
        x["contro_btc"] = contro_btc(d, M, df, H)
        for nome, s in (("scarto_largo", LARGO), ("scarto_0_50", LARGHISSIMO)):
            ol = prezza(d, [o for o in tutte if o["presa"]], scarto=s)
            x[nome] = misure(tabella(d, M, ol)) | breve(riassunto(conto(ol)["E"]))
        x["scarto_largo"]["passa"] = bool(x["scarto_largo"]["media_netta"] > 0)
        st = con_stop(d, M, cand[v], H)
        x["stop"] = breve(st) | {"stop": st["stop"], "passa": bool(st["composto"] > 0)}
        for nome, cc_, dm in (("dal_minuto_5", cand[v], 5), ("con_bitcoin", cand_btc[v], 1)):
            _, _, _, _, rr, dff = operativo(d, M, cc_, H, dm)
            x[nome] = misure(dff) | breve(rr)
            descr[f"{nome}_{v}"] = x[nome]
            if nome == "con_bitcoin":
                x[nome]["operazioni_su_bitcoin"] = int((dff.moneta == "BTCUSDT").sum())
        x["compagne"] = {nb: p305.compagna(w, b, q) for nb, b in basi.items()}
        su, giu = btc > 0.05, btc < -0.05
        x["settimane_btc"] = {n: {"settimane": int(s.sum()), "variante": float(w[s].mean()), "F5": float(basi["F5"][s].mean()),
                                  "miscela": float((0.8 * basi["F5"] + 0.2 * w)[s].mean()), "Bitcoin": float(btc[s].mean())}
                              for n, s in (("sopra_+5%", su), ("sotto_-5%", giu))}
        x["correlazioni"] = {n: float(np.corrcoef(w, s)[0, 1]) for n, s in
                             {"F5": basi["F5"], "F5T": basi["F5T"], "Bitcoin": btc, **{n: s.reindex(LUNEDI) for n, s in oa.items()}}.items()}
        ris[v] = x
        print(f"[{v}] {time.time() - t_inizio:.0f}s", file=sys.stderr, flush=True)

    ex = ast.esame(serie, list(serie))
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    puro = lambda o: json.loads(json.dumps(o, default=dj))
    (RIS / "esame.json").write_text(json.dumps({k: ex[k] for k in ("in_vigore", "candidate")}, indent=1, default=str))
    for v, (k, H) in VARIANTI.items():
        x = ris[v]
        cand_ = ex["candidate"][f"306 {v}"]
        e = cand_["in_vigore"]
        x["esame"] = {y: e[y] for y in ("esito", "probabilita", "t", "settimane_efficaci", "settimane_usate", "per_anno", "ogni_anno_positivo")}
        x["esame"] |= {"famiglia": cand_["gruppo"], "misure": cand_["misure"], "non_ufficiali": cand_["non_ufficiali"]}
        controlli = {"1_ore_a_caso": x["ore_a_caso"]["passa"], "2_contro_bitcoin": x["contro_btc"]["passa"], "3_scarto_largo": x["scarto_largo"]["passa"],
                     "4_stop": x["stop"]["passa"], "5_senza_5_giorni": x["senza_5_giorni_migliori"]["passa"]}
        sola, compagna = e["esito"] == "PROMETTENTE", x["compagne"]["F5"]["passa"]
        if not x["cancello_0"]["passa"]:
            x["esito"] = "inconcludente"
        else:
            x["esito"] = "PROMETTENTE" if all(controlli.values()) and (sola or compagna) else "non passa"
        x["punti"] = {"controlli": controlli, "da_sola": sola, "compagna_F5": compagna}
    (RIS / "risultati.json").write_text(json.dumps(puro({"commit": cm, "seme": SEME, "dati": dati, "varianti": ris}), indent=1))

    for v, (k, H) in VARIANTI.items():
        x = ris[v]
        par = {"variante": v, "scarti": k, "ore": H, "quota_ordine": QUOTA, "posti": POSTI, "periodo": "2021-01-04..2024-12-29"}
        nota = "regole chiuse al commit 5ddad09; codice non ancora committato"
        prove.registra(ID, v, par, SCALA, x["operazioni"],
                       puro({y: x[y] for y in ("scatti", "media_netta", "mediana_netta", "composto", "sharpe_52", "discesa_oraria", "punti")} |
                            {"discesa_minuto": x["minuto"]["discesa_minuto"], "probabilita": x["esame"]["probabilita"], "t": x["esame"]["t"],
                             "caso_percentile": x["ore_a_caso"]["percentile_del_vero"], "contro_btc": x["contro_btc"]["media_differenza"],
                             "scarto_largo_media_netta": x["scarto_largo"]["media_netta"], "stop_composto": x["stop"]["composto"]}),
                       x["esito"], note=nota, seme=SEME, commit=cm)
        for nome, extra in (("dal_minuto_5", {"dal_minuto": 5}), ("con_bitcoin", {"con_bitcoin": True}), ("scarto_0_50", {"scarto": LARGHISSIMO})):
            s = x[nome]
            prove.registra(ID, f"descrittiva_{nome}_{v}", par | extra, SCALA, s["operazioni"],
                           puro({y: s[y] for y in ("media_netta", "composto", "sharpe_52", "discesa_oraria")}), "descrittiva, senza verdetto",
                           note="non è una variante: da non adottare", seme=SEME, commit=cm)

    pc = lambda z: f"{100 * z:+.2f}%"
    for v in VARIANTI:
        x = ris[v]
        f = x["compagne"]["F5"]
        print(f"{v}: n {x['operazioni']} netta {pc(x['media_netta'])} med {pc(x['mediana_netta'])} comp {pc(x['composto'])} disc {pc(x['discesa_oraria'])} "
              f"caso {x['ore_a_caso']['percentile_del_vero']:.1f} btc {pc(x['contro_btc']['media_differenza'])} largo {pc(x['scarto_largo']['media_netta'])} "
              f"stop {pc(x['stop']['composto'])} senza5 {pc(x['senza_5_giorni_migliori']['media_netta'])} p {x['esame']['probabilita']:.2f} t {x['esame']['t']:.2f}")
        print(f"   compagna {f['base']['sharpe']:.3f}/{f['base_piu_btc']['sharpe']:.3f}/{f['miscela']['sharpe']:.3f} "
              + " ".join(f"{y[0]}={int(f[y])}" for y in f if y[1] == "_") + f" -> {x['esito']}")
    print(f"tempo {time.time() - t_inizio:.0f}s", dati)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
