"""Controllo a mano di tre operazioni scelte a caso (seme 48), rifatte minuto per minuto senza usare motore.py per i conti."""
import pickle
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_048 import motore as M

D = pickle.load(open(M.TMP / "segnali.pkl", "rb"))
cand = [s for s in D["S"]["15"] if s["x"] in M.GRUPPO and M.data_di(s["giorno"]).year >= 2016]
rng = np.random.default_rng(48); ordine = rng.permutation(len(cand))
cache = {}


def ny(c):
    if c not in cache:
        d = dati.minuti(c, range(2015, 2025))
        d.index = d.index.tz_localize("UTC").tz_convert("America/New_York")
        g = (d.index.tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        cache[c] = (d, g)
    return cache[c]


def prima(c, giorno):
    d, g = ny(c)
    t = d.groupby(g).agg({"h": "max", "l": "min", "c": "size"})
    t = t[(t.index < giorno) & (t.index.dayofweek < 5) & (t["c"] >= 600)]
    return t.index[-1], t["h"].iloc[-1], t["l"].iloc[-1], (t["h"] - t["l"]).iloc[-20:].mean()


def finestra(c, giorno):
    d, g = ny(c); return d[g == giorno]


def corr_mano(x, y, mese):
    v = {}
    for c in (x, y):
        d, g = ny(c); t = d.groupby(g)["c"].agg(["last", "size"])
        t = t[(t.index.dayofweek < 5) & (t["size"] >= 600)]
        v[c] = t["last"].pct_change()[t.index < mese].iloc[-120:]
    return pd.concat(v, axis=1, join="inner").corr().iloc[0, 1]


def rifai(s):
    giorno = M.data_di(s["giorno"]); x, y = s["x"], s["y"]; lato = s["lato"]
    ieri, ph, pl, A = prima(x, giorno); ieri_y, phy, ply, _ = prima(y, giorno)
    d = finestra(x, giorno)
    rott = d[d["l"] < pl] if lato > 0 else d[d["h"] > ph]
    t_rot = rott.index[0]
    for inizio, c in d.groupby(d.index.floor("15min")):
        fine = inizio + pd.Timedelta(minutes=15)
        if inizio < t_rot.floor("15min") or len(c) < 4: continue
        if (lato > 0 and c["c"].iloc[-1] > pl) or (lato < 0 and c["c"].iloc[-1] < ph): break
    dy = finestra(y, giorno); dy = dy[dy.index < fine]
    tenuta = (dy["l"].min() >= ply) if lato * s["s"] > 0 else (dy["h"].max() <= phy)
    post = d[d.index >= fine]; t0 = post.index[0]; o0 = post["o"].iloc[0]
    utc = post.index.tz_convert("UTC").tz_localize(None)
    forti = M.ore_forti(utc); diff = spese.differenza(x, utc, forti=forti); sc = spese.scarto(x) * np.where(forti, 3, 1)
    est = d[d.index < fine]
    if lato > 0:
        E = o0 * (1 + diff[0]) * (1 + sc[0]); S = min(est["l"].min() - .1 * A, E - .15 * A); Tg = E + 2 * (E - S)
    else:
        E = o0 * (1 - sc[0]); S = max(est["h"].max() + .1 * A, E + .15 * A); Tg = E - 2 * (S - E)
    for k, (t, r) in enumerate(post.iterrows()):
        spr, z = diff[k], sc[k]
        if t.hour >= 15:
            X = r.o * (1 - z) if lato > 0 else r.o * (1 + spr) * (1 + z); mot = "tempo"; break
        if lato > 0:
            if r.o <= S or r.l <= S: X = (r.o if r.o <= S else S) * (1 - z); mot = "protezione"; break
            if k and r.h >= Tg * (1 + z): X = Tg; mot = "obiettivo"; break
        else:
            if r.o * (1 + spr) >= S or r.h * (1 + spr) >= S: X = max(r.o * (1 + spr), S) * (1 + z); mot = "protezione"; break
            if k and r.l * (1 + spr) <= Tg * (1 - z): X = Tg; mot = "obiettivo"; break
    netto = lato * (X / E - 1); dist = abs(E - S) / E
    return dict(x=x, y=y, s=s["s"], lato=lato, giorno=giorno, ieri=ieri, ph=ph, pl=pl, phy=phy, ply=ply, A=A, rottura=t_rot, fine=fine, tenuta=tenuta,
                entrata=t0, o0=o0, diff=diff[0], sc=sc[0], E=E, S=S, Tg=Tg, uscita=t, X=X, motivo=mot, netto=netto, dist=dist, peso=min(.0005 / dist, .5))


serve = ["compra", "vende", "protezione"]; fatti = set(); F = D["F"]
for n in ordine:
    if not serve: break
    s = cand[n]
    Px = M.Prezzi(s["x"])
    r = M.simula(Px, F[s["x"]], s, s["lato"])
    if isinstance(r, str): continue
    nome = ("compra" if s["lato"] > 0 else "vende")
    if r["motivo"] == "protezione" and "protezione" in serve: preso = "protezione"
    elif nome in serve and r["motivo"] != "protezione": preso = nome
    else: continue
    serve.remove(preso)
    m = rifai(s); mese = M.data_di(s["giorno"]).to_period("M").to_timestamp()
    print(f"--- {preso}: {m['x']} gemella {m['y']} segno {m['s']} corr mano {corr_mano(m['x'], m['y'], mese):.4f} motore {D['gem'][(m['x'], mese)][2]:.4f}")
    print(f"ieri {m['ieri'].date()} X max/min {m['ph']:.5f}/{m['pl']:.5f} Y {m['phy']:.5f}/{m['ply']:.5f} A {m['A']:.5f} tenuta {m['tenuta']}")
    print(f"rottura {m['rottura']:%F %H:%M} candela fine {m['fine']:%H:%M} entrata {m['entrata']:%H:%M} prezzo {m['o0']:.5f} diff {m['diff']:.6f} scarto {m['sc']:.6f}")
    print(f"E {m['E']:.6f} S {m['S']:.6f} Tg {m['Tg']:.6f} uscita {m['uscita']:%H:%M} X {m['X']:.6f} {m['motivo']}")
    print(f"netto mano {m['netto']:.7f} motore {r['netto']:.7f} | peso mano {m['peso']:.4f} motore {r['peso']:.4f} | motivo motore {r['motivo']} T_out-T_in {r['T_out'] - r['T_in']}")
print("manca:", serve)
t = spese.tassi().loc["2023-06-14"]
for c, l in (("USDJPY", 1), ("EURUSD", 1)):
    v = spese.notte(c, [pd.Timestamp("2023-06-13")], l)[0]
    atteso = (l * (t[c[:3]] - t[c[3:]]) - .0075) / 360
    print(f"notte {c} comprata 13/6/2023: tassi {t[c[:3]]:.4f}/{t[c[3:]]:.4f} atteso {atteso:.7f} spese {v:.7f}")
