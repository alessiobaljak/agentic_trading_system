"""Prova 183: presa di profitto di notte con un ordine limite gia' sul mercato (REGOLE.md, AMBIGUITA.md). Uso: python3 -m stock.ricerca.prova_183.prova [chiuso]
Posizioni, barre ed esclusioni della 182 (importate, non cambiate). Il 2025-2026 si apre solo se il 2018-2024 passa."""
import datetime as dt, re, subprocess, sys, time, warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_vero import riga
from stock.ricerca.prova_176.conto_finale import TAV, prudente
from stock.ricerca.prova_182 import scarica as Sc
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.vault import PeriodoChiuso, aperta, controlla_serie
from stock.ricerca.prova_182 import prova as B
RIS = Path(__file__).with_name("risultati"); SOGLIE = (3, 2, 4); VOCI = ["annuo", "discesa", "peggiore", "giorni", "mesi", "sharpe", "t", "anni_neg"]


def finestra(f, P):
    """Tiene le barre fino alle 9:00 della seduta dopo."""
    R = []
    for p, dopo in zip(P, f.dopo):
        if p is None: R.append(None); continue
        k = int(np.searchsorted(p[0], np.datetime64(dopo + pd.Timedelta(hours=9)))); R.append(tuple(x[:k] for x in p))
    return R


def eseguiti(f, W, s):
    """(indice, ora della barra) degli ordini limite eseguiti alla soglia s."""
    R = []
    for i, (lato, ch0) in enumerate(zip(f.lato.values, f.ch0.values)):
        if W[i] is None: continue
        t, c, h, l, v = W[i]
        if lato > 0: lim = np.ceil(round(ch0 * (1 + s) * 100, 6)) / 100; hit = (h >= lim * 1.0005) & (v >= 100)
        else: lim = np.floor(round(ch0 * (1 - s) * 100, 6)) / 100; hit = (l <= lim * .9995) & (v >= 100)
        hit[:1] = False
        if hit.any(): R.append((i, t[int(hit.argmax())]))
    return R


def caso(f, W, C, veri, giri=200, seme=183):
    pos, ore = {}, {}
    for i, g in enumerate(f.g):
        if W[i] is not None and len(W[i][0]) > 1: pos.setdefault(g, []).append(i)
    for i, t in veri: ore.setdefault(f.g.iat[i], []).append(t)
    rng = np.random.default_rng(seme); K = []; mancate = 0
    for _ in range(giri):
        idx, mosse = [], []
        for g, T in ore.items():
            usate = set()
            for t in sorted(T):
                c = [i for i in pos[g] if i not in usate and (W[i][0][1:] == t).any()]
                if not c:
                    d = [(W[i][0][1:][W[i][0][1:] > t].min(), i) for i in pos[g] if i not in usate and (W[i][0][1:] > t).any()]; c = [i for u, i in d if u == min(u for u, _ in d)] if d else []
                if not c: mancate += 1; continue
                i = c[rng.integers(len(c))]; usate.add(i); idx.append(i); mosse.append(W[i][1][max(1, int(np.searchsorted(W[i][0], t)))] / f.ch0.iat[i] - 1)
        K.append(riga(C.serie(idx, mosse)))
    return pd.DataFrame(K)[VOCI], mancate


def calcola(f, cal, P):
    f = f.assign(giorni=f.giorni.fillna(1.0)); C = B.Conto(f, cal); W = finestra(f, P); base = C.serie(); S = {"senza presa": base}; M = []; veri3 = None
    for s in SOGLIE:
        nome = f"presa {s}%"; H = eseguiti(f, W, s / 100); idx = [i for i, _ in H]; lato = f.lato.values[idx]; x = C.serie(idx, lato * s / 100); S[nome] = x
        a = np.full(len(H), s / 100); w = lato * C.y[idx]; q = f.q.values[idx] * f.ch.values[idx]
        M.append(dict(versione=nome, uscite=len(H), per_cento_posizioni=100 * len(H) / len(f), uscite_per_notte=len(H) / len(cal), comprati=int((lato > 0).sum()), mossa_uscita=100 * s / 100, mossa_apertura=100 * w.mean(), rinunciato=100 * (w - a).mean(), meglio_uscire=100 * (a > w).mean(), effetto_annuo=100 * (x - base).mean() * 252, rinunciato_dollari_anno=(q * (w - a)).sum() / len(cal) * 252))
        if s == 3: veri3 = H
    return C, W, S, pd.DataFrame(M).set_index("versione"), veri3


