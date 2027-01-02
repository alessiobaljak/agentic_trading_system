"""Controllo 3: dieci casi delle regole scelte, con le condizioni rifatte dai prezzi del file, con cicli semplici (senza il codice di mattoni.py). Nessun rendimento."""
import json, pickle
import mattoni as MT
import numpy as np, pandas as pd, pyarrow.parquet as pq
import scelta

QUI = "/home/user/agentic_trading_system/stock/ricerca/prova_369/"


def media(x): return sum(x) / len(x)


def esponenziale(x, a):
    y = x[0]
    for v in x[1:]:
        y = a * v + (1 - a) * y
    return y


def valore(nome, o, h, l, c, v, spy):
    """o,h,l,c,v: liste fino al giorno del segnale. Rende (vero/falso, numero da leggere)."""
    n = len(c); d = [c[i] - c[i - 1] for i in range(1, n)]
    tr = [h[0] - l[0]] + [max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])) for i in range(1, n)]
    if nome.startswith("rsi"):
        k = 2 if nome.startswith("rsi2") else 14
        su = esponenziale([max(x, 0) for x in d], 1 / k); gi = esponenziale([max(-x, 0) for x in d], 1 / k); r = 100 * su / (su + gi)
        s = float(nome.split("<")[-1].split(">")[-1]); return (r < s if "<" in nome else r > s), r
    if nome.startswith("ibs"):
        r = (c[-1] - l[-1]) / (h[-1] - l[-1]); return (r < .2 if "<" in nome else r > .8), r
    if "boll" in nome:
        m = media(c[-20:]); s = (sum((x - m) ** 2 for x in c[-20:]) / 19) ** .5
        soglia = m - 2 * s if nome == "sotto_boll" else m + 2 * s; return (c[-1] < soglia if nome == "sotto_boll" else c[-1] > soglia), soglia
    if nome.startswith("macd"):
        def diff(k): return esponenziale(c[:k], 2 / 13) - esponenziale(c[:k], 2 / 27)
        linea = [diff(k) for k in range(26, n + 1)]
        seg = lambda L: esponenziale(L, 2 / 10)
        oggi, ieri = linea[-1] > seg(linea), linea[-2] > seg(linea[:-1]); return ((oggi and not ieri) if nome == "macd_su" else (ieri and not oggi)), linea[-1] - seg(linea)
    if nome.startswith("stoc"):
        k = 100 * (c[-1] - min(l[-14:])) / (max(h[-14:]) - min(l[-14:])); return (k < 20 if "<" in nome else k > 80), k
    tp = [(h[i] + l[i] + c[i]) / 3 for i in range(n)]
    if nome.startswith("cci"):
        sc = [abs(tp[i] - media(tp[i - 19:i + 1])) for i in range(n - 20, n)]
        x = (tp[-1] - media(tp[-20:])) / (.015 * media(sc)); return (x < -100 if "<" in nome else x > 100), x
    if nome.startswith("mfi"):
        p = sum(tp[i] * v[i] for i in range(n - 14, n) if tp[i] > tp[i - 1]); q = sum(tp[i] * v[i] for i in range(n - 14, n) if tp[i] < tp[i - 1])
        x = 100 * p / (p + q); return (x < 20 if "<" in nome else x > 80), x
    if nome in ("c>m50", "c<m50", "c>m200", "c<m200"):
        m = media(c[-int(nome[3:]):]); return (c[-1] > m if ">" in nome else c[-1] < m), m
    if nome == "m50>m200": return media(c[-50:]) > media(c[-200:]), media(c[-50:]) - media(c[-200:])
    if nome == "max20": return c[-1] >= max(c[-20:]), max(c[-20:])
    if nome == "min20": return c[-1] <= min(c[-20:]), min(c[-20:])
    if nome == "vicino_max252": return c[-1] >= .95 * max(h[-252:]), .95 * max(h[-252:])
    if nome == "3giu": return all(x < 0 for x in d[-3:]), d[-1]
    if nome == "3su": return all(x > 0 for x in d[-3:]), d[-1]
    if nome == "salto_su": return o[-1] > c[-2] * 1.02, o[-1] / c[-2] - 1
    if nome == "salto_giu": return o[-1] < c[-2] * .98, o[-1] / c[-2] - 1
    if nome.startswith("vol"):
        r = v[-1] / media(v[-21:-1]); return (r > 2 if ">" in nome else r < .5), r
    if nome == "nr7": return h[-1] - l[-1] <= min(h[i] - l[i] for i in range(n - 7, n)), h[-1] - l[-1]
    if nome == "dentro": return h[-1] < h[-2] and l[-1] > l[-2], h[-1] - h[-2]
    if nome == "adx>25":
        pdm, mdm = [0.0], [0.0]
        for i in range(1, n):
            up, dn = h[i] - h[i - 1], l[i - 1] - l[i]
            pdm.append(up if up > dn and up > 0 else 0.0); mdm.append(dn if dn > up and dn > 0 else 0.0)
        a = p = m = None; dx = []
        for i in range(n):
            a = tr[i] if a is None else tr[i] / 14 + a * 13 / 14
            p = pdm[i] if p is None else pdm[i] / 14 + p * 13 / 14
            m = mdm[i] if m is None else mdm[i] / 14 + m * 13 / 14
            dx.append(100 * abs(p - m) / (p + m) if i >= 13 and p + m > 0 else 0.0)
        x = esponenziale(dx, 1 / 14); return x > 25, x
    if nome == "giorno_largo":
        x = (h[-1] - l[-1]) / esponenziale(tr[:-1], 1 / 20); return x > 2, x
    if "keltner" in nome:
        e, a = esponenziale(c, 2 / 21), esponenziale(tr, 1 / 20)
        soglia = e - 2 * a if nome == "sotto_keltner" else e + 2 * a; return (c[-1] < soglia if nome == "sotto_keltner" else c[-1] > soglia), soglia
    s = spy[0]
    if nome in ("spy>m200", "spy<m200"):
        m = media(s[-200:]); return (s[-1] > m if ">" in nome else s[-1] <= m), s[-1] / m - 1
    if nome == "spy_rsi2<10":
        d2 = [s[i] - s[i - 1] for i in range(1, len(s))]
        r = 100 * esponenziale([max(x, 0) for x in d2], .5) / esponenziale([abs(x) for x in d2], .5); return r < 10, r
    if nome == "5g_peggio_spy":
        x = (c[-1] / c[-6] - 1) - (s[-1] / s[-6] - 1); return x < -.05, x
    raise ValueError(nome)


