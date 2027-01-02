"""Revisione prova 87, ricetta 1: ritardi, parametri, fondi, confronti semplici, pesi di giorni/coppie/valute, conto da 10.000 dollari. Usa p087_conti (riscritto da zero).
   python3 -m forex.revisioni.repro.p087_esami PARTE      parti: ritardi parametri fondi pesi confronti lotti"""
import sys
import numpy as np, pandas as pd
from forex.revisioni.repro import p087_conti as k

G = lambda gr=k.GRUPPI: {a: k.flusso_gruppo(f) for a, f in gr.items()}


def base(**i): p, w, u = k.impara(G(), **i); return p


def ritardi():
    g = G()
    for r in (1, 2, 3, 4, 5, 7, 10, 15, 21):
        p, _, _ = k.impara(g, ritardo=r, giuste=True); q, _, _ = k.impara(g, ritardo=r, ritardo_scuola=2, giuste=True); print(f"ritardo {r:2d} anche nell'addestramento", k.riga(k.conto(k.voluto(p))), "| solo dal vivo S", f"{k.sharpe(k.conto(k.voluto(q))):.2f} {k.sharpe(k.conto(k.voluto(q))['2021':]):.2f}", flush=True)
    for nome, chi in (("solo i fondi europei sull'America +3 giorni", "A"), ("solo l'Europa +3", "E")):
        z = {a: (x.shift(3) if a == chi else x) for a, x in g.items()}; p, _, _ = k.impara(z, giuste=True); print(nome, k.riga(k.conto(k.voluto(p))))


def parametri():
    g = G(); F0 = list(k.FIN); p0 = base(); print("come congelata       ", k.riga(k.conto(k.voluto(p0))))
    for m in (.8, .9, 1.1, 1.2):
        k.FIN[:] = [max(2, round(x * m)) for x in F0]; p, _, _ = k.impara(g); k.FIN[:] = F0; print(f"finestre x{m}", k.riga(k.conto(k.voluto(p))))
        p, _, _ = k.impara(g, avanti=round(21 * m)); print(f"avanti x{m}  ", k.riga(k.conto(k.voluto(p)))); p, _, _ = k.impara(g, freno=1e5 * m); print(f"freno x{m}   ", k.riga(k.conto(k.voluto(p))))
        print(f"oscillaz. x{m}", k.riga(k.conto(k.voluto(p0, n=round(120 * m))))); print(f"soglia x{m}  ", k.riga(k.conto(k.voluto(p0), soglia=.05 * m))); print(f"scala x{m}   ", k.riga(k.conto(k.voluto(p0, scala=.16 * m))), flush=True)
    for d in (2004, 2008, 2010, 2012): p, _, _ = k.impara(g, dal=d); print("scuola dal", d, k.riga(k.conto(k.voluto(p))))
    print("differenza doppia    ", k.riga(k.conto(k.voluto(p0), doppia=2.0))); print("scarto x5            ", k.riga(k.conto(k.voluto(p0), scarto=.0001))); print("senza spese          ", k.riga(k.conto(k.voluto(p0), spese_si=False))); print("ordini alle 16:05    ", k.riga(k.conto(k.voluto(p0), prezzo="p1605")))


