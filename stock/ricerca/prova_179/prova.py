"""Prova 179: lunedì e venerdì fra azioni agitate e calme, di giorno, alle aste (REGOLE.md, AMBIGUITA.md). Uso: python3 -B -m stock.ricerca.prova_179.prova"""
import datetime, glob, math
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import aste, dati_comuni as dc, vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_170.prova import SEC, PRESTITO
from stock.ricerca.prova_176 import insieme as I

QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = QUI.parent / "dati"; INIZIO = pd.Timestamp("2016-04-01"); SSR = -0.07
SEGNALI, ENNE, GIORNI_V = ("V", "M", "U"), (25, 50), ("tutti", "lun", "ven"); EXTRA = (1e-4, 2e-4, 5e-4)


def carica():
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"); spy.index = spy.index.tz_localize(None).normalize(); spy = vault.taglia(spy); K = spy.index
    u = dc.universo_mensile(1500); u["mese"] = pd.to_datetime(u.mese); S = set(u.simbolo)
    d = pd.concat([pd.read_csv(f, usecols=["simbolo", "ora", "Open", "Close"], dtype={"simbolo": str}, keep_default_na=False) for f in sorted(glob.glob(str(DATI / "p167" / "all_*.csv.gz")))])
    d = d[d.simbolo.isin(S)]; d["ora"] = pd.to_datetime(d.ora.astype(str).str[:10]); vault.controlla_serie(d.set_index("ora"), prova=179); d = d.drop_duplicates(["ora", "simbolo"])
    P = {c: d.pivot(index="ora", columns="simbolo", values=c).reindex(K).sort_index(axis=1) for c in ("Open", "Close")}; col = P["Close"].columns; ix = dict(index=K, columns=col)
    G = aste.leggi_grezze(("grezze1500",)).reindex(**ix); A = aste.pannelli(P, ("aste1500", "aste500"), grezze=G)
    ins = pd.DataFrame(False, **ix); me = K.to_period("M").to_timestamp()
    for m, x in u.groupby("mese"): ins.loc[me == m, [s for s in x.simbolo if s in col]] = True
    C = P["Close"]; Gp = G.shift(1); el = ins & (Gp >= 5) & (C.notna().cumsum().shift(1) >= 60) & C.shift(1).notna()
    y = C / C.shift(1) - 1; rs = spy.Close / spy.Close.shift(1) - 1
    Y = y.to_numpy(); x = np.where(np.isnan(Y), np.nan, rs.to_numpy()[:, None]); X = pd.DataFrame(x, **ix)
    R = lambda D: D.rolling(21, min_periods=18).sum(); n = y.rolling(21, min_periods=18).count(); sx, sy = R(X), R(y)
    sxx = R(X * X) - sx * sx / n; syy = R(y * y) - sy * sy / n; sxy = R(X * y) - sx * sy / n
    V = np.sqrt(((syy - sxy ** 2 / sxx) / (n - 1)).clip(lower=0)); M = y.rolling(21, min_periods=18).max()
    d_ = y.sub(rs, axis=0); wd = K.weekday.to_numpy(); solo = lambda g: d_.where(np.repeat((wd == g)[:, None], len(col), 1)).rolling(252, min_periods=40).mean(); U = solo(4) - solo(0)
    sig = {k: v.shift(1).where(el).to_numpy() for k, v in (("V", V), ("M", M), ("U", U))}
    ga = A["ch"] / A["ap"] - 1; gb = A["giorno_barre"]; g = A["giorno"]
    lont = (ga.notna() & (((ga - gb).abs() > .05) | ((A["notte"] - A["notte_barre"]).abs() > .05)))
    gmin = g.where(~lont, np.minimum(g, gb.fillna(g))); gmax = g.where(~lont, np.maximum(g, gb.fillna(g)))
    D = dict(K=K, col=col, wd=wd, sig=sig, el=el.to_numpy(), ssr=(y.shift(1) <= SSR).to_numpy(), g=g.to_numpy(), gmin=gmin.to_numpy(), gmax=gmax.to_numpy(), lont=lont.to_numpy(),
             senza_asta=(A["ap"].isna() | A["ch"].isna()).to_numpy(), ap=A["ap"].to_numpy(), Gp=Gp.to_numpy(), spy=rs, i0=int(K.searchsorted(INIZIO)))
    print("conteggi aste (tutto il pannello)", {k: round(v, 4) for k, v in A["conteggi"].items()}, "| titoli", len(col), "| al giorno", int(el[K >= INIZIO].sum(axis=1).mean()))
    return D


