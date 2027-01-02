"""Audit della prova 381 (freno alla leva di F5 dentro la settimana). Solo 2021-2024.

Motore scritto da zero, a quantita' e cassa: prezzi a 1 ora, funding a ogni regolamento vero, stop e freno a ore o al minuto (prezzo di riferimento
«mark» dall'archivio pubblico, o scambi), ripartenza come il bot o come la 275, minimi anche il lunedi'. Pesi rifatti con `prova302_2026-12-26.py`.
Uso (dalla radice): python3 audits/repro/prova381_2027-01-02.py <comando> <cartella temporanea>
  prepara (una volta) | giorni, scarica (una volta: giorni a rischio e mark a 1 minuto) | base | criteri | soglie | settimane | liquidazione | minimi |
  esame | partenze | alternative | freni | mosse | caso | scomponi | misure | dati | taglio | scambi | severe | una_leva | chiuso_criterio | parita.  Esiti in `prova381_2027-01-02_esito_*.txt`, scritti da chi lancia. Non scrive fuori dalla cartella temporanea."""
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
PRIMO, NW = 18631, 208                           # lunedi' 4 gennaio 2021, 208 settimane (fine 29 dicembre 2024)
NH = NW * 168
ND = NW * 7
RIS = RAD / "research/programma7/risultati_trecentottantunesima"
T0 = time.time()
GIORNI = pd.to_datetime(np.arange(PRIMO, PRIMO + ND) * 86400, unit="s")
ANNO = GIORNI.year.to_numpy()
BASI = ("F5", "F5TB")


def log(*a):
    print(f"[{time.time() - T0:5.0f}s]", *a, flush=True)


def quando(minuto):
    return str(pd.Timestamp(PRIMO * 86400 + int(minuto) * 60, unit="s"))[:16]


def prepara(C: Path):
    import importlib.util
    from research.insieme import prova_323 as m3
    from research.programma6 import seconda as sc
    from research.src import lettori, vault
    sp = importlib.util.spec_from_file_location("p302", RAD / "audits/repro/prova302_2026-12-26.py")
    argv, sys.argv = sys.argv, [sys.argv[0], "base", "--cache", str(C)]
    p302 = importlib.util.module_from_spec(sp)
    try:
        sp.loader.exec_module(p302)
    finally:
        sys.argv = argv
    cx, sett, _ = m3.carica()
    pan, ps = cx["pan"], cx["ps"]
    sim = list(pan["simboli"])
    r0 = int(np.searchsorted(ps["lunedi"], PRIMO))
    d = {"pan": pan, "lunedi": ps["lunedi"], "U": ps["U"], "r0": r0}
    W5 = p302.pesi_f5(d)
    mie = {"F5": 1.5 * W5[r0:r0 + NW], "F5TB": p302.libro(d, W5, lati=(1, -1), tetto=0.5, mm=1.5)[0]}
    mie["F5TL"] = p302.libro(d, W5, lati=(1,), tetto=0.5, mm=1.5)[0]
    for b in mie:
        log("pesi", b, "rifatti da zero, scarto massimo", float(np.abs(mie[b] - 1.5 * sett[b][r0:r0 + NW]).max()))
    usate = sorted(set(np.flatnonzero(sum((mie[b] != 0).any(0) for b in BASI)).tolist()))
    griglia = np.arange(PRIMO * 24, PRIMO * 24 + NH + 1)
    n = len(usate)
    X = np.full((NH + 1, n, 4), np.nan)
    fo, fo2 = np.zeros((NH + 1, n)), np.zeros((NH + 1, n))
    senza = []
    for q, j in enumerate(usate):
        b = vault.ore_sviluppo(sim[j])
        if b.empty:
            senza.append(sim[j])
        else:
            X[:, q] = b[["open", "high", "low", "close"]].reindex(griglia).to_numpy(float)
        a = sc._regolamenti(sc.simbolo_base(sim[j], pan.get("rilanci"))[0], api=False)[0]
        h = np.rint(a["ts"].to_numpy(np.int64) / 3_600_000).astype(np.int64) - PRIMO * 24
        k = (h >= 0) & (h <= NH)
        np.add.at(fo[:, q], h[k], a["tasso"].to_numpy(float)[k])
        try:
            a = lettori.funding(sim[j])
            h = np.rint(a["ts"].to_numpy(np.int64) / 3_600_000).astype(np.int64) - PRIMO * 24
            k = (h >= 0) & (h <= NH)
            np.add.at(fo2[:, q], h[k], a["tasso"].to_numpy(float)[k])
        except Exception as e:                                   # noqa: BLE001
            log("funding di lettori", sim[j], type(e).__name__, str(e)[:80])
            fo2[:, q] = fo[:, q]
    log("monete", n, "senza ore", senza)
    filtri = json.loads((RAD / "research/src/minimi_binance.json").read_text())["filtri"]
    f = [filtri.get(sim[j].split("_prima_del_")[0], {}) for j in usate]
    pickle.dump(dict(W={b: mie[b][:, usate] for b in mie}, sim=[sim[j] for j in usate], base=[sc.simbolo_base(sim[j], pan.get("rilanci"))[0] for j in usate],
                     X=X, fo=fo, fo2=fo2, R0=np.nan_to_num(cx["R"])[:, usate], costo=cx["costo"][usate], passo=np.array([float(x.get("passo", 0)) for x in f]),
                     minimo=np.array([float(x.get("valore_minimo", 5)) for x in f])), open(C / "base.pkl", "wb"), protocol=4)
    log("salvato", X.shape)


class D:
    def __init__(self, C: Path):
        self.__dict__.update(pickle.load(open(C / "base.pkl", "rb")))
        self.C = C
        n = len(self.sim)
        c = self.X[:, :, 3]
        o = self.X[:, :, 0]
        self.P = pd.DataFrame(c[:NH]).ffill().to_numpy()                                    # chiusure, riempite con l'ultima
        pre = np.vstack([np.full(n, np.nan), self.P])                                       # chiusura prima di ogni ora
        self.O = np.where(np.isfinite(o), o, pre)                                           # aperture
        self.Lo, self.Hi = (np.where(np.isfinite(self.X[:NH, :, z]), self.X[:NH, :, z], self.P) for z in (2, 1))
        self.vera = np.isfinite(c[:NH])
        # costo del lunedi' per ordine a limite valido un'ora: 0,02% se il prezzo passa oltre, altrimenti a mercato al prezzo dell'ora dopo
        a = np.arange(NW) * 168
        x0, x1 = self.X[a], self.X[a + 1]
        buono = np.isfinite(x0).all(2) & np.isfinite(x1).all(2)
        with np.errstate(all="ignore"):
            self.cb = np.where(buono, np.where(x0[:, :, 2] < x0[:, :, 0], 0.0002, self.costo + x1[:, :, 0] / x0[:, :, 0] - 1), self.costo)
            self.cs = np.where(buono, np.where(x0[:, :, 1] > x0[:, :, 0], 0.0002, self.costo + 1 - x1[:, :, 0] / x0[:, :, 0]), self.costo)
        self.minuti, self.scambi = {}, {}

    def carica(self, cosa="mark"):
        """I prezzi a 1 minuto dei giorni a rischio (1440 x monete), dove mancano la chiusura dell'ora."""
        dove = self.minuti if cosa == "mark" else self.scambi
        S = json.loads((self.C / "serve.json").read_text())
        manca = tot = 0
        ix = {s: q for q, s in enumerate(self.sim)}
        for g, v in S.items():
            g = int(g)
            a = np.repeat(self.P[g * 24:g * 24 + 24], 60, axis=0)
            for s in v:
                f = self.C / cosa / f"{s}_{g}.npy"
                x = np.load(f) if f.exists() else np.full(1440, np.nan)
                tot += 1
                if not np.isfinite(x).any():
                    manca += 1
                    continue
                a[:, ix[s]] = pd.Series(x).ffill().bfill().to_numpy()
            dove[g] = a
        return tot, manca


def giu(q, passo):
    with np.errstate(all="ignore"):
        return np.where(passo > 0, np.sign(q) * np.floor(np.abs(q) / np.where(passo > 0, passo, 1) + 1e-9) * passo, q)