def fondi():
    print("primo giorno di ogni fondo:"); t = {n: k.quote(n).index[0] for f in k.GRUPPI.values() for n in f}; print(" ".join(f"{n}:{d.date()}" for n, d in sorted(t.items(), key=lambda x: x[1])))
    for a in (2006, 2010, 2016, 2021): print(a, {g: sum(t[n] + pd.Timedelta(days=180) < pd.Timestamp(a, 1, 1) for n in f) for g, f in k.GRUPPI.items()}, end=" ")
    print("\nultimo giorno piu' vecchio:", min(k.quote(n).index[-1] for f in k.GRUPPI.values() for n in f).date())
    print("salti piu' grandi in un giorno:", sorted(((round(float(k.quote(n).pct_change()['2005':].abs().max()), 2), n) for f in k.GRUPPI.values() for n in f), reverse=True)[:8])
    vecchi = {g: [n for n in f if t[n] < pd.Timestamp("2006-01-01")] for g, f in k.GRUPPI.items()}; print("solo fondi nati prima del 2006", {g: len(f) for g, f in vecchi.items()}); p, _, _ = k.impara(G(vecchi)); print(k.riga(k.conto(k.voluto(p))))
    grandi = {"E": ["EZU", "EWG", "IEV", "FEZ", "EWU"], "A": k.AMERICA, "C": k.CINA}; p, _, _ = k.impara(G(grandi)); print("Europa: solo i cinque piu' grandi", k.riga(k.conto(k.voluto(p))))
    for via in "EAC": p, _, _ = k.impara(G({g: f for g, f in k.GRUPPI.items() if g != via})); print("senza il gruppo", via, k.riga(k.conto(k.voluto(p))), flush=True)
    for n in ("EZU", "EWG", "EWQ", "EWI", "EWP", "FEZ", "IEV", "EWU", "EWL"): p, _, _ = k.impara(G({g: [x for x in f if x != n] for g, f in k.GRUPPI.items()})); print("senza", n, k.riga(k.conto(k.voluto(p))), flush=True)
    r = np.random.default_rng(87); S = []
    for _ in range(100):
        m = {g: list(r.choice(f, max(1, round(len(f) * 2 / 3)), replace=False)) for g, f in k.GRUPPI.items()}; p, _, _ = k.impara(G(m)); s = k.conto(k.voluto(p)); S.append((k.sharpe(s), k.sharpe(s["2021":]), *k.anni(s)))
    S = np.array(S); print("un terzo dei fondi tolto a caso, 100 volte: Sharpe 16-24 (5, 50, 95 su 100)", np.percentile(S[:, 0], [5, 50, 95]).round(2), "| 21-24", np.percentile(S[:, 1], [5, 50, 95]).round(2), "| anni in guadagno su 100:", dict(zip(range(2016, 2025), (S[:, 2:] > 0).mean(0).round(2))))


