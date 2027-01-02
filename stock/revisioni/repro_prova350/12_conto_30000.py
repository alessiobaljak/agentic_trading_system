"""V0 e originale con 30.000 $ (deposito chiesto per le aste), stessi titoli: pesano meno gli arrotondamenti."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import pandas as pd, base as b
t = b.titoli(); n = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(n); m, _ = b.somma_v0(n)
for nome, a in (("V0", m), ("originale", pd.Series(1.0, index=n))):
    for e in (0, 1e-4):
        x, s = b.rifai(t, a, c, e, conto=30000.0); print(nome, f"+{1e4*e:g} pb", round(100*b.annuo(x), 2), "discesa", round(100*b.discesa(x), 1), "t", round(b.t_robusto(x-c), 2), "lordo massimo", round(s.val.max()/3e4, 3), "tagliate", int(s.tagliata.sum()), "debito", round(s.debito.sum()), [round(z, 1) for z in b.anni(x-c).values()])
