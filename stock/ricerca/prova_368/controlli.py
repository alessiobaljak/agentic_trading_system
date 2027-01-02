"""Prova 368, controlli prima del passo 5. Uso: python3 controlli.py futuro N (0, 1, 2 = le prove, 3 = stessa costruzione e buchi) | mano | conto | distacco"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"
import json, math, sys, time
from pathlib import Path
import numpy as np, pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
import misure, allena, conto as C

OUT = allena.OUT
SCRIVI = QUI / "controlli.json"


def segna(chiave, valore):
    d = json.loads(SCRIVI.read_text()) if SCRIVI.exists() else {}
    d[chiave] = valore
    SCRIVI.write_text(json.dumps(d, indent=1, default=float))
    print(chiave, json.dumps(valore, default=float)[:600], flush=True)


def mem(s):
    v = {r.split(":")[0]: round(int(r.split()[1]) / 1e6, 2) for r in Path("/proc/self/status").read_text().splitlines() if r.startswith(("VmRSS", "VmHWM"))}
    if "rete" not in s:
        print(s[:40], v, flush=True)


def guasta(p, h, vix, quando, quota, rng, tronca=False):
    """Cambia (o taglia) tutto quello che viene dopo `quando`; quota = parte dei titoli cambiata. Scrive sulle tavole date (una prova per processo)."""
    if tronca:
        return p[p.data <= quando], h[h.data <= quando], {k: v[v.index <= quando] for k, v in vix.items()}
    codici = np.unique(p.simbolo.to_numpy()); scelti = codici[rng.random(len(codici)) < quota]
    m = ((p.data > quando) & p.simbolo.isin(scelti)).to_numpy(); n = int(m.sum())
    for col in ("o_a", "c_a", "c_r", "dollari"):
        p.loc[m, col] = p.loc[m, col].to_numpy() * np.exp(rng.normal(0, 0.4, n))
    m2 = (h.data > quando).to_numpy()
    for col in ("h_a", "l_a", "vw_a"):
        h.loc[m2, col] = h.loc[m2, col].to_numpy() * np.exp(rng.normal(0, 0.05, int(m2.sum())))
    vix = {k: v.where(v.index <= quando, v * np.exp(rng.normal(0, 0.3, len(v)))) for k, v in vix.items()}
    return p, h, vix


def futuro():
    X0 = np.load(OUT / "X.npy"); E0 = np.load(OUT / "E.npy"); r0 = pd.read_parquet(OUT / "righe.parquet")
    nomi_m = (OUT / "nomi_misure.txt").read_text().split("\n")
    rng = np.random.default_rng(368)
    date = [np.datetime64(str(x)[:10]) for x in sorted(rng.choice(r0.data[r0.data >= "2018-06-01"].unique(), 3, replace=False))]
    prove = [("tutti i titoli cambiati dopo", date[1], 1.0, False), ("metà dei titoli a caso cambiata dopo", date[2], 0.5, False),
             ("dati tagliati dopo", date[0], 0.0, True)]
    quale = int(sys.argv[2])
    for nome, quando, quota, tronca in prove[quale:quale + 1]:
        t0 = time.time()
        p, h, vix, nomi, simb = misure.leggi_dati()
        rng = np.random.default_rng(1000 + quale)
        p2, h2, v2 = guasta(p, h, vix, pd.Timestamp(quando), quota, rng, tronca)
        dati = [p2, h2, v2, nomi, simb]
        del p, h, p2, h2, v2
        X, E, righe, _, _, _ = misure.costruisci(dati, diario=mem)
        n0 = int((r0.data <= quando).sum()); n1 = int((righe.data <= quando).sum())
        a, b = r0.iloc[:n0], righe.iloc[:n1]
        res = dict(data=str(quando), righe_prima=n0, righe_uguali=bool(n0 == n1 and (a.t.to_numpy() == b.t.to_numpy()).all()
                                                                       and (a.simbolo.to_numpy() == b.simbolo.to_numpy()).all()))
        if res["righe_uguali"]:
            dX = np.abs(X[:n0].astype(float) - X0[:n0].astype(float))
            peggiori = np.argsort(-(dX > 0.002).sum(0))[:5]
            ii, kk = np.nonzero(dX > 0.002)
            pd.DataFrame(dict(data=a.data.to_numpy()[ii], simbolo=a.simbolo.to_numpy()[ii], misura=np.array(nomi_m)[kk], prima=X0[ii, kk], dopo=X[ii, kk])
                         ).to_csv(OUT / "tmp" / f"diverse_{quale}.csv", index=False)
            res.update(celle=int(dX.size), celle_diverse_oltre_0002=int((dX > 0.002).sum()), diff_max=float(dX.max()),
                       misure_peggiori={nomi_m[k]: int((dX[:, k] > 0.002).sum()) for k in peggiori if (dX[:, k] > 0.002).any()},
                       E_diff_max=float(np.nanmax(np.abs(E[:n0].astype(np.float32) - E0[:n0]))),
                       b_diff_max=float(np.nanmax(np.abs(a.b.to_numpy() - b.b.to_numpy()))),
                       gruppo_diversi=int((a.gruppo.to_numpy() != b.gruppo.to_numpy()).sum()))
            if not tronca:
                res["dopo_cambiano"] = float((np.abs(X[n0:n0 + 20000].astype(float) - X0[n0:n0 + 20000].astype(float)) > 0.002).mean()) if len(X) >= n0 + 20000 and len(X0) >= n0 + 20000 else None
        res["secondi"] = time.time() - t0
        segna(f"futuro: {nome}", res)
    if quale == 3:
        X, E, righe, _, _, _ = misure.costruisci(list(misure.leggi_dati()), diario=mem)
        segna("stessa costruzione due volte", dict(celle_diverse=int((X != X0).sum()), E_diff_max=float(np.nanmax(np.abs(E.astype(np.float32) - E0)))))
        v = pd.Series(misure.VUOTI)
        ob = r0
        segna("buchi e valori", dict(
            righe=len(ob), misure=len(v), quota_vuota_media=float(v.mean()), misure_vuote_oltre_20pc=int((v > 0.2).sum()),
            misure_vuote_oltre_5pc=int((v > 0.05).sum()), peggiori={k: round(float(x), 3) for k, x in v.sort_values(ascending=False).head(10).items()},
            vuote_D_media=float(v.iloc[286:464].mean()), senza_rete=int((ob.gruppo < 0).sum()),
            r_giorno_oltre_50pc=int((ob.r.abs() > 0.5).sum()), R5_oltre_100pc=int((ob.R5.abs() > 1).sum()), R21_oltre_200pc=int((ob.R21.abs() > 2).sum()),
            y5_vuoti=int(ob.y5.isna().sum()), y21_vuoti=int(ob.y21.isna().sum()), beta_vuoti=int(ob.b.isna().sum()),
            beta_oltre_4=int((ob.b.abs() > 4).sum()), senza_minimo=int(ob.rmin.isna().sum())))


def mano():
    """Dieci righe rifatte con codice diverso, a partire dal file delle barre: misure grezze -> posto fra tutti i titoli del giorno."""
    from stock.ricerca import rettifiche
    X = np.load(OUT / "X.npy"); r0 = pd.read_parquet(OUT / "righe.parquet"); z = np.load(OUT / "conto.npz")
    nomi_m = (OUT / "nomi_misure.txt").read_text().split("\n")
    p, h, vix, nomi, simb = misure.leggi_dati()
    p = p[p.dollari > 0].sort_values(["col", "data"]).reset_index(drop=True)
    misure.correggi_serie(p, simb)
    cal = pd.DatetimeIndex(z["cal"]); cols = z["cols"]
    rng = np.random.default_rng(3680)
    scelte = r0.iloc[np.sort(rng.choice(np.flatnonzero((r0.data >= "2018-01-01").to_numpy()), 10, replace=False))]
    serie = {int(j): p[p.col == cols[j]].set_index("data") for j in np.unique(r0.j)}
    hh = h.set_index(["simbolo", "data"])
    nn = nomi.to_dict()
    buoni = np.array([not (misure.PROVA.match(x) or misure.FONDO.search(str(nn.get(x, "")))) for x in simb])
    ibo = (p.simbolo.isin(np.flatnonzero(simb == "IBO")) & (p.data < "2019-01-01")).to_numpy()
    mercato = p[buoni[p.simbolo.to_numpy()] & ~ibo].copy()
    mercato["r"] = mercato.c_a / mercato.groupby("col").c_a.shift(1) - 1
    g = mercato.groupby("col")
    mercato["med"] = g.dollari.rolling(63, min_periods=20).median().reset_index(level=0, drop=True)
    mercato["med"] = mercato.groupby("col").med.shift(1); mercato["cprima"] = mercato.groupby("col").c_r.shift(1)
    mm = mercato[(mercato.cprima >= 5) & mercato.med.notna() & mercato.r.notna()]
    m = mm.sort_values("med", ascending=False).groupby("data").head(1000)
    m = m.r.clip(-0.9, 3).groupby(m.data).mean().reindex(cal)
    segna("mercato m rifatto", dict(diff_max=float(np.nanmax(np.abs(m.to_numpy() - z["m"])))))
    e_tutti = {}
    for j, s in serie.items():
        r = s.c_a.pct_change(fill_method=None)
        mk = m.reindex(s.index).where(r.notna())
        cov = (r.where(mk.notna())).rolling(252, min_periods=60).cov(mk)
        beta = cov / mk.rolling(252, min_periods=60).var()
        e_tutti[j] = r - beta * m.reindex(s.index)
    EG = pd.DataFrame(e_tutti).reindex(cal)
    esiti = []
    for _, riga in scelte.iterrows():
        t, j0 = int(riga.t), int(riga.j); giorno = cal[t]
        sl = np.flatnonzero((r0.t == t).to_numpy()); mio = int(np.flatnonzero(sl == riga.name)[0])
        valori = {k: np.full(len(sl), np.nan) for k in ("ret21", "sde63", "dmax252", "rsi14", "sma21", "notte", "lnd", "gem_m5", "gem_meno21")}
        # gemelli: rete dell'ultima seduta t % 21 == 0
        q = t - t % 21
        uni = r0.j[r0.t == t].to_numpy()
        fin = EG.iloc[q - 249:q + 1]
        u_q = np.flatnonzero(z["U"][q]); M = [int(k) for k in u_q if k in fin.columns and fin[k].count() >= 150]
        Z = fin[M]; Z = ((Z - Z.mean()) / Z.std(ddof=0)).fillna(0).to_numpy(); Cm = Z.T @ Z / 250
        pos = {k: i for i, k in enumerate(M)}
        E5 = np.array([EG[k].iloc[:t + 1].dropna().iloc[-5:].sum() if np.isfinite(EG[k].iat[t]) else np.nan for k in M])
        E21 = np.array([EG[k].iloc[:t + 1].dropna().iloc[-21:].sum() if np.isfinite(EG[k].iat[t]) else np.nan for k in M])
        for n_, k in enumerate(uni):
            s = serie[int(k)].loc[:giorno]
            c = s.c_a.to_numpy()
            if len(c) > 21:
                valori["ret21"][n_] = c[-1] / c[-22] - 1
            ee = e_tutti[int(k)].loc[:giorno].iloc[-63:].dropna()
            if len(ee) >= 51:
                valori["sde63"][n_] = np.std(ee, ddof=1)
            if len(c) >= 202:
                valori["dmax252"][n_] = c[-1] / c[-252:].max() - 1
            su = giu = None; cnt = 0
            for d_ in np.diff(c):
                a_, b_ = max(d_, 0), max(-d_, 0)
                su, giu = (a_, b_) if su is None else (su + (a_ - su) / 14, giu + (b_ - giu) / 14); cnt += 1
            if cnt >= 12:
                valori["rsi14"][n_] = 100 * su / (su + giu) if su + giu > 0 else np.nan
            if len(c) >= 17:
                valori["sma21"][n_] = c[-1] / c[-21:].mean() - 1
            if len(c) > 1:
                valori["notte"][n_] = s.o_a.iat[-1] / c[-2] - 1
            valori["lnd"][n_] = math.log(np.median(s.dollari.to_numpy()[-63:]))
            if int(k) in pos:
                i = pos[int(k)]
                ordine = [x for x in np.argsort(-Cm[i], kind="stable") if x != i][:20]
                w = np.maximum(Cm[i, ordine], 0)
                for nome_, E_, w_ in (("gem_m5", E5, 5), ("gem_meno21", E21, 21)):
                    ok = np.isfinite(E_[ordine])
                    media = (w[ok] * E_[ordine][ok]).sum() / w[ok].sum()
                    valori[nome_][n_] = media if nome_ == "gem_m5" else E21[i] - media
        for nome_, v in valori.items():
            posto = misure.percentile(v, np.zeros(len(v)))[mio]
            k = nomi_m.index(nome_)
            esiti.append(dict(data=str(giorno)[:10], simbolo=riga.simbolo, misura=nome_, grezzo=float(v[mio]), a_mano=float(posto), file=float(X[riga.name, k])))
        # obiettivo a 5 sedute
        s = serie[j0]; dopo = s[s.index > giorno]
        if len(dopo):
            esc = s[s.index >= cal[min(t + 6, len(cal) - 1)]]
            R5 = (esc.o_a.iat[0] if len(esc) else s.c_a.iat[-1]) / dopo.o_a.iat[0] - 1
            esiti.append(dict(data=str(giorno)[:10], simbolo=riga.simbolo, misura="R5", grezzo=float(R5), a_mano=float(R5), file=float(riga.R5)))
        print(str(giorno)[:10], riga.simbolo, "fatta", flush=True)
    t = pd.DataFrame(esiti); t["differenza"] = (t.a_mano - t.file).abs()
    t.to_csv(QUI / "dieci_righe.csv", index=False)
    segna("dieci righe a mano", dict(controlli=len(t), diff_max=float(t.differenza.max()), oltre_0005=int((t.differenza > 0.005).sum()),
                                    peggiori=t.sort_values("differenza", ascending=False).head(4)[["data", "simbolo", "misura", "a_mano", "file"]].to_dict("records")))


def conto_():
    """Il conto con punteggi a caso e con un segnale finto (il futuro più rumore). Nessun modello."""
    from corri import mercato, misure_conto
    d = allena.Dati(); M = mercato(d)
    rng = np.random.default_rng(36800)
    n = len(d.righe)
    casi = {}
    for nome, s, kw in [("a caso", rng.random(n), {}), ("a caso senza spese", rng.random(n), dict(scarto=0.0, prestito=0.0)),
                        ("segnale finto (esito a 5 sedute più rumore)", d.righe.y5.fillna(0).to_numpy(float) + rng.normal(0, 0.5, n), {})]:
        ris = C.simula(M, s, "A", registro=True, **kw)
        st = ris["st"]; e = ris["eq"]
        # identità: conto finale = partenza + guadagni e spese per titolo - interessi sul debito
        scarto_identita = float(e.iloc[-1] - (C.BASE + ris["pnl_j"].sum() - st["debito"]))
        pz = ris["posizioni"]
        casi[nome] = dict(annuo=misure_conto(M, ris)["annuo"], identita_dollari=scarto_identita,
                          posizioni_vs_conto=float((pz.guadagno - pz.spese).sum() - ris["pnl_j"].sum()), aperture=st["aperture"],
                          lunghe_medie=st["n_lunghe"] / st["giorni"], corte_medie=st["n_corte"] / st["giorni"], lunghi=st["lordo_lunghi"], corti=st["lordo_corti"],
                          lordo_max=st["lordo_max"], ricambio=st["ricambio_annuo"], spese_scarto=st["spese_scarto"], prestito=st["prestito"], tasse=st["tasse"],
                          non_apribili=st["non_apribili"], saltate_201=st["saltate_201"], margine=st["chiusure_margine"], senza_barra=st["senza_barra"],
                          serie_finite=st["serie_finite"])
    for v in ("B", "C"):
        ris = C.simula(M, rng.random(n), v)
        st = ris["st"]
        casi[f"{v} a caso"] = dict(identita_dollari=float(ris["eq"].iloc[-1] - (C.BASE + ris["pnl_j"].sum() - st["debito"])), lunghi=st["lordo_lunghi"],
                                   corti=st["lordo_corti"], lordo_max=st["lordo_max"], debito=st["debito"], margine=st["chiusure_margine"])
    segna("conto", casi)


def distacco():
    d = allena.Dati(); righe = []
    for a in allena.ANNI:
        TY = d.T_Y[a]
        for H in (5, 21):
            y = d.righe[f"y{H}"].to_numpy(float); usc = d.righe[f"usc{H}"].to_numpy()
            tr = d.allenamento(a, H, y)
            prima = np.flatnonzero((d.anno >= 2017) & np.isfinite(y) & (d.t + 1 + H <= TY - 21))
            te = np.flatnonzero(d.anno_esec == a)
            assert (d.t[tr] + 1 + H <= TY - 21).all() and (usc[tr] < TY).all() and (d.t[tr] < d.t[te].min()).all()
            righe.append(dict(anno=a, durata=H, T_Y=TY, primo_giorno=str(d.cal[TY])[:10], righe_imparate=len(tr), righe_previste=len(te),
                              ultimo_t=int(d.t[tr].max()), max_t_piu_1_piu_H=int((d.t[tr] + 1 + H).max()), distacco_sedute=int(TY - (d.t[tr] + 1 + H).max()),
                              ultima_uscita=str(d.cal[int(usc[tr].max())])[:10], tolte_per_buco=len(prima) - len(tr), prima_decisione_prevista=str(d.cal[d.t[te].min()])[:10]))
    t = pd.DataFrame(righe); t.to_csv(QUI / "distacco.csv", index=False)
    segna("distacco", dict(minimo_sedute=int(t.distacco_sedute.min()), tolte_per_buco=int(t.tolte_per_buco.sum()), righe_imparate_2019=int(t.righe_imparate.iloc[0]),
                           righe_imparate_2024=int(t.righe_imparate.iloc[-2])))


if __name__ == "__main__":
    misure.primo_a_morire()
    {"futuro": futuro, "mano": mano, "conto": conto_, "distacco": distacco}[sys.argv[1]]()