def pesi():
    x = k.conto(k.voluto(base()), dettaglio=True); s = x["serie"]; P = x["parti"]; z = s["2021":]
    for nome, v in (("2016-2024", s), ("2021-2024", z)):
        o = v.sort_values(ascending=False); m = ((1 + v).groupby([v.index.year, v.index.month]).prod() - 1).sort_values(ascending=False); tot = v.sum()
        print(nome, "somma", round(tot * 100, 1), "| 5 giorni migliori", round(o[:5].sum() * 100, 1), "5 peggiori", round(o[-5:].sum() * 100, 1), "| 10 migliori", round(o[:10].sum() * 100, 1), "10 peggiori", round(o[-10:].sum() * 100, 1), "| 3 mesi migliori", round(m[:3].sum() * 100, 1), [f"{a}-{b}:{c * 100:.1f}" for (a, b), c in m[:3].items()], "3 peggiori", round(m[-3:].sum() * 100, 1), [f"{a}-{b}:{c * 100:.1f}" for (a, b), c in m[-3:].items()], "| senza i 10 migliori e i 10 peggiori", round((tot - o[:10].sum() - o[-10:].sum()) * 100, 1))
        c = (1 + v).cumprod(); dd = c / c.cummax() - 1; fondo = dd.idxmin(); da = c[:fondo].idxmax(); dopo = c[fondo:][c[fondo:] >= c[da]]; print("   discesa", round(dd.min() * 100, 1), da.date(), fondo.date(), "recuperata", dopo.index[0].date() if len(dopo) else "no", "| giorni in discesa piu' lunghi", int((c < c.cummax()).astype(int).groupby((c >= c.cummax()).cumsum()).sum().max()), "| Sortino", round(float(v.mean() / np.sqrt((np.minimum(v, 0) ** 2).mean()) * np.sqrt(260)), 2))
    print("per coppia, punti (2016-24 | 2021-24)", {c: (round(P[c].sum() * 100, 1), round(P[c]["2021":].sum() * 100, 1)) for c in P}); print("senza una coppia, 2021-24:", {c: round((P["2021":].sum().sum() - P[c]["2021":].sum()) * 100, 1) for c in P})
    print("senza un anno, 2021-24 per anno composto:", k.anni(z).round(1).to_dict())
    Q = x["quote"]; eur = sum(Q[c] * (1 if c[:3] == "EUR" else 0) for c in Q); usd = sum(Q[c] * (-1 if c[3:] == "USD" else 1 if c[:3] == "USD" else 0) for c in Q); E = k.prezzi("EURUSD").chiude.reindex(s.index).ffill()
    for nome, v in (("dollaro", usd), ("euro", eur)): print("posizione in", nome, "media per anno", v.groupby(v.index.year).mean().round(2).to_dict(), "| giorni comprato su 100", (v > .05).groupby(v.index.year).mean().mul(100).round(0).to_dict())
    lato = np.sign(usd); L = {"dollaro comprato": s[lato > 0], "dollaro venduto": s[lato < 0]}; print({a: (len(v), round(v.sum() * 100, 1), "21-24", len(v["2021":]), round(v["2021":].sum() * 100, 1)) for a, v in L.items()})
    tr = E.pct_change(120).shift(1); cl = pd.Series(np.where(tr > .03, "euro su", np.where(tr < -.03, "euro giu'", "laterale")), index=s.index); print("clima (euro-dollaro negli ultimi 120 giorni, 3%)", {a: (int((cl == a).sum()), round(s[cl == a].sum() * 100, 1), "21-24", round(z[cl[z.index] == a].sum() * 100, 1)) for a in ("euro su", "laterale", "euro giu'")})
    y = E.pct_change().fillna(0); 
    for nome, v in (("2016-24", s), ("2021-24", z)): b = np.polyfit(y[v.index], v, 1); print(nome, "legame con euro-dollaro", round(float(np.corrcoef(y[v.index], v)[0, 1]), 2), "pendenza", round(b[0], 2), "guadagno tolto quello", round(b[1] * 26000, 1), "l'anno")
    print("leva media per anno", Q.abs().sum(axis=1).groupby(Q.index.year).mean().round(2).to_dict())


def confronti():
    p = base(); g = k.calendario(); w = k.voluto(p); s = k.conto(w); print("ricetta 1                     ", k.riga(s)); x = k.conto(w, dettaglio=True); Q = x["quote"]
    f = pd.DataFrame(np.tile(Q["2016":"2020"].mean().to_numpy(), (len(g), 1)), index=g, columns=Q.columns); print("fissa: media delle quote 2016-20", k.riga(k.conto(f)))
    f = pd.DataFrame(np.tile(Q["2021":"2024"].mean().to_numpy(), (len(g), 1)), index=g, columns=Q.columns); print("fissa: media delle quote 2021-24 (col senno di poi)", k.riga(k.conto(f)))
    for a, v in (("sempre comprata di euro e valute contro dollaro", 1), ("sempre venduta", -1)):
        f = pd.DataFrame({c: v * k.COPPIE[c][0] * .16 * .8 / k.oscillazione(c) * .01 for c in k.NOMI}); print(a, k.riga(k.conto(f)))
    def tend(n, segno=True):
        o = {}
        for c in k.NOMI: d = k.prezzi(c); q = d.p805.fillna(d.dopo); r = q.pct_change(n).shift(1).reindex(g, method="ffill"); z = np.sign(r) if segno else (r / (k.oscillazione(c) * np.sqrt(n))).clip(-2.5, 2.5); o[c] = z
        return pd.DataFrame(o)
    T = {}
    for n in (21, 63, 126, 252): T[n] = tend(n); f = pd.DataFrame({c: .16 * .8 * T[n][c] / k.oscillazione(c) * .01 for c in k.NOMI}); z = k.conto(f); print(f"tendenza a {n} giorni, stesse coppie", k.riga(z), "| legame con la ricetta", round(float(np.corrcoef(z, s)[0, 1]), 2), flush=True)
    f = sum(T.values()) / 4; f = pd.DataFrame({c: .16 * f[c] / k.oscillazione(c) * .01 for c in k.NOMI}); z = k.conto(f); print("media delle quattro tendenze     ", k.riga(z), "| legame", round(float(np.corrcoef(z, s)[0, 1]), 2))
    X = np.column_stack([np.ones(len(z)), z, k.prezzi("EURUSD").chiude.reindex(g).ffill().pct_change().fillna(0)])
    for nome, q in (("2016-24", slice(None)), ("2021-24", np.asarray(g.year >= 2021))): b, *_ = np.linalg.lstsq(X[q], s.to_numpy()[q], rcond=None); e = s.to_numpy()[q] - X[q] @ b; print(nome, "guadagno non spiegato da tendenza ed euro-dollaro", round(b[0] * 26000, 1), "l'anno, t", round(float(b[0] / (e.std() / np.sqrt(len(e)))), 2))


