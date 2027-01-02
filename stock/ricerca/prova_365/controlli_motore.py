"""Prova 365: controlli del motore prima di usarlo. `python3 controlli_motore.py ops` (versione lenta e semplice su numeri a caso, e
nessuna formula guarda avanti) oppure `python3 controlli_motore.py ricerca` (rendimenti a caso e segnale finto). Nessun rendimento vero."""
import sys
import math
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motore as m
import dati
import ricerca as C

warnings.filterwarnings("ignore")
FALLITI = []


def lenta(op, x, y, par, M):
    """la stessa operazione scritta nel modo piu' semplice, un giorno e un titolo alla volta."""
    T, N = x.shape
    out = np.full((T, N), np.nan)
    if op in ("rango_titoli", "scarto_titoli", "media_titoli"):
        for t in range(T):
            ids = [i for i in range(N) if M[t, i] and np.isfinite(x[t, i])]
            v = [float(x[t, i]) for i in ids]
            for i in ids:
                u = float(x[t, i])
                if op == "rango_titoli":
                    out[t, i] = 0.5 if len(v) == 1 else (sum(a < u for a in v) + (sum(a == u for a in v) - 1) / 2) / (len(v) - 1)
                else:
                    mm = v[0] if min(v) == max(v) else sum(v) / len(v)
                    out[t, i] = u - mm if op == "scarto_titoli" else mm
        return out
    for i in range(N):
        s = np.nan
        for t in range(T):
            u = float(x[t, i])
            if op in ("var", "diff", "ritardo"):
                if t >= par:
                    out[t, i] = float(x[t - par, i]) if op == "ritardo" else u - float(x[t - par, i])
                continue
            w = 252 if op == "sopra" else par
            mi = 202 if op == "sopra" else math.ceil(0.8 * par - 1e-9)
            i0 = max(0, t - w + 1)
            a = x[i0:t + 1, i].astype(float)
            b = y[i0:t + 1, i].astype(float)
            if op in ("corr", "beta", "pendenza"):
                if op == "pendenza":
                    b = np.arange(i0, t + 1, dtype=float)
                k = np.isfinite(a) & np.isfinite(b)
                a, b = a[k], b[k]
                if len(a) < mi or len(a) < 2:
                    continue
                if op == "corr":
                    if a.std() > 1e-6 * abs(a.mean()) and b.std() > 1e-6 * abs(b.mean()) and a.std() > 1e-12 and b.std() > 1e-12:
                        out[t, i] = np.corrcoef(a, b)[0, 1]
                else:
                    if b.std() > (0 if op == "pendenza" else max(1e-12, 1e-6 * abs(b.mean()))):
                        out[t, i] = ((a - a.mean()) * (b - b.mean())).sum() / ((b - b.mean()) ** 2).sum()
                continue
            v = a[np.isfinite(a)]
            if op == "media_esp":
                if np.isfinite(u):
                    s = u if not np.isfinite(s) else s + 2 / (par + 1) * (u - s)
                if len(v) >= mi:
                    out[t, i] = s
                continue
            if len(v) < mi or len(v) == 0:
                continue
            if op == "media":
                out[t, i] = v.mean()
            elif op == "somma":
                out[t, i] = v.sum()
            elif op in ("dev", "dispersione") and len(v) >= 2:
                out[t, i] = v.std(ddof=1)
            elif op in ("z_t", "sopra") and len(v) >= 2 and np.isfinite(u):
                sd = v.std(ddof=1)
                if sd > 1e-12 and sd > 1e-7 * abs(v.mean()):
                    z = (u - v.mean()) / sd
                    out[t, i] = z if op == "z_t" else (1.0 if z > par else -1.0)
            elif op == "asimmetria":
                d = v - v.mean()
                m2 = (d ** 2).mean()
                if m2 > 1e-24:
                    out[t, i] = (d ** 3).mean() / m2 ** 1.5
            elif op == "sopra_media" and np.isfinite(u):
                out[t, i] = u - v.mean()
            elif op == "massimo":
                out[t, i] = v.max()
            elif op == "minimo":
                out[t, i] = v.min()
            elif op == "dal_massimo":
                out[t, i] = u - v.max()
            elif op == "dal_minimo":
                out[t, i] = u - v.min()
            elif op in ("rango_t", "rango_tL") and np.isfinite(u):
                out[t, i] = (v <= u).sum() / len(v)
    return out