if __name__ == "__main__":
    J = json.load(open(QUI + "regole.json"))
    nomi = J["nomi"]
    B = pickle.load(open(MT.D + "p369/tmp/blocco_S.pkl", "rb"))
    spy = pd.read_csv(MT.D + "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    anni = B["giorni"].year[B["g"]]
    gen = np.random.default_rng(369)
    righe = []
    for anno in [2018, 2019, 2020, 2021, 2022, 2023, 2024, 2018, 2021, 2023]:
        reg = J["regole"][str(anno)]
        while True:
            r = reg[int(gen.integers(len(reg)))]
            m = np.flatnonzero((anni == anno) & scelta.maschera(B["M"], r["combo"]))
            if len(m):
                break
        i = int(gen.choice(m))
        col, giorno = B["colonne"][B["serie"][i]], B["giorni"][B["g"][i]]
        d = pq.read_table(MT.D + "p176d_barre.parquet", filters=[("col", "=", col)], columns=["data", "o_a", "h_a", "l_a", "c_a", "c_r", "v_a"], use_threads=False).to_pandas()
        d = d[(d.v_a > 0) & (d.data <= giorno)].sort_values("data")
        o, h, l, c, v = (d[x].tolist() for x in ("o_a", "h_a", "l_a", "c_a", "v_a"))
        s = [spy[:giorno].tolist()]
        esiti = [(nomi[k], *valore(nomi[k], o, h, l, c, v, s)) for k in r["combo"]]
        tutti = all(e[1] for e in esiti)
        righe.append(f"{col} {giorno.date()} sedute {len(c)} grezzo {d.c_r.iloc[-1]:.2f} chiusure {[round(x, 2) for x in c[-4:]]} max/min {h[-1]:.2f}/{l[-1]:.2f} apertura {o[-1]:.2f} | "
                     + "; ".join(f"{n} {x:.4g} {'VERO' if e else 'FALSO'}" for n, e, x in esiti) + f" | {'coincide' if tutti else 'NON COINCIDE'}")
    open(QUI + "controllo_maschere.txt", "w").write("\n".join(righe) + "\n")
    print("\n".join(righe))