# ---- 2025-2026: solo dopo vault.segna_apertura(183, ...). Scritto prima dell'apertura, mai eseguito fino ad allora. ----
D3 = Q.DATI / "p183"; CORTE_C = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}


def chiedi_tutto(percorso, par, chiave):
    """Tutte le pagine; toglie i simboli che Alpaca rifiuta."""
    S = par["symbols"].split(","); R, tok = [], None
    while S:
        p = {**par, "symbols": ",".join(S), **({"page_token": tok} if tok else {})}
        try: j = chiedi(percorso, p)
        except RuntimeError as e:
            m = re.search(r"invalid symbol: ([^\"}]+)", str(e))
            if not m or m.group(1) not in S: raise
            S.remove(m.group(1)); R, tok = [], None; continue
        R.append(j.get(chiave) or {}); tok = j.get("next_page_token")
        if not tok: break
    return R


def posizioni_chiuso():
    G = pd.read_parquet(TAV["chiuso"]); ch0 = G[["g", "sim", "ch"]].rename(columns={"ch": "ch0"}); Z = prudente(G); fetta = 1e4 / 2 / 25
    z = Z[Z.P1 * 1.01 <= fetta]; f = Q.posizioni(z, z.V2, 25).merge(ch0, on=["g", "sim"], how="left"); f["q"] = np.floor(fetta / (f.P1 * 1.01)); f["s"] = f.sim.str.split("~").str[0]
    cal = pd.DatetimeIndex(np.sort(Z.g.unique())); f["dopo"] = f.g.map(pd.Series(list(cal[1:]) + [cal[-1] + pd.offsets.BDay(1)], index=cal)); return f, cal


def barre_c(fonte, g, dopo, S, oggi):
    dest = D3 / (fonte + "2" if oggi else fonte) / f"{g:%F}.parquet"
    if dest.exists(): return
    ny = lambda x: pd.Timestamp(x, tz="America/New_York").isoformat(); a = ny(f"{g:%F}T20:00:00" if fonte == "boats" else f"{g:%F}T{'12:55' if f'{g:%F}' in Sc.CORTE else '15:55'}:00")
    par = dict(symbols=",".join(sorted(set(S))), timeframe="5Min", start=a, end=ny(f"{dopo:%F}T09:20:00"), limit=10000, adjustment="raw", feed=fonte, **({} if oggi else {"asof": f"{g:%F}"}))
    R = [(s, x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]) for j in chiedi_tutto("v2/stocks/bars", par, "bars") for s, L in j.items() for x in L]
    d = pd.DataFrame(R, columns=["s", "t", "o", "h", "l", "c", "v"]); d["t"] = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None); d.to_parquet(dest)


def scarica_chiuso(f):
    for k in ("sip", "boats", "sip2", "boats2"): (D3 / k).mkdir(parents=True, exist_ok=True)
    notti = [(g, x) for g, x in f.groupby("g")]; t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda n: [barre_c(k, n[0], n[1].dopo.iloc[0], list(n[1].s), False) for k in ("sip", "boats")], notti)); print("barre", round(time.time() - t0), flush=True)
        def secondo(n):
            g, x = n; S = Sc.falliti(g, x, pd.read_parquet(D3 / "sip" / f"{g:%F}.parquet"))
            if S: [barre_c(k, g, x.dopo.iloc[0], S, True) for k in ("sip", "boats")]
        list(ex.map(secondo, notti)); print("ripasso", round(time.time() - t0), flush=True)


