"""Audit della prova 357 (F5 con la tendenza solo sulle comprate + «Comprare i crolli» sullo stesso conto). Solo 2021-2024.

Motore scritto da zero, in ordine di tempo (nessuna iterazione), a quantita': prezzi a 1 ora per F5, a 5 minuti per i crolli, funding a ogni
regolamento vero, regola del margine, stop orario. Riempimenti dei crolli rifatti come fa il bot (`paper_crolli._una`: rapporto dalle candele a
5 minuti). Pesi di F5TL rifatti con le funzioni da zero di `prova302_2026-12-26.py`.

Uso (dalla radice):  python3 audits/repro/prova357_2027-01-01.py <comando> <cartella temporanea>
  prepara (una volta) | base | giorni, scarica (una volta: giorni a rischio e mark a 1 minuto dall'archivio pubblico) | minuto | criteri | criteri_ora |
  quota4 | letture | sensi | minimi | margine | liquidazione (vuole <cartella>/fasce.json, le fasce pubbliche di Binance) | folla | misure | apertura |
  taglio | dati.  Esiti in `prova357_2027-01-01_esito_*`. Non scrive fuori dalla cartella temporanea. Al massimo 3 corse insieme (memoria)."""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

RAD = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAD))
PRIMO, FINE = 18631, 20087                       # 4 gennaio 2021 - 29 dicembre 2024
ND = FINE - PRIMO
G0 = 18628                                       # 1 gennaio 2021: inizio della griglia a 5 minuti
M5 = 288
BTC = "BTCUSDT"
T0 = time.time()
ANNO = pd.to_datetime(np.arange(PRIMO, FINE) * 86400, unit="s").year.to_numpy()
RIS = RAD / "research" / "insieme" / "risultati_357"


def log(*a):
    print(f"[{time.time() - T0:5.0f}s]", *a, flush=True)


