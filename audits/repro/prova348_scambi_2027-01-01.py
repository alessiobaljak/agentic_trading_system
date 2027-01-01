#!/usr/bin/env python3
"""Audit della prova 348: gli scambi veri (aggTrades dei perpetui, archivio pubblico giornaliero, mai oltre il 31 dicembre 2024) per un campione di entrate e uscite.
REGOLA DEL CAMPIONE, scritta prima di leggere gli scambi: per C e per A 15 entrate eseguite per ogni anno (2021-2024) estratte a caso con seme 348 fra quelle che non sono nelle 10 che
rendono di più sul conto; in più le 10 che rendono di più di C, A e B. Uscite: quelle a ordine limite (o all'apertura) delle stesse entrate, finché il tetto di byte lo permette.
I file si leggono in corrente, si tengono solo i secondi che servono e non si salva niente altro. Bitcoin al secondo: candele da 1 secondo del mercato a pronti, riportate al perpetuo col
rapporto fra i due alla chiusura della candela da 5 minuti.
Uso: python3 audits/repro/prova348_scambi_2027-01-01.py campione | leggi TETTO_GB | esito"""
import importlib.util
import io
import json
import sys
import threading
import time
import urllib.error
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

_s = importlib.util.spec_from_file_location("p348", Path(__file__).with_name("prova348_2027-01-01.py"))
z = importlib.util.module_from_spec(_s)
_s.loader.exec_module(z)
CART = z.CACHE / "scambi"
URL = "https://data.binance.vision/data/"
usati, luc = [0], threading.Lock()


def campione():
    CART.mkdir(exist_ok=True)
    righe = []
    for v in ("C", "A", "B"):
        d = pd.read_csv(z.RIS / f"operazioni_{v}.csv.gz")
        top = d.quota_netto.nlargest(10).index
        for i in top:
            righe.append((v, i, "migliori"))
        if v == "B":
            continue
        rng = np.random.default_rng(348)
        for a in range(2021, 2025):
            resto = d.index[(d.anno == a) & ~d.index.isin(top)]
            for i in rng.choice(resto, 15, replace=False):
                righe.append((v, int(i), "caso"))
    c = pd.DataFrame(righe, columns=["v", "i", "strato"])
    out = []
    for r in c.itertuples():
        d = pd.read_csv(z.RIS / f"operazioni_{r.v}.csv.gz").loc[r.i]
        out.append(dict(v=r.v, i=r.i, strato=r.strato, s=d.s, t=int(d.t), u=int(d.u), tipo=d.tipo, L=d.L, px=d.px, valore=d.valore, cap=d.cap, quota=d.quota_netto, anno=int(d.anno)))
    c = pd.DataFrame(out)
    c.to_csv(CART / "campione.csv", index=False)
    print(c.groupby(["v", "strato", "anno"]).size().unstack(), c.groupby("v").tipo.value_counts().to_dict())


