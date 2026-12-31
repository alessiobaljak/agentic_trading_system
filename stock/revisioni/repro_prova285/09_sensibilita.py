"""E, 5, 7. Sensibilità, costo del prestito di pareggio, lotti da 100, posti persi a caso, le due società tolte dal ricercatore. Motore del revisore."""
import re, sys
from pathlib import Path
QUI = "/home/user/agentic_trading_system/stock/revisioni/repro_prova285"
sys.path.insert(0, QUI)
import numpy as np, pandas as pd
import motore as M

e, B, A, f, S = M.prepara(); y = M.sintesi(M.SPY_R)


def riga(nome, r, info=None):
    a = M.sintesi(r)
    print(f"{nome:60s} {a['annuo']*100:6.2f} {a['discesa']*100:7.2f} {a['sharpe']:.2f} più {'sì' if a['annuo'] > y['annuo'] else 'NO'} discesa {'sì' if a['discesa'] >= y['discesa'] else 'NO'}" + (f" aperte {info['aperte']} forzate {info['forzate']}" if info else ""))
    return a


parte = set(sys.argv[1:]) or {"griglia", "prestito", "caso", "società"}
if "griglia" in parte:
    for p in (.03, .20):
        print("--- prestito", p)
        k = dict(prestito=p)
        riga("com'è", *M.conto(f, S, **k)[:2])
        for n, kw in [(f"tenuta {t}", dict(tenuta=t)) for t in (202, 227, 277, 302)] + [(f"peso {w:.1%}", dict(peso=w)) for w in (.024, .027, .033, .036)] + [(f"tetto {z:.0%}", dict(tetto=z)) for z in (.32, .36, .44, .48)]:
            riga(n, *M.conto(f, S, **k, **kw)[:2])
        for pr in (4.0, 4.5, 5.5, 6.0):
            g = M.passano(e, B, prezzo=pr); T = {c: S.get(c) or M.scheda(c, B, A) for c in g.cik}
            riga(f"prezzo minimo {pr}", *M.conto(g, T, **k)[:2])
        for do in (8e5, 9e5, 1.1e6, 1.2e6):
            g = M.passano(e, B, dollari=do); T = {c: S.get(c) or M.scheda(c, B, A) for c in g.cik}
            riga(f"scambi minimi {do/1e6:.1f} milioni", *M.conto(g, T, **k)[:2])
        for rit in (1, 2, 5, 10):
            g = f.assign(i=f.i + rit); g = g[g.i < M.N]
            riga(f"entrata {rit} sedute dopo", *M.conto(g, S, **k)[:2])
        for sc in (.0025, .005, .01):
            riga(f"scarto in più {sc:.2%} per scambio sui titoli", *M.conto(f, S, scarto_asta=sc, **k)[:2])
        riga("senza il rientro al 3%", *M.conto(f, S, rientro=False, **k)[:2])
        riga("base 100.000 $ (quote intere senza peso)", *M.conto(f, S, base=1e5, **k)[:2])
if "prestito" in parte:
    # lotti da 100: Alpaca conta il prestito dei titoli difficili a lotti interi di 100 azioni (stock/README.md, riga «Vendere allo scoperto»)
    src = Path(QUI, "motore.py").read_text()
    vecchio = "costo_p += v * ("
    assert src.count(vecchio) == 1
    L = {}; exec(compile(src.replace(vecchio, "costo_p += math.ceil(round(p['az'], 6) / 100) * 100 * S['c'][d - 1] * ("), "motore_lotti", "exec"), L)

    def pareggio(conto):
        a, b = 0.0, 1.5
        for _ in range(18):
            m = (a + b) / 2
            if M.sintesi(conto(f, S, prestito=m)[0])["annuo"] > y["annuo"]: a = m
            else: b = m
        return a
    for p in (.05, .10, .15, .20, .25, .30, .35, .40):
        riga(f"prestito {p:.0%}", *M.conto(f, S, prestito=p)[:2])
    print("la versione fissata rende come lo SPY con un prestito del", round(pareggio(M.conto) * 100, 1), "% l'anno; a lotti interi di 100 azioni", round(pareggio(L["conto"]) * 100, 1), "%")
    for p in (.03, .10, .20, .30):
        riga(f"prestito {p:.0%} contato a lotti interi di 100 azioni", *L["conto"](f, S, prestito=p)[:2])
    r, info, ops = M.conto(f, S)
    az = pd.Series([o.noz / S[o.cik]["ap"][o.i] for o in ops.itertuples()])
    print("azioni per operazione all'entrata: mediana", round(az.median()), "sotto 100:", int((az < 100).sum()), "su", len(az))
    # quota nel tempo: esposizione media dei corti
if "caso" in parte:
    rng = np.random.default_rng(11)
    for q in (.9, .7, .5, .3, .1):
        X = []
        for _ in range(200):
            g = f[rng.random(len(f)) < q]
            a = M.sintesi(M.conto(g, S)[0]); b = M.sintesi(M.conto(g, S, prestito=.20)[0]); X.append((a["annuo"], a["discesa"], b["annuo"], b["discesa"]))
        X = np.array(X)
        print(f"prestabile a caso il {q:.0%} degli eventi, 200 giri: annuo mediano {np.median(X[:,0])*100:.2f} (5%-95% {np.quantile(X[:,0],.05)*100:.1f}-{np.quantile(X[:,0],.95)*100:.1f}), più dello SPY {np.mean(X[:,0]>y['annuo']):.2f}, criterio 1 al 3% {np.mean((X[:,0]>y['annuo'])&(X[:,1]>=y['discesa'])):.2f}, "
              f"ai due prestiti {np.mean((X[:,0]>y['annuo'])&(X[:,1]>=y['discesa'])&(X[:,2]>y['annuo'])&(X[:,3]>=y['discesa'])):.2f} | al 20% mediano {np.median(X[:,2])*100:.2f}, più dello SPY {np.mean(X[:,2]>y['annuo']):.2f}")
if "società" in parte:
    s = pd.read_csv(M.D / "eventi_simboli.csv", keep_default_na=False, na_values=[""])
    pezzi = {p.stem: p for p in sorted((M.D / "barre").glob("*.parquet"))}
    for x in e[e.nome.str.contains("BTHC|BTRS|Kaixin|SBLK|Biotech Acq|BiOptio|Allarity|Star Bulk", case=False, na=False)].itertuples():
        print("  candidata", x.cik, x.nome, x.data.date(), "simbolo scelto", x.sim)
    for nome in ("SBLK", "ATHM", "BVXV"):
        for k, p in pezzi.items():
            t = pd.read_parquet(p)
            if len(t) and (t.sim == nome).any():
                z = t[t.sim == nome]; print("  barre di", nome, "nel file", k, len(z), "dal", z.g.min().date(), "al", z.g.max().date())
