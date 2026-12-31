"""4. Raggruppamenti, dividendi e uscite dalla borsa dentro la tenuta: il guadagno rifatto dai prezzi veri e dall'elenco dei frazionamenti, contro quello dei prezzi corretti."""
import json, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import numpy as np, pandas as pd
import motore as M

e, B, A, f, S = M.prepara()
sp = json.loads((M.D / "splits_tutti.json").read_text())
fr = {}
for t in ("forward_splits", "reverse_splits"):
    for x in sp.get(t, []):
        fr.setdefault(x["symbol"], {})[pd.Timestamp(x["ex_date"])] = x["old_rate"] / x["new_rate"]
op = json.loads((M.D / "operazioni_societarie.json").read_text())
cambi = {}
for x in op.get("name_changes", []):
    cambi.setdefault(x["old_symbol"], set()).add(x["new_symbol"])
r, info, ops = M.conto(f, S); aperte = set(ops.cik)
R, sal = [], []
for x in f.itertuples():
    s = S[x.cik]; i = x.i; fine = min(i + 251, s["ultimo"], M.N - 1)
    simboli = {x.sim} | cambi.get(x.sim, set())
    eventi = {g: k for z in simboli for g, k in fr.get(z, {}).items() if M.K[i] < g <= M.K[fine]}
    c, fa = s["c"], s["f"]
    corr = c * fa
    # rendimento coi soli frazionamenti dell'elenco
    mol = 1.0
    for g, k in eventi.items():
        mol *= 1 / k
    p0 = s["ap"][i]
    grezzo = c[fine] * mol / p0 - 1
    corretto = corr[fine] / (p0 * fa[i]) - 1
    R.append(dict(sim=x.sim, cik=x.cik, entrata=M.K[i].date(), fine=M.K[fine].date(), aperta=x.cik in aperte, frazionamenti=[(str(g.date()), round(1 / k, 4)) for g, k in eventi.items()], c0=round(p0, 3), c1=round(c[fine], 4), dai_veri=round(grezzo, 3),
                  dai_corretti=round(corretto, 3), diff=round(corretto - grezzo, 3), uscito=s["ultimo"] < i + 251 and s["ultimo"] < M.N - 1))
    # salti della correzione non spiegati dall'elenco
    j = np.log(fa[i + 1: fine + 1] / fa[i: fine])
    for k in np.where(np.abs(j) > 0.02)[0]:
        g = M.K[i + 1 + k]
        sal.append((x.sim, x.cik in aperte, str(g.date()), round(float(np.exp(-j[k])), 4), "nell'elenco" if any(abs((g - h).days) <= 5 for h in eventi) else "NON nell'elenco", round(c[i + k], 3), round(c[i + 1 + k], 3)))
R = pd.DataFrame(R)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
print("eventi con raggruppamenti nella tenuta:", int((R.frazionamenti.str.len() > 0).sum()), "| fra le operazioni aperte", int(((R.frazionamenti.str.len() > 0) & R.aperta).sum()))
print(R[R.frazionamenti.str.len() > 0].drop(columns=["cik"]).to_string())
print("differenza oltre 2 punti fra prezzi veri con l'elenco e prezzi corretti:"); print(R[R["diff"].abs() > .02].drop(columns=["cik"]).to_string())
print("salti della correzione oltre il 2%:"); [print("  ", z) for z in sal]
print("usciti dalla borsa dentro la tenuta:"); print(R[R.uscito].drop(columns=["cik"]).to_string())
for x in R[R.uscito].itertuples():
    b = B[x.cik]; k = b.index.searchsorted(pd.Timestamp(x.fine))
    print(x.sim, "ultime barre:", [(str(g.date()), round(v.c_raw, 3), int(v.v_raw)) for g, v in b.iloc[max(0, k - 5): k + 4].iterrows()])
# mosse di un giorno grandi dentro le operazioni aperte: prezzo vero, prezzo corretto, volume
print("mosse di un giorno oltre +60% o sotto -45% nelle operazioni aperte:")
for x in ops.itertuples():
    s = S[x.cik]; z = s["c"] * s["f"]; m = z[x.i: x.x + 1] / np.r_[s["ap"][x.i] * s["f"][x.i], z[x.i: x.x]] - 1
    for k in np.where((m > .6) | (m < -.45))[0]:
        d = x.i + k; b = B[x.cik]
        print("  ", x.sim, M.K[d].date(), f"{m[k]:+.0%}", "vero", round(s["c"][d - 1], 3), "->", round(s["c"][d], 3), "volume", int(b.v_raw.get(M.K[d], 0)), "vigilia", int(b.v_raw.get(M.K[d - 1], 0)))