def quote(val, eq, nom, versione):
    a = np.abs(val)
    tot, vuole = a.sum(), nom * eq
    if tot <= vuole or eq <= 0:
        return np.zeros(len(val)) if eq > 0 else np.ones(len(val))
    if versione != "B":
        return np.full(len(val), 1 - vuole / tot)
    c, v = a[val > 0].sum(), a[val < 0].sum()
    ecc, segno = tot - vuole, 1 if c >= v else -1
    f = np.zeros(len(val))
    if ecc <= abs(c - v):
        f[np.sign(val) == segno] = ecc / max(c, v)
    else:
        for s, x in ((1, c), (-1, v)):
            f[np.sign(val) == s] = max(0, 1 - vuole / 2 / x) if x else 0
    return f


# ------------------------------------------------------------------------------------------------ il motore
def corri(d: D, base="F5", L=300, versione="orig", fattore=4 / 3, ritorno=1.0, stop=0.35, minuto=None, freno_minuto=False, riparte="bot", fondo="bot", minimi_lun=False,
          conto_minimi=None, minimi_rit=True, ritardo=0, volte=1.0, senza_freno=(), W=None, fondo2=False, tieni=False, stop_prudente=False, extra_stop=0.0, capitale=1000.0,
          extra_rit=0.0, ritardo_min=0, a_caso=None):
    """`minuto`: None = solo ore; «mark» o «scambi» = nei giorni scaricati lo stop si guarda ogni minuto. `freno_minuto`: anche il freno ogni minuto (esecuzione al minuto
    dopo). `fondo`: «bot» = il funding pagato entra nello stop; «275» = stop sul conto senza il funding della settimana, e funding sul valore del lunedi'.
    `conto_minimi`: USDT su cui si guardano i minimi (None = il conto che cresce). `senza_freno`: settimane in cui il freno e' spento."""
    nom = L / 100
    W = (d.W[base] if W is None else W) * (nom / 3)
    lim = nom * fattore
    fo = d.fo2 if fondo2 else d.fo
    mm = {"mark": d.minuti, "scambi": d.scambi}.get(minuto, {})
    n = len(d.sim)
    Q, cassa = np.zeros(n), capitale
    massimo, fermo_fino, morto = capitale, -1, False
    E = np.zeros(ND)
    H = np.zeros(NH)                                              # conto alla chiusura di ogni ora
    gr = np.zeros(NH)
    stops, rit, libri = [], [], []
    picco = capitale
    dd_min, dove_dd = 0.0, None
    lmax, lq = 0.0, None
    sp_lun = sp_rit = sp_stop = pagato = 0.0
    salt_lun = salt_rit = 0
    vuoto_min = []
    for k in range(NW):
        a0 = k * 168
        o = np.where(np.isfinite(d.O[a0]), d.O[a0], 1.0)
        E0 = cassa + float(Q @ o)
        if k:
            E[k * 7 - 1] = E0
        massimo = max(massimo, E0)
        if k < fermo_fino or morto:
            E[k * 7:k * 7 + 7], H[a0:a0 + 168] = E0, E0
            continue
        if k == fermo_fino:
            massimo = E0
            if E0 <= 0.65 * capitale:
                morto = True
                E[k * 7:k * 7 + 7], H[a0:a0 + 168] = E0, E0
                continue
        w = W[k]
        vuole = w * E0 / o
        dq = vuole - Q
        if minimi_lun:
            sc = 1.0 if conto_minimi is None else conto_minimi / E0
            dq = giu(dq * sc, d.passo) / sc
            sotto = (np.abs(dq) * o * sc < d.minimo) & (vuole != 0)
            dq = np.where(vuole == 0, -Q, np.where(sotto, 0.0, dq))
            salt_lun += int((sotto & (w != 0)).sum())
        sp = float((np.abs(dq) * o * np.where(dq > 0, d.cb[k], d.cs[k])).sum())
        Q, cassa = Q + dq, cassa - float(dq @ o) - sp
        sp_lun += sp / E0
        nz = np.flatnonzero(Q)
        plun = o[nz]
        q = Q[nz]
        fuori = 0.0                                              # funding della settimana gia' pagato (per la lettura «275»)
        # ---- la griglia dei tempi della settimana: ore, e minuti nei giorni scaricati
        righe, ora, mi = [], [], []
        for g in range(7):
            gg = k * 7 + g
            h0 = a0 + g * 24
            if gg in mm:
                righe.append(mm[gg][:, nz])
                ora.append(np.repeat(np.arange(h0, h0 + 24), 60))
                mi.append(np.tile(np.arange(60), 24))
            else:
                righe.append(d.P[h0:h0 + 24][:, nz])
                ora.append(np.arange(h0, h0 + 24))
                mi.append(np.full(24, 59))
        M, ora, mi = np.vstack(righe), np.concatenate(ora), np.concatenate(mi)
        M = np.where(np.isfinite(M), M, plun)
        fine_ora = mi == 59
        T = len(M)
        # funding: alla fine di ogni ora, sul prezzo di quell'ora
        t = 0
        fermato = False
        while t < T:
            F = np.zeros((T - t, len(nz)))
            fe = fine_ora[t:]
            F[fe] = fo[ora[t:][fe] + 1][:, nz] * (M[t:][fe] if fondo == "bot" else plun)
            pag = F @ q
            cum = np.cumsum(pag)
            v = cassa + M[t:] @ q - cum                          # conto con il funding pagato fino a quel momento
            segn = v + (cum + fuori if fondo == "275" else 0.0)
            lordo = (M[t:] @ np.abs(q)) / np.where(v > 0, v, np.nan)
            corsa = np.maximum.accumulate(np.r_[massimo, segn])[1:]
            i_stop = T
            if stop:
                x = np.flatnonzero(segn <= np.maximum((1 - stop) * corsa, (1 - stop) * capitale if fondo == "bot" else 0))
                i_stop = t + int(x[0]) if len(x) else T
            i_fr = T
            if versione in ("A", "B") and k not in senza_freno:
                guarda = np.ones(T - t, bool) if freno_minuto else fe
                x = np.flatnonzero(guarda & (lordo > lim))
                i_fr = t + int(x[0]) if len(x) else T
            elif versione == "C" and k not in senza_freno:
                x = np.flatnonzero(fe & ((ora[t:] + 1) % 24 == 0) & (lordo > nom))
                i_fr = t + int(x[0]) if len(x) else T
            elif a_caso is not None and k in a_caso and not any(x["k"] == k for x in rit):
                x = np.flatnonzero(fe & (ora[t:] == a0 + a_caso[k]))       # placebo: un quarto in meno a un'ora a sorte
                i_fr = t + int(x[0]) if len(x) else T
            fino = min(i_stop, i_fr, T - 1)
            z = slice(0, fino - t + 1)
            # misure fino all'evento
            pk = np.maximum.accumulate(np.r_[picco, v[z]])[1:]
            dd = v[z] / pk - 1
            i = int(dd.argmin())
            if dd[i] < dd_min:
                dd_min, dove_dd = float(dd[i]), int(ora[t + i] * 60 + mi[t + i])
            picco = float(pk[-1])
            i = int(np.nanargmax(lordo[z]))
            if lordo[i] > lmax:
                lmax, lq = float(lordo[i]), int(ora[t + i] * 60 + mi[t + i])
            s = np.flatnonzero(fe[z])
            H[ora[t + s]], gr[ora[t + s]] = v[s], lordo[s]
            if tieni:
                libri.append((t, fino, k, nz, q.copy(), M[t:fino + 1], v[z], lordo[z], ora[t:fino + 1], mi[t:fino + 1], corsa[z]))
            massimo = float(corsa[fino - t])
            cassa -= float(cum[fino - t])
            fuori += float(cum[fino - t])
            pagato += float(cum[fino - t]) / E0
            if i_stop <= i_fr and i_stop < T:
                c = float((np.abs(q) * M[i_stop]) @ (d.costo[nz] + extra_stop))
                cassa += float(q @ M[i_stop]) - c
                sp_stop += c / E0
                Q = np.zeros(n)
                oo = int(ora[i_stop])
                H[oo:a0 + 168], gr[oo:a0 + 168] = cassa, 0
                dd_min = min(dd_min, cassa / picco - 1)
                g = oo // 24
                fermo_fino = k + 1 if riparte == "bot" else int(np.ceil((g + 3) / 7))
                stops.append(dict(quando=quando(oo * 60 + mi[i_stop]), k=k, conto=cassa, lordo=float(lordo[i_stop - t])))
                fermato = True
                break
            if i_fr >= T - 1:
                break                                            # il lunedi' dopo si rifa' tutto comunque
            # ---- il freno: si decide a i_fr, si esegue alla riga dopo (apertura dell'ora dopo, o mark del minuto dopo)
            val = q * M[i_fr]
            f = quote(val, float(v[i_fr - t]), nom * ritorno, versione) if a_caso is None else np.full(len(val), 0.25)
            e = i_fr + 1
            if ritardo:                                          # ore di ritardo in piu'
                e = int(np.searchsorted(ora, ora[i_fr] + 1 + ritardo))
            if ritardo_min:
                e = i_fr + 1 + ritardo_min
            if e >= T:
                t = i_fr + 1
                if t >= T:
                    break
                # troppo tardi: nessun ritocco, la settimana finisce cosi'
                versione_, versione_k = versione, k
                senza_freno = tuple(senza_freno) + (k,)
                continue
            if e > i_fr + 1:                                      # fra la decisione e l'esecuzione il conto va avanti (funding compreso)
                F = np.zeros((e - i_fr - 1, len(nz)))
                fe2 = fine_ora[i_fr + 1:e]
                F[fe2] = fo[ora[i_fr + 1:e][fe2] + 1][:, nz] * (M[i_fr + 1:e][fe2] if fondo == "bot" else plun)
                cu = np.cumsum(F @ q)
                v2 = cassa + M[i_fr + 1:e] @ q - cu
                l2 = (M[i_fr + 1:e] @ np.abs(q)) / v2
                massimo = max(massimo, float(v2.max()))
                picco = max(picco, float(v2.max()))
                dd_min = min(dd_min, float(v2.min() / picco - 1))
                lmax = max(lmax, float(l2.max()))
                s = np.flatnonzero(fe2)
                H[ora[i_fr + 1:e][s]], gr[ora[i_fr + 1:e][s]] = v2[s], l2[s]
                cassa -= float(cu[-1])
            hh = int(ora[e])
            px = d.O[hh, nz] if not (freno_minuto and hh // 24 in mm) else M[e]
            px = np.where(np.isfinite(px), px, M[i_fr])
            dq = q * f
            if minimi_rit:
                sc = 1.0 if conto_minimi is None else conto_minimi / E0
                dq = giu(dq * sc, d.passo[nz]) / sc
                via = np.abs(dq) * px * sc < d.minimo[nz]
                salt_rit += int((via & (f > 0)).sum())
                dq = np.where(via, 0.0, dq)
            dq = np.where(d.vera[min(hh, NH - 1), nz], dq, 0.0)
            c = float((np.abs(dq) * px) @ (d.costo[nz] + extra_rit)) * volte
            cassa += float(dq @ px) - c
            prima = float(lordo[i_fr - t])
            q = q - dq
            sp_rit += c / E0
            v1 = cassa + float(q @ px)
            rit.append(dict(k=k, quando=quando(int(ora[i_fr]) * 60 + mi[i_fr]), lordo=prima, dopo=float(np.abs(q) @ px / v1), ordini=int((dq != 0).sum()), conto=v1, spesa=c / E0,
                            valore=float(np.abs(dq) @ px / E0)))
            t = e
        for g in range(6):
            E[k * 7 + g] = H[a0 + g * 24 + 23]
        if not fermato:
            Q = np.zeros(n)
            Q[nz] = q
        E[k * 7 + 6] = cassa
    a1 = np.where(np.isfinite(d.O[NH]), d.O[NH], 1.0)
    E[-1] = cassa + float(Q @ a1)
    rg = E / np.r_[capitale, E[:-1]] - 1
    x = np.r_[capitale, H]
    return dict(E=E, rg=rg, H=H, gr=gr, stops=stops, rit=rit, dd_min=dd_min, dove_dd=dove_dd, dd_ora=float((x / np.maximum.accumulate(x) - 1).min()), lmax=max(lmax, float(gr.max())), lq=lq,
                sp=(sp_lun / 4, sp_rit / 4, sp_stop / 4), funding=pagato / 4, salt_lun=salt_lun, salt_rit=salt_rit, libri=libri, morto=morto)


def t_nw(w, L=4):
    x = w - w.mean()
    n = len(x)
    v = x @ x / n
    for k in range(1, L + 1):
        v += 2 * (1 - k / (L + 1)) * (x[k:] @ x[:-k]) / n
    return float(w.mean() / np.sqrt(v / n))


def mis(r, cap=1000.0):
    E, rg = r["E"], r["rg"]
    m = pd.Series(1 + rg, index=GIORNI).groupby([GIORNI.year, GIORNI.month]).prod() - 1
    a = {int(y): float(np.prod(1 + rg[ANNO == y]) - 1) for y in (2021, 2022, 2023, 2024)}
    i22 = int(np.flatnonzero(ANNO == 2022)[0])
    X = np.r_[E[i22 - 1], r["H"][i22 * 24:]]
    sett = (1 + rg).reshape(NW, 7).prod(1) - 1
    return dict(annuo=float((E[-1] / cap) ** (365 / ND) - 1) if E[-1] > 0 else -1.0, annuo22=float((E[-1] / E[i22 - 1]) ** (365 / (ND - i22)) - 1), dd=min(r["dd_min"], r["dd_ora"]), dd_ora=r["dd_ora"],
                dd22=float((X / np.maximum.accumulate(X) - 1).min()), mesi=int((m > 0).sum()), anni=a, sharpe=float(rg.mean() / rg.std(ddof=1) * 365 ** 0.5), t=t_nw(sett), stop=[s["quando"] for s in r["stops"]],
                lordo=r["lmax"], o4=int((r["gr"] > 4).sum()), o5=int((r["gr"] > 5).sum()), sett=sett, mult=float(E[-1] / cap), rit=sorted({x["k"] for x in r["rit"]}))


def riga(nome, r):
    m = mis(r)
    print(f"{nome:<44} {m['annuo'] * 100:6.1f}% (22-24 {m['annuo22'] * 100:6.1f}%) dd {m['dd'] * 100:6.1f}% (ore {m['dd_ora'] * 100:.1f}, 22-24 {m['dd22'] * 100:.1f}) mesi {m['mesi']} t {m['t']:.2f} | "
          + " ".join(f"{v * 100:+.0f}" for v in m["anni"].values()) + f" | lordo {m['lordo']:.2f} o4 {m['o4']} o5 {m['o5']} | freno {len(r['rit'])}/{len(m['rit'])} sett | stop {m['stop']}", flush=True)
    return m


def sei(m, o, esami=None):
    """I punti 2-6, con il margine di ognuno (positivo = passa). m, o: {300: misure, 200: misure}. Il punto 1 (esame) a parte."""
    p = {"2_rend": min(m[L]["annuo"] / o[L]["annuo"] - 0.95 for L in (300, 200)), "3_disc": min(m[L]["dd"] - o[L]["dd"] + 0.005 for L in (300, 200)),
         "3_stop": min(len(o[L]["stop"]) - len(m[L]["stop"]) for L in (300, 200)), "4_mesi": min(m[L]["mesi"] - o[L]["mesi"] for L in (300, 200)),
         "4_anni": min(min(m[L]["anni"].values()) for L in (300, 200)), "5_lordo": 0.75 - m[300]["lordo"] / o[300]["lordo"], "5_ore5": -m[300]["o5"],
         "6_rend": m[300]["annuo22"] / o[300]["annuo22"] - 0.95, "6_disc": m[300]["dd22"] - o[300]["dd22"] + 0.005}
    no = [k for k, x in p.items() if x < 0]
    return p, no


def base(C):
    d = D(C)
    print("== Le due letture del programma, a ore: «originale» = funding sul lunedi' e fuori dallo stop, ripartenza 275; «regole» = come il bot")
    for b in BASI:
        for L in (300, 200):
            r = corri(d, b, L, fondo="275", riparte="275")
            m = riga(f"{b} {L} originale (cancello zero)", r)
            cz = json.loads((RIS / f"cancello_zero_{b}.json").read_text())[str(L)]
            print(f"      mio x{m['mult']:.3f} programma x{cz['mio']:.3f} scarto {m['mult'] / cz['mio'] - 1:+.3%}")
            t = json.loads((RIS / f"tabella_{b}_{L}.json").read_text())
            for v in ("orig", "A", "B", "C"):
                r = corri(d, b, L, v)
                m = riga(f"{b} {L} {v} regole, ore", r)
                s = t[v]["solo_ore"]
                print(f"      programma {s['annuo'] * 100:.1f}% ({s['annuo_2022'] * 100:.1f}%) dd {s['discesa'] * 100:.1f} ({s['discesa_2022'] * 100:.1f}) mesi {s['mesi_positivi']} lordo {s['lordo_max']:.2f} o4 {s['ore_oltre_4']} "
                      f"o5 {s['ore_oltre_5']} sett {s['ritocchi_settimane']} stop {s['stop']}")
                if v == "A":
                    for x in r["rit"]:
                        print("        freno", x["quando"], f"lordo {x['lordo']:.2f} -> {x['dopo']:.2f}, {x['ordini']} ordini, mosso {x['valore']:.2f}, spesa {x['spesa']:.3%}")


def giorni(C):
    """I giorni in cui, ai prezzi peggiori dell'ora, il conto arriva a -32% dal massimo o il lordo supera 1,18 volte la leva scelta: `serve.json` (giorno: monete tenute)."""
    d = D(C)
    serve = {}
    for b in BASI:
        for L in (300, 200):
            casi = [dict(versione="orig"), dict(versione="orig", riparte="275", fondo="275"), dict(versione="orig", stop=None), dict(versione="orig", stop=0.34), dict(versione="B"), dict(versione="C")]
            casi += [dict(versione="A", fattore=x) for x in (1.2, 1.25, 4 / 3, 1.4, 1.5)] + [dict(versione="A", stop=None), dict(versione="A", stop=0.34), dict(versione="A", riparte="275")]
            for kw in casi:
                r = corri(d, b, L, tieni=True, **kw)
                for _, _, k, nz, q, M, v, lo, ora, _, corsa in r["libri"]:
                    p = np.where(q > 0, d.Lo[ora][:, nz], d.Hi[ora][:, nz])
                    w = v + ((p - M) * q).sum(1)
                    g = (p * np.abs(q)).sum(1) / w
                    a, c = w <= 0.68 * corsa, (g > 1.18 * L / 100) | (w <= 0)
                    for h in ora[a | c]:
                        serve.setdefault(int(h) // 24, set()).update(d.sim[i] for i in nz)
    (C / "serve.json").write_text(json.dumps({str(g): sorted(v) for g, v in sorted(serve.items())}))
    print("giorni", len(serve), "file", sum(map(len, serve.values())), "per anno", pd.Series(ANNO[sorted(serve)]).value_counts().to_dict())


def scarica(C):
    """Mark a 1 minuto dall'archivio pubblico di Binance (giorno, poi mese; mai il prezzo scambiato al suo posto). Solo fino al 2024."""
    import io
    import threading
    import urllib.error
    import urllib.request
    import zipfile
    from concurrent.futures import ThreadPoolExecutor
    K = C / "mark"
    K.mkdir(exist_ok=True)
    nomi = pickle.load(open(C / "base.pkl", "rb"))
    nomi = dict(zip(nomi["sim"], nomi["base"]))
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

    def leggi(b, giorno=None):
        z = zipfile.ZipFile(io.BytesIO(b))
        x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 4], low_memory=False)
        x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float)
        return x[0].to_numpy(), x[4].to_numpy()

    def taglia(x, ms):
        i = ((x[0] - ms) // 60000).astype(int)
        ok, a = (i >= 0) & (i < 1440), np.full(1440, np.nan)
        a[i[ok]] = x[1][ok]
        return a

    def uno(x):
        g, s = x
        f = K / f"{s}_{g}.npy"
        if f.exists():
            return
        b, ms = nomi[s], (PRIMO + int(g)) * 86_400_000
        t = str(pd.Timestamp(ms, unit="ms"))[:10]
        assert t < "2025"
        r = prendi(f"daily/markPriceKlines/{b}/1m/{b}-1m-{t}.zip")
        a = taglia(leggi(r), ms) if r else None
        if a is None or not np.isfinite(a).any():
            with lucchetto:
                m = mensili.setdefault((b, t[:7]), [threading.Lock(), 0])
            with m[0]:
                if m[1] == 0:
                    r = prendi(f"monthly/markPriceKlines/{b}/1m/{b}-1m-{t[:7]}.zip")
                    m[1] = leggi(r) if r else None
            a = taglia(m[1], ms) if m[1] is not None else None
        if a is not None and np.isfinite(a).any():
            np.save(f, a)
    S = json.loads((C / "serve.json").read_text())
    T = [(g, s) for g, v in S.items() for s in v]
    with ThreadPoolExecutor(10) as ex:
        list(ex.map(uno, T))
    print("chiesti", len(T), "trovati", sum((K / f"{s}_{g}.npy").exists() for g, s in T))


def scambi(C):
    """I prezzi scambiati a 1 minuto degli stessi giorni, dove sono in casa (gli stessi file del programma)."""
    from research.src import lettori
    K = C / "scambi"
    K.mkdir(exist_ok=True)
    S, memo, ok = json.loads((C / "serve.json").read_text()), {}, 0
    per = {}
    for g, v in S.items():
        for s in v:
            per.setdefault((s, str(GIORNI[int(g)])[:7]), []).append(int(g))
    for (s, mese), gg in per.items():
        try:
            r = lettori.minuti(s, mese)
        except Exception:                                        # noqa: BLE001
            r = None
        if r is None:
            continue
        for g in gg:
            i = np.flatnonzero(r[0] == PRIMO + g)
            if len(i) and np.isfinite(r[1][i[0], :, 3]).any():
                np.save(K / f"{s}_{g}.npy", r[1][i[0], :, 3])
                ok += 1
    print("chiesti", sum(map(len, S.values())), "trovati", ok)


LETTURE = {                                                       # nome: (chiavi comuni, chiavi solo per le versioni col freno)
    "ore, come il bot": ({}, {}),
    "ore, ripartenza 275": (dict(riparte="275"), {}),
    "ore, 275 per tutto (funding fuori dallo stop)": (dict(riparte="275", fondo="275"), {}),
    "minuto scambi, come il programma": (dict(minuto="scambi"), {}),
    "minuto MARK, come il bot (freno a ore)": (dict(minuto="mark"), {}),
    "minuto MARK, freno ogni minuto": (dict(minuto="mark"), dict(freno_minuto=True)),
    "minuto MARK, ripartenza 275": (dict(minuto="mark", riparte="275"), {}),
    "minuto MARK, minimi anche il lunedi', conto che cresce": (dict(minuto="mark", minimi_lun=True), {}),
    "minuto MARK, minimi sempre come a 1.000 USDT": (dict(minuto="mark", minimi_lun=True, conto_minimi=1000.0), {}),
    "minuto MARK, freno un'ora dopo": (dict(minuto="mark"), dict(ritardo=1)),
    "minuto MARK, spese del freno triple": (dict(minuto="mark"), dict(volte=3.0)),
    "minuto MARK, stop venduto 0,5% peggio": (dict(minuto="mark", extra_stop=0.005), dict(extra_rit=0.0)),
    "minuto MARK, funding con i buchi riempiti": (dict(minuto="mark", fondo2=True), {}),
    "minuto MARK, stop a -34%": (dict(minuto="mark", stop=0.34), {}),
    "minuto MARK, stop a -36%": (dict(minuto="mark", stop=0.36), {}),
    "minuto MARK, senza stop": (dict(minuto="mark", stop=None), {}),
}


def dettaglio(m):
    return f"{m['annuo'] * 100:.1f}% dd {m['dd'] * 100:.1f} 22-24 {m['annuo22'] * 100:.1f}% dd {m['dd22'] * 100:.1f} mesi {m['mesi']} lordo {m['lordo']:.2f} o5 {m['o5']} stop {[x[:10] for x in m['stop']]}"


def criteri(C):
    """I punti 2-6 in ogni lettura ragionevole, con il margine di ognuno."""
    d = D(C)
    print("mark: chiesti, mancanti", d.carica("mark"), "scambi", d.carica("scambi"))
    for nome, (com, sue) in LETTURE.items():
        print("==", nome, flush=True)
        for b in BASI:
            o = {L: mis(corri(d, b, L, **com)) for L in (300, 200)}
            for v in ("A", "B", "C"):
                m = {L: mis(corri(d, b, L, v, **com, **(sue if v != "C" or "freno_minuto" not in sue else {}))) for L in (300, 200)}
                p, no = sei(m, o)
                print(f"  {b} {v}: {'SI' if not no else 'NO ' + ','.join(no)} | margini " + " ".join(f"{k} {x:+.3f}" if isinstance(x, float) else f"{k} {x:+d}" for k, x in p.items()))
                if v == "A":
                    for L in (300, 200):
                        print(f"      {L} orig {dettaglio(o[L])}")
                        print(f"      {L} A    {dettaglio(m[L])}", flush=True)


def soglie(C):
    """Soglie vicine, ritorno vicino alla leva scelta."""
    d = D(C)
    d.carica("mark")
    for nome, com in (("minuto MARK, come il bot", dict(minuto="mark")), ("ore", {}), ("minuto MARK, ripartenza 275", dict(minuto="mark", riparte="275"))):
        print("==", nome)
        for b in BASI:
            o = {L: mis(corri(d, b, L, **com)) for L in (300, 200)}
            for L in (300, 200):
                print(f"  {b} {L} orig {dettaglio(o[L])}")
            for fa, ri in [(x, 1.0) for x in (16 / 15, 1.2, 1.25, 4 / 3, 1.4, 22 / 15, 1.5, 1.6)] + [(4 / 3, x) for x in (0.8, 0.9, 1.1, 1.2)]:
                m = {L: mis(corri(d, b, L, "A", fattore=fa, ritorno=ri, **com)) for L in (300, 200)}
                p, no = sei(m, o)
                print(f"  {b} limite {fa:.3f} ritorno {ri:.1f}: {'SI' if not no else 'NO ' + ','.join(no)} | 300: {dettaglio(m[300])} sett {len(m[300]['rit'])} | 200: {dettaglio(m[200])} sett {len(m[200]['rit'])}", flush=True)


def scomponi(C):
    """Dalla lettura delle soglie (1 gennaio) e della 357 a quella della 381, un passo alla volta."""
    d = D(C)
    d.carica("mark")
    d.carica("scambi")
    passi = (("soglie: mark al minuto, 275 per tutto", dict(minuto="mark", riparte="275", fondo="275")), ("+ funding vero dentro lo stop", dict(minuto="mark", riparte="275")),
             ("+ riparte il lunedi' dopo = COME IL BOT", dict(minuto="mark")), ("+ scambi invece del mark = programma 381", dict(minuto="scambi")), ("solo ore, come il bot", {}), ("ore, 275 per tutto", dict(riparte="275", fondo="275")),
             ("mark, come il bot, senza stop", dict(minuto="mark", stop=None)), ("come il bot + minimi a 1.000 USDT", dict(minuto="mark", minimi_lun=True, conto_minimi=1000.0)))
    for b in ("F5", "F5TB", "F5TL"):
        for L in (300, 200):
            for n, k in passi:
                if L == 300 or "programma" in n or "BOT" in n or "soglie" in n:
                    riga(f"{b} {L} {n}", corri(d, b, L, **k))


def settimane(C):
    """Quanto vale il freno settimana per settimana: la stessa corsa con il freno spento in quella settimana, e l'originale col freno acceso solo li'."""
    d = D(C)
    d.carica("mark")
    for nome, com in (("minuto MARK, come il bot", dict(minuto="mark")), ("ore", {})):
        for b in BASI:
            for L in (300, 200):
                o, a = corri(d, b, L, **com), corri(d, b, L, "A", **com)
                mo, ma = mis(o), mis(a)
                print(f"== {nome} {b} {L}: orig x{mo['mult']:.2f} A x{ma['mult']:.2f} log A/orig {np.log(ma['mult'] / mo['mult']):+.4f}")
                utili = inutili = 0.0
                for k in ma["rit"]:
                    z = corri(d, b, L, "A", senza_freno=(k,), **com)
                    solo = corri(d, b, L, "A", senza_freno=tuple(x for x in range(NW) if x != k), **com)
                    fine = k * 7 + 6
                    w = float(np.log(a["E"][fine] / z["E"][fine]))
                    stz, sta = [s["quando"] for s in z["stops"] if s["k"] == k], [s["quando"] for s in a["stops"] if s["k"] == k]
                    utili, inutili = utili + max(w, 0), inutili + min(w, 0)
                    i0 = a["E"][k * 7 - 1] if k else 1000.0
                    print(f"   {quando(k * 7 * 1440)[:10]} freni {[x['quando'][5:] for x in a['rit'] if x['k'] == k]} settimana con {a['E'][fine] / i0 - 1:+.1%} senza {z['E'][fine] / i0 - 1:+.1%} log {w:+.4f} | stop senza {stz} con {sta} | "
                          f"fine corsa: A/A-senza {np.log(ma['mult'] / mis(z)['mult']):+.4f}, solo qui/orig {np.log(mis(solo)['mult'] / mo['mult']):+.4f}")
                print(f"   somma dove aiuta {utili:+.4f}, dove costa {inutili:+.4f}; l'anno {inutili / 4:+.4f}")
                for via, n in (((5,), "senza l'8 febbraio 2021"), ((0, 4, 5), "senza i primi tre episodi (4 gen, 1 feb, 8 feb 2021)")):
                    z = mis(corri(d, b, L, "A", senza_freno=via, **com))
                    print(f"   A {n}: {dettaglio(z)} | annuo su orig {z['annuo'] / mo['annuo']:.3f}")
        for via, n in (((), "tutto"), ((5,), "senza l'8 febbraio 2021")):
            for b in BASI:
                o = {L: mis(corri(d, b, L, **com)) for L in (300, 200)}
                m = {L: mis(corri(d, b, L, "A", senza_freno=via, **com)) for L in (300, 200)}
                p, no = sei(m, o)
                print(f"   sei punti {nome} {b} {n}: {'SI' if not no else 'NO ' + ','.join(no)}", {k: round(x, 3) for k, x in p.items()})


def liquidazione(C):
    """Di quanto devono muoversi contro TUTTE le posizioni perche' resti solo il mantenimento: 1/lordo - mantenimento, all'ora e al minuto peggiori; e che cosa succede allo stop."""
    d = D(C)
    d.carica("mark")
    for b in BASI:
        for L in (300, 200):
            for st in (0.35, None):
                for v, kw in (("orig", {}), ("A", {}), ("A", dict(freno_minuto=True)), ("C", {})):
                    r = corri(d, b, L, v, minuto="mark", stop=st, tieni=True, **kw)
                    h = corri(d, b, L, v, stop=st, **kw) if not kw else None
                    gr = np.concatenate([x[7] for x in r["libri"]])
                    ora = np.concatenate([x[8] for x in r["libri"]])
                    solo = float(np.nanmax(h["gr"])) if h else np.nan
                    lm = r["lmax"]
                    # limite prudente dell'ora: comprate al minimo, vendute al massimo insieme
                    pr = 0.0
                    for _, _, k, nz, q, M, x, lo, oo, _, _ in r["libri"]:
                        p = np.where(q > 0, d.Lo[oo][:, nz], d.Hi[oo][:, nz])
                        w = x + ((p - M) * q).sum(1)
                        g = np.where(w > 0, (p * np.abs(q)).sum(1) / w, np.inf)
                        pr = max(pr, float(g.max()))
                    print(f"{b} {L} {v}{' freno al minuto' if kw else ''} {'con stop' if st else 'SENZA stop'}: lordo max ore {solo:.2f} minuto {lm:.2f} ({quando(r['lq'])}) prudente {pr:.2f} | manca a liquidazione (mantenimento 1/2,5/5%): "
                          + "/".join(f"{100 * (1 / lm - m):.1f}%" for m in (0.01, 0.025, 0.05)) + f", prudente {100 * (1 / pr - 0.025):.1f}% | minuti/ore lette oltre 4: {int((gr > 4).sum())}, oltre 5: {int((gr > 5).sum())} | "
                          f"stop: " + "; ".join(f"{s['quando']} lordo {s['lordo']:.2f}" for s in r["stops"]), flush=True)


def minimi(C):
    """Il freno con 1.000 USDT: quanti ordini saltano, che lordo resta; e con le riduzioni senza minimo di valore (Binance lo toglie ai «solo riduzione»)."""
    d = D(C)
    d.carica("mark")
    m0 = d.minimo.copy()
    for cap in (1000.0, 500.0, 300.0, 5000.0):
        for b in BASI:
            for L in (300, 200):
                for senza in (False, True):
                    d.minimo = np.zeros_like(m0) if senza else m0
                    kw = dict(minuto="mark", minimi_lun=True, conto_minimi=cap)
                    if senza:                                    # solo il freno senza minimo: i minimi del lunedi' restano
                        d.minimo = m0
                        r = corri(d, b, L, "A", **kw, minimi_rit=False)
                    else:
                        r = corri(d, b, L, "A", **kw)
                    m = mis(r)
                    print(f"{cap:.0f} USDT {b} {L} freno {'senza minimi' if senza else 'con minimi'}: {m['annuo'] * 100:.1f}% dd {m['dd'] * 100:.1f} lordo max {m['lordo']:.2f} freni {len(r['rit'])} saltati {r['salt_rit']} su {r['salt_rit'] + sum(x['ordini'] for x in r['rit'])} "
                          f"| lordo dopo: {[round(x['dopo'], 2) for x in r['rit']]} | lunedi' saltati {r['salt_lun']}")
    d.minimo = m0


def partenze(C):
    """Partire in un lunedi' diverso cambia dove scattano gli stop: A contro l'originale in 52 partenze (pesi a zero prima)."""
    d = D(C)
    d.carica("mark")
    for b in BASI:
        out = []
        for s in range(0, 105, 2):
            W = d.W[b].copy()
            W[:s] = 0
            o, a = (corri(d, b, 300, v, W=W, minuto="mark") for v in ("orig", "A"))
            f = lambda r: float((r["E"][-1] / 1000) ** (365 / (ND - 7 * s)) - 1)
            mo, ma = mis(o), mis(a)
            out.append((s, f(a) / f(o), ma["dd"] - mo["dd"], len(ma["stop"]) - len(mo["stop"]), np.log(a["E"][-1] / o["E"][-1]), ma["lordo"], mo["lordo"]))
        x = np.array(out)
        for n, q in (("tutte", x), ("prima dell'8 feb 2021", x[x[:, 0] <= 5]), ("dopo", x[x[:, 0] > 5])):
            print(f"{b} {n}: {len(q)} partenze; rendimento A/orig mediana {np.median(q[:, 1]):.3f} (min {q[:, 1].min():.3f} max {q[:, 1].max():.3f}), sotto 0,95 {int((q[:, 1] < 0.95).sum())}; discesa diff mediana {np.median(q[:, 2]) * 100:+.1f} punti "
                  f"(peggio {q[:, 2].min() * 100:+.1f}), peggiore di 0,5: {int((q[:, 2] < -0.005).sum())}; stop in piu' {int((q[:, 3] > 0).sum())}, in meno {int((q[:, 3] < 0).sum())}; lordo max A {q[:, 5].max():.2f} orig {q[:, 6].max():.2f}")


def alternative(C):
    """Lo stesso rischio ottenuto con meno leva: l'originale a leve piu' basse accanto ad A al 300%."""
    d = D(C)
    d.carica("mark")
    for b in BASI:
        riga(f"{b} A 300", corri(d, b, 300, "A", minuto="mark"))
        for L in (300, 290, 280, 270, 260, 250, 225, 200):
            riga(f"{b} orig {L}", corri(d, b, L, minuto="mark"))


def esame(C):
    from research.programma6 import asticella as ast
    d = D(C)
    d.carica("mark")
    S = {}
    for b in BASI:
        for L in (300, 200):
            for v in ("orig", "A", "B", "C"):
                S[f"{v}_{b}_{L}"] = pd.Series(mis(corri(d, b, L, v, minuto="mark"))["sett"], index=PRIMO + 7 * np.arange(NW))
                x = pd.read_csv(RIS / f"settimane_{v}_{b}_{L}.csv")
                S[f"programma_{v}_{b}_{L}"] = pd.Series(x["netto"].to_numpy(), index=x["settimana"].to_numpy())
    e = ast.esame(S, list(S), base=({}, []))["candidate"]
    for k in S:
        z = e[k]["in_vigore"]
        print(k, {a: (round(c, 3) if isinstance(c, float) else c) for a, c in z.items() if not isinstance(c, (dict, list))})


def caso(C):
    """Placebo: le stesse riduzioni di un quarto, ma in settimane e ore a sorte (tante quante quelle di A). Quanto spesso passano i punti 2, 3, 4 e 6?"""
    d = D(C)
    d.carica("mark")
    com = dict(minuto="mark")
    for b in BASI:
        o = {L: mis(corri(d, b, L, **com)) for L in (300, 200)}
        a = {L: mis(corri(d, b, L, "A", **com)) for L in (300, 200)}
        rng = np.random.default_rng(381)
        out = []
        for _ in range(200):
            m = {}
            for L in (300, 200):
                ks = rng.choice(NW, len(a[L]["rit"]), replace=False)
                m[L] = mis(corri(d, b, L, a_caso={int(k): int(rng.integers(1, 160)) for k in ks}, **com))
            p, no = sei(m, o)
            out.append((not [x for x in no if not x.startswith("5")], m[300]["annuo"] / o[300]["annuo"], m[200]["annuo"] / o[200]["annuo"], m[300]["dd"] - o[300]["dd"], m[300]["lordo"] / o[300]["lordo"], m[300]["o5"]))
        x = np.array(out, float)
        print(f"{b}: placebo che passa i punti 2, 3, 4 e 6: {x[:, 0].mean():.0%}; rendimento su originale 300% mediana {np.median(x[:, 1]):.3f} (5-95%: {np.quantile(x[:, 1], .05):.3f}-{np.quantile(x[:, 1], .95):.3f}), A {a[300]['annuo'] / o[300]['annuo']:.3f}; "
              f"200% mediana {np.median(x[:, 2]):.3f}, A {a[200]['annuo'] / o[200]['annuo']:.3f}; A batte il {np.mean(x[:, 1] < a[300]['annuo'] / o[300]['annuo']):.0%} dei placebo al 300% e il {np.mean(x[:, 2] < a[200]['annuo'] / o[200]['annuo']):.0%} al 200%; "
              f"placebo con zero ore oltre 5: {np.mean(x[:, 5] == 0):.0%}")


def mosse(C):
    """Quanto si sono mosse davvero contro il libro tutte le posizioni insieme, in quota del loro valore: da confrontare con la distanza dalla liquidazione."""
    d = D(C)
    for b in BASI:
        W = d.W[b]
        out = {h: [] for h in (1, 4, 24)}
        for k in range(NW):
            nz = np.flatnonzero(W[k])
            a0 = k * 168
            o = np.where(np.isfinite(d.O[a0, nz]), d.O[a0, nz], 1)
            q = W[k, nz] / o
            P = np.vstack([o, np.where(np.isfinite(d.P[a0:a0 + 168][:, nz]), d.P[a0:a0 + 168][:, nz], o)])
            pr = np.where(q > 0, np.where(np.isfinite(d.Lo[a0:a0 + 168][:, nz]), d.Lo[a0:a0 + 168][:, nz], o), np.where(np.isfinite(d.Hi[a0:a0 + 168][:, nz]), d.Hi[a0:a0 + 168][:, nz], o))
            g = P @ np.abs(q)
            v = P @ q
            for h in (1, 4, 24):
                x = (v[h:] - v[:-h]) / g[:-h]
                out[h] += [(float(z), quando((a0 + i) * 60)) for i, z in enumerate(x)]
            out.setdefault("1 prudente", []).extend((float(z), quando((a0 + i) * 60)) for i, z in enumerate((pr @ q - v[:-1]) / g[:-1]))
        for h in out:
            print(b, "ore", h, "mosse peggiori del libro in quota del suo valore:", [(f"{100 * x:.1f}%", q) for x, q in sorted(out[h])[:4]])


def freni(C):
    """I freni uno per uno: conto dal lunedi', lordo prima e dopo; a ore e al minuto."""
    d = D(C)
    d.carica("mark")
    for b in BASI:
        for L in (300, 200):
            for n, kw in (("ore", {}), ("ogni minuto", dict(freno_minuto=True))):
                r = corri(d, b, L, "A", minuto="mark", **kw)
                print(b, L, "freno", n, len(r["rit"]), "volte;", "; ".join(f"{x['quando']} conto {x['conto'] / (r['E'][x['k'] * 7 - 1] if x['k'] else 1000) - 1:+.0%} dal lunedi', {x['lordo']:.2f}->{x['dopo']:.2f}, {x['ordini']} ordini" for x in r["rit"]))


def misure(C):
    """Concentrazione, Sharpe, Sortino, esposizione, clima di mercato (Bitcoin sopra o sotto la sua media a 200 giorni alla domenica prima)."""
    from research.src import vault
    d = D(C)
    d.carica("mark")
    pan = vault.pannello_sviluppo()
    j, t0 = list(pan["simboli"]).index("BTCUSDT"), int(pan["t0"])
    c = pd.Series(pan["close"][:, j])
    m200, r90 = c.rolling(200, min_periods=100).mean(), c / c.shift(28) - 1
    clima = []
    for k in range(NW):
        i = PRIMO + 7 * k - t0 - 1
        clima.append("laterale" if abs(r90[i]) < 0.05 else ("rialzo" if r90[i] > 0 else "ribasso"))
    clima = np.array(clima)
    for b in BASI:
        for L in (300, 200):
            for v in ("orig", "A"):
                r = corri(d, b, L, v, minuto="mark")
                m = mis(r)
                g, tot = np.log1p(r["rg"]), np.log(m["mult"])
                mesi = pd.Series(g, index=GIORNI).groupby([GIORNI.year, GIORNI.month]).sum()
                neg = np.minimum(r["rg"], 0)
                x = np.r_[1000.0, r["H"]]
                sotto = x < np.maximum.accumulate(x)
                durata = max(len(z) for z in "".join("1" if q else "0" for q in sotto).split("0")) / 24
                lw = np.log1p(m["sett"])
                print(f"{b} {L} {v}: Sharpe {m['sharpe']:.2f} Sortino {r['rg'].mean() / np.sqrt((neg ** 2).mean()) * 365 ** .5:.2f} t {m['t']:.2f}; 5 giorni migliori {np.sort(g)[-5:].sum() / tot:.0%} del guadagno (log), 3 mesi migliori {np.sort(mesi)[-3:].sum() / tot:.0%}; "
                      f"esposta {(r['gr'] > 0).mean():.0%}, lordo mediano {np.median(r['gr'][r['gr'] > 0]):.2f}; sott'acqua al massimo {durata:.0f} giorni; spese l'anno lunedi' {r['sp'][0]:.1%} freno {r['sp'][1]:.2%} stop {r['sp'][2]:.1%} funding {r['funding']:.1%} | clima "
                      + ", ".join(f"{z} {int((clima == z).sum())} sett {lw[clima == z].mean():+.2%}" for z in ("rialzo", "ribasso", "laterale")))


def dati(C):
    """Ore mancanti e funding nelle settimane in cui le monete sono tenute."""
    d = D(C)
    for b in BASI:
        ten = np.repeat(d.W[b] != 0, 168, axis=0)
        buco = ten & ~d.vera
        g = np.flatnonzero(buco.any(1)) // 24
        print(b, "moneta-ore tenute", int(ten.sum()), "senza candela", int(buco.sum()), "per giorno:", {str(GIORNI[x])[:10]: int(buco[x * 24:x * 24 + 24].sum()) for x in sorted(set(g))})
        fo, f2 = d.fo[1:], d.fo2[1:]
        gg = lambda f: (f.reshape(ND, 24, -1) != 0).sum(1)
        t7 = np.repeat(d.W[b] != 0, 7, axis=0)
        print("   moneta-giorni senza nessun regolamento: archivio", int(((gg(fo) == 0) & t7).sum()), "con i buchi riempiti", int(((gg(f2) == 0) & t7).sum()), "su", int(t7.sum()),
              "; funding in un verso solo diverso di", f"{float(np.abs((fo - f2) * ten).sum()):.4f}", "(somma dei tassi)")
        ore = np.flatnonzero((fo != 0).any(1)) + 1
        print("   ore di regolamento viste (UTC):", pd.Series(ore % 24).value_counts().sort_index().to_dict())
        x = d.X[:NH, :, :]
        male = ten & np.isfinite(x[:, :, 3]) & ((x[:, :, 1] < x[:, :, 2]) | (x[:, :, 3] > x[:, :, 1] * 1.0000001) | (x[:, :, 3] < x[:, :, 2] * 0.9999999) | (x[:, :, 3] <= 0))
        print("   candele impossibili", int(male.sum()))


def taglio(C):
    """I pesi del lunedi' rifatti con il pannello tagliato alla domenica prima (piu' l'apertura del lunedi'): devono essere gli stessi."""
    import importlib.util
    from research.programma6 import terza as te
    from research.src import vault
    sp = importlib.util.spec_from_file_location("p302", RAD / "audits/repro/prova302_2026-12-26.py")
    argv, sys.argv = sys.argv, [sys.argv[0], "base", "--cache", str(C)]
    p302 = importlib.util.module_from_spec(sp)
    try:
        sp.loader.exec_module(p302)
    finally:
        sys.argv = argv
    d0 = D(C)
    pan = vault.pannello_sviluppo()
    sim = list(pan["simboli"])
    ix = [sim.index(s) for s in d0.sim]
    t0, n = int(pan["t0"]), len(pan["close"])
    male = 0
    for k in (0, 5, 40, 90, 130, 170, 207):
        i = PRIMO + 7 * k - t0
        p = dict(pan)
        for c, v in pan.items():
            if isinstance(v, np.ndarray) and v.ndim == 2 and len(v) == n and v.dtype.kind == "f":
                v = v.copy()
                v[i + (c == "open"):] = np.nan if c != "funding" else 0.0       # l'apertura del lunedi' si conosce quando si esegue
                p[c] = v
        ps = te.pannello_settimane(p, log=lambda x: None, indicatori_si=False)
        r0 = int(np.searchsorted(ps["lunedi"], PRIMO))
        p302._D.clear()
        d = {"pan": p, "lunedi": ps["lunedi"], "U": ps["U"], "r0": r0}
        W5 = p302.pesi_f5(d)
        a = 1.5 * W5[r0 + k, ix]
        z = p302.libro(d, np.vstack([W5, np.zeros((max(0, r0 + NW - len(W5)), W5.shape[1]))]), lati=(1, -1), tetto=0.5, mm=1.5)[0][k, ix]
        e = max(np.abs(a - d0.W["F5"][k]).max(), np.abs(z - d0.W["F5TB"][k]).max())
        male += e > 1e-9
        print(quando(k * 7 * 1440)[:10], "scarto massimo dei pesi", f"{e:.1e}")
    print("lunedi' diversi:", male, "su 7")


def severe(C):
    """Le letture severe tutte insieme, e il filo dei criteri: 48 combinazioni di letture (stop, ripartenza, minimi, freno), quante passano."""
    import itertools
    d = D(C)
    d.carica("mark")
    d.carica("scambi")
    com = dict(minuto="mark", minimi_lun=True, conto_minimi=1000.0, extra_stop=0.005)
    for b in BASI:
        o = {L: mis(corri(d, b, L, **com)) for L in (300, 200)}
        m = {L: mis(corri(d, b, L, "A", ritardo=1, volte=3.0, **com)) for L in (300, 200)}
        p, no = sei(m, o)
        print(b, "tutte severe insieme:", "SI" if not no else no, {k: round(x, 3) for k, x in p.items()})
        for L in (300, 200):
            print("    ", L, "orig", dettaglio(o[L]), "\n     ", L, "A", dettaglio(m[L]))
    for b in BASI:
        tot, passa, conta, filo = 0, 0, {}, []
        for mi, rip, lun, fr in itertools.product((None, "mark", "scambi"), ("bot", "275"), (None, "cresce", 1000.0), (dict(), dict(freno_minuto=True), dict(ritardo=1), dict(volte=3.0))):
            if mi is None and "freno_minuto" in fr:
                continue
            c = dict(minuto=mi, riparte=rip) | (dict(minimi_lun=True, conto_minimi=None if lun == "cresce" else lun) if lun else {})
            o = {L: mis(corri(d, b, L, **c)) for L in (300, 200)}
            m = {L: mis(corri(d, b, L, "A", **c, **fr)) for L in (300, 200)}
            p, no = sei(m, o)
            tot += 1
            passa += not no
            filo.append([p[k] for k in p])
            for k in no:
                conta[k] = conta.get(k, 0) + 1
        x = np.array(filo, float)
        print(f"{b}: passa in {passa} letture su {tot}; mancati {conta}; margini minimo/mediano: " + ", ".join(f"{k} {x[:, i].min():+.3f}/{np.median(x[:, i]):+.3f}" for i, k in enumerate(p)))


def chiuso_criterio(C):
    """Il punto 5 nel periodo chiuso: con la stessa definizione di `lordo_soglie_2027-01-01.py` (senza stop, conto dal lunedi', senza funding) quante ore oltre 4 e 5 volte
    stanno gia' nel 2021-2024? Il resto delle ore pubblicate (4 gennaio 2021 - 13 dicembre 2026) sta nel 2025-2026. Nessun dato del 2025-2026 letto qui."""
    d = D(C)
    for b in ("F5", "F5TB"):
        for L in (300, 200):
            for sp in (0.0, 0.001, 0.003):
                g = []
                for k in range(NW):
                    w = d.W[b][k] * L / 300
                    nz = np.flatnonzero(w)
                    a0 = k * 168
                    X = d.P[a0:a0 + 168][:, nz] / d.O[a0, nz]
                    X = np.where(np.isfinite(X), X, 1)
                    g.append((X @ np.abs(w[nz])) / (1 + (X - 1) @ w[nz] - sp))
                g = np.concatenate(g)
                g2 = g[ANNO[np.arange(NH) // 24] >= 2022]
                print(f"{b} {L} spese del lunedi' {sp:.1%}: lordo massimo {g.max():.2f}, ore oltre 4 {int((g > 4).sum())}, oltre 5 {int((g > 5).sum())}; 2022-2024 massimo {g2.max():.2f}, oltre 4 {int((g2 > 4).sum())}, oltre 5 {int((g2 > 5).sum())}")
    # il punto 5 senza l'episodio di febbraio 2021: A contro l'originale a partire dal 2022
    for b in BASI:
        W = d.W[b].copy()
        W[:52] = 0
        o, a = corri(d, b, 300, W=W), corri(d, b, 300, "A", W=W)
        print(b, f"partendo dal 3 gennaio 2022: lordo massimo originale {o['lmax']:.2f}, A {a['lmax']:.2f}, rapporto {a['lmax'] / o['lmax']:.3f} (serve 0,75)")


def una_leva(C):
    """I criteri letti a una leva sola, nelle stesse 66 letture di `severe`."""
    import itertools
    d = D(C)
    d.carica("mark")
    d.carica("scambi")
    for b in BASI:
        conta = {300: [0, {}], 200: [0, {}]}
        tot = 0
        for mi, rip, lun, fr in itertools.product((None, "mark", "scambi"), ("bot", "275"), (None, "cresce", 1000.0), (dict(), dict(freno_minuto=True), dict(ritardo=1), dict(volte=3.0))):
            if mi is None and "freno_minuto" in fr:
                continue
            c = dict(minuto=mi, riparte=rip) | (dict(minimi_lun=True, conto_minimi=None if lun == "cresce" else lun) if lun else {})
            o = {L: mis(corri(d, b, L, **c)) for L in (300, 200)}
            m = {L: mis(corri(d, b, L, "A", **c, **fr)) for L in (300, 200)}
            tot += 1
            for L in (300, 200):
                no = [n for n, x in (("2", m[L]["annuo"] / o[L]["annuo"] - 0.95), ("3d", m[L]["dd"] - o[L]["dd"] + 0.005), ("3s", len(o[L]["stop"]) - len(m[L]["stop"])), ("4", m[L]["mesi"] - o[L]["mesi"]),
                                     ("5", min(0.75 - m[L]["lordo"] / o[L]["lordo"], -m[L]["o5"]) if L == 300 else 0), ("6", min(m[L]["annuo22"] / o[L]["annuo22"] - 0.95, m[L]["dd22"] - o[L]["dd22"] + 0.005) if L == 300 else 0)) if x < 0]
                conta[L][0] += not no
                for n in no:
                    conta[L][1][n] = conta[L][1].get(n, 0) + 1
        print(b, "su", tot, "letture:", {L: f"passa {x[0]}, mancati {x[1]}" for L, x in conta.items()})


def parita(C):
    """I pesi del lunedi' con le funzioni del bot (`bot/portafoglio/f5.py`) contro i miei: banda e inverso della volatilita' (F5), tendenza e tetto al 50% (F5TB)."""
    from bot.portafoglio import f5
    from research.programma6 import terza as te
    from research.src import vault
    d = D(C)
    pan = vault.pannello_sviluppo()
    sim = list(pan["simboli"])
    ix = {s: q for q, s in enumerate(d.sim)}
    t0 = int(pan["t0"])
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    r0 = int(np.searchsorted(ps["lunedi"], PRIMO))
    su, giu_ = set(), set()
    peggio, diversi = {"F5": 0.0, "F5TB": 0.0}, {"F5": 0, "F5TB": 0}
    for k in range(0, r0 + NW):
        m = int(ps["lunedi"][k])
        i = m - t0
        if i < 45:
            continue
        ju = np.flatnonzero(ps["U"][k])
        ch = {sim[j]: {m - 45 + h: float(v) for h, v in enumerate(pan["close"][i - 45:i, j]) if np.isfinite(v)} for j in ju}
        fu = {sim[j]: -float(np.round(pan["funding"][i - 7:i, j].sum(), 12)) for j in ju}
        sg = {s: f5.sigma_30(ch[s], m) for s in ch}
        p, su, giu_ = f5.pesi_banda(fu, sg, su, giu_)
        if k < r0:
            continue
        td = {s: f5.tendenza_20(ch[s], m) for s in p}
        t = f5.tetto_per_moneta(f5.filtro_tendenza(p, sg, td, "s")[0], 0.5, 1.5)[0]
        for b, x in (("F5", p), ("F5TB", t)):
            v = np.zeros(len(d.sim))
            for s, w in x.items():
                v[ix[s]] = 1.5 * w
            e = float(np.abs(v - d.W[b][k - r0]).max())
            peggio[b], diversi[b] = max(peggio[b], e), diversi[b] + (e > 1e-9)
    print("scarto massimo", peggio, "lunedi' diversi su 208", diversi)
    veri = json.loads((RAD / "bot/portafoglio/filtri_conto_vero.json").read_text())["filtri"]
    print("minimi della prova diversi da quelli del conto vero:", sum(1 for s, mi in zip(d.sim, d.minimo) if s in veri and float(veri[s].get("valore_minimo", 5)) != mi), "su", sum(s in veri for s in d.sim),
          "; monete senza filtri oggi", sum(s not in veri for s in d.sim), "su", len(d.sim))


if __name__ == "__main__":
    np.seterr(all="ignore")
    {k: v for k, v in globals().items() if callable(v)}[sys.argv[1]](Path(sys.argv[2]))