def scegli(D, seg, n, giorni, vietati=None, filtro=None):
    """Per ogni giorno le due scelte: tipo lunedì (0: comprati i bassi) e tipo venerdì (1: comprati gli alti). Tutto noto la sera prima."""
    S = D["sig"][seg]; out = {}
    for i in giorni:
        s = S[i]; idx = np.flatnonzero(~np.isnan(s) if filtro is None else (~np.isnan(s) & filtro[i]))
        if len(idx) < 2 * n + 20: continue
        su = idx[np.argsort(s[idx], kind="stable")]; giu = idx[np.argsort(-s[idx], kind="stable")]; no = D["ssr"][i] if vietati is None else (D["ssr"][i] | vietati)
        r = []
        for lunghi, corti in ((su[:n], giu), (giu[:n], su)):
            ok = ~no[corti]; c = corti[ok][:n]; saltati = int((~ok[: np.flatnonzero(ok)[n - 1] + 1]).sum()); r.append((lunghi, c, saltati))
        out[i] = r
    return out


def giorno_serie(D, i, L, C, n, extra=0.0, peggiore=False):
    """(lungo netto, corto netto, lordo, spese, posizioni scambiate) di un giorno, in frazione del conto (50% per lato)."""
    gl = D["gmin" if peggiore else "g"][i][L]; gc = D["gmax" if peggiore else "g"][i][C]; tl, tc = ~np.isnan(gl), ~np.isnan(gc); gl, gc = np.nan_to_num(gl), np.nan_to_num(gc); w = .5 / n
    cl = tl.sum() * (SEC + 2 * extra) * w; cc = tc.sum() * (SEC + PRESTITO / 360 + 2 * extra) * w
    return gl.sum() * w - cl, -gc.sum() * w - cc, (gl.sum() - gc.sum()) * w, cl + cc, int(tl.sum() + tc.sum())


def serie(D, sel, n, a=0, b=4, **kw):
    T = np.zeros((len(D["K"]), 5))
    for i, r in sel.items():
        g = D["wd"][i]
        if g not in (a, b): continue
        L, C, _ = r[0 if g == a else 1]; T[i] = giorno_serie(D, i, L, C, n, **kw)
    d = pd.DataFrame(T, index=D["K"], columns=["lungo", "corto", "lordo", "spese", "pos"]).iloc[D["i0"]:]; d["netto"] = d.lungo + d.corto
    return d


def annuo(v): return float(np.prod(1 + v) ** (252 / len(v)) - 1)
def discesa(v): e = np.concatenate([[1.0], np.cumprod(1 + v)]); return float((e / np.maximum.accumulate(e) - 1).min())
def t_rob(v):
    sd = v.std(ddof=1)
    if not sd > 0: return 0.0
    n = max(3, int(round(len(v) * E.rapporto_robusto(v, E.RITARDI)))); return float(v.mean() / sd * math.sqrt(n))


def lettura(x, spy):
    """x = parte aggiunta netta (Series su tutti i giorni), spy = rendimenti SPY sugli stessi giorni."""
    r = {}; anni = x.index.year
    for nome, m in (("sviluppo", np.ones(len(x), bool)), ("2018-2024", anni >= 2018)):
        v, s = x.to_numpy()[m], spy.to_numpy()[m]; p = s + v
        r[nome] = dict(P_annuo=annuo(p), SPY_annuo=annuo(s), P_discesa=discesa(p), SPY_discesa=discesa(s), aggiunta_annua=annuo(v), t=t_rob(v),
                       rende=annuo(p) > annuo(s), discesa_ok=abs(discesa(p)) <= abs(discesa(s)) + 1e-9, positiva=annuo(v) > 0, t_ok=t_rob(v) >= 2)
    r["anni_positivi"] = int(sum(np.prod(1 + x.to_numpy()[anni == a]) > 1 for a in range(2017, 2025)))
    r["passa"] = bool(r["anni_positivi"] >= 6 and all(r[k][c] for k in ("sviluppo", "2018-2024") for c in ("rende", "discesa_ok", "positiva", "t_ok")))
    return r


