#!/usr/bin/env python3
"""Audit della prova 348: lo stesso conto letto alle candele da 1 minuto (archivio pubblico giornaliero, solo i giorni che servono, mai oltre il 31 dicembre 2024).
Uso: python3 audits/repro/prova348_minuti_2027-01-01.py COMANDO
  scarica    candele da 1 minuto: Bitcoin intero, ogni moneta nel giorno d'entrata e d'uscita di ogni riempimento possibile (A, B, C)
  unisci     per ogni riempimento: minuto d'entrata e d'uscita, Bitcoin alla fine di quel minuto e di quello dopo, prezzi della moneta
  copertura  il conto con la copertura al minuto invece che alla chiusura della candela da 5 minuti
  scelta     chi entra quando i riempimenti sono più dei posti (prima i primi, a caso, i migliori)
  insieme    riempimenti nello stesso minuto oltre i 10 posti, esposizione, margine e liquidazione"""
import importlib.util
import io
import json
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

_s = importlib.util.spec_from_file_location("p348", Path(__file__).with_name("prova348_2027-01-01.py"))
z = importlib.util.module_from_spec(_s)
_s.loader.exec_module(z)
MIN = z.CACHE / "min"
URL = "https://data.binance.vision/data/futures/um/"


def giorno_testo(g):
    return pd.Timestamp(g * 86400, unit="s").strftime("%Y-%m-%d")


def prendi(u):
    for k in range(6):
        try:
            return urllib.request.urlopen(URL + u, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:
            pass
        time.sleep(1 + 2 * k)
    raise RuntimeError(u)


def leggi(b):
    zz = zipfile.ZipFile(io.BytesIO(b))
    d = pd.read_csv(zz.open(zz.namelist()[0]), header=None, low_memory=False)
    d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)
    return d