def lotti():
    """Conto da 10.000 dollari: ordini in multipli di 1.000 unita' della prima valuta (il piu' piccolo di molti intermediari) o di 1 unita'."""
    w = k.voluto(base()); x = k.conto(w, dettaglio=True); o = x["ordini"]; a = o.cambio.abs() * 1e4; print("ordini", len(o), "giorni con ordini", o.giorno.nunique(), "| grandezza in dollari con 10.000: 5, 25, 50, 75, 95 su 100", np.percentile(a, [5, 25, 50, 75, 95]).round(0), "| sotto 1.000", round(float((a < 1000).mean() * 100)), "su 100 | per giorno al massimo", o.groupby("giorno").size().max())
    print("senza arrotondare", k.riga(k.conto(w)))
    for cap in (10000, 5000, 3000): print("lotti da 1.000, conto", cap, k.riga(con_lotti(w, 1000 / cap)))


def con_lotti(w, lotto):
    """Come conto(), ma la posizione in unita' e' un multiplo del lotto (il conto vale 1 all'inizio; i prezzi portano le unita' in dollari)."""
    g = w.index; co = list(w.columns); un = pd.Series(0.0, co); K = 1.0; out = []; P = {c: k.prezzi(c).reindex(g) for c in {*co, "USDJPY"}}; A = {c: (P[c].p805.to_numpy(), P[c].chiude.ffill().bfill().to_numpy()) for c in P}; rif = {c: A[c][1][0] for c in co}; W = w.to_numpy(); S = {c: k.differenza(c) for c in co}; N = {(c, l): k.notte(c, l) for c in co for l in (1, -1)}
    def us(v, i, j): return 1.0 if v == "USD" else (A[v + "USD"][j][i] if v + "USD" in A else 1 / A["USD" + v][j][i])
    for i in range(len(g)):
        K0 = K; ok = all(np.isfinite(A[c][0][i]) for c in P); t = np.abs(W[i]).sum(); v = W[i] * min(1, 4.995 / t) if t else W[i]
        if ok:
            b = {c: A[c][0][i] * us(c[3:], i, 0) for c in co}; K += sum(un[c] * (A[c][0][i] - rif[c]) * us(c[3:], i, 0) for c in co); eq = K
            for j, c in enumerate(co):
                if abs(v[j] - un[c] * b[c] / eq) > .05 or v[j] * un[c] < 0:
                    m = round(v[j] * eq / b[c] / lotto) * lotto; d = m - un[c]; K -= abs(d) * b[c] * ((S[c][i] if d > 0 else 0) + .00002); un[c] = m
                rif[c] = A[c][0][i]
        for c in co:
            h = A[c][1][i]; u = us(c[3:], i, 1); K += un[c] * (h - rif[c]) * u + abs(un[c]) * h * u * (N[c, 1][i] if un[c] > 0 else N[c, -1][i]); rif[c] = h
        out.append(K / K0 - 1)
    return pd.Series(out, index=g)


if __name__ == "__main__":
    for n in sys.argv[1:]: print("==", n); globals()[n]()