def finti(T, N, seme):
    """prezzi a caso: apertura, massimo, minimo, chiusura, volume, con buchi e titoli nati tardi."""
    rng = np.random.default_rng(seme)
    C_ = 50 * np.exp(np.cumsum(rng.normal(0, 0.015, (T, N)), axis=0))
    O = C_ * np.exp(rng.normal(0, 0.008, (T, N)))
    H = np.maximum(O, C_) * np.exp(np.abs(rng.normal(0, 0.006, (T, N))))
    L = np.minimum(O, C_) * np.exp(-np.abs(rng.normal(0, 0.006, (T, N))))
    V = np.exp(rng.normal(13, 0.6, (T, N)))
    p = dict(O=O, H=H, L=L, C=C_, V=V)
    for i in range(N):
        nato = int(rng.integers(0, T // 4)) if i % 3 == 0 else 0
        buchi = rng.random(T) < 0.01
        for x in p.values():
            x[:nato, i] = np.nan
            x[buchi, i] = np.nan
    return p


def dataset(p, mercato_p, azioni=False):
    io_ = dati.campi(p)
    M = np.isfinite(io_["lC"])
    R, trad, morto = dati.riempi(p["O"], p["C"])
    sig = dati.sigma60(io_["r"])
    with np.errstate(all="ignore"):
        q = np.where(np.isfinite(sig) & M, 0.01 / np.maximum(sig, 0.003), 0.0)
    merc = {(s, k): v[:, 0] for j, s in enumerate(m.FONTI) for k, v in dati.campi({a: b[:, j:j + 1] for a, b in mercato_p.items()}).items()}
    return dict(azioni=azioni, io=io_, pres=M, M=M, mercato=merc, R=R, trad=trad, morto=morto, sig=sig, q=q.astype(float),
                spesa=np.full(M.shape, 0.0005))


def uguali(a, b, tol=2e-3):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if not (np.isnan(a) == np.isnan(b)).all():
        return False, int((np.isnan(a) != np.isnan(b)).sum())
    k = ~np.isnan(a)
    d = np.abs(a[k] - b[k]) / np.maximum(1.0, np.abs(b[k]))
    return bool(k.sum() == 0 or d.max() <= tol), float(d.max()) if k.sum() else 0.0


def controllo_ops():
    d = dataset(finti(700, 7, 1), finti(700, 8, 2))
    val = m.Valuta(d)
    x = d["io"]["r"].copy()
    x[100:130, 1] = x[99, 1]          # tratto costante
    d["io"]["r"] = x
    d["io"]["lC"] = d["io"]["lC"]
    rng = np.random.default_rng(3)
    n = 0
    for op in m.OPS:
        if op == "meno" or op in ("neg", "ass", "segno", "positivo", "se") or op in ("+", "-", "*", "diviso", "maggiore", "max2", "min2"):
            continue
        prove = [m.estrai_par(rng, op) for _ in range(3)]
        if m.tipo_par(op) == "w":
            prove += [m.min_w(op), 252]
        for par in prove:
            figli = [("L", "io", "lC")] if op in m.LX else [("X", "io", "r")] + ([("X", "io", "dv")] if op in ("corr", "beta") else [])
            albero = (op, par) + tuple(figli)
            veloce = val(albero)
            a = val(figli[0])
            b = val(figli[-1])
            ref = lenta(op, a, b, par, d["M"])
            ok, err = uguali(veloce, ref)
            n += 1
            if not ok:
                FALLITI.append(f"{op} {par}: {err}")
    r, dv = d["io"]["r"], d["io"]["dv"]
    nan = np.nan
    semplici = {"neg": -r, "ass": np.abs(r), "segno": np.sign(r), "positivo": np.where(np.isnan(r), nan, np.where(r > 0, r, 0)),
                "+": r + dv, "-": r - dv, "*": r * dv, "diviso": np.where(np.abs(dv) < 1e-9, nan, r / dv),
                "maggiore": np.where(np.isnan(r + dv), nan, np.where(r > dv, 1, -1)), "max2": np.where(np.isnan(r + dv), nan, np.where(r > dv, r, dv)),
                "min2": np.where(np.isnan(r + dv), nan, np.where(r < dv, r, dv))}
    for op, ref in semplici.items():
        figli = (("X", "io", "r"),) + ((("X", "io", "dv"),) if op in m.DUE else ())
        ok, err = uguali(val((op, None) + figli), ref)
        n += 1
        if not ok:
            FALLITI.append(f"{op}: {err}")
    ok, err = uguali(val(("se", None, ("X", "io", "r"), ("X", "io", "dv"), ("X", "SPY", "r"))),
                     np.where(np.isnan(r), nan, np.where(r > 0, dv, val(("X", "SPY", "r")))))
    ok2, _ = uguali(val(("meno", ("SPY", "lH", "lL"))), val(("X", "SPY", "amp")))
    ok3, _ = uguali(val(("L", "io", "rel_TLT")), d["io"]["lC"] - val(("L", "TLT", "lC")))
    n += 3
    if not (ok and ok2 and ok3):
        FALLITI.append("se / meno / rel")
    # posizione, fitness, portafoglio: confronto con cicli semplici
    f = val(("media", 5, ("X", "io", "r")))
    for az in (False, True):
        d2 = dict(d, azioni=az)
        p = m.posizione(f, d2)
        T, N = f.shape
        ref = np.zeros((T, N))
        for t in range(T):
            ids = [i for i in range(N) if d["M"][t, i] and np.isfinite(f[t, i])]
            for i in range(N):
                if az:
                    if i in ids:
                        v = [f[t, j] for j in ids]
                        ref[t, i] = 2 * ((sum(a < f[t, i] for a in v) + (sum(a == f[t, i] for a in v) - 1) / 2) / (len(v) - 1)) - 1 if len(v) > 1 else 0
                elif d["M"][t, i] and np.isfinite(f[t, i]):
                    w = f[max(0, t - 251):t + 1, i].astype(float)
                    w = w[np.isfinite(w)]
                    if len(w) >= 200 and w.std(ddof=1) > 1e-6 * abs(w.mean()):
                        ref[t, i] = min(3, max(-3, (f[t, i] - w.mean()) / w.std(ddof=1)))
        ok, err = uguali(p, ref)
        n += 1
        if not ok:
            FALLITI.append(f"posizione azioni={az}: {err}")
        g = m.guadagno(p, d["M"], d["R"], d["q"], d["spesa"], az)
        gr = np.zeros(T)
        prima = np.zeros(N)
        for t in range(T):
            H = p[max(0, t - 4):t + 1].astype(float).sum(0) / 5
            k = d["M"][t]
            if k.sum() == 0:
                prima[:] = 0
                continue
            if az:
                H = np.where(k, H - H[k].mean(), 0)
            gr[t] = (H * d["R"][t] * d["q"][t] - d["spesa"][t] * np.abs(H - prima) * d["q"][t])[k].sum() / k.sum()
            prima = H
        ok, err = uguali(g, gr, 1e-5)
        n += 1
        if not ok:
            FALLITI.append(f"guadagno azioni={az}: {err}")
    n += conto_lento(d)
    return n


def conto_lento(d):
    """il portafoglio confrontato con un conto fatto a mano in dollari."""
    rng = np.random.default_rng(5)
    T, N = d["M"].shape
    sig = np.where(d["M"], 0.01, np.nan)
    s = np.where(d["M"], rng.normal(0, 1, (T, N)), 0)
    W = m.pesi_fondi(s, d["M"], sig, 1.5, 0.225)
    cassa = np.full(T, 0.0001)
    giorni = np.ones(T)
    prezzo = np.full((T, N), 50.0)
    no = np.zeros(N, bool)
    x = m.conto(W, d["R"], d["trad"], d["morto"], d["spesa"], prezzo, cassa, giorni, 300, T - 2, np.ones(N, bool), no, -1, cassa, no[:0] if False else np.zeros(T, bool), 0.0)[0]
    eq, pos = 10000.0, np.zeros(N)
    for t in range(300, T - 2):
        tot = pos.sum() + cash if t > 300 else eq
        voluto = np.zeros(N)
        for i in range(N):
            w = W[t, i]
            if pos[i] == 0 and w * tot < 50:
                w = 0
            voluto[i] = w * tot if d["trad"][t, i] else pos[i]
        spese = 0.0
        for i in range(N):
            delta = voluto[i] - pos[i]
            spese += abs(delta) * 0.0005 + abs(delta) / 50 * 0.000003 + (max(-delta, 0) * 20.6e-6 + max(-delta, 0) / 50 * 0.000166)
        dopo = tot - spese
        inv = voluto / tot * dopo            # pesi sul conto dopo le spese
        liquido = dopo - inv.sum()
        debito = max(0.0, inv.sum() - dopo)
        pos = inv * (1 + d["R"][t])
        cash = liquido + max(liquido, 0) * cassa[t] - debito * 0.0675 / 360
        nuovo = pos.sum() + cash
        ok = abs(nuovo / tot - 1 - x[t]) < 1e-9
        if not ok:
            FALLITI.append(f"conto al giorno {t}: {nuovo / tot - 1} {x[t]}")
            break
    return 1 + conto_corto()


def conto_corto():
    """due azioni comprate e lo SPY venduto a quote intere, con prestito: confronto con il conto in dollari."""
    rng = np.random.default_rng(6)
    T = 40
    R = rng.normal(0, 0.02, (T, 3))
    W = np.zeros((T, 3))
    W[:, :2] = rng.uniform(0.05, 0.2, (T, 2))
    az = np.array([True, True, False])
    si = np.ones((T, 3), bool)
    px = rng.uniform(200, 400, T)
    blocco = np.zeros(T, bool)
    blocco[10] = True
    cassa = np.full(T, 0.0001)
    spesa = np.full((T, 3), 0.0002)
    x = m.conto(W, R, si, ~si, spesa, np.zeros((T, 3)), cassa, np.ones(T), 0, T, np.zeros(3, bool), az, 2, px, blocco, 0.03)[0]
    eq, pos = 10000.0, np.zeros(3)
    liq = eq
    for t in range(T):
        tot = liq + pos.sum()
        voluto = W[t] * tot
        quote = math.floor(voluto[:2].sum() / px[t])
        voluto[2] = -quote * px[t]
        if blocco[t] and voluto[2] < pos[2]:
            voluto[2] = pos[2]
        d = voluto - pos
        spese = (np.abs(d) * 0.0002 + np.maximum(-d, 0) * 20.6e-6).sum()
        dopo = tot - spese
        inv = voluto / tot * dopo
        liq = dopo - inv.sum()
        comprati = inv[:2].sum()
        nuovo = liq + (inv * (1 + R[t])).sum() + max(0, dopo - comprati) * 0.0001 - (-inv[2]) * 0.03 / 360
        pos = inv * (1 + R[t])
        liq = nuovo - pos.sum()
        if abs(nuovo / tot - 1 - x[t]) > 1e-9:
            FALLITI.append(f"conto con lo SPY venduto al giorno {t}: {nuovo / tot - 1} {x[t]}")
            break
    return 1


def controllo_avanti():
    """cambiando i dati dopo il giorno t, ogni formula fino a t non cambia (dati veri dei fondi: solo valori)."""
    d1 = dati.fondi("2015-12-31")
    d2 = dati.fondi("2015-12-31")
    taglio = 2500
    rng = np.random.default_rng(9)
    for gruppo in ("io", "mercato"):
        for k, v in d2[gruppo].items():
            v = v.copy()
            v[taglio + 1:] = v[taglio + 1:] + rng.normal(0, 1, v[taglio + 1:].shape).astype(np.float32)
            d2[gruppo][k] = v
    v1, v2 = m.Valuta(d1), m.Valuta(d2)
    gr = m.Grammatica(False)
    rng = np.random.default_rng(11)
    cambiate = 0
    alberi = [gr.nuova(rng) for _ in range(600)]
    alberi += [(op, m.estrai_par(rng, op)) + tuple(gr.foglia(rng, a) for a in m.ARGS[op]) for op in m.OPS if op != "meno" for _ in range(3)]
    for a in alberi:
        x, y = v1(a)[:taglio + 1], v2(a)[:taglio + 1]
        p, q = m.posizione(v1(a), d1)[:taglio + 1], m.posizione(v2(a), d2)[:taglio + 1]
        if not (np.array_equal(x, y, equal_nan=True) and np.array_equal(p, q)):
            cambiate += 1
            FALLITI.append("guarda avanti: " + m.testo(a))
    return len(alberi), cambiate


def controllo_ricerca():
    """rendimenti a caso: niente in conferma; un segnale finto messo apposta nei dati: trovato. Dati tutti a caso."""
    T, N = 1500, 20
    for nome, forza in (("caso", 0.0), ("segnale", 0.004)):
        d = dataset(finti(T, N, 21), finti(T, 8, 22))
        if forza:
            r = np.nan_to_num(d["io"]["r"])
            segnale = m.fra_titoli(r, d["M"], 0)
            d["R"] = d["R"] + forza * np.nan_to_num(2 * segnale - 1)      # chi e' salito di piu' ieri sale domani
        d.update(nome="finto", blocchi=[(300, 600), (600, 900), (900, 1200)], conf=(1200, T - 2), sel=np.arange(300, 1200))
        C.D["fondi"] = d
        C._V.update(nome=None, R={})
        pool = C.nuovo_pool()
        stato = dati.TMP / f"finto_{nome}"
        ris, G = C.evolvi(pool, "fondi", 0, 4, 200, 8, [1, 2, 3, 4], stato)
        scelte, conti = C.scegli(pool, "fondi", 0, ris, G)
        pool.shutdown()
        __import__("shutil").rmtree(stato)
        conf = np.array([ris[s["testo"]]["conferma"] for s in scelte]) if scelte else np.zeros(1)
        cand = sorted((t for t in ris if ris[t]["F"] > 0), key=lambda t: -ris[t]["F"])[:200]
        tutte = np.array([ris[t]["conferma"] for t in cand]) if cand else np.zeros(1)
        print(f"{nome}: {conti}; F migliore {max(r['F'] for r in ris.values()):.2f}; conferma delle 200 migliori: media {tutte.mean():.2f}, quota positiva {(tutte > 0).mean():.2f};"
              f" formule rimaste media conferma {conf.mean():.2f}")
        # trovato: la formula scelta per prima porta il segnale (conferma forte) e molte formule rimaste reggono
        if forza and not (scelte and ris[scelte[0]["testo"]]["conferma"] > 2 and conf.mean() > 1 and conti["K"] >= 5):
            FALLITI.append("segnale finto non trovato")
        if not forza and not abs(tutte.mean()) < 0.6:
            FALLITI.append("con rendimenti a caso la conferma non e' intorno a zero")
        if forza:
            print("  prime formule trovate:", [s["testo"] for s in scelte[:3]])


if __name__ == "__main__":
    C.scalda()
    if sys.argv[1] == "ops":
        n = controllo_ops()
        na, c = controllo_avanti()
        print(f"operazioni confrontate con la versione lenta: {n} prove; formule controllate per lo sguardo avanti: {na}, cambiate {c}")
    else:
        controllo_ricerca()
    print("FALLITI:", len(FALLITI))
    for x in FALLITI[:12]:
        print(" ", x)