def stacchi_chiuso(f, fine):
    """Azioni societarie di Alpaca piu' salti oltre 0,5% fra chiusure giornaliere aggiustate e non aggiustate (chieste qui)."""
    S = sorted(set(f.s)); E, C = {}, {"all": {}, "raw": {}}
    for k in range(0, len(S), 50):
        gruppo = ",".join(S[k:k + 50])
        for j in chiedi_tutto("v1/corporate-actions", dict(symbols=gruppo, types="cash_dividend,stock_dividend,forward_split,reverse_split,unit_split,spin_off", start="2024-12-31", end=f"{fine:%F}", limit=1000), "corporate_actions"):
            for L in j.values():
                for x in L:
                    for campo in ("symbol", "old_symbol", "new_symbol", "source_symbol"):
                        if x.get(campo) and x.get("ex_date"): E.setdefault(x[campo], set()).add(pd.Timestamp(x["ex_date"]))
        for a in C:
            for j in chiedi_tutto("v2/stocks/bars", dict(symbols=gruppo, timeframe="1Day", start="2024-12-01", end=f"{fine:%F}", limit=10000, adjustment=a, feed="sip"), "bars"):
                for s, L in j.items(): C[a].setdefault(s, {}).update({x["t"][:10]: x["c"] for x in L})
    for s in C["all"]:
        k = (pd.Series(C["all"][s]) / pd.Series(C["raw"].get(s, {}), dtype=float)).dropna().sort_index(); E.setdefault(s, set()).update(pd.Timestamp(x) for x in k[(k / k.shift(1) - 1).abs() > 5e-3].index)
    return E


def chiuso():
    if not aperta(183): raise PeriodoChiuso("183 non aperta: serve vault.segna_apertura(183, ...)")
    fatto = RIS / "chiuso_versioni.csv"
    if fatto.exists(): raise PeriodoChiuso("il 2025-2026 della 183 è già stato calcolato")
    Sc.CORTE.update(CORTE_C); f, cal = posizioni_chiuso(); f = f.reset_index(drop=True); scarica_chiuso(f)
    E = stacchi_chiuso(f, min(cal[-1] + pd.offsets.BDay(1), pd.Timestamp.now().normalize() - pd.Timedelta(days=1))); B.D = D3
    P, escl, _, _, _ = B.notti(f, E, {}); C, W, S, M, _ = calcola(f, cal, P); S = {k: S[k] for k in ("senza presa", "presa 3%")}
    for v in S.values(): controlla_serie(v, prova=183)
    R = pd.DataFrame({k: riga(v) for k, v in S.items()}).T[VOCI]; b, p = R.loc["senza presa"], R.loc["presa 3%"]
    L = {"giorni buoni salgono": bool(p.giorni > b.giorni), "guadagno non più basso di oltre 1": bool(p.annuo - b.annuo >= -1), "discesa non peggiore": bool(p.discesa >= b.discesa - 1e-9)}; L["PASSA"] = all(L.values())
    R.to_csv(fatto); M.loc[["presa 3%"]].to_csv(RIS / "chiuso_uscite.csv"); pd.Series(L).to_csv(RIS / "chiuso_lettura.csv"); pd.DataFrame(S).to_csv(RIS / "chiuso_serie.csv.gz")
    A = pd.DataFrame([{"versione": n, "anno": a, "rendimento": r, "discesa": d, "giorni": 100 * (x[x.index.year == a] > 0).mean()} for n, x in S.items() for a, (r, d) in B.anni(x).items()]); A.to_csv(RIS / "chiuso_per_anno.csv", index=False)
    ora = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"); commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    pd.DataFrame([{"ora_utc": ora, "prova": 183, "versione": n, "periodo": "2025-2026", "n_versioni": 9, "commit": commit, "seme": 183, "giorni_di_borsa": len(cal), **R.loc[n].to_dict(), **(M.loc[n].to_dict() if n in M.index else {}), "esito": ("passa" if L["PASSA"] else "non passa") if n == "presa 3%" else "riferimento"} for n in S]).reindex(columns=pd.read_csv(RIS / "varianti.csv", nrows=0).columns).to_csv(RIS / "varianti.csv", mode="a", header=False, index=False)
    print(ora, "escluse", int((escl != "").sum())); print(R.round(2).to_string()); print(M.loc[["presa 3%"]].round(3).T.to_string()); print(L); print(A.round(1).to_string(index=False))