def uno(sg):
    c, g = sg
    f = MIN / f"{c}_{g}.npy"
    if f.exists():
        return 0
    base = z.meta()[c]["base"]
    t = giorno_testo(g)
    assert t <= "2024-12-31"
    b = prendi(f"daily/klines/{base}/1m/{base}-1m-{t}.zip")
    a = np.full((7, 1440), np.nan)
    if b:
        d = leggi(b)
        i = (d[0].to_numpy() // 60000 - g * 1440).astype(int)
        k = (i >= 0) & (i < 1440)
        a[:, i[k]] = d.loc[k, [1, 2, 3, 4, 7, 10, 8]].to_numpy().T          # apre, max, min, chiude, volume USDT, comprato a mercato USDT, scambi
    np.save(f, a)
    return len(b or b"")


def scarica():
    MIN.mkdir(exist_ok=True)
    K = set()
    for v in z.VERS:
        e = z.ev_base(v)
        K |= set(zip(e.s, e.t // 288 + z.G0)) | set(zip(e.s, e.u // 288 + z.G0))
    K = sorted(K)
    t0, tot = time.time(), 0
    n = (z.G1 - z.G0) * 1440
    if not (z.CACHE / "btc1.npy").exists():
        B = np.full((4, n), np.nan)
        mesi = [str(m) for m in pd.period_range("2021-01", "2024-12", freq="M")]
        with ThreadPoolExecutor(6) as p:
            for b in p.map(lambda m: prendi(f"monthly/klines/BTCUSDT/1m/BTCUSDT-1m-{m}.zip"), mesi):
                d = leggi(b)
                tot += len(b)
                i = (d[0].to_numpy() // 60000 - z.G0 * 1440).astype(int)
                k = (i >= 0) & (i < n)
                B[:, i[k]] = d.loc[k, [1, 2, 3, 4]].to_numpy().T
        np.save(z.CACHE / "btc1.npy", B)
        print("Bitcoin al minuto: mancanti", int(np.isnan(B[3]).sum()), flush=True)
    with ThreadPoolExecutor(12) as p:
        for k, b in enumerate(p.map(uno, K)):
            tot += b
            if k % 2000 == 0:
                print(k, len(K), round(tot / 1e6), "MB", round(time.time() - t0), "s", flush=True)
    print("fatto", len(K), round(tot / 1e6), "MB", flush=True)


_M = {}


def minuti(c, g):
    if (c, g) not in _M:
        f = MIN / f"{c}_{g}.npy"
        _M[(c, g)] = np.load(f) if f.exists() else np.full((7, 1440), np.nan)
    return _M[(c, g)]


def unisci(v):
    f = z.CACHE / f"min_{v}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    e = z.ev_base(v).copy()
    B1 = np.load(z.CACHE / "btc1.npy")
    n1 = B1.shape[1]
    out = []
    for r in e.itertuples(index=False):
        A = minuti(r.s, r.t // 288 + z.G0)
        j = (r.t % 288) * 5
        o, h, l, c, q, tb, nt = A[:, j:j + 5]
        w = np.flatnonzero(l < r.L)
        me = int(w[0]) if len(w) else -1
        ge = r.t * 5 + max(me, 0)
        d = dict(me=me, pc=c[me] if me >= 0 else np.nan, pc1=np.nan, bp=B1[3][ge - 1] if ge > 0 else np.nan, be=B1[3][ge], be1=B1[3][min(ge + 1, n1 - 1)], bo=B1[0][ge],
                 vol_min=q[me] if me >= 0 else np.nan, vol_vend=(q[me] - tb[me]) if me >= 0 else np.nan, vol5=float(np.nansum(q)), vicino=float(np.nanmin(l) / r.L - 1) if len(w) else np.nan)
        if me >= 0 and j + me + 1 < 1440:
            d["pc1"] = A[3][j + me + 1]
        # uscita
        d.update(mu=-1, bu=np.nan, bu1=np.nan)
        if r.tipo == "limite":
            A2 = minuti(r.s, r.u // 288 + z.G0)
            ju = (r.u % 288) * 5
            w2 = np.flatnonzero(A2[1][ju:ju + 5] > r.px)
            if len(w2):
                d["mu"] = int(w2[0])
                gu = r.u * 5 + d["mu"]
                d["bu"], d["bu1"] = B1[3][gu], B1[3][min(gu + 1, n1 - 1)]
        elif r.tipo == "apertura":
            d["mu"], gu = 0, r.u * 5
            d["bu"], d["bu1"] = B1[0][gu], B1[3][gu]
        out.append(d)
    e = pd.concat([e.reset_index(drop=True), pd.DataFrame(out)], axis=1)
    e.to_pickle(f)
    return e


def copertura():
    out = {}
    for v in ("C", "A", "B"):
        e = unisci(v)
        d0 = pd.read_pickle(z.CACHE / f"ops_{v}.pkl").merge(e[["s", "t", "me", "be", "be1", "bp", "bo", "mu", "bu", "bu1", "pc", "pc1", "cl", "bl", "vicino"]], on=["s", "t"], how="left")
        r = dict(entrate=len(d0), senza_minuto=int((d0.me < 0).sum()), limite_senza_minuto=int(((d0.tipo == "limite") & (d0.mu < 0)).sum()))
        # Bitcoin dentro la candela: dalla chiusura usata nel livello al minuto del riempimento, e da lì alla chiusura della candela
        x = d0[d0.me >= 0]
        r["btc_da_livello_a_riempimento"] = [round(float(q) * 100, 3) for q in (x.be / x.bl - 1).quantile([.05, .25, .5, .75, .95])]
        r["btc_da_fine_minuto_a_chiusura_5m_media_%"] = float((x.b0 / x.be - 1).mean() * 100)
        r["btc_minuto_dopo_a_chiusura_5m_media_%"] = float((x.b0 / x.be1 - 1).mean() * 100)
        r["moneta_sotto_il_livello_a_fine_minuto"] = float((x.pc < x.L).mean())
        r["moneta_sotto_il_livello_un_minuto_dopo"] = float((x.pc1 < x.L).mean())
        r["scarto_medio_moneta_dal_livello_%"] = {"fine_minuto": float((x.pc / x.L - 1).mean() * 100), "minuto_dopo": float((x.pc1 / x.L - 1).mean() * 100), "chiusura_5m": float((x.cl / x.L - 1).mean() * 100)}
        for nome, be, bu in (("come_la_prova", None, None), ("fine_del_minuto", "be", "bu"), ("fine_del_minuto_dopo", "be1", "bu1")):
            g = e.copy()
            if be:
                g["b0"] = g[be].where(g[be].notna() & (g.me >= 0), g.b0)
                g["bx"] = g[bu].where(g[bu].notna(), g.bx)
            eq, d, s = z.conto(g)
            r[nome] = z.corta(z.settimane(eq), eq)
            print(v, nome, r[nome], flush=True)
        # alla chiusura della candela si compra a mercato invece che al livello (quanto del guadagno sta nel prezzo del riempimento)
        for nome, col, bcol in (("compra_a_mercato_a_fine_minuto", "pc", "be"), ("compra_a_mercato_un_minuto_dopo", "pc1", "be1"), ("compra_a_mercato_a_chiusura_5m", "cl", "b0")):
            g = e[e[col].notna() & e[bcol].notna()].copy()
            px, bb, ordine = g[col].to_numpy().copy(), g[bcol].to_numpy().copy(), (g.cl / g.L).to_numpy()
            g["L"], g["b0"], g["cl"] = px, bb, ordine * px                       # stessa scelta fra i contemporanei della prova
            eq, d, s = z.conto(g, lim_in=0.0007)
            r[nome] = z.corta(z.settimane(eq), eq)
            print(v, nome, r[nome], flush=True)
        out[v] = r
    z.scrivi("copertura", out)


def scelta():
    """Chi entra davvero quando i riempimenti sono più dei posti: la prova prende quelli andati peggio alla chiusura della candela; nella realtà entrano i primi."""
    out = {}
    for v in ("C", "A", "B"):
        e = unisci(v)
        e = e[e.me >= 0].copy()
        peggio = e.cl / e.L
        rg = np.random.default_rng(348).random(len(e))
        for nome, chiave in (("prova (i peggiori)", None), ("primi per minuto, nel minuto i peggiori", e.me + peggio.rank(pct=True) * .9), ("primi per minuto, nel minuto a caso", e.me + rg * .9),
                             ("primi per minuto, nel minuto i migliori", e.me + (1 - peggio.rank(pct=True)) * .9)):
            for cop in (False, True):
                g = e.copy()
                if cop:
                    g["b0"] = g.be1.fillna(g.b0)
                    g["bx"] = g.bu1.fillna(g.bx)
                if chiave is not None:
                    g["sec"] = chiave
                eq, d, s = z.conto(g, scelta="peggio" if chiave is None else "primo")
                r = z.corta(z.settimane(eq), eq) | {"n": len(d)}
                out[f"{v} | {nome}" + (" | copertura alla fine del minuto dopo" if cop else "")] = r
                print(v, nome, cop, r, flush=True)
    z.scrivi("scelta", out)


def insieme():
    """Quanti si riempiono insieme; conto in cui gli ordini si tolgono solo alla fine del minuto in cui si riempie il decimo; perdita aperta minuto per minuto e margine."""
    B1 = np.load(z.CACHE / "btc1.npy")
    F = z._filtri()
    out = {}
    for v in ("C", "A", "B"):
        e = unisci(v)
        e = e[e.me >= 0].copy()
        e["gm"] = e.t * 5 + e.me
        r = {}
        # senza limite di posti ma con una posizione per moneta e riposo
        q0, d0, _ = z.conto(e, posti=10 ** 6, scelta="primo", fisso=100.0) if False else (None, None, None)
        libere = []
        fermo = {}
        for x in e.sort_values("t").itertuples(index=False):
            if x.t > fermo.get(x.s, -1):
                fermo[x.s] = x.u + 288
                libere.append((x.t, x.gm))
        L = pd.DataFrame(libere, columns=["t", "gm"])
        c5, c1 = L.groupby("t").size(), L.groupby("gm").size()
        r["candele_da_5_minuti_con_piu_di_5"], r["candele_con_piu_di_10"], r["massimo_in_una_candela"] = int((c5 > 5).sum()), int((c5 > 10).sum()), int(c5.max())
        r["minuti_con_piu_di_5"], r["minuti_con_piu_di_10"], r["massimo_in_un_minuto"] = int((c1 > 5).sum()), int((c1 > 10).sum()), int(c1.max())
        for nome, el in (("posti fissi a 10", False), ("ordini tolti alla fine del minuto", True)):
            g = e.copy()
            g["sec"] = g.me + (g.cl / g.L).rank(pct=True) * .9
            g["b0"], g["bx"] = g.be1.fillna(g.b0), g.bu1.fillna(g.bx)
            if not el:
                eq, d, s = z.conto(g)                                          # come la prova, copertura al minuto dopo
            else:
                eq, d, s = z.conto(g, scelta="primo", elastico=True)
            k = np.zeros(z.N + 1)
            for a, b in zip(d.t, d.u):
                k[a] += 1
                k[b + 1] -= 1
            k = np.cumsum(k)
            x = z.corta(z.settimane(eq), eq) | dict(n=len(d), posizioni_massime=int(k.max()), candele_sopra_10=int((k > 10).sum()))
            # minuto per minuto: moneta al minimo, Bitcoin al massimo del minuto; conto = conto di mezzanotte + chiuse nel giorno + aperte
            peggio, mant_min = [], []
            n1 = B1.shape[1]
            giorni = sorted(set(d.t // 288) | set(d.u // 288))
            for gg in giorni:
                su = d[(d.t // 288 <= gg) & (d.u // 288 >= gg)]
                a0, a1 = gg * 1440, (gg + 1) * 1440
                tot_min, tot_chi, mant, lordo = np.zeros(1440), np.zeros(1440), np.zeros(1440), np.zeros(1440)
                for o in su.itertuples():
                    A = minuti(o.s, int(gg) + z.G0)
                    i0 = max(o.t * 5 + o.me - a0, 0)
                    i1 = min(o.u * 5 + 4 - a0, 1439)
                    lo, cl = pd.Series(A[2]).ffill().bfill().to_numpy(), pd.Series(A[3]).ffill().bfill().to_numpy()
                    sl = slice(i0, i1 + 1)
                    pz = cl[sl]
                    nt = o.q * (pz - o.L) - o.qb * (B1[3][a0:a1][sl] - o.b0)
                    nm = o.q * (np.minimum(lo[sl], pz) - o.L) - o.qb * (B1[1][a0:a1][sl] - o.b0)
                    parte = 0.0
                    if o.t // 288 < gg:                                        # la parte già nel conto della mezzanotte prima
                        parte = o.q * (z.prezzo(o.s, int(gg) * 288 - 1) - o.L) - o.qb * (z.prezzo("BTCUSDT", int(gg) * 288 - 1) - o.b0)
                    tot_chi[sl] += nt - parte
                    tot_min[sl] += nm - parte
                    if i1 < 1439:
                        fin = o.q * (o.px - o.L) - o.qb * (o.bx - o.b0) + o.spese - parte
                        tot_chi[i1 + 1:] += fin
                        tot_min[i1 + 1:] += fin
                    lordo[sl] += o.q * pz + o.qb * B1[3][a0:a1][sl]
                    mant[sl] += o.q * pz * 0.05 + o.qb * B1[3][a0:a1][sl] * 0.004          # mantenimento prudente: 5% sulle monete, 0,4% su Bitcoin
                E0 = eq[int(gg)]
                W = E0 + tot_min
                j = int(np.argmin(W - mant))
                peggio.append((gg, W.min() / E0 - 1, (E0 + tot_chi).min() / E0 - 1, (lordo / (E0 + tot_chi)).max(), (mant / W).max(), len(su)))
            P = pd.DataFrame(peggio, columns=["g", "min", "chiusure", "leva", "mant", "pos"])
            P["data"] = [giorno_testo(int(a) + z.G0) for a in P.g]
            x["peggior_momento_nel_giorno_%"] = round(float(P["min"].min() * 100), 2)
            x["peggior_momento_alle_chiusure_dei_minuti_%"] = round(float(P.chiusure.min() * 100), 2)
            x["leva_lorda_massima"] = round(float(P.leva.max()), 2)
            x["mantenimento_su_conto_massimo_%"] = round(float(P.mant.max() * 100), 1)
            x["cinque_giorni_peggiori"] = P.nsmallest(5, "min")[["data", "min", "chiusure", "leva", "mant", "pos"]].round(3).values.tolist()
            # discesa minuto per minuto dal massimo alle mezzanotti
            pic = np.maximum.accumulate(eq)
            x["discesa_al_minuto_%"] = round(float(min((eq[int(a)] * (1 + m)) / pic[int(a)] - 1 for a, m in zip(P.g, P["min"])) * 100), 2)
            r[nome] = x
            print(v, nome, x, flush=True)
        out[v] = r
        print(v, {a: b for a, b in r.items() if not isinstance(b, dict)}, flush=True)
    z.scrivi("insieme", out)


def dati():
    """Il livello: rapporto dell'ultima ora intera contro le candele a 5 minuti e a 1 minuto, ore ferme, candele anomale, monete appena quotate; volumi venduti nel minuto del riempimento."""
    from research.src import vault
    pan = vault.pannello_sviluppo()
    nomi, t0 = list(pan["simboli"]), int(pan["t0"])
    primo = {n: t0 + int(np.flatnonzero(np.isfinite(pan["close"][:, j]))[0]) for j, n in enumerate(nomi) if np.isfinite(pan["close"][:, j]).any()}
    bc = z.btc()[3]
    hB = np.load(z.CACHE / "btc_ore.npy")[3]
    out = {}
    for v in ("C", "A", "B"):
        e = unisci(v).merge(pd.read_pickle(z.CACHE / f"ops_{v}.pkl")[["s", "t", "valore", "quota"]], on=["s", "t"])
        R5, fer, spk, fresche, mr, tardi = [], [], [], [], [], []
        for c, x in e.groupby("s"):
            A, H = z.moneta(c)
            for r in x.itertuples():
                k = r.t // 12 * 12 - 1                                         # la candela che chiude l'ultima ora intera
                R5.append((r.Index, abs((A[3][k] / bc[k]) / r.R0 - 1) if k >= 0 else np.nan))
                M = minuti(c, r.t // 288 + z.G0)
                j1 = (r.t % 288) // 12 * 60
                if j1 >= 60:
                    q, cc = M[4][j1 - 60:j1], M[3][j1 - 60:j1]
                    fer.append((r.Index, int((~(q > 0)).sum())))
                    spk.append((r.Index, cc[-1] / np.nanmedian(cc[-10:]) - 1))
                fresche.append((r.Index, r.t // 288 + z.G0 - primo[c]))
        R5, fer, spk, fr = (pd.Series(dict(a)) for a in (R5, fer, spk, fresche))
        rap = (e.vol_vend / e.valore)
        o = dict(entrate=len(e), rapporto_ore_contro_5m_max=float(R5.max()), rapporto_non_verificabile=int(R5.isna().sum()), ultima_ora_con_minuti_senza_scambi=int((fer > 0).sum()), con_piu_di_10_minuti_fermi=int((fer > 10).sum()),
                 chiusura_ora_oltre_3_per_cento_dalla_mediana_degli_ultimi_10_minuti=int((spk.abs() > .03).sum()), sopra_3=int((spk > .03).sum()), media_quota_senza_questi_pct=float(e.quota[~e.index.isin(spk.index[spk > .03])].mean() * 100), media_quota_pct=float(e.quota.mean() * 100),
                 giorni_dalla_quotazione_minimo=int(fr.min()), entro_60_giorni=int((fr < 60).sum()), quota_entro_60_giorni=float(e.quota[fr[fr < 60].index].sum()),
                 usd_venduti_nel_minuto_su_ordine=[round(float(a), 1) for a in rap.quantile([.01, .05, .1, .25, .5])], minuti_con_meno_di_10_volte=int((rap < 10).sum()), minuti_con_meno_di_1_volta=int((rap < 1).sum()),
                 minuto_del_riempimento=e.me.value_counts().sort_index().to_dict())
        out[v] = o
        print(v, o, flush=True)
    z.scrivi("dati", out)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