# ------------------------------------------------------------------------------------------------ preparazione
def prepara(C: Path):
    import importlib.util
    from research.insieme import prova_323 as m3
    from research.programma6 import seconda as sc
    from research.programma7 import trecentoquarantottesima as m348
    from research.src import vault
    sp = importlib.util.spec_from_file_location("p302", RAD / "audits/repro/prova302_2026-12-26.py")
    argv, sys.argv = sys.argv, [sys.argv[0], "base", "--cache", str(C)]
    p302 = importlib.util.module_from_spec(sp)
    try:
        sp.loader.exec_module(p302)
    finally:
        sys.argv = argv
    cx, sett, gior = m3.carica()
    pan, ps = cx["pan"], cx["ps"]
    sim = list(pan["simboli"])
    r0 = int(np.searchsorted(ps["lunedi"], PRIMO))
    d = {"pan": pan, "lunedi": ps["lunedi"], "U": ps["U"], "r0": r0}
    W5 = p302.pesi_f5(d)
    mio, _ = p302.libro(d, W5, lati=(1,), tetto=0.5, mm=1.5)
    loro = 1.5 * sett["F5TL"][r0:r0 + 208]
    log("pesi F5TL rifatti da zero, scarto massimo", float(np.abs(mio - loro).max()))
    usate = sorted(set(np.flatnonzero((loro != 0).any(0)).tolist()) | {sim.index(BTC)})
    griglia = np.arange(PRIMO * 24, (FINE + 1) * 24)
    H, fnd, senza = {}, {}, 0
    for j in usate:
        b = vault.ore_sviluppo(sim[j])
        H[j] = None if b.empty else b[["open", "high", "low", "close"]].reindex(griglia).to_numpy(float)
        senza += b.empty
        a = sc._regolamenti(sc.simbolo_base(sim[j], pan.get("rilanci"))[0], api=False)[0]
        h = np.rint(a["ts"].to_numpy(np.int64) / 3_600_000).astype(np.int64) - PRIMO * 24
        k = (h >= 0) & (h <= ND * 24)
        fnd[j] = (h[k], a["tasso"].to_numpy(float)[k])
    R0 = np.nan_to_num(cx["R"])
    F = np.nan_to_num(cx["F"])
    log("monete di F5", len(usate), "senza ore", senza)
    filtri = json.loads((m348.RIS.parent / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json").read_text())["vero"]
    veri = json.loads((RAD / "bot/portafoglio/filtri_conto_vero.json").read_text())["filtri"]
    # --- universo dei crolli rifatto: le 50 monete col volume medio piu' alto nei 30 giorni prima del mese
    u = json.loads((m348.RIS / "universo.json").read_text())
    V, t0 = pan["quote_volume"], int(pan["t0"])
    diversi = 0
    nomi_ok = np.array([sc.simbolo_base(n, pan.get("rilanci"))[0] not in (m348.FUORI | set(pan.get("non_monete") or {})) for n in sim])
    for m in u:
        i = (pd.Timestamp(m + "-01") - pd.Timestamp("1970-01-01")).days - t0
        X = V[i - 30:i]
        ok = np.isfinite(X).all(0) & (np.nan_to_num(X) > 0).all(0) & nomi_ok
        top = sorted(np.flatnonzero(ok), key=lambda j: -X[:, j].mean())[:50]
        diversi += set(sim[j] for j in top) != set(u[m])
    log("mesi dell'universo diversi dal mio:", diversi, "su", len(u))
    # --- candele a 5 minuti
    N = m348.N
    A = {}
    for col in sorted({c for x in u.values() for c in x} | {BTC}):
        base, _, al = sc.simbolo_base(col, pan.get("rilanci"))
        a = m348.cinque(base).astype(np.float64)
        fine = N if al is None else max(0, min(N, (al - G0) * M5))
        a[:, fine:] = np.nan
        if np.isfinite(a[3]).any():
            A[col] = a
    fc = {}
    for col in A:
        a = sc._regolamenti(sc.simbolo_base(col, pan.get("rilanci"))[0], api=False)[0]
        fc[col] = (a["ts"].to_numpy(np.int64) // 300_000 - G0 * M5, a["tasso"].to_numpy(float))
    log("monete dei crolli", len(A))
    pickle.dump(dict(W=mio, Wloro=loro, sim=sim, usate=usate, H=H, fnd=fnd, R0=R0, F=F, costo=cx["costo"], minimo=np.array([float(veri.get(s, {}).get("valore_minimo", 5.0)) for s in sim]),
                     passo=np.array([float(veri.get(s, {}).get("passo", 0.0)) for s in sim]), filtri=filtri, u=u, fc=fc), open(C / "base.pkl", "wb"), protocol=4)
    np.savez(C / "cinque.npz", **{k: v.astype(np.float64) for k, v in A.items()})
    log("salvato")
    for X in (0.12, 0.096, 0.108, 0.132, 0.144):
        ev = riempimenti(A, u, fc, X)
        pickle.dump(ev, open(C / f"ev_{X}.pkl", "wb"), protocol=4)
        log("distanza", X, "riempimenti possibili", len(ev))
    ev = riempimenti(A, u, fc, 0.12, ritardo=1)
    pickle.dump(ev, open(C / "ev_rit.pkl", "wb"), protocol=4)


def riempimenti(A, u, fc, X, ritardo=0):
    """Ogni candela in cui l'ordine fermo sarebbe stato toccato, con la sua uscita. Regole del bot (`paper_crolli._una`, `_esce`)."""
    B = A[BTC]
    N = B.shape[1]
    bp = np.r_[np.nan, B[3][:-1]]                                  # chiusura di Bitcoin della candela prima
    bl = np.r_[np.full(1 + ritardo, np.nan), B[3][:N - 1 - ritardo]]
    k = np.arange(N)
    ora = k // 12 * 12 - 1                                         # ultima candela dell'ora intera prima
    bo = np.where(ora >= 0, B[3][np.maximum(ora, 0)], np.nan)
    mese = {}
    for m in u:
        a = (pd.Timestamp(m + "-01") - pd.Timestamp("1970-01-01")).days
        b = ((pd.Timestamp(m + "-01") + pd.offsets.MonthBegin(1)) - pd.Timestamp("1970-01-01")).days
        mese[m] = ((a - G0) * M5, (b - G0) * M5)
    bF = pd.Series(B[3]).ffill().to_numpy()
    out = []
    for s, a in A.items():
        if s == BTC:
            continue
        o, h, l, c = a
        cF = pd.Series(c).ffill().to_numpy()
        r = np.where(ora >= 0, c[np.maximum(ora, 0)], np.nan) / bo
        L = r * bl * (1 - X)
        dentro = np.zeros(N, bool)
        for m, x in u.items():
            if s in x:
                dentro[mese[m][0]:mese[m][1]] = True
        with np.errstate(invalid="ignore"):
            T = np.flatnonzero(dentro & np.isfinite(np.r_[np.nan, c[:-1]]) & np.isfinite(B[3]) & (o >= L) & (l < L))
        ks, ts = fc[s]
        kb, tb = fc[BTC]
        for t in T:
            R = r[t]
            fatto = None
            for v in range(t + 1, min(N, t + 40 * M5)):
                if not (np.isfinite(o[v]) and np.isfinite(B[3][v])):
                    continue
                if v <= t + M5 and np.isfinite(bp[v]):
                    liv = R * bp[v]
                    if o[v] >= liv:
                        fatto = (v, o[v], "apertura")
                        break
                    if h[v] > liv:
                        fatto = (v, liv, "limite")
                        break
                if v >= t + M5:
                    fatto = (v, c[v], "tempo")
                    break
            if fatto is None:
                v = int(np.flatnonzero(np.isfinite(c))[-1])
                fatto = (max(v, t), c[v], "fine")
            v, px, tipo = fatto
            g = [(int(x), float(y), float(cF[x]), float(bF[x]), 0.0) for x, y in zip(ks, ts) if t < x <= v]
            gb = [(int(x), 0.0, float(cF[x]), float(bF[x]), float(y)) for x, y in zip(kb, tb) if t < x <= v]
            out.append(dict(s=s, t=int(t), u=int(v), L=float(L[t]), c=float(c[t]), b0=float(B[3][t]), px=float(px), bx=float(B[3][v]) if np.isfinite(B[3][v]) else float(bF[v]), tipo=tipo, f=g + gb))
    out.sort(key=lambda x: (x["t"], x["c"] / x["L"], x["s"]))
    return out


# ------------------------------------------------------------------------------------------------ dati pronti
class D:
    def __init__(self, C: Path):
        b = pickle.load(open(C / "base.pkl", "rb"))
        self.__dict__.update(b)
        self.C = C
        if not (C / "cF.npy").exists():                             # chiusure (riempite) e minimi in un file solo, letto senza copiarlo in memoria
            z = np.load(C / "cinque.npz")
            K = np.lib.format.open_memmap(C / "cF.npy", "w+", np.float64, (len(z.files), 2, z[BTC].shape[1]))
            for i, k in enumerate(z.files):
                a = z[k]
                K[i, 0], K[i, 1] = pd.Series(a[3]).ffill().to_numpy(), a[2]
            K.flush()
            (C / "nomi5.json").write_text(json.dumps(z.files))
        K = np.load(C / "cF.npy", mmap_mode="r")
        nomi = json.loads((C / "nomi5.json").read_text())
        self.cF = {k: K[i, 0] for i, k in enumerate(nomi)}
        self.A = {k: (None, None, K[i, 1]) for i, k in enumerate(nomi)}
        self.j = np.array(self.usate)
        n = len(self.usate)
        self.O = np.full((ND + 1, n), np.nan)                       # apertura delle 00:00
        self.P = np.full((ND, 24, n), np.nan)                       # chiusure orarie
        self.Hi, self.Lo = np.full((ND, 24, n), np.nan), np.full((ND, 24, n), np.nan)
        self.ok1, self.cb, self.cs = np.zeros((ND, n), bool), np.zeros((ND, n)), np.zeros((ND, n))
        self.sim_u = [self.sim[j] for j in self.usate]
        for q, j in enumerate(self.usate):
            a = self.H[j]
            if a is None:
                self.O[:, q], self.P[:, :, q] = 1.0, 1.0
                continue
            x = a[:ND * 24].reshape(ND, 24, 4)
            self.O[:ND, q], self.P[:, :, q], self.Hi[:, :, q], self.Lo[:, :, q] = x[:, 0, 0], x[:, :, 3], x[:, :, 1], x[:, :, 2]
            self.O[ND, q] = a[ND * 24, 0]
            o, h, l, p1 = x[:, 0, 0], x[:, 0, 1], x[:, 0, 2], x[:, 1, 0]
            buono = np.isfinite(x[:, :2, :]).all(axis=(1, 2))
            c = self.costo[j]
            with np.errstate(all="ignore"):
                self.cb[:, q] = np.where(buono, np.where(l < o, 0.0002, c + p1 / o - 1), c)
                self.cs[:, q] = np.where(buono, np.where(h > o, 0.0002, c + 1 - p1 / o), c)
        # funding per ora: la quota del regolamento all'inizio dell'ora h si paga sulla posizione tenuta nell'ora h-1
        self.fo = np.zeros((ND * 24 + 1, n))
        for q, j in enumerate(self.usate):
            h, t = self.fnd[j]
            np.add.at(self.fo[:, q], h, t)
        self.c = self.costo[self.j]
        self.minj = self.minimo[self.j]
        self.R0j = self.R0[:, self.j]
        self.W0 = self.W[:, self.j]


def scarto(s):
    return 0.0001 if s in (BTC, "ETHUSDT", "SOLUSDT") else 0.0002


def giu(q, passo):
    return q if passo <= 0 else np.floor(q / passo + 1e-9) * passo


# ------------------------------------------------------------------------------------------------ il motore
def corri(d: D, ev, q=1 / 30, w5=1.0, modo="giorno", stop=0.35, leva=5.0, posti=10, volte=1.0, capitale=1000.0, cresce=False, esatta=False, margine=True, tetto=None,
          minimi=True, riserva_cop=True, tieni=False, f5_tutti=False, extra_f5=0.0, riduci_f5=None, ogni_quota="mezzanotte", stop_crolli=True, minuto=False, riparte="prova", ora_f5=0, fondo_fuori=False, senza=None, fondo_lunedi=False):
    """Un conto. `modo`: «giorno» = F5 riportata ogni giorno ai pesi del lunedi' (come il programma della prova), «settimana» = quantita' ferme fino al
    lunedi' dopo (come il bot). `cresce`: i minimi si guardano sul conto vero che cresce da `capitale`, altrimenti sempre come a `capitale` USDT.
    `minuto`: nei giorni scaricati (`d.minuti`) lo stop si guarda ogni minuto sul prezzo mark, come il bot. `riparte`: «prova» = primo lunedi' dopo
    almeno 3 giorni, «bot» = il lunedi' dopo.
    `fondo_fuori`: stop e discesa sul conto senza il funding di F5 maturato dal lunedi' (come il motore della 275); falso = con il funding, come il bot.
    `fondo_lunedi`: il funding di F5 si paga sul valore del lunedi' (come il programma), non su quello del momento.
    `senza`: giorni in cui i crolli non entrano ne' restano (entrate che li toccano tolte). `tetto`: lordo massimo del conto insieme: un'entrata dei crolli che lo supera non parte. `riduci_f5`: lordo massimo, e F5 si taglia per farle posto."""
    n = len(d.usate)
    Q = np.zeros(n)                                                # quantita' di F5 (conto iniziale = 1)
    cassa = 1.0
    px = np.where(np.isfinite(d.O[0]), d.O[0], 1.0)
    E, X = np.zeros(ND), np.zeros(ND * 24)
    lordo, netto_lordo, margine_su = np.zeros(ND * 24), np.zeros(ND * 24), np.zeros(ND * 24)
    aperte, riposo, ops, cont = [], {}, [], dict(posti=0, riposo=0, margine=0, minimi=0, tetto=0, tolti=0, guardate=0)
    off = (PRIMO - G0) * M5
    i = next((k for k, x in enumerate(ev) if x["t"] >= off), len(ev))
    massimo, fermo_fino, stops = 1.0, -1, []
    minn = 50
    spesef5 = spesec = 0.0
    btcF = d.cF[BTC]
    libri = []
    cap = lambda E0: capitale * E0 if cresce else capitale
    spostate = 0.0
    fondo = []
    fs = 0.0
    for g in range(ND):
        # ---- mezzanotte: prezzi d'apertura, conto
        o = np.where(np.isfinite(d.O[g]), d.O[g], px)
        valc = sum(vale(d, x, off + g * M5 - 1) for x in aperte)
        E0 = cassa + float(Q @ o) + valc
        if g:
            E[g - 1] = E0
        if g % 7 == 0:
            fs, plun = 0.0, o.copy()
            massimo = max(massimo, E0) if fondo_fuori else massimo
        px = o
        if g >= fermo_fino and fermo_fino >= 0:
            massimo, fermo_fino = E0, -1
        attivo = fermo_fino < 0
        w = d.W0[g // 7] * w5

        def ribilancia(Q, cassa, o, E0, cb, cs):
            voluta = w * E0 / o
            dq = voluta - Q
            if minimi and not f5_tutti:
                nuovo = (Q == 0) | (np.sign(voluta) != np.sign(Q))
                c1 = cap(E0) / E0
                fermo = ~nuovo & (np.abs(dq) * o * c1 < d.minj) & (voluta != 0)
                dq = np.where(fermo, 0.0, dq)
                piccola = nuovo & (np.abs(voluta) * o * c1 < d.minj)
                dq = np.where(piccola, -Q, dq)
            sp = np.abs(dq) * o * (np.where(dq > 0, cb, cs) + extra_f5) * volte
            return Q + dq, cassa - float(dq @ o) - float(sp.sum()), float(sp.sum()) / E0

        tocca = modo == "giorno" or g % 7 == 0
        if attivo and tocca and not ora_f5:
            Q, cassa, z_ = ribilancia(Q, cassa, o, E0, d.cb[g], d.cs[g])
            spesef5 += z_
        # ---- ora per ora
        for h in range(24):
            hh = g * 24 + h
            a5 = off + hh * 12
            if attivo and tocca and ora_f5 and h == ora_f5:        # F5 in ritardo: ai prezzi di quest'ora, tutta a mercato (severo)
                E1 = cassa + float(Q @ px) + sum(vale(d, y, a5 - 1) for y in aperte)
                Q, cassa, z_ = ribilancia(Q, cassa, px, E1, d.c, d.c)
                spesef5 += z_
            guarda = minuto and attivo and g in d.minuti
            if guarda:
                foto, prima_ops = (cassa, list(aperte)), len(ops)
            if attivo:
                while i < len(ev) and ev[i]["t"] < a5 + 12:
                    x = ev[i]
                    i += 1
                    s, t = x["s"], x["t"]
                    if x["t"] < a5:
                        continue
                    if senza and any(z in senza for z in range((t - off) // M5, (x["u"] - off) // M5 + 1)):
                        continue
                    if t <= riposo.get(s, -1):
                        cont["riposo"] += 1
                        continue
                    # chi e' uscito prima di questa candela libera il posto
                    for y in [y for y in aperte if y["u"] < t]:
                        cassa += vale(d, y, t)
                        aperte.remove(y)
                    if len(aperte) >= posti:
                        cont["posti"] += 1
                        continue
                    nom5 = float(np.abs(Q) @ px)                     # F5 alla chiusura dell'ora finita prima
                    conto = cassa + float(Q @ px) + sum(vale(d, y, t - 1) for y in aperte)
                    nomc = sum(y["q"] * d.cF[y["s"]][t - 1] + y["qb"] * btcF[t - 1] for y in aperte)
                    V = q * (conto if ogni_quota == "adesso" else E0)
                    if margine:
                        cont["guardate"] += 1
                        libero = conto - (nom5 + nomc) / leva
                        ccop = 0.0
                        cu = cap(E0) * q
                        if riserva_cop and (esatta or giu(cu / btcF[t - 1], 0.001) * btcF[t - 1] >= 50):
                            ccop = V / leva * (posti - len(aperte))
                        su = int(min(50, max(0, np.floor((libero - ccop) / (V / leva) + 1e-9))))
                        if su < 50:
                            cont["tolti"] += 1
                            minn = min(minn, su)
                            occ = {y["s"] for y in aperte} | {k for k, v in riposo.items() if t <= v}
                            m = str(pd.Timestamp((G0 + t // M5) * 86400, unit="s"))[:7]
                            if s not in [z for z in d.u[m] if z not in occ][:su]:
                                cont["margine"] += 1
                                continue
                    if tetto is not None and nom5 + nomc + V > tetto * conto + 1e-12:
                        cont["tetto"] += 1
                        continue
                    if riduci_f5 is not None:
                        troppo = (nom5 + nomc + V) / conto - riduci_f5
                        if troppo > 1e-12 and nom5 > 0:
                            k = min(1.0, troppo * conto / nom5)
                            dq = -Q * k
                            sp = float((np.abs(dq) * px) @ d.c) * volte
                            cassa -= float(dq @ px) + sp
                            spesef5 += sp / E0
                            spostate += k
                            Q = Q + dq
                    y = entra(d, x, V, cap(E0) * q, esatta, volte, minimi)
                    if y is None:
                        cont["minimi"] += 1
                        continue
                    spesec += y["spese"] / E0
                    y["g"], y["E0"] = g, E0
                    y["corta"] = bool(s in d.sim_u and Q[d.sim_u.index(s)] < 0)
                    aperte.append(y)
                    ops.append(y)
                    riposo[s] = x["u"] + M5
            p = d.P[g, h]
            if guarda:
                tutte = foto[1] + ops[prima_ops:]
                via, nom = al_minuto(d, g, h, a5, foto[0] - (fs if fondo_fuori else 0.0), Q, np.where(np.isfinite(p), p, px), tutte)
                mx = np.maximum.accumulate(np.r_[massimo, via])[1:]
                dm = via / mx - 1
                giu_ = np.flatnonzero(dm <= -stop + 1e-15) if stop else []
                zz = int(dm[:(int(giu_[0]) + 1 if len(giu_) else 60)].argmin())      # dopo lo stop il conto e' fermo
                fondo.append((float(dm[zz]), hh * 60 + zz, float(nom[zz] / via[zz]), float(via[zz])))
                if len(giu_):
                    z = int(giu_[0])
                    c0 = a5 + z // 5
                    mk = prezzi_minuto(d, g, h, np.where(np.isfinite(p), p, px))[z]
                    cassa = foto[0] + float(Q @ mk) - float((np.abs(Q) * mk) @ d.c) * volte
                    spesef5 += float((np.abs(Q) * mk) @ d.c) * volte / E0
                    for y in tutte:
                        if y["t"] > c0:
                            ops.remove(y)
                            riposo.pop(y["s"], None)
                            continue
                        v = valm(d, y, g, h, a5, z)
                        if y["u"] >= c0:
                            v -= (y["q"] * d.cF[y["s"]][c0] * (0.0005 + scarto(y["s"])) + y["qb"] * btcF[c0] * 0.0006) * volte
                            y["fermata"] = True
                        cassa += v
                    Q, aperte, attivo = np.zeros(n), [], False
                    x3 = PRIMO + g + (3 if riparte == "prova" else 1)
                    fermo_fino = x3 + ((-(x3 + 3)) % 7) - PRIMO
                    stops.append(str(pd.Timestamp((PRIMO + g) * 86400 + h * 3600 + z * 60, unit="s")))
                massimo = float(max(massimo, mx[: (z + 1 if len(giu_) else 60)].max()))
            px = np.where(np.isfinite(p), p, px)
            if h == 23:                                            # monete senza ore: il movimento del giorno dal pannello
                for z, jj in enumerate(d.usate):
                    if d.H[jj] is None and Q[z]:
                        cassa += Q[z] * px[z] * d.R0j[g, z]
            # funding del regolamento alla fine di quest'ora
            f = d.fo[hh + 1]
            if Q.any() and f.any():
                pf = float((Q * (plun if fondo_lunedi else px)) @ f)
                cassa -= pf
                fs -= pf
            fin5 = a5 + 11
            for y in [y for y in aperte if y["u"] <= fin5]:
                cassa += vale(d, y, fin5)
                aperte.remove(y)
            vc = [vale(d, y, fin5) for y in aperte]
            val = cassa + float(Q @ px) + sum(vc)
            segnato = val - (fs if fondo_fuori else 0.0)
            X[hh] = segnato
            nomc = sum(y["q"] * d.cF[y["s"]][fin5] + y["qb"] * btcF[fin5] for y in aperte)
            n5 = float(np.abs(Q) @ px)
            lordo[hh] = (n5 + nomc) / val
            if aperte:
                tot = {s: Q[z] * px[z] for z, s in enumerate(d.sim_u) if Q[z]}
                for y in aperte:
                    tot[y["s"]] = tot.get(y["s"], 0.0) + y["q"] * d.cF[y["s"]][fin5]
                    if y["qb"]:
                        tot[BTC] = tot.get(BTC, 0.0) - y["qb"] * btcF[fin5]
                netto_lordo[hh] = sum(abs(v) for v in tot.values()) / val
            else:
                netto_lordo[hh] = lordo[hh]
            if tieni:
                libri.append((Q.copy(), [(y["s"], y["q"], y["qb"], y["t"], y["u"]) for y in aperte], cassa, val, massimo))
            massimo = max(massimo, segnato)
            if attivo and stop and segnato <= (1 - stop) * massimo:
                sp = float((np.abs(Q) * px) @ d.c) * volte
                cassa += float(Q @ px) - sp
                Q = np.zeros(n)
                if stop_crolli:
                    for y in aperte:                               # a mercato alla chiusura dell'ora
                        v = vale(d, y, fin5) - (y["q"] * d.cF[y["s"]][fin5] * (0.0005 + scarto(y["s"])) + y["qb"] * btcF[fin5] * 0.0006) * volte
                        cassa += v
                        y["fermata"] = True
                    aperte = []
                attivo = False
                x3 = PRIMO + g + (3 if riparte == "prova" else 1)
                fermo_fino = x3 + ((-(x3 + 3)) % 7) - PRIMO
                stops.append(str(pd.Timestamp((PRIMO + g) * 86400 + h * 3600, unit="s")))
        # il giorno finisce: il massimo riparte dal conto al prezzo d'apertura dopo
    o = np.where(np.isfinite(d.O[ND]), d.O[ND], px)
    E[ND - 1] = cassa + float(Q @ o) + sum(vale(d, x, off + ND * M5 - 1) for x in aperte)
    r = dict(E=E, X=X, lordo=lordo, netto=netto_lordo, ops=ops, cont=cont, stops=stops, minn=minn, spese_f5=spesef5, spese_cr=spesec, libri=libri, spostate=spostate, fondo=fondo)
    r["rg"] = E / np.r_[1.0, E[:-1]] - 1
    return r


def prezzi_minuto(d, g, h, riserva):
    """(60, monete di F5) il mark a 1 minuto dell'ora h; dove manca, la chiusura dell'ora."""
    m = d.minuti[g][0][h * 60:(h + 1) * 60]
    return np.where(np.isfinite(m), m, riserva)


def valm(d, y, g, h, a5, z):
    """La posizione dei crolli al minuto z dell'ora, sul mark."""
    c = a5 + z // 5
    if c < y["t"]:
        return 0.0
    if c > y["u"]:
        return vale(d, y, c)
    M = h * 60 + z
    a, b = d.minuti[g][1].get(y["s"]), d.minuti[g][1][BTC]
    p = a[M] if a is not None and np.isfinite(a[M]) else d.cF[y["s"]][c]
    if c == y["t"]:
        p = min(p, y["L"])
    pb = b[M] if np.isfinite(b[M]) else d.cF[BTC][c]
    f = sum(-y["q"] * pc * r + y["qb"] * pbb * rb for m, r, pc, pbb, rb in y["f"] if m <= c)
    return y["q"] * (p - y["L"]) - y["qb"] * (pb - y["b0"]) - y["sin"] + f


def al_minuto(d, g, h, a5, cassa, Q, riserva, tutte):
    mk = prezzi_minuto(d, g, h, riserva)
    via = cassa + mk @ Q
    nom = mk @ np.abs(Q)
    for y in tutte:
        v = np.array([valm(d, y, g, h, a5, z) for z in range(60)])
        via = via + v
        cc = a5 + np.arange(60) // 5
        nom = nom + np.where((cc >= y["t"]) & (cc <= y["u"]), y["q"] * d.cF[y["s"]][cc] + y["qb"] * d.cF[BTC][cc], 0.0)
    return via, nom


def carica_minuti(d, C):
    S = json.loads((C / "serve.json").read_text())["giorni"]
    d.minuti = {}
    for g, v in S.items():
        a = np.full((1440, len(d.usate)), np.nan)
        x = {}
        for s in v:
            f = C / "mark" / f"{s}_{g}.npy"
            if f.exists():
                z = pd.Series(np.load(f)[3]).ffill().to_numpy()
                x[s] = z
                if s in d.sim_u:
                    a[:, d.sim_u.index(s)] = z
        d.minuti[int(g)] = (a, x)


def entra(d, x, V, Vc, esatta, volte, minimi=True):
    """Posizione di V (unita' di conto); quantita' e minimi come una posizione di Vc USDT."""
    s, L, b0 = x["s"], x["L"], x["b0"]
    f = d.filtri.get(s, {})
    if esatta:
        q, qb = Vc / L, Vc / b0
    else:
        q, qb = giu(Vc / L, f.get("passo", 0)), giu(Vc / b0, 0.001)
        if minimi and q * L < f.get("valore_minimo", 5.0):
            return None
        if qb * b0 < 50:
            qb = 0.0
    k = V / Vc
    q, qb = q * k, qb * k
    sin = (q * L * 0.0002 + qb * b0 * 0.0006) * volte
    sout = (q * x["px"] * (0.0002 if x["tipo"] == "limite" else 0.0005 + scarto(s)) + qb * x["bx"] * 0.0006) * volte
    return dict(x, q=q, qb=qb, sin=sin, sout=sout, spese=sin + sout)


def vale(d, y, k):
    """Guadagno della posizione dei crolli segnato alla chiusura della candela k (a k >= u: quello finale)."""
    fin = k >= y["u"]
    k = min(k, y["u"])
    if k < y["t"]:
        return 0.0
    p, b = (y["px"], y["bx"]) if fin else (d.cF[y["s"]][k], d.cF[BTC][k])
    f = sum(-y["q"] * pc * r + y["qb"] * pb * rb for m, r, pc, pb, rb in y["f"] if m <= k)
    return y["q"] * (p - y["L"]) - y["qb"] * (b - y["b0"]) - y["sin"] - (y["sout"] if fin else 0.0) + f


# ------------------------------------------------------------------------------------------------ misure
def mis(r):
    E, X = r["E"], np.r_[1.0, r["X"]]
    dd = X / np.maximum.accumulate(X) - 1
    rg = r["rg"]
    w = np.r_[1.0, E][7::7] / np.r_[1.0, E][:-7:7] - 1
    a = {int(y): float(np.prod(1 + rg[ANNO == y]) - 1) for y in (2021, 2022, 2023, 2024)}
    return dict(annuo=float(E[-1] ** (365 / ND) - 1), finale=float(E[-1]), discesa=float(dd.min()), quando=str(pd.Timestamp(PRIMO * 86400 + int(dd.argmin()) * 3600, unit="s")),
                sharpe=float(rg.mean() / rg.std(ddof=1) * 365 ** 0.5), anni=a, stop=r["stops"], entrate=len(r["ops"]), lordo=float(r["lordo"].max()), lordo_netto=float(r["netto"].max()),
                t=t_nw(w), cont=r["cont"])


def t_nw(w, L=4):
    x = w - w.mean()
    n = len(x)
    v = x @ x / n
    for k in range(1, L + 1):
        v += 2 * (1 - k / (L + 1)) * (x[k:] @ x[:-k]) / n
    return float(w.mean() / np.sqrt(v / n))


def riga(nome, r):
    m = mis(r)
    print(f"{nome:<58} {m['annuo'] * 100:6.1f}% {m['discesa'] * 100:6.1f}% Sh {m['sharpe']:.2f} t {m['t']:.2f} | " + " ".join(f"{v * 100:+6.0f}%" for v in m["anni"].values())
          + f" | lordo {m['lordo']:.2f} netto {m['lordo_netto']:.2f} | entrate {m['entrate']} {({k: v for k, v in m['cont'].items() if v})} stop {len(m['stop'])} {m['stop'][:3]}", flush=True)
    return m


def pubblicata(nome="A"):
    x = pd.read_csv(RIS / f"giorni_{nome}.csv.gz")
    return x


def base(C):
    d = D(C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    out = {}
    for nome, k in (("A, F5 riportata ogni giorno (come la prova)", dict()), ("F5TL sola, ogni giorno", dict(q=1 / 30, ev=[])),
                    ("B, ogni giorno", dict(q=0.02, w5=0.8)),
                    ("A, F5 a quantita' ferme nella settimana (come il bot)", dict(modo="settimana")), ("F5TL sola, a settimana", dict(modo="settimana", ev=[])),
                    ("B, a settimana", dict(modo="settimana", q=0.02, w5=0.8))):
        k = dict(k)
        e = k.pop("ev", ev)
        r = corri(d, e, **k)
        out[nome] = riga(nome, r)
        if nome.startswith(("A,", "B,")) and k.get("modo", "giorno") == "giorno":
            p = pubblicata(nome[0])
            diff = r["rg"] - p["rendimento"].to_numpy()
            po = pd.read_csv(RIS / f"operazioni_{nome[0]}.csv.gz")
            mie = {(x["s"], x["t"] - (PRIMO - G0) * M5) for x in r["ops"]}
            loro = set(zip(po["moneta"], po["candela_entrata"]))
            netti = {(x["s"], x["t"] - (PRIMO - G0) * M5): vale(d, x, x["u"]) / (x["E0"] * (1 / 30 if nome[0] == "A" else 0.02)) for x in r["ops"]}
            ln = {(a, b): c for a, b, c in zip(po["moneta"], po["candela_entrata"], po["netto_su_posizione"])}
            com = mie & loro
            out[nome]["contro_la_prova"] = dict(finale_prova=float(p["capitale_fine_giorno"].iloc[-1]), scarto_finale=float(r["E"][-1] / p["capitale_fine_giorno"].iloc[-1] - 1),
                                                scarto_giorno_max=float(np.abs(diff).max()), scarto_giorno_medio=float(np.abs(diff).mean()), entrate_mie=len(mie), entrate_loro=len(loro),
                                                in_comune=len(com), scarto_netto_operazione_max=float(max(abs(netti[k] - ln[k]) for k in com)))
            print("   contro la prova:", out[nome]["contro_la_prova"], flush=True)
    (C / "esito_base.json").write_text(json.dumps(out, indent=1, default=float))


def giorni(C):
    """I giorni in cui il limite prudente dell'ora (comprate al minimo, vendute al massimo) arriva al -33% dal massimo, e le monete tenute: `serve.json`."""
    from research.programma6 import seconda as sc
    d = D(C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    off, serve = (PRIMO - G0) * M5, {}
    sett = dict(modo="settimana")
    for e, k in ((ev, {}), (ev, sett), (ev, dict(stop=0.34, **sett)), ([], sett), ([], {}), (ev, dict(q=0.02, w5=0.8)), (ev, dict(q=0.02, w5=0.8, **sett)),
                 (ev, dict(w5=0.889)), (ev, dict(w5=0.889, **sett)), ([], dict(w5=0.87, **sett))):
        r = corri(d, e, tieni=True, **k)
        px, mm = np.where(np.isfinite(d.O[0]), d.O[0], 1.0), 1.0
        for h in range(ND * 24):
            g, hh = divmod(h, 24)
            Q, ap, _, v, _ = r["libri"][h]
            px = np.where(np.isfinite(d.P[g, hh]), d.P[g, hh], px)
            lo, hi = np.where(np.isfinite(d.Lo[g, hh]), d.Lo[g, hh], px), np.where(np.isfinite(d.Hi[g, hh]), d.Hi[g, hh], px)
            a5 = off + h * 12
            w = v + float(Q @ (np.where(Q > 0, lo, hi) - px))
            for s, q, qb, t, u in ap:
                w += q * (np.nanmin(np.r_[d.A[s][2][max(t, a5):a5 + 12], d.cF[s][a5 + 11]]) - d.cF[s][a5 + 11])
            if w <= 0.67 * mm:
                serve.setdefault(g, {BTC}).update(d.sim_u[i] for i in np.flatnonzero(d.W0[g // 7]))
            mm = max(mm, v)
    for x in ev:
        for g in range((x["t"] - off) // M5, (x["u"] - off) // M5 + 1):
            if g in serve:
                serve[g].add(x["s"])
    (C / "serve.json").write_text(json.dumps({"giorni": {str(g): sorted(v) for g, v in sorted(serve.items())}, "base": {s: sc.simbolo_base(s)[0] for v in serve.values() for s in v}}))
    print("giorni", len(serve), "file", sum(map(len, serve.values())))


def scarica(C):
    """Mark a 1 minuto dall'archivio pubblico di Binance (file del giorno, poi del mese, poi prezzo scambiato) nella cartella temporanea. Solo fino al 2024."""
    import io
    import threading
    import urllib.error
    import urllib.request
    import zipfile
    from concurrent.futures import ThreadPoolExecutor
    K, S = C / "mark", json.loads((C / "serve.json").read_text())
    K.mkdir(exist_ok=True)
    U, mensili, lucchetto = "https://data.binance.vision/data/futures/um/", {}, threading.Lock()

    def prendi(u):
        for _ in range(4):
            try:
                return urllib.request.urlopen(urllib.request.Request(U + u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None
            except OSError:
                pass

    def leggi(b, ms):
        z = zipfile.ZipFile(io.BytesIO(b))
        x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4], low_memory=False)
        x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float)
        i = ((x[0].to_numpy() - ms) // 60000).astype(int)
        ok, a = (i >= 0) & (i < 1440), np.full((4, 1440), np.nan)
        a[:, i[ok]] = x[[1, 2, 3, 4]].to_numpy()[ok].T
        return a

    def uno(x):
        g, s = x
        f = K / f"{s}_{g}.npy"
        if f.exists():
            return
        b, ms = S["base"][s], (PRIMO + int(g)) * 86_400_000
        t = str(pd.Timestamp(ms, unit="ms"))[:10]
        assert t < "2025"
        r = prendi(f"daily/markPriceKlines/{b}/1m/{b}-1m-{t}.zip")
        a = leggi(r, ms) if r else None
        if a is None or not np.isfinite(a[3]).any():
            with lucchetto:
                m = mensili.setdefault((b, t[:7]), [threading.Lock(), 0])
            with m[0]:
                m[1] = prendi(f"monthly/markPriceKlines/{b}/1m/{b}-1m-{t[:7]}.zip") if m[1] == 0 else m[1]
            a = leggi(m[1], ms) if m[1] else None
        if a is None or not np.isfinite(a[3]).any():
            r = prendi(f"daily/klines/{b}/1m/{b}-1m-{t}.zip")
            a = leggi(r, ms) if r else np.full((4, 1440), np.nan)
        np.save(f, a)
    L = [(g, s) for g, v in S["giorni"].items() for s in v]
    with ThreadPoolExecutor(12) as ex:
        list(ex.map(uno, L))
    print("file", len(L))


MODI = (("giorno", {}), ("settimana", dict(modo="settimana")))


def minuto(C):
    """Lo stop guardato ogni minuto sul mark, come il bot; F5 riportata ogni giorno (come la prova) o ferma nella settimana (come il bot)."""
    d = D(C)
    carica_minuti(d, C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    ora = lambda q: str(pd.Timestamp(PRIMO * 86400 + int(q) * 60, unit="s"))[:16]
    out = {}
    for rip in ("prova", "bot"):
        for nome, e, k in (("A", ev, {}), ("F5TL", [], {}), ("B", ev, dict(q=0.02, w5=0.8)), ("A entro 300 (F5 x0,889)", ev, dict(w5=8 / 9))):
            for mo, kk in MODI:
                r = corri(d, e, minuto=True, riparte=rip, **k, **kk)
                v = riga(f"{nome}, {mo}, stop al minuto, riparte {rip}", r)
                f = sorted(r["fondo"])[:4]
                v["fondo"] = [(ora(a[1]), round(a[0], 4), round(a[2], 2)) for a in f]
                v["lordo_massimo_al_minuto"] = max((a[2] for a in r["fondo"]), default=0)
                v["minimo"] = min(r["fondo"])[0]
                print("     fondo al minuto (quando, dal massimo, lordo):", v["fondo"], "lordo massimo", round(v["lordo_massimo_al_minuto"], 2), flush=True)
                out[f"{nome}|{mo}|{rip}"] = v
    (C / "esito_minuto.json").write_text(json.dumps(out, indent=1, default=str))


def diff(a, b, da=0):
    """Vantaggio settimanale in logaritmo di a su b dalla settimana `da`: media l'anno, t robusto, quota delle 5 settimane migliori."""
    f = lambda r: np.log(np.r_[1.0, r["E"]][7::7] / np.r_[1.0, r["E"]][:-7:7])
    x = (f(a) - f(b))[da:]
    return dict(punti_log_anno=round(float(x.mean() * 52 * 100), 1), t=round(t_nw(x), 2), settimane_sopra=round(float((x > 0).mean()), 3), prime5=round(float(np.sort(x)[-5:].sum() / x.sum()), 2))


def pezzo(r, da, a):
    """Guadagno annuo e discesa oraria fra due giorni della griglia."""
    E = np.r_[1.0, r["E"]]
    X = np.r_[E[da], r["X"][da * 24:a * 24]]
    return float((E[a] / E[da]) ** (365 / (a - da)) - 1), float((X / np.maximum.accumulate(X) - 1).min())


def quota4(C):
    """Anno per anno contro F5 da sola, senza il 2021, e con il lordo entro il 300%."""
    d = D(C)
    carica_minuti(d, C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    g22 = int(np.flatnonzero(ANNO == 2022)[0])
    sett22 = int(np.ceil(g22 / 7))
    out = {}
    for mo, kk in MODI:
        b = corri(d, [], minuto=True, **kk)
        vb = riga(f"F5TL 300% [{mo}]", b)
        print("      2022-2024: %.1f%% l'anno, discesa %.1f%%" % tuple(100 * z for z in pezzo(b, g22, ND)), flush=True)
        for nome, k in (("A", {}), ("A, F5 x 8/9 (300% alla mezzanotte)", dict(w5=8 / 9)), ("A, F5 x 0,8 (240% + 33%)", dict(w5=0.8)), ("B", dict(w5=0.8, q=0.02)),
                        ("A, nessuna entrata oltre 300%", dict(tetto=3.0)), ("A, F5 tagliata per fare posto entro 300%", dict(riduci_f5=3.0)),
                        ("F5 x 8/9 + crolli, e nessuna entrata oltre 300%", dict(w5=8 / 9, tetto=3.0)),
                        ("F5TL da sola al 333%", dict(w5=10 / 9, ev=[])), ("F5TL da sola al 267%", dict(w5=8 / 9, ev=[])), ("F5TL da sola al 350%", dict(w5=7 / 6, ev=[]))):
            k = dict(k)
            e = k.pop("ev", ev)
            r = corri(d, e, minuto=True, **k, **kk)
            v = riga(f"{nome} [{mo}]", r)
            p = pezzo(r, g22, ND)
            v.update(p22=p, diff=diff(r, b), diff22=diff(r, b, sett22), meno={a: round(100 * (v["anni"][a] - vb["anni"][a]), 1) for a in v["anni"]})
            print("      2022-2024: %.1f%% l'anno, discesa %.1f%%" % (p[0] * 100, p[1] * 100), "| contro F5TL: anni", v["meno"], "tutto", v["diff"], "senza 2021", v["diff22"], flush=True)
            out[f"{nome}|{mo}"] = v
    (C / "esito_quota4.json").write_text(json.dumps(out, indent=1, default=str))


def letture(C):
    """Quanto sposta ogni lettura scelta (dichiarata o no)."""
    d = D(C)
    carica_minuti(d, C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    rit = pickle.load(open(C / "ev_rit.pkl", "rb"))
    rov = sorted(ev, key=lambda x: (x["t"], -x["c"] / x["L"], x["s"]))
    rng = np.random.default_rng(0)
    bassi = {}
    for x in ev:
        bassi[(x["s"], x["t"])] = d.A[x["s"]][2][x["t"]] / x["L"]
    severi = [x for x in ev if bassi[(x["s"], x["t"])] < 0.995]
    tardi = []
    for x in ev:                                                   # chi compra a mercato alla fine della candela in cui il livello e' stato toccato
        tardi.append(dict(x, L=x["c"], r5=x["c"] / x["L"]))
    out = {}
    for mo, kk in MODI:
        for nome, e, k in (("A (base)", ev, {}), ("senza regola del margine", ev, dict(margine=False)), ("ordini della stessa candela al contrario", rov, {}),
                           ("ordini della stessa candela a sorte", sorted(ev, key=lambda x: (x["t"], rng.random())), {}),
                           ("quota sul conto di adesso, non di mezzanotte", ev, dict(ogni_quota="adesso")), ("conto vero che cresce da 1.000 (copertura quando si puo')", ev, dict(cresce=True)),
                           ("copertura esatta", ev, dict(esatta=True)), ("nessun minimo ne' passo su F5", ev, dict(f5_tutti=True)), ("crolli senza stop", ev, dict(stop_crolli=False)),
                           ("Bitcoin di una candela prima", rit, {}), ("riempito solo se passa dello 0,5%", severi, {}), ("entrata alla chiusura della candela", tardi, {}),
                           ("spese doppie", ev, dict(volte=2.0)), ("F5 tutta a mercato (0,05% e scarto in piu')", ev, dict(extra_f5=0.0005)), ("tutti i riempimenti della 10a", ev, dict(posti=50))):
            r = corri(d, e, minuto=True, **k, **kk)
            out[f"{nome}|{mo}"] = riga(f"{nome} [{mo}]", r)
            if nome.startswith("conto vero"):
                print("      coperte", sum(o["qb"] > 0 for o in r["ops"]), "su", len(r["ops"]))
    (C / "esito_letture.json").write_text(json.dumps(out, indent=1, default=str))


def sensi(C):
    """Parametri piu' e meno 10 e 20%."""
    d = D(C)
    carica_minuti(d, C)
    EV = {x: pickle.load(open(C / f"ev_{x}.pkl", "rb")) for x in (0.12, 0.096, 0.108, 0.132, 0.144)}
    out = {}
    prove = [("base", 0.12, {})] + [(f"quota crolli x{z}", 0.12, dict(q=z / 30)) for z in (0.8, 0.9, 1.1, 1.2)] + [(f"quota F5 x{z}", 0.12, dict(w5=z)) for z in (0.8, 0.9, 1.1, 1.2)] \
        + [(f"distanza {x:.1%}", x, {}) for x in (0.096, 0.108, 0.132, 0.144)] + [(f"stop {z:.3f}", 0.12, dict(stop=z)) for z in (0.28, 0.315, 0.385, 0.42)] \
        + [(f"posti {z}", 0.12, dict(posti=z)) for z in (8, 9, 11, 12)] + [(f"leva del margine {z}", 0.12, dict(leva=z)) for z in (4.0, 4.5, 5.5, 6.0)]
    for mo, kk in MODI:
        for nome, x, k in prove:
            out[f"{nome}|{mo}"] = riga(f"{nome} [{mo}]", corri(d, EV[x], minuto=True, **k, **kk))
    (C / "esito_sensi.json").write_text(json.dumps(out, indent=1, default=str))


def minimi(C):
    """Il conto minimo: quantita' e minimi veri di Binance a capitali diversi, fissi o che crescono; e quanti ordini ci stanno a ogni ora."""
    d = D(C)
    carica_minuti(d, C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    f = json.loads((RAD / "bot/portafoglio/filtri_conto_vero.json").read_text())["filtri"]
    d.filtri = {**{s: dict(passo=x["passo"], valore_minimo=x["valore_minimo"]) for s, x in f.items()}, **{s: x for s, x in d.filtri.items() if s not in f}}
    for cr in (False, True):
        for cap in (150, 200, 300, 400, 500, 600, 750, 1000, 1500, 3000, 5000):
            r = corri(d, ev, minuto=True, modo="settimana", capitale=float(cap), cresce=cr)
            riga(f"{'cresce da' if cr else 'sempre come'} {cap} USDT [settimana]", r)
            b = corri(d, [], minuto=True, modo="settimana", capitale=float(cap), cresce=cr)
            m, mb = mis(r), mis(b)
            print(f"      F5TL da sola {mb['annuo'] * 100:.1f}% {mb['discesa'] * 100:.1f}% | sotto i minimi {r['cont']['minimi']} | coperte {sum(o['qb'] > 0 for o in r['ops'])} su {len(r['ops'])}", flush=True)
    for mo, kk in MODI:
        r = corri(d, ev, **kk)
        su = np.floor((5.0 - r["lordo"]) / (1 / 30) + 1e-9).clip(0, 50)
        print(f"[{mo}] ordini che ci stanno a ogni ora: tutti 50 nel {np.mean(su >= 50):.2%} delle ore, meno di 50 {np.mean(su < 50):.2%}, meno di 10 {np.mean(su < 10):.2%}, zero {np.mean(su == 0):.2%}; margine libero piu' piccolo {(1 - r['lordo'] / 5).min():.1%}")


def liquidazione(C):
    """Minuto per minuto, sul mark, nei giorni scaricati: lordo, margine di mantenimento (fasce di oggi; 2,5% fisso come la borsa finta) e quanto manca."""
    d = D(C)
    carica_minuti(d, C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    F = {x["symbol"]: x["riskBrackets"][0]["bracketMaintenanceMarginRate"] for x in json.loads((C / "fasce.json").read_text())["data"]["brackets"]}
    mt = np.array([F.get(s, 0.05) for s in d.sim_u])
    ora = lambda q: str(pd.Timestamp(PRIMO * 86400 + int(q) * 60, unit="s"))[:16]
    for nome, k in (("A giorno", {}), ("A settimana", dict(modo="settimana")), ("A giorno, tutti i riempimenti, senza stop", dict(posti=50, stop=None)),
                    ("A settimana, tutti i riempimenti, senza stop", dict(posti=50, stop=None, modo="settimana"))):
        r = corri(d, ev, tieni=True, **k)
        righe = []
        for g in sorted(d.minuti):
            for h in range(24):
                hh = g * 24 + h
                Q, ap, cassa, val, mx = r["libri"][hh]
                if not Q.any():
                    continue
                a5 = (PRIMO - G0) * M5 + hh * 12
                px = np.where(np.isfinite(d.P[g, h]), d.P[g, h], 0.0)
                mk = prezzi_minuto(d, g, h, px)
                v0, _ = cassa, 0
                ops = [y for y in r["ops"] if y["t"] < a5 + 12 and y["u"] >= a5]
                chiuse = sum(vale(d, y, y["u"]) for y in ops if y["u"] <= a5 + 11)           # gia' finite in cassa a fine ora: si tolgono e si rimettono al minuto giusto
                via, nom = al_minuto(d, g, h, a5, cassa - chiuse, Q, px, ops)
                man = mk @ (np.abs(Q) * mt)
                for y in ops:
                    cc = a5 + np.arange(60) // 5
                    man = man + np.where((cc >= y["t"]) & (cc <= y["u"]), y["q"] * d.cF[y["s"]][cc] * F.get(y["s"], 0.05), 0.0)
                for z in range(60):
                    righe.append((hh * 60 + z, via[z], nom[z], man[z], mx))
        x = np.array(righe)
        q, v, n, m, mx = x.T
        manca = (v - m) / n                                        # movimento contrario uguale su tutte le posizioni che porta al mantenimento
        manca25 = (v - 0.025 * n) / n
        dd = v / np.maximum(mx, 1e-9) - 1
        giorno = (q // 1440).astype(int)
        print(f"{nome}: minuti {len(x)}; lordo massimo {np.max(n / v):.2f} ({ora(q[np.argmax(n / v)])}); mantenimento massimo {np.max(m / v):.1%} del conto ({ora(q[np.argmax(m / v)])}), al 2,5% fisso {np.max(0.025 * n / v):.1%}; "
              f"manca alla liquidazione, nel minuto peggiore: {manca.min():.1%} di movimento contrario su tutto ({ora(q[np.argmin(manca)])}), al 2,5% fisso {manca25.min():.1%}; conto ancora da perdere {np.min((v - m) / v):.1%}", flush=True)
        for gg in pd.Series(manca).groupby(giorno).min().nsmallest(6).index:
            s = giorno == gg
            i = np.flatnonzero(s)[np.argmin(manca[s])]
            print(f"     {ora(q[i])}: lordo {n[i] / v[i]:.2f}, dal massimo {dd[i]:.1%}, mantenimento {m[i] / v[i]:.1%} del conto, manca {manca[i]:.1%}")
        for data in ("2021-05-19", "2022-05-11", "2024-01-03"):
            gg = (pd.Timestamp(data) - pd.Timestamp("1970-01-01")).days - PRIMO
            s = np.flatnonzero(giorno == gg)
            if len(s):
                i = s[np.argmin(v[s])]
                print(f"     {data}, minuto piu' basso {ora(q[i])}: dal massimo {dd[i]:.1%}, nel giorno {v[i] / v[s[0]] - 1:.1%}, lordo {n[i] / v[i]:.2f}, mantenimento {m[i] / v[i]:.1%}, manca {manca[i]:.1%}")


def criteri_ora(C):
    """Come `criteri`, con lo stop e la discesa segnati ogni ora (come dicono le regole della prova)."""
    criteri(C, al_minuto_=False)


def criteri(C, al_minuto_=True):
    """I criteri 1, 3, 4, 5 e 6 rifatti con F5 come la tiene il bot (quantita' ferme nella settimana, stop al minuto)."""
    d = D(C)
    carica_minuti(d, C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    rit = pickle.load(open(C / "ev_rit.pkl", "rb"))
    c1 = lambda v, b: bool((v["annuo"] > b["annuo"] and v["discesa"] >= b["discesa"]) or (v["annuo"] >= b["annuo"] and v["discesa"] >= b["discesa"] + 0.05))
    for mo, kk in MODI[::-1]:
        for rip in ("prova", "bot"):
            k0 = dict(minuto=al_minuto_, riparte=rip, **kk)
            for nome, ea, ka, kb in (("base", ev, {}, {}), ("un passo di ritardo (F5 alle 01:00 a mercato, crolli col Bitcoin vecchio)", rit, dict(ora_f5=1), {}),
                                     ("un passo di ritardo, anche F5TL", rit, dict(ora_f5=1), dict(ora_f5=1)), ("spese doppie", ev, dict(volte=2.0), dict(volte=2.0))):
                a, b = corri(d, ea, **ka, **k0), corri(d, [], **kb, **k0)
                va, vb = mis(a), mis(b)
                st = None
                for z in np.arange(115, 59, -1) / 100:
                    t = mis(corri(d, [], w5=float(z), **kb, **k0))
                    if t["discesa"] >= va["discesa"] - 1e-12:
                        st = (float(z), t["annuo"], t["discesa"])
                        break
                print(f"[{mo}, riparte {rip}] {nome}: A {va['annuo']:.1%} / {va['discesa']:.2%}, F5TL {vb['annuo']:.1%} / {vb['discesa']:.2%} -> criterio 1 {c1(va, vb)}; F5TL alla stessa discesa (quota {st and st[0]}): "
                      f"{st and round(st[1] * 100, 1)}% -> criterio 3 {bool(st and va['annuo'] > st[1])}; anni meno F5TL {[round(100 * (va['anni'][y] - vb['anni'][y]), 1) for y in va['anni']]}", flush=True)
                if nome == "base":
                    f = lambda r: np.log(np.r_[1.0, r["E"]][7::7] / np.r_[1.0, r["E"]][:-7:7])
                    i = int(np.argmax(np.convolve(f(a) - f(b), np.ones(4), "valid")))
                    tieni = np.ones(ND, bool)
                    tieni[i * 7:(i + 4) * 7] = False
                    oh = lambda r: np.r_[1.0, r["X"]][1:] / np.r_[1.0, r["X"]][:-1] - 1

                    def serie(rg, rh):
                        X = np.r_[1.0, np.cumprod(1 + rh)]
                        return dict(annuo=float(np.prod(1 + rg) ** (365 / len(rg)) - 1), discesa=float((X / np.maximum.accumulate(X) - 1).min()))
                    t24 = np.repeat(tieni, 24)
                    x, y = serie(a["rg"][tieni], oh(a)[t24]), serie(b["rg"][tieni], oh(b)[t24])
                    print(f"      senza le 4 settimane dal {str(pd.Timestamp((PRIMO + i * 7) * 86400, unit='s'))[:10]}: A {x['annuo']:.1%} / {x['discesa']:.1%}, F5TL {y['annuo']:.1%} / {y['discesa']:.1%} -> {c1(x, y)}", flush=True)
                    g = np.zeros(ND)                               # guadagno dei crolli per giorno, in quota del conto
                    off = (PRIMO - G0) * M5
                    for o in a["ops"]:
                        for gg in range((o["t"] - off) // M5, min(ND - 1, (o["u"] - off) // M5) + 1):
                            g[gg] += (vale(d, o, off + (gg + 1) * M5 - 1) - vale(d, o, off + gg * M5 - 1)) / np.r_[1.0, a["E"]][gg]
                    top = np.argsort(-g)[:10]
                    rg, rh = a["rg"].copy(), oh(a).copy()
                    for q in top:
                        rg[q] = b["rg"][q]
                        rh[q * 24:(q + 1) * 24] = oh(b)[q * 24:(q + 1) * 24]
                    x, y = serie(rg, rh), serie(b["rg"], oh(b))
                    print(f"      senza i 10 giorni migliori dei crolli: A {x['annuo']:.1%} / {x['discesa']:.1%}, F5TL {y['annuo']:.1%} / {y['discesa']:.1%} -> {c1(x, y)}", flush=True)


def misure(C):
    """Concentrazione, durata delle discese, climi, Sortino, esposizione, costo contro guadagno; sulla serie pubblicata di A e sul conto come il bot."""
    d = D(C)
    carica_minuti(d, C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    z = BTC in d.sim_u and d.sim_u.index(BTC)
    btc = d.O[1:, z] / d.O[:-1, z] - 1
    mese = pd.to_datetime(np.arange(PRIMO, FINE) * 86400, unit="s").strftime("%Y-%m").to_numpy()
    b30 = np.array([np.prod(1 + btc[max(0, k - 30):k]) - 1 if k >= 30 else np.nan for k in range(ND)])
    for mo, kk in MODI:
        r = corri(d, ev, minuto=True, **kk)
        b = corri(d, [], minuto=True, **kk)
        rg = r["rg"]
        lg = np.log1p(rg)
        E = np.r_[1.0, r["E"]]
        sotto = E < np.maximum.accumulate(E)
        lungh = max(len(x) for x in "".join("1" if x else "0" for x in sotto).split("0"))
        senza5 = np.sort(rg)[:-5]
        m = pd.Series(lg).groupby(mese).sum().sort_values()
        print(f"[{mo}] giorno medio {rg.mean():.3%}, Sortino {rg.mean() / np.sqrt(np.mean(np.minimum(rg, 0) ** 2)) * 365 ** .5:.2f}, discesa piu' lunga {lungh} giorni, 5 giorni migliori = {np.sort(lg)[-5:].sum() / lg.sum():.1%} del logaritmo, "
              f"3 mesi migliori {m.iloc[-3:].sum() / m.sum():.1%} {list(m.index[-3:])}, mesi in perdita {(m < 0).sum()} su {len(m)}, senza i 5 giorni migliori {np.prod(1 + senza5) ** (365 / len(rg)) - 1:.1%} l'anno")
        n = np.array([vale(d, o, o["u"]) / o["E0"] for o in r["ops"]])
        tot = np.array([vale(d, o, o["u"]) / (o["q"] * o["L"]) for o in r["ops"]])
        sp = np.array([o["spese"] / (o["q"] * o["L"]) for o in r["ops"]])
        an = np.array([ANNO[o["g"]] for o in r["ops"]])
        print(f"      crolli: {len(n)} operazioni, somma {n.sum():.1%} del conto, media per operazione {tot.mean():.2%} netta contro costo {sp.mean():.3%}, vinte {(n > 0).mean():.1%}, 5 migliori {np.sort(n)[-5:].sum() / n.sum():.1%}, 20 migliori {np.sort(n)[-20:].sum() / n.sum():.1%}; "
              f"per anno {[round(float(n[an == a].sum() * 100), 1) for a in (2021, 2022, 2023, 2024)]} punti; su monete vendute da F5: {sum(o['corta'] for o in r['ops'])}")
        nomc = r["lordo"]
        ap = np.zeros(ND * 24)
        off = (PRIMO - G0) * M5
        for o in r["ops"]:
            ap[(o["t"] - off) // 12:(o["u"] - off) // 12 + 1] += 1
        print(f"      crolli aperti nel {np.mean(ap > 0):.1%} delle ore, in media {ap.mean() / 30:.2%} del conto; lordo medio {nomc.mean():.2f}; spese F5 {r['spese_f5'] / ND * 365:.1%} l'anno, crolli {r['spese_cr'] / ND * 365:.2%}")
        for nome, s in (("Bitcoin 30 giorni prima oltre +10%", b30 > .1), ("fra -10 e +10%", np.abs(b30) <= .1), ("sotto -10%", b30 < -.1)):
            print(f"      {nome}: {s.sum()} giorni, A {rg[s].mean():.3%} al giorno, F5TL {b['rg'][s].mean():.3%}")


def margine(C):
    """Il margine come lo conta Binance (`borsa_finta._margine_impegnato`): per moneta il lato piu' grande fra posizione piu' acquisti e posizione, / 5."""
    d = D(C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    off = (PRIMO - G0) * M5
    for mo, kk in MODI:
        r = corri(d, ev, tieni=True, **kk)
        lib, ord_, regola = [], [], []
        px = np.where(np.isfinite(d.O[0]), d.O[0], 1.0)
        E = np.r_[1.0, r["E"]]
        for hh in range(ND * 24):
            g, h = divmod(hh, 24)
            px = np.where(np.isfinite(d.P[g, h]), d.P[g, h], px)
            Q, ap, cassa, val, _ = r["libri"][hh]
            m = str(pd.Timestamp((PRIMO + g) * 86400, unit="s"))[:7]
            V = E[g] / 30
            pos = {s: Q[i] * px[i] for i, s in enumerate(d.sim_u) if Q[i]}
            for s, q, qb, t, u in ap:
                pos[s] = pos.get(s, 0.0) + q * d.cF[s][off + hh * 12 + 11]
            occ = {x[0] for x in ap}
            nud = sum(abs(v) for v in pos.values()) / 5
            con = 0.0 if len(ap) >= 10 else sum(max(0.0, abs(pos.get(s, 0.0) + V) - abs(pos.get(s, 0.0))) for s in d.u[m] if s not in occ) / 5
            lib.append((val - nud) / val)
            ord_.append((val - nud - con) / val)
        lib, ord_ = np.array(lib), np.array(ord_)
        ora = lambda q: str(pd.Timestamp(PRIMO * 86400 + int(q) * 3600, unit="s"))[:13]
        print(f"[{mo}] margine libero con le sole posizioni: minimo {lib.min():.1%} ({ora(lib.argmin())}), ore sotto zero {np.sum(lib < 0)}; con tutti i 50 ordini in attesa, alla maniera di Binance: minimo {ord_.min():.1%}, ore in cui non ci stanno {np.sum(ord_ < 0)} ({np.mean(ord_ < 0):.2%})")


def apertura(C):
    """Quanto vale l'apertura del 2025-2026: quante volte il criterio scritto dice «si'» ricampionando lo sviluppo (104 settimane, blocchi di 4) con il vantaggio intero, a meta', un quarto e nullo."""
    c = pd.read_csv(RIS / "giorni_confronti.csv.gz", index_col=0)
    a, b = np.log1p(c["A"].to_numpy()).reshape(208, 7), np.log1p(c["F5TL_nel_conto"].to_numpy()).reshape(208, 7)
    df = a - b
    rng = np.random.default_rng(0)
    sh = lambda x: np.expm1(x).mean() / np.expm1(x).std(ddof=1) * 365 ** .5
    dd = lambda x: float((lambda e: (e / np.maximum.accumulate(e) - 1).min())(np.exp(np.r_[0.0, np.cumsum(x)])))
    for nome, k in (("intero", 1.0), ("meta'", 0.5), ("un quarto", 0.25), ("nullo", 0.0)):
        x = b + df - df.mean() * (1 - k)
        s0, d0 = sh(a.ravel()), dd(a.ravel())
        si = [0, 0, 0]
        for _ in range(4000):
            i = (rng.integers(0, 205, 26)[:, None] + np.arange(4)).ravel()
            p, q = x[i].ravel(), b[i].ravel()
            fa, fb, da, db = p.sum(), q.sum(), dd(p), dd(q)
            base = fa > 0 and sh(p) >= s0 / 2 and da >= 1.5 * d0
            rel = (fa >= fb and da >= db) or (fa >= fb and da >= db + .05)
            si[0] += base
            si[1] += rel
            si[2] += base and rel
        print(f"vantaggio {nome}: netto, Sharpe e discesa {si[0] / 4000:.0%}; meglio di F5TL {si[1] / 4000:.0%}; criterio intero {si[2] / 4000:.0%}")


def taglio(C):
    """Prova del taglio: prezzi rovinati dopo un giorno, riempimenti e conto rifatti: prima del taglio niente deve cambiare."""
    import copy
    d = D(C)
    z = np.load(C / "cinque.npz")
    for g in (700, 1100):
        r0 = corri(d, pickle.load(open(C / "ev_0.12.pkl", "rb")))
        da = (PRIMO - G0 + g) * M5
        rng = np.random.default_rng(g)
        A = {k: z[k].copy() for k in z.files}
        for k in A:
            A[k][:, da:] *= rng.uniform(0.5, 1.5)
        ev = riempimenti(A, d.u, d.fc, 0.12)
        e = copy.copy(d)
        e.cF = {k: pd.Series(v[3]).ffill().to_numpy() for k, v in A.items()}
        for nome in ("O", "P", "Hi", "Lo"):
            x = getattr(d, nome).copy()
            x[g + (nome == "O"):] *= rng.uniform(0.5, 1.5, x.shape[-1])
            setattr(e, nome, x)
        e.W0 = d.W0.copy()
        e.W0[g // 7 + 1:] = np.roll(e.W0[g // 7 + 1:], 3, axis=1)
        r1 = corri(e, ev)
        a = [(o["s"], o["t"], o["q"]) for o in r0["ops"] if o["t"] < da]
        b = [(o["s"], o["t"], o["q"]) for o in r1["ops"] if o["t"] < da]
        print(f"taglio al giorno {g}: entrate prima {len(a)} e {len(b)}, uguali {a == b}; scarto massimo del conto prima {np.abs(r0['X'][:g * 24] / r1['X'][:g * 24] - 1).max():.1e}; dopo {np.abs(r0['X'][g * 24 + 24:] / r1['X'][g * 24 + 24:] - 1).max():.1e}", flush=True)
        del A, ev, e


def folla(C):
    """Annullamento in ritardo: piu' posti di dieci; e i crolli ogni 5 minuti nel 19 maggio 2021."""
    d = D(C)
    carica_minuti(d, C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    ora = lambda q: str(pd.Timestamp(PRIMO * 86400 + int(q) * 60, unit="s"))[:16]
    for mo, kk in MODI:
        for p in (10, 15, 20, 30, 50):
            r = corri(d, ev, minuto=True, posti=p, riserva_cop=False, **kk)
            riga(f"posti {p} [{mo}]", r)
            f = [x for x in r["fondo"] if x[1] // 1440 == (pd.Timestamp("2021-05-19") - pd.Timestamp("1970-01-01")).days - PRIMO]
            m = min(f)
            print("      19 maggio 2021: fondo", ora(m[1]), f"dal massimo {m[0]:.1%}, lordo {m[2]:.2f}", "insieme", max(sum(1 for o in r["ops"] if o["t"] <= x["t"] <= o["u"]) for x in r["ops"]))
    r = corri(d, ev)
    off = (PRIMO - G0) * M5
    g = (pd.Timestamp("2021-05-19") - pd.Timestamp("1970-01-01")).days - PRIMO
    E0 = np.r_[1.0, r["E"]][g]
    v = np.array([sum(vale(d, o, off + g * M5 + k) - vale(d, o, off + g * M5 - 1) for o in r["ops"] if o["t"] <= off + g * M5 + k and o["u"] >= off + g * M5) for k in range(M5)]) / E0
    print("19 maggio 2021, crolli ogni 5 minuti: minimo", round(float(v.min()) * 100, 2), "% alla candela", int(v.argmin()), "=", ora(g * 1440 + int(v.argmin()) * 5))


def dati(C):
    """Buchi, monete ferme, salti, funding; l'esame in vigore sulle mie serie."""
    from research.programma6 import asticella as ast, terza as te
    from research.src import vault
    d = D(C)
    carica_minuti(d, C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    pan = vault.pannello_sviluppo()
    t0 = int(pan["t0"])
    W = d.W0[np.arange(ND) // 7] != 0
    V = np.nan_to_num(pan["quote_volume"][PRIMO - t0:FINE - t0][:, d.j])
    print("giorni-moneta tenuti da F5", int(W.sum()), "con volume zero o mancante", int((W & (V <= 0)).sum()), "senza apertura delle 00:00", int((W & ~np.isfinite(d.O[:ND])).sum()))
    with np.errstate(all="ignore"):
        x = np.diff(np.log(d.P.reshape(ND * 24, -1)), axis=0)
    w24 = np.repeat(W, 24, axis=0)[1:]
    x = np.where(w24 & np.isfinite(x), x, 0)
    for i in np.argsort(-np.abs(x).ravel())[:6]:
        h, j = divmod(int(i), x.shape[1])
        print("  salto orario piu' grande", str(pd.Timestamp(PRIMO * 86400 + (h + 1) * 3600, unit="s"))[:13], d.sim_u[j], f"{np.expm1(x[h, j]):+.0%}")
    dentro = tot = 0
    z = np.load(C / "cinque.npz")
    print("candele di Bitcoin a 5 minuti mancanti", int((~np.isfinite(z[BTC][3][(PRIMO - G0) * M5:(FINE - G0) * M5])).sum()))
    op = corri(d, ev)["ops"]
    print("operazioni dei crolli con un buco di candele durante la tenuta", sum(int((~np.isfinite(z[o["s"]][3][o["t"]:o["u"] + 1])).any()) for o in op), "su", len(op), "; uscite", pd.Series([o["tipo"] for o in op]).value_counts().to_dict(),
          "; con funding nella tenuta", sum(any(f[1] for f in o["f"]) for o in op))
    for mo, kk in MODI:
        for nome, k in (("A", {}), ("A entro 300 (F5 x 8/9)", dict(w5=8 / 9)), ("A con F5 tagliata entro 300", dict(riduci_f5=3.0))):
            r = corri(d, ev, minuto=True, **kk, **k)
            E = np.r_[1.0, r["E"]]
            s = pd.Series(E[7::7] / E[:-7:7] - 1, index=np.arange(PRIMO, FINE, 7))
            m = mis(r)
            e = ast.esame({"mia": s}, {"mia": {**te.numeri_settimana(s), "annuo": m["annuo"], "per_anno": m["anni"]}})["candidate"]["mia"]["in_vigore"]
            print(nome, mo, {q: e[q] for q in ("t", "probabilita", "ogni_anno_positivo", "esito")})


def seconda(C):
    """Seconda lettura: il programma corretto (F5 ferma) contro il mio motore; i criteri 1 e 5 con ogni lettura del funding nello stop, della ripartenza e del minuto."""
    d = D(C)
    carica_minuti(d, C)
    ev = pickle.load(open(C / "ev_0.12.pkl", "rb"))
    c1 = lambda v, b: bool((v[0] > b[0] and v[1] >= b[1]) or (v[0] >= b[0] and v[1] >= b[1] + 0.05))
    oh = lambda r: np.r_[1.0, r["X"]][1:] / np.r_[1.0, r["X"]][:-1] - 1
    off = (PRIMO - G0) * M5

    def serie(rg, rh):
        X = np.r_[1.0, np.cumprod(1 + rh)]
        return float(np.prod(1 + rg) ** (365 / len(rg)) - 1), float((X / np.maximum.accumulate(X) - 1).min())

    def crolli(r):
        g = np.zeros(ND)
        for o in r["ops"]:
            for z in range((o["t"] - off) // M5, min(ND - 1, (o["u"] - off) // M5) + 1):
                g[z] += (vale(d, o, off + (z + 1) * M5 - 1) - vale(d, o, off + z * M5 - 1)) / np.r_[1.0, r["E"]][z]
        return g
    for lett, k in (("funding fuori dallo stop, come la prova 275", dict(fondo_fuori=True, fondo_lunedi=True)), ("funding dentro, come il bot", {})):
        for mi in (False, True):
            for rip in ("prova", "bot"):
                k0 = dict(modo="settimana", minuto=mi, riparte=rip, **k)
                a, b, bs = corri(d, ev, **k0), corri(d, [], **k0), corri(d, [], f5_tutti=True, **k0)
                dd = lambda r: min(mis(r)["discesa"], min((x[0] for x in r["fondo"]), default=0))
                A, B, S = [(mis(r)["annuo"], dd(r)) for r in (a, b, bs)]
                print(f"{lett} | stop {'al minuto' if mi else 'ogni ora'} | riparte {rip}: A {A[0]:.1%} {A[1]:.2%} {a['stops']}, F5TL nel conto {B[0]:.1%} {B[1]:.2%} {b['stops']}, senza minimi {S[0]:.1%} {S[1]:.2%} -> criterio 1 {c1(A, B) and c1(A, S)} (margine {100 * (A[1] - max(B[1], S[1])):+.2f} punti)")
                top = np.argsort(-crolli(a))[:10]
                for nome, x in (("conto", b), ("senza minimi", bs)):
                    rg, rh, bh = a["rg"].copy(), oh(a).copy(), oh(x)
                    for q in top:
                        rg[q] = x["rg"][q]
                        rh[q * 24:(q + 1) * 24] = bh[q * 24:(q + 1) * 24]
                    u, v = serie(rg, rh), serie(x["rg"], bh)
                    print(f"      senza i 10 giorni, contro F5TL {nome}: A {u[0]:.1%} {u[1]:.2%}, F5TL {v[0]:.1%} {v[1]:.2%} -> {c1(u, v)} (margine {100 * (u[1] - v[1]):+.2f} punti)")
                z = corri(d, ev, senza=set(int(q) for q in top), **k0)
                Z = (mis(z)["annuo"], dd(z))
                print(f"      rifacendo il conto senza le entrate che toccano quei 10 giorni ({len(a['ops']) - len(z['ops'])} in meno): A {Z[0]:.1%} {Z[1]:.2%} {z['stops']} -> {c1(Z, B) and c1(Z, S)} (margine {100 * (Z[1] - max(B[1], S[1])):+.2f})", flush=True)


if __name__ == "__main__":
    c, cart = sys.argv[1], Path(sys.argv[2])
    globals()[c](cart)
