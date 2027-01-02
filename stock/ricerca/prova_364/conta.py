"""Prova 364, passo 2: solo conteggi e controlli dei dati, conto fisso a 10.000 $ (nessun rendimento della strategia)."""
import glob, sys
import numpy as np, pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/prova_364")
import motore as M

D = M.Dati()
T = {}
for nome, z, facili in (("A", 0.05, False), ("B", 0.03, False), ("A facili", 0.05, True)):
    r = M.simula(D, z, facili=facili, fisso=True)
    f = r["fatti"]
    T[nome] = f
    per = f.groupby(f.entrata.dt.year).size().to_dict()
    print(f"{nome}: ordini {r['ordini']}, operazioni {len(f)}, per anno {per}")
    print(f"  facili oggi {f.facile.mean():.2f}; sedute {f.sedute.mean():.1f}; 201 {int(f.sec201.sum())}; apertura sopra {int(f.apertura_sopra.sum())}; "
          f"prezzo>1000 {int((f.prezzo_grezzo > 1000).sum())}; motivi {f.motivo.value_counts().to_dict()}; avvisi {r['avvisi'][:3]}")
    f.to_parquet(M.OUT / f"tmp/casi_{nome.replace(' ', '_')}.parquet", index=False)

c = pd.concat([pd.read_parquet(x) for x in glob.glob(str(M.OUT / "confronto_*.parquet"))])
print(f"p176d contro Alpaca: {len(c)} giorni di {c.simbolo.nunique()} serie; massimo/chiusura diverso oltre 0,5%: {(c.dh > .005).sum()}, minimo: {(c.dl > .005).sum()}; max diff {c.dh.max():.3f} {c.dl.max():.3f}")

# barre senza massimo nei giorni di un ordine, e salti sospetti nelle tenute
nan = sum(1 for k, v in D.segnali.items() for _, _, ch in v if (k + 1) in D.serie[ch]["righe"] and not D.serie[ch]["righe"][k + 1][4] > 0)
senza = sum(1 for k, v in D.segnali.items() for _, _, ch in v if k + 1 < len(D.cal) and (k + 1) not in D.serie[ch]["righe"])
pos = {d: k for k, d in enumerate(D.cal)}
salti = []
for x in T["A"].itertuples():
    s = D.serie[(x.anno, x.col)]["righe"]
    for k in range(x.ks + 1, pos[x.uscita] + 1):
        if k in s and k - 1 in s:
            a, g = s[k][1] / s[k - 1][1], s[k][2] / s[k - 1][2]
            if a > 1.6 or a < 0.6 or abs(np.log(a / g)) > 0.1:
                salti.append((x.simbolo, str(D.cal[k].date()), round(float(a), 2), round(float(g), 2)))
print(f"segnali senza barra il giorno dopo {senza}; senza massimo {nan}; salti nelle tenute {len(salti)}")
(M.OUT / "tmp/salti.txt").write_text("\n".join(map(str, salti)))

gia = {"NBEV", "PGEN", "NXH", "CRC", "CPRX", "MGI", "PCG", "CLVS", "SSI", "RAD", "AGIG", "AMTD"}
f = T["A"][~T["A"].simbolo.isin(gia)].sample(10, random_state=364).sort_values("segnale")
righe = []
for x in f.itertuples():
    s = D.serie[(x.anno, x.col)]["righe"]
    e = pos[x.entrata]
    chius = [round(float(s[k][2]), 2) for k in range(x.ks - 5, x.ks + 1) if k in s]
    o, ca, cr, crsi, hr, lr, _ = s[e]
    righe.append(f"{x.simbolo} {x.segnale.date()} chiusure grezze {chius} crsi {s[x.ks][3]:.0f} limite {x.limite_grezzo} -> giorno dopo o {o*cr/ca:.2f} h {hr*cr:.2f} "
                 f"l {lr*cr:.2f} c {cr:.2f}; ricompra {x.uscita.date()} a {x.prezzo_uscita*cr/ca:.2f}")
(M.OUT / "tmp/dieci.txt").write_text("\n".join(righe))