if __name__ == "__main__" and sys.argv[1:] == ["chiuso"]: warnings.filterwarnings("ignore", category=DeprecationWarning); chiuso()
elif __name__ == "__main__":
    warnings.filterwarnings("ignore", category=DeprecationWarning); pd.set_option("display.width", 250, "display.max_columns", 40); RIS.mkdir(exist_ok=True)
    Z, f, cal = B.posizioni(); f = f.reset_index(drop=True); E, Mx, _, _ = B.stacchi(f); P, escl, _, _, _ = B.notti(f, E, Mx); assert cal.max() <= B.ULTIMO
    C, W, S, M, veri = calcola(f, cal, P)
    spy = pd.read_parquet(Q.DATI / "p172_sviluppo.parquet", columns=["g", "spy_cc"]).drop_duplicates("g").set_index("g").spy_cc.reindex(cal).dropna()
    R = pd.DataFrame({k: riga(v) for k, v in {**S, "SPY tenuto": spy}.items()}).T[VOCI]; A = pd.DataFrame([{"versione": n, "anno": a, "rendimento": r, "discesa": d, "giorni": 100 * (x[x.index.year == a] > 0).mean()} for n, x in S.items() for a, (r, d) in B.anni(x).items()])
    R.to_csv(RIS / "versioni.csv"); M.to_csv(RIS / "uscite.csv"); A.to_csv(RIS / "per_anno.csv", index=False); pd.DataFrame(S).to_csv(RIS / "serie.csv.gz")
    b, p = R.loc["senza presa"], R.loc["presa 3%"]
    L = {"giorni buoni +2 punti": bool(p.giorni - b.giorni >= 2), "giorni buoni sopra 60": bool(p.giorni > 60), "mesi buoni non più bassi": bool(p.mesi >= b.mesi - 1e-9), "discesa non peggiore": bool(p.discesa >= b.discesa - 1e-9), "guadagno non più basso di oltre 1": bool(p.annuo - b.annuo >= -1),
         "2% e 4%: giorni più alti": bool(all(R.loc[f"presa {s}%"].giorni > b.giorni for s in (2, 4))), "2% e 4%: guadagno non oltre -3": bool(all(R.loc[f"presa {s}%"].annuo - b.annuo >= -3 for s in (2, 4)))}
    L["PASSA"] = all(L.values()); pd.Series(L).to_csv(RIS / "lettura.csv")
    K, mancate = caso(f, W, C, veri); K.to_csv(RIS / "controllo_caso.csv", index=False)
    T = pd.DataFrame({"vero 3%": p[["annuo", "discesa", "peggiore", "giorni", "mesi"]], "caso mediana": K.median(), "caso 5%": K.quantile(.05), "caso 95%": K.quantile(.95), "quota casi sotto il vero %": pd.Series({v: 100 * (K[v] < p[v]).mean() for v in K})}).dropna(); T.to_csv(RIS / "controllo_caso_riassunto.csv")
    ora = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"); commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    reg = pd.DataFrame([{"ora_utc": ora, "prova": 183, "versione": n, "periodo": "2018-2024", "n_versioni": 9, "commit": commit, "seme": 183, "giorni_di_borsa": len(cal), **R.loc[n].to_dict(), **(M.loc[n].to_dict() if n in M.index else {}), "esito": ("passa" if L["PASSA"] else "non passa") if n == "presa 3%" else ("riferimento" if n == "senza presa" else "accanto")} for n in S])
    reg.to_csv(RIS / "varianti.csv", mode="a", header=not (RIS / "varianti.csv").exists(), index=False)
    print(ora, "escluse", int((escl != "").sum())); print(R.round(2).to_string()); print(M.round(3).to_string()); print(L); print("mancate nel caso", mancate); print(T.round(2).to_string()); print(A.pivot(index="anno", columns="versione", values=["rendimento", "discesa", "giorni"]).T.round(1).to_string())