def main():
    RIS.mkdir(exist_ok=True); pd.set_option("display.width", 220, "display.max_columns", 30); D = carica(); K = D["K"]; i0 = D["i0"]
    spy = D["spy"].iloc[i0:]; idx = spy.index; cont = contanti_giornalieri(idx); lv = [i for i in range(i0, len(K)) if D["wd"][i] in (0, 4)]; tutti = range(i0, len(K))
    sel = {(s, n): scegli(D, s, n, tutti) for s in SEGNALI for n in ENNE}
    # 1. le 18 versioni
    X, T = {}, {}
    for (s, n), z in sel.items():
        for gv, (a, b) in zip(GIORNI_V, ((0, 4), (0, -1), (-1, 4))):
            d = serie(D, z, n, a, b); X[f"{s}|{n}|{gv}"] = d.netto; T[f"{s}|{n}|{gv}"] = d
    sh = [E.sharpe(v) for v in X.values()]; R = {}
    for k, v in X.items():
        d = T[k]; es = E.esame(cont + v, spy, contanti=cont, sharpe_versioni=sh, n_versioni=18); L = lettura(v, spy); pos = d.pos.sum()
        R[k] = dict(giorni=int((d.pos > 0).sum()), annuo=annuo(v.to_numpy()), somma_annua=v.mean() * 252, discesa=discesa(v.to_numpy()), sharpe=E.sharpe(v), t=es["in_vigore"]["t_robusto"],
                    prob_scontata=es["esame"]["sconto"]["probabilita"], lordo_pb=1e4 * d.lordo.sum() / pos * (int(k.split("|")[1]) / .5), spese_pb=1e4 * d.spese.sum() / pos * (int(k.split("|")[1]) / .5),
                    rapporto=d.lordo.sum() / d.spese.sum(), **{f"netto_+{1e4*e:g}pb": annuo(serie(D, sel[(k.split('|')[0], int(k.split('|')[1]))], int(k.split('|')[1]), *{'tutti': (0, 4), 'lun': (0, -1), 'ven': (-1, 4)}[k.split('|')[2]], extra=e).netto.to_numpy()) for e in EXTRA},
                    P_annuo=L["sviluppo"]["P_annuo"], P_discesa=L["sviluppo"]["P_discesa"], P_annuo_18=L["2018-2024"]["P_annuo"], anni_pos=L["anni_positivi"], lettura=L["passa"], esame=es["esame"]["passa_esame_e_confronto"])
    R = pd.DataFrame(R).T
    for k in X: vault.controlla_serie(X[k], prova=179)
    R.to_csv(RIS / "versioni.csv"); pd.DataFrame(X).assign(SPY=spy, contanti=cont).to_csv(RIS / "serie.csv")
    ora = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"); f = RIS / "varianti.csv"
    R.reset_index(names="variante").assign(ora_utc=ora, prova=179)[["ora_utc", "prova", "variante", "giorni", "sharpe", "annuo", "t", "prob_scontata", "lettura", "esame"]].to_csv(f, mode="a", header=not f.exists(), index=False)
    print(R[["annuo", "discesa", "sharpe", "t", "prob_scontata", "rapporto", "anni_pos", "lettura"]].to_string(float_format=lambda v: f"{v:.3f}"))
    # 2. la versione fissata
    z = sel[("V", 50)]; base = T["V|50|tutti"]; w = serie(D, z, 50, peggiore=True); es = E.esame(cont + base.netto, spy, contanti=cont, sharpe_versioni=sh, n_versioni=18)
    LB, LW = lettura(base.netto, spy), lettura(w.netto, spy); pd.DataFrame({k: {**{f"{p}|{c}": v for p in ("sviluppo", "2018-2024") for c, v in L[p].items()}, "anni_positivi": L["anni_positivi"], "passa": L["passa"]} for k, L in (("aste", LB), ("prezzo peggiore", LW))}).to_csv(RIS / "lettura.csv")
    A = {}
    for a, m in base.groupby(base.index.year):
        s = spy[m.index]; x = m.netto
        A[a] = dict(aggiunta_composta=np.prod(1 + x) - 1, aggiunta_somma=x.sum(), comprati=m.lungo.sum(), venduti=m.corto.sum(), lordo=m.lordo.sum(), spese=m.spese.sum(), P=np.prod(1 + s + x) - 1, SPY=np.prod(1 + s) - 1, P_discesa=discesa((s + x).to_numpy()), SPY_discesa=discesa(s.to_numpy()), aggiunta_peggiore=np.prod(1 + w.netto[m.index]) - 1)
    pd.DataFrame(A).T.to_csv(RIS / "anno_per_anno.csv"); print((100 * pd.DataFrame(A).T).round(1).to_string())
    print("LETTURA aste", LB); print("LETTURA peggiore", LW); iv = es["in_vigore"]; print("esame", es["esame"]["motivi"], es["esame"]["sconto"], "t", round(iv["t_robusto"], 2), "P(battere SPY)", round(es["confronto_spy"]["probabilita_di_battere_lo_spy"], 3))
    # conteggi sulle posizioni della fissata
    c = dict(posizioni=0, senza_asta_barra=0, senza_prezzo_zero=0, asta_lontana=0, ssr_saltati=0, giorni=0, giorni_con_salto=0)
    for i in lv:
        if i not in z: continue
        L, C_, salt = z[i][0 if D["wd"][i] == 0 else 1]; q = np.r_[L, C_]; nan = np.isnan(D["g"][i][q])
        c["posizioni"] += len(q); c["senza_prezzo_zero"] += int(nan.sum()); c["senza_asta_barra"] += int((D["senza_asta"][i][q] & ~nan).sum()); c["asta_lontana"] += int(D["lont"][i][q].sum()); c["ssr_saltati"] += salt; c["giorni"] += 1; c["giorni_con_salto"] += salt > 0
    print("conteggi fissata", c); pd.Series(c).to_csv(RIS / "conteggi.csv")
    # 3. accanto
    acc = {}
    def metti(nome, x):
        x = x.reindex(idx).fillna(0); acc[nome] = dict(annuo=annuo(x.to_numpy()), somma_annua=x.mean() * 252, discesa=discesa(x.to_numpy()), t=t_rob(x.to_numpy()), P_annuo=annuo((spy + x).to_numpy()), P_discesa=discesa((spy + x).to_numpy()), SPY_annuo=annuo(spy.to_numpy()))
    metti("fissata", base.netto); metti("fissata, prezzo peggiore", w.netto); metti("100% per lato", 2 * base.netto); metti("solo comprati (50%)", base.lungo); metti("solo venduti (50%)", base.corto)
    for e in EXTRA: metti(f"+{1e4*e:g}pb per lato", serie(D, z, 50, extra=e).netto)
    m = idx.year < 2018; v = base.netto[m].to_numpy(); acc["2016-2017"] = dict(annuo=annuo(v), somma_annua=v.mean() * 252, discesa=discesa(v), t=t_rob(v), P_annuo=annuo(spy[m].to_numpy() + v), P_discesa=discesa(spy[m].to_numpy() + v), SPY_annuo=annuo(spy[m].to_numpy()))
    viet = np.isin(D["col"], list(I.vietati())); metti("senza prestito facile (guarda avanti)", serie(D, scegli(D, "V", 50, lv, vietati=viet), 50).netto)
    # 10.000 $ e azioni intere, N = 25
    filtro = D["el"] & (D["Gp"] * 1.01 <= 200); z25 = scegli(D, "V", 25, lv, filtro=filtro); x = pd.Series(0.0, index=K); inv = []
    for i, r in z25.items():
        L, C_, _ = r[0 if D["wd"][i] == 0 else 1]; q = np.r_[L, C_]; lato = np.r_[np.ones(len(L)), -np.ones(len(C_))]; g = D["g"][i][q]; qt = np.floor(200 / (D["Gp"][i][q] * 1.01)); pr = np.where(np.isnan(D["ap"][i][q]), D["Gp"][i][q], D["ap"][i][q]); val = np.where(np.isnan(g), 0, qt * pr)
        x.iloc[i] = (val * (lato * np.nan_to_num(g) - SEC - (lato < 0) * PRESTITO / 360)).sum() / 1e4; inv.append(val.sum() / 1e4)
    metti("10.000 $, azioni intere, N=25", x); print("investito medio con 10.000 $", round(float(np.mean(inv)), 3))
    pd.DataFrame(acc).T.to_csv(RIS / "accanto.csv"); print(pd.DataFrame(acc).T.to_string(float_format=lambda v: f"{v:.4f}"))
    peg = spy[np.isin(idx.weekday, (0, 4))].nsmallest(20); print("20 peggiori lun/ven SPY: SPY somma", round(100 * peg.sum(), 1), "aggiunta somma", round(100 * base.netto[peg.index].sum(), 2), "giorni positivi", int((base.netto[peg.index] > 0).sum()), "di cui lunedì", int((peg.index.weekday == 0).sum()))
    altro = {}
    a = pd.read_csv(QUI.parent / "prova_176" / "risultati" / "serie_completo_sviluppo.csv", index_col=0, parse_dates=True); altro["176"] = vault.taglia(a)["elenco completo"]
    a = vault.taglia(pd.read_csv(QUI.parent / "prova_153" / "risultati" / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)); altro["153"] = a.V1_sul_conto - a.SPY
    for k, s in altro.items():
        j = pd.concat([base.netto, s], axis=1, join="inner").dropna(); print("correlazione con la", k, round(float(j.corr().iloc[0, 1]), 3), "giorni comuni", len(j))
    # 4. giorni finti
    F = []
    for a in range(5):
        for b in range(5):
            if a == b: continue
            x = serie(D, z, 50, a, b).netto; x18 = x[x.index.year >= 2018]; F.append(dict(coppia=f"{a}-{b}", annuo=annuo(x.to_numpy()), sharpe=E.sharpe(x), annuo_18=annuo(x18.to_numpy()), sharpe_18=E.sharpe(x18), passa=lettura(x, spy)["passa"]))
    F = pd.DataFrame(F); F.to_csv(RIS / "giorni_finti.csv", index=False); posto = {c: int((F[c] > F.loc[F.coppia == "0-4", c].iloc[0]).sum() + 1) for c in ("annuo", "sharpe", "annuo_18", "sharpe_18")}; print("posto lunedì-venerdì su 20", posto, "| coppie che passano", int(F.passa.sum())); print(F.sort_values("sharpe", ascending=False).head(4).to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    # 5. rimescolamento
    rng = np.random.default_rng(179); S = D["sig"]["V"]; giorni = [(i, np.flatnonzero(~np.isnan(S[i]))) for i in lv]; giorni = [(i, q) for i, q in giorni if len(q) >= 120]; righe = []
    for giro in range(500):
        xb, xw = np.zeros(len(K)), np.zeros(len(K))
        for i, q in giorni:
            p = q[rng.permutation(len(q))]; L = p[:50]; resto = p[50:]; C_ = resto[~D["ssr"][i][resto]][:50]
            a = giorno_serie(D, i, L, C_, 50); b = giorno_serie(D, i, L, C_, 50, peggiore=True); xb[i] = a[0] + a[1]; xw[i] = b[0] + b[1]
        xb, xw = pd.Series(xb[i0:], index=idx), pd.Series(xw[i0:], index=idx); lb = lettura(xb, spy); lw = lettura(xw, spy)
        righe.append(dict(annuo=annuo(xb.to_numpy()), sharpe=E.sharpe(xb), passa=lb["passa"], passa_peggiore=lw["passa"], passa_due=lb["passa"] and lw["passa"]))
    Q = pd.DataFrame(righe); Q.to_csv(RIS / "rimescolamenti.csv", index=False); print("rimescolamenti 500: passano (aste, peggiore, due)", int(Q.passa.sum()), int(Q.passa_peggiore.sum()), int(Q.passa_due.sum()), "| annuo medio", round(Q.annuo.mean(), 4), "max", round(Q.annuo.max(), 4), "| quanti sopra la fissata", int((Q.annuo >= annuo(base.netto.to_numpy())).sum()))


if __name__ == "__main__": main()