def corrente(u, tratti, col_t, colonne):
    """Legge il file compresso in corrente, tiene le righe con il tempo (ms) in uno dei tratti [a, b), si ferma dopo l'ultimo."""
    fine_ms = max(b for _, b in tratti)
    for k in range(5):
        try:
            with urllib.request.urlopen(URL + u, timeout=60) as h:
                testa = h.read(30)
                assert testa[:4] == b"PK\x03\x04"
                h.read(int.from_bytes(testa[26:28], "little") + int.from_bytes(testa[28:30], "little"))
                zz, resto, out, letti, fine = zlib.decompressobj(-15), b"", [], 30, False
                while not fine:
                    b = h.read(1 << 18)
                    letti += len(b)
                    t = resto + (zz.decompress(b) if b else zz.flush())
                    if b:
                        c = t.rfind(b"\n")
                        t, resto = t[:c + 1], t[c + 1:]
                    if t:
                        x = pd.read_csv(io.BytesIO(t), header=None, dtype=str)
                        x = x[x[0].str.isdigit()]
                        if len(x):
                            tt = x[col_t].astype(np.int64).to_numpy()
                            tt = np.where(tt > 10 ** 14, tt // 1000, tt)
                            m = np.zeros(len(tt), bool)
                            for a, b_ in tratti:
                                m |= (tt >= a) & (tt < b_)
                            if m.any():
                                y = np.column_stack([tt[m].astype(float)] + [(x[c_][m].str.lower().eq("true") if c_ == 6 else x[c_][m]).astype(float) for c_ in colonne])
                                out.append(y)
                            fine = tt[-1] >= fine_ms
                    if not b:
                        fine = True
            with luc:
                usati[0] += letti
            return np.vstack(out) if out else np.zeros((0, 1 + len(colonne)))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except Exception as e:
            err = e
        time.sleep(1 + 2 * k)
    print("errore", u, repr(err)[:100], flush=True)
    return None


def leggi(tetto="3.0"):
    tetto = float(tetto) * 1e9
    c = pd.read_csv(CART / "campione.csv")
    lav = {}                                                          # (gruppo, file) -> tratti
    gg = lambda k: pd.Timestamp((z.G0 + k // 288) * 86400, unit="s").strftime("%Y-%m-%d")
    for r in c.itertuples():
        base = z.meta()[r.s]["base"]
        T0 = lambda k: (z.G0 * 288 + k) * 300_000
        lav.setdefault((0, base, gg(r.t)), []).append((T0(r.t) - 5_000, T0(r.t) + 420_000))
        lav.setdefault((1, "BTC", gg(r.t)), []).append((T0(r.t) - 5_000, T0(r.t) + 420_000))
        if r.tipo in ("limite", "apertura"):
            lav.setdefault((2, base, gg(r.u)), []).append((T0(r.u) - 5_000, T0(r.u) + 420_000))
            lav.setdefault((3, "BTC", gg(r.u)), []).append((T0(r.u) - 5_000, T0(r.u) + 420_000))
    # un file solo per moneta e giorno quando l'uscita è nello stesso giorno
    for (g, b, d) in list(lav):
        if g in (2, 3) and (g - 2, b, d) in lav:
            lav[(g - 2, b, d)] += lav.pop((g, b, d))
    t0 = time.time()

    def fai(k):
        g, b, d = k
        assert d <= "2024-12-31"
        f = CART / f"{b}_{d}.npy"
        if f.exists() or usati[0] > tetto:
            return
        if b == "BTC":
            x = corrente(f"spot/daily/klines/BTCUSDT/1s/BTCUSDT-1s-{d}.zip", lav[k], 0, [1, 4])      # apertura e chiusura del secondo
        else:
            x = corrente(f"futures/um/daily/aggTrades/{b}/{b}-aggTrades-{d}.zip", lav[k], 5, [1, 2, 6])
        if x is not None:
            np.save(f, x)
        else:
            print("manca", b, d, flush=True)

    for g in range(4):
        L = [k for k in lav if k[0] == g]
        with ThreadPoolExecutor(6) as p:
            list(p.map(fai, L))
        print("gruppo", g, len(L), "file", round(usati[0] / 1e9, 2), "GB", round(time.time() - t0), "s", flush=True)
    (CART / "byte.txt").write_text(str(usati[0]))


def _tratto(b, k):
    gg = pd.Timestamp((z.G0 + k // 288) * 86400, unit="s").strftime("%Y-%m-%d")
    f = CART / f"{b}_{gg}.npy"
    if not f.exists():
        return None
    x = np.load(f)
    a = (z.G0 * 288 + k) * 300_000
    x = x[(x[:, 0] >= a - 5_000) & (x[:, 0] < a + 420_000)].copy()
    x[:, 0] = (x[:, 0] - a) / 1000
    return x

ESITO_CSV = Path(__file__).resolve().parent / "prova348_2027-01-01_scambi.csv"


def _btc(bt, sec):
    """Prezzo di Bitcoin (pronti) alla fine del secondo `sec` dall'inizio della candela."""
    w = np.searchsorted(bt[:, 0], sec, side="right") - 1
    return bt[w, 2] if w >= 0 else np.nan


def esito():
    c = pd.read_csv(CART / "campione.csv")
    R = []
    for r in c.itertuples():
        base = z.meta()[r.s]["base"]
        x, bt = _tratto(base, r.t), _tratto("BTC", r.t)
        ev = z.ev_base(r.v)
        e = ev[(ev.s == r.s) & (ev.t == r.t)].iloc[0]
        d = dict(v=r.v, i=r.i, strato=r.strato, s=r.s, anno=r.anno, tipo=r.tipo, t=r.t, u=r.u, valore=r.valore, quota=r.quota, L=e.L, letto=x is not None and len(x) > 0)
        if d["letto"]:
            m = x[(x[:, 0] >= 0) & (x[:, 0] < 300)]
            usd = m[:, 1] * m[:, 2]
            sotto, vend = m[:, 1] < e.L, m[:, 3] == 1
            d["passato"] = bool(sotto.any())
            d["passato_con_vendite"] = bool((sotto & vend).any())
            d["usd_candela"] = usd.sum()
            d["usd_al_livello_o_sotto"] = usd[m[:, 1] <= e.L].sum()
            d["usd_venduti_sotto"] = usd[sotto & vend].sum()
            if (sotto & vend).any():
                k = np.flatnonzero(sotto & vend)
                d["sec"] = m[k[0], 0]
                cum = np.cumsum(usd[k])
                for n_, mult in (("sec_pieno", 1), ("sec_10volte", 10)):
                    j = np.searchsorted(cum, mult * r.valore)
                    d[n_] = m[k[j], 0] if j < len(k) else np.nan
                j = np.searchsorted(cum, 1000.0 * 10)
                d["sec_10volte_100usdt"] = m[k[np.searchsorted(cum, 1000.0)], 0] if cum[-1] >= 1000 else np.nan
                # secondi passati sotto il livello nella candela (ultimo prezzo scambiato)
                tt = np.append(m[:, 0], 300.0)
                d["secondi_sotto"] = float(np.sum(np.diff(tt) * (m[:, 1] <= e.L)))
                dopo = np.flatnonzero((m[:, 0] > d["sec"]) & (m[:, 1] > e.L))
                d["primo_ritorno_dopo_s"] = float(m[dopo[0], 0] - d["sec"]) if len(dopo) else np.nan
                tutti = x[x[:, 0] >= d["sec"]]
                for s_ in (1, 10, 60):
                    w = np.searchsorted(x[:, 0], d["sec"] + s_, side="right") - 1
                    d[f"moneta_{s_}s"] = x[w, 1] / e.L - 1
                d["minimo"] = m[:, 1].min() / e.L - 1
                if bt is not None and len(bt):
                    fine = _btc(bt, 299)
                    d["btc_livello"] = fine and e.b0 * _btc(bt, d["sec"]) / fine / e.bl - 1          # Bitcoin al riempimento contro quello del livello
                    for s_ in (1, 10, 60):
                        d[f"b_{s_}s"] = _btc(bt, d["sec"] + s_) / fine - 1                      # più alto = copertura venduta meglio della prova
                    if np.isfinite(d.get("sec_10volte", np.nan)):
                        d["b_10volte_10s"] = _btc(bt, d["sec_10volte"] + 10) / fine - 1
        # uscita
        if r.tipo in ("limite", "apertura"):
            x, bt = _tratto(base, r.u), _tratto("BTC", r.u)
            d["uscita_letta"] = x is not None and len(x) > 0
            if d["uscita_letta"]:
                m = x[(x[:, 0] >= 0) & (x[:, 0] < 300)]
                usd = m[:, 1] * m[:, 2]
                k = np.flatnonzero((m[:, 1] > r.px) & (m[:, 3] == 0)) if r.tipo == "limite" else np.arange(len(m))
                d["u_passata"] = bool(len(k))
                if len(k):
                    d["u_sec"] = m[k[0], 0]
                    cum = np.cumsum(usd[k])
                    d["u_usd_sopra"] = cum[-1]
                    for n_, mult in (("u_sec_pieno", 1), ("u_sec_10volte", 10)):
                        j = np.searchsorted(cum, mult * r.valore)
                        d[n_] = m[k[j], 0] if j < len(k) else np.nan
                    if bt is not None and len(bt):
                        fine = _btc(bt, 299)
                        for s_ in (1, 10, 60):
                            d[f"ub_{s_}s"] = _btc(bt, d["u_sec"] + s_) / fine - 1              # più alto = ricomprata peggio della prova
        R.append(d)
    R = pd.DataFrame(R)
    R.to_pickle(z.CACHE / "scambi_esito.pkl")
    R.to_csv(ESITO_CSV, index=False, float_format="%.6g")
    out = {}
    for (v, st), x in R.groupby(["v", "strato"]):
        y = x[x.letto]
        q = lambda c_: [round(float(a), 3) for a in y[c_].quantile([.1, .25, .5, .75, .9])]
        r = dict(entrate=len(x), lette=len(y), passate_sotto=int(y.passato.sum()), passate_con_venditori=int(y.passato_con_vendite.sum()), secondi_sotto=q("secondi_sotto"),
                 usd_venduti_sotto=q("usd_venduti_sotto"), ordine=q("valore"), rapporto_usd_ordine=[round(float(a), 1) for a in (y.usd_venduti_sotto / y.valore).quantile([.1, .25, .5, .75, .9])],
                 piene_in_coda_ultimi=int(y.sec_pieno.notna().sum()), piene_con_10_volte=int(y.sec_10volte.notna().sum()), entro_1s=int((y.sec < 1).sum()), entro_3s=int((y.sec < 3).sum()),
                 entro_10s=int((y.sec < 10).sum()), secondo_del_riempimento=q("sec"), ritorno_sopra_dopo_s=q("primo_ritorno_dopo_s"),
                 moneta_dopo={s_: round(float(y[f"moneta_{s_}s"].mean() * 100), 3) for s_ in (1, 10, 60)},
                 btc_al_riempimento_contro_livello=[round(float(a) * 100, 3) for a in y.btc_livello.quantile([.1, .25, .5, .75, .9])],
                 copertura_contro_prova={s_: dict(media=round(float(y[f"b_{s_}s"].mean() * 100), 3), mediana=round(float(y[f"b_{s_}s"].median() * 100), 3), peggiore=round(float(y[f"b_{s_}s"].min() * 100), 2)) for s_ in (1, 10, 60)})
        w = x[x.get("uscita_letta", pd.Series(False, index=x.index)) == True]
        if len(w):
            r["uscite"] = dict(lette=len(w), passate=int(w.u_passata.sum()), piene_in_coda_ultimi=int(w.u_sec_pieno.notna().sum()), piene_con_10_volte=int(w.u_sec_10volte.notna().sum()),
                               usd_sopra_su_ordine=[round(float(a), 1) for a in (w.u_usd_sopra / w.valore).quantile([.1, .25, .5, .75])],
                               candela_subito_dopo=int((w.u - w.t == 1).sum()), ricopertura_contro_prova={s_: round(float(w[f"ub_{s_}s"].mean() * 100), 3) for s_ in (1, 10, 60)})
        # risultato medio sul conto: come la prova, solo piene, solo con dieci volte, copertura al secondo
        cop = 1.0
        for nome, sel in (("tutte", y.passato), ("piene_in_coda_ultimi", y.sec_pieno.notna()), ("piene_con_10_volte", y.sec_10volte.notna()), ("non_piene_con_10_volte", y.sec_10volte.isna())):
            k = y[sel.astype(bool)]
            if not len(k):
                continue
            ris = {"prova": k.quota.mean()}
            for s_ in (1, 10, 60):
                ub = k[f"ub_{s_}s"].fillna(0) if f"ub_{s_}s" in k else 0
                ris[f"copertura_{s_}s"] = (k.quota + 0.1 * (k[f"b_{s_}s"].fillna(0) - ub)).mean()
            r["media_sul_conto_%_" + nome] = {a: round(float(b) * 100, 3) for a, b in ris.items()} | {"n": len(k)}
        out[f"{v} {st}"] = r
        print(v, st, json.dumps(r, default=float), flush=True)
    z.scrivi("scambi", out)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
