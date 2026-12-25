"""Prova 25 bis: il conto (4 versioni, basi, esame, misura a pesi uguali, 20 rimescolati, scarto zero). Letture: AMBIGUITA_BIS.md.
Uso: python3 -m stock.ricerca.prova_025.bis_prova"""
import csv, glob, hashlib, json, math, warnings
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.rettifiche import correggi
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_025 import bis_segnali as S

QUI = Path(__file__).parent; RIS = QUI / "risultati_bis"; DATI = S.DATI; D = S.D; NY = S.NY
SEC, SPY_C, ALTO, BASSO, PRESTITO = 0.00206e-2, 0.0001, 0.0002, 0.0005, 0.03
SEMI = range(2500, 2520)


# ------------------------------------------------------------------ prezzi
def prezzi(correzione=True):
    """Chiusura d'asta x (rettificata / non rettificata) della stessa barra; senza asta la chiusura rettificata; poi ultimo prezzo noto."""
    cal = S.calendario(); U = sorted(set().union(*(pd.read_parquet(DATI / f"{f}.parquet", columns=["sim"]).sim.unique() for f in S.TAVOLE.values())))
    def m(agg):
        d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(D / "barre" / f"{agg}_*.parquet")))]).drop_duplicates(["g", "sim"])
        return d.pivot(index="g", columns="sim", values="c").reindex(index=cal, columns=U).astype("float64")
    A, R = m("all"), m("raw")
    a = pd.concat([pd.read_parquet(f, columns=["sim", "g", "ch"]) for c in ("aste500", "aste1500") for f in sorted(glob.glob(str(DATI / c / "*.parquet")))]).drop_duplicates(["sim", "g"])
    assert a.g.max() <= vault.FINE_SVILUPPO and cal.max() <= vault.FINE_SVILUPPO
    CH = a[a.ch > 0].pivot(index="g", columns="sim", values="ch").reindex(index=cal, columns=U).astype("float64")
    P = (CH * A / R).where(CH.notna(), A).where(A.notna())
    fuori = ((CH / R - 1).abs() > 0.2) & A.notna()
    if correzione:                                                                  # correzione comune dei dati (25/12/2026), non una variante
        P = P.where(~fuori, A)                                                      # asta oltre il 20% dalla barra: vale la barra rettificata
        P = correggi(P, mercato=spy_serie(cal).pct_change(fill_method=None))
    ok = A.notna() & (cal >= "2016-04-29")[:, None]; lontane = ((CH / R - 1).abs() > 0.05) & ok
    info = {"giorni_titolo": int(ok.sum().sum()), "senza_asta": int((ok & CH.isna()).sum().sum()), "asta_lontana_oltre_5pc": int(lontane.sum().sum()),
            "aste_oltre_20pc_sostituite_dal_2016_04": int((fuori & ok).sum().sum()) if correzione else 0}
    return cal, P, info


def spy_serie(cal):
    s = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31").Close
    s.index = s.index.tz_localize(None).normalize()
    return s.reindex(cal)


# ------------------------------------------------------------------ il conto
def conto(P, decisioni, pesi, tassi, sec=SEC):
    """P: matrice giorni x titoli (ultimo prezzo noto, senza buchi dopo il primo). decisioni: indici di giorno; pesi/tassi: un vettore per decisione
    (tassi = costo per lato di ogni titolo). Torna (rendimenti giornalieri dal giorno dopo la prima decisione, spese totali in quota del conto, rotazione media)."""
    T, n = P.shape; v = np.zeros(n); eq = np.full(T, np.nan); cassa = 1.0; quando = {d: k for k, d in enumerate(decisioni)}; spese = 0.0; giro = []
    for t in range(decisioni[0], T):
        if t > decisioni[0]:
            r = np.where(v > 0, P[t] / np.where(v > 0, P[t - 1], 1.0), 1.0); v = v * r
        k = quando.get(t)
        if k is not None and t < T - 1:
            tot = v.sum() + cassa; delta = pesi[k] * tot - v
            c = float(np.abs(delta) @ tassi[k] + np.maximum(-delta, 0).sum() * sec)
            if k: giro.append(float(np.abs(delta).sum() / tot))
            v = pesi[k] * (tot - c); spese += c / tot; cassa = 0.0 if pesi[k].sum() > 0 else tot - c
        eq[t] = v.sum() + cassa
    x = eq[decisioni[0]:]; r = np.empty(len(x) - 1); r[0] = x[1] - 1.0; r[1:] = x[2:] / x[1:-1] - 1
    return r, spese, float(np.mean(giro)) if giro else 0.0


class Universo:
    def __init__(self, u, cal, P):
        self.u = u; Z = S.decisioni(u); med = S.controvalore(sorted(Z.sim.unique()), cal)
        Z["m"] = med.to_numpy()[cal.get_indexer(Z.g), med.columns.get_indexer(Z.sim)]; self.Z = Z
        sims = sorted(Z.sim.unique()); self.sims = sims; self.P = P[sims].ffill().to_numpy(); self.col = pd.Index(sims).get_indexer(Z.sim)
        G = Z.groupby("g").indices; self.g = sorted(G); self.righe = [G[g] for g in self.g]; self.dec = cal.get_indexer(self.g)
        assert not np.isnan(self.P[self.dec[0]][self.col[self.righe[0]]]).any()
        self.indice = cal[self.dec[0] + 1:]
        m = np.nan_to_num(Z.m.to_numpy())
        self.tassi = []
        for ix in self.righe:
            t = np.full(len(sims), BASSO)
            if u == "500": t[self.col[ix[np.argsort(-m[ix], kind="stable")[:100]]]] = ALTO
            self.tassi.append(t)

    def pesi(self, fuori=None, uguali=False, solo=False):
        """fuori: per riga, vero = cambiatore. Base: fuori=None. solo=True: tiene i cambiatori invece degli altri."""
        W = []
        for ix in self.righe:
            sel = ix if fuori is None else ix[fuori[ix] if solo else ~fuori[ix]]
            w = np.zeros(len(self.sims))
            if len(sel):
                w[self.col[sel]] = 1.0 / len(sel) if uguali else S.pesi_tetto(self.Z.m.to_numpy()[sel])
            W.append(w)
        return W

    def serie(self, W, zero=False, senza_sec=False):
        tassi = [t * 0 for t in self.tassi] if zero or senza_sec else self.tassi
        r, spese, giro = conto(self.P, self.dec, W, tassi, sec=0.0 if senza_sec else SEC)
        assert np.isfinite(r).all(), "prezzo mancante per un titolo tenuto"
        return pd.Series(r, index=self.indice), spese, giro

    def uscite(self, W, P_vera):
        """Peso (alla decisione) dei titoli che smettono di avere prezzo prima della decisione dopo."""
        V = P_vera[self.sims].notna().to_numpy(); fine = list(self.dec[1:]) + [len(V) - 1]
        return [float(W[k][~V[b]].sum()) for k, b in enumerate(fine)]


# ------------------------------------------------------------------ misure ed esame
def comp(x): return float((1 + x).prod() - 1)
def annuo(x): return float((1 + comp(x)) ** (252 / len(x)) - 1)


def discesa(x):
    q = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))]); return float((q / np.maximum.accumulate(q) - 1).min())


def per_anno(x): return x.groupby(x.index.year).apply(comp)


def valuta(x, base, spy):
    """x, base, spy: dizionari versione -> serie giornaliera. Le condizioni 1-3 e i numeri, per ogni versione."""
    cont = {v: contanti_giornalieri(s.index) for v, s in x.items()}
    sh = [E.sharpe(x[v] - cont[v]) for v in x]
    d_spy = {v: x[v] - spy[v] for v in x}; d_base = {v: x[v] - base[v] for v in x}
    sd_spy = [E.sharpe(d) for d in d_spy.values()]; sd_base = [E.sharpe(d) for d in d_base.values()]
    out = {}
    for v in x:
        es = E.esame(x[v], spy[v], contanti=cont[v], sharpe_versioni=sh, n_versioni=4)
        eb = E.esame(x[v], base[v], contanti=cont[v], sharpe_versioni=sh, n_versioni=4)
        ds = E.esame(d_spy[v], sharpe_versioni=sd_spy, n_versioni=4); db = E.esame(d_base[v], sharpe_versioni=sd_base, n_versioni=4)
        anni = per_anno(x[v]) - per_anno(base[v]); anni_spy = per_anno(x[v]) - per_anno(spy[v])
        r = dict(versione=v, dal=str(x[v].index[0].date()), giorni=len(x[v]), annuo=annuo(x[v]), annuo_base=annuo(base[v]), annuo_spy=annuo(spy[v]),
                 discesa=discesa(x[v]), discesa_base=discesa(base[v]), discesa_spy=discesa(spy[v]),
                 sharpe_oltre_contanti=es["misure"]["sharpe"], sharpe_base=eb["confronto_spy"]["misure"]["sharpe"], sharpe_spy=es["confronto_spy"]["misure"]["sharpe"],
                 differenza_base=annuo(x[v]) - annuo(base[v]), differenza_spy=annuo(x[v]) - annuo(spy[v]),
                 anni_sopra_base=int((anni > 0).sum()), anni_sopra_spy=int((anni_spy > 0).sum()), anni=len(anni), anni_positivi=int((per_anno(x[v]) > 0).sum()),
                 t_robusto=es["in_vigore"]["t_robusto"], t_differenza_base=db["in_vigore"]["t_robusto"], t_differenza_spy=ds["in_vigore"]["t_robusto"],
                 prob_sharpe_spy=es["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza_spy=ds["esame"]["sconto"]["probabilita"],
                 prob_sharpe_base=eb["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza_base=db["esame"]["sconto"]["probabilita"],
                 prob_esame_con_sconto=es["esame"]["sconto"]["probabilita"], esame_intero_contro_spy=es["esame"]["passa_esame_e_confronto"],
                 esame_intero_contro_base=eb["esame"]["passa_esame_e_confronto"], motivi_esame="; ".join(es["esame"]["motivi"]))
        r["c1"] = bool(r["annuo"] > r["annuo_spy"] and abs(r["discesa"]) <= abs(r["discesa_spy"]))
        r["c2"] = bool(r["differenza_base"] > 0 and r["anni_sopra_base"] >= 6 and r["t_differenza_base"] >= 2)
        r["c3"] = bool(min(r["prob_sharpe_spy"], r["prob_differenza_spy"], r["prob_sharpe_base"], r["prob_differenza_base"]) >= 0.80)
        r["passa"] = r["c1"] and r["c2"] and r["c3"]
        out[v] = r
    return out


def rimescola(s, seme):
    """Permuta le somiglianze coseno fra le righe società-documento depositate nello stesso mese di New York."""
    rng = np.random.default_rng(seme); v = s["cos"].to_numpy().copy()
    mese = s.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.strftime("%Y-%m").to_numpy()
    valide = np.flatnonzero(~np.isnan(v))
    for _, ix in pd.Series(valide).groupby(mese[valide]):
        i = ix.to_numpy(); v[i] = v[rng.permutation(i)]
    return v


def misura(u, camb, spy):
    """A pesi uguali: non cambiatori meno cambiatori; prima e dopo spese e prestito."""
    N = u.pesi(camb, uguali=True); C = u.pesi(camb, uguali=True, solo=True); T = u.pesi(uguali=True)
    ng = u.serie(N, senza_sec=True)[0]; cg = u.serie(C, senza_sec=True)[0]; nn = u.serie(N)[0]; cn = u.serie(C)[0]; tg = u.serie(T, senza_sec=True)[0]
    giorni = np.diff(np.concatenate([[u.g[0].to_datetime64()], ng.index.to_numpy()])).astype("timedelta64[D]").astype(float)
    ha = np.zeros(len(ng), bool); pos = u.dec - u.dec[0]
    for k, (a, b) in enumerate(zip(pos, list(pos[1:]) + [len(ng)])): ha[a:b] = C[k].sum() > 0
    prima = pd.Series(np.where(ha, ng - cg, 0.0), index=ng.index)
    dopo = pd.Series(np.where(ha, nn - cg - (cg - cn) - PRESTITO * giorni / 360, 0.0), index=ng.index)
    return prima, dopo, ng, cg, cn, tg


def mensile(x): return x.groupby(x.index.to_period("M")).apply(comp)


def t_rob(x): return E.sharpe(x) * math.sqrt(max(3, int(round(len(x) * E.rapporto_robusto(x, E.RITARDI)))) / 252)


def registra(v, misure, giorni, esito, note):
    f = QUI / "varianti_bis.csv"; p, m, u = S.VERSIONI[v]
    par = {"parte": p, "somiglianza": m, "universo": u, "percentile": 20, "tetto": 0.05, "ribilancio": "mensile", "dati": "10-K 2014-2024, depositi comuni"}
    codice = hashlib.sha1(b"".join((QUI / n).read_bytes() for n in ("bis_dati.py", "bis_segnali.py", "bis_prova.py"))).hexdigest()[:10]
    col = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit_regole", "impronta_codice", "seme", "giorni", "misure", "esito", "note"]
    with f.open("a", newline="", encoding="utf-8") as g:
        csv.DictWriter(g, col).writerow(dict(ora_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), prova="25bis", variante=v, parametri=json.dumps(par),
            impronta_parametri=hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], scala_di_tempo="mensile (decisione), conto giornaliero",
            commit_regole="non letto (vietato); impronta file " + hashlib.sha1((QUI / "REGOLE_BIS.md").read_bytes()).hexdigest()[:10], impronta_codice=codice, seme="nessuno",
            giorni=giorni, misure=json.dumps({k: (round(float(x), 5) if isinstance(x, (float, np.floating)) else x) for k, x in misure.items()}), esito=esito, note=note))


def main():
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    cop = pd.read_csv(RIS / "controllo_copertura_completi.csv"); assert cop.peso_con_coppia.min() >= 0.70, "controllo 1"
    cal, P, info = prezzi(); spy = spy_serie(cal); assert spy[cal >= "2016-04-29"].notna().all()
    U = {u: Universo(u, cal, P) for u in ("500", "1500")}
    spy_r = {}
    for u, o in U.items():
        r = spy.pct_change(fill_method=None).reindex(o.indice); r.iloc[0] = (1 + r.iloc[0]) / (1 + SPY_C) - 1; spy_r[u] = r
    sim = {p: pd.read_parquet(D / f"somiglianze_{p}.parquet") for p in "RT"}
    camb_doc = {(p, m): S.cambiatori(sim[p], sim[p][m])[0] for p, m, _ in S.VERSIONI.values()}
    camb = {v: S.stato(sim[p], camb_doc[(p, m)], U[u].Z.cik, U[u].Z.g)[1] for v, (p, m, u) in S.VERSIONI.items()}
    base, x, base0, x0, spy_v, spy_v0, extra = {}, {}, {}, {}, {}, {}, {}
    B = {u: (o.pesi(), ) for u, o in U.items()}
    for u, o in U.items(): B[u] = (o.pesi(), o.serie(o.pesi()), o.serie(o.pesi(), zero=True))
    for v, (p, m, u) in S.VERSIONI.items():
        o = U[u]; W = o.pesi(camb[v]); x[v], spese, giro = o.serie(W); x0[v] = o.serie(W, zero=True)[0]
        base[v] = B[u][1][0]; base0[v] = B[u][2][0]; spy_v[v] = spy_r[u]; spy_v0[v] = spy.pct_change(fill_method=None).reindex(o.indice)
        usc = o.uscite(W, P); anni = len(o.indice) / 252
        extra[v] = dict(spese_annue=spese / anni, spese_base_annue=B[u][1][1] / anni, rotazione_mensile=giro, rotazione_base=B[u][1][2],
                        uscite_peso_medio=float(np.mean(usc)), uscite_peso_max=float(np.max(usc)), peso_max_titolo=float(max(w.max() for w in W)))
    ris = valuta(x, base, spy_v); ris0 = valuta(x0, base0, spy_v0)
    for v in ris:
        ris[v].update(extra[v]); ris[v].update(annuo_scarto_zero=ris0[v]["annuo"], annuo_base_scarto_zero=ris0[v]["annuo_base"], differenza_base_scarto_zero=ris0[v]["differenza_base"],
                                               differenza_spy_scarto_zero=ris0[v]["differenza_spy"])
    pd.DataFrame(ris.values()).to_csv(RIS / "versioni.csv", index=False)
    pd.DataFrame({**{v: x[v] for v in x}, **{f"base_{v}": base[v] for v in x}, "SPY": spy_v["V0"]}).to_csv(RIS / "serie_giornaliere.csv")
    A = []
    for v in x:
        for y, a, b, c in zip(per_anno(x[v]).index, per_anno(x[v]), per_anno(base[v]), per_anno(spy_v[v])): A.append(dict(versione=v, anno=y, conto=a, base=b, spy=c, contro_base=a - b, contro_spy=a - c))
    pd.DataFrame(A).to_csv(RIS / "anni.csv", index=False)
    for v, r in ris.items():
        registra(v, r, r["giorni"], ("passa le condizioni 1-3" if r["passa"] else "non passa") if v == "V0" else "riportata (non sostituisce la V0)", f"prezzi corretti; c1={r['c1']} c2={r['c2']} c3={r['c3']}")
    # misura a pesi uguali
    M, Ma, Mm = [], [], []
    for v, (p, m, u) in S.VERSIONI.items():
        prima, dopo, ng, cg, cn, tg = misura(U[u], camb[v], spy_r[u])
        mn, mc = mensile(ng), mensile(cg)
        for nome, s, mm in (("prima", prima, mn - mc), ("dopo", dopo, mensile(dopo))):
            M.append(dict(segnale=v, quando=nome, media_mensile=float(mm.mean()), differenza_annua=float(s.mean() * 252), t_robusto=t_rob(s), mesi_positivi=float((mm > 0).mean())))
            for y, q in mm.groupby(mm.index.year): Ma.append(dict(segnale=v, quando=nome, anno=y, somma_dei_mesi=float(q.sum())))
            Mm += [dict(segnale=v, quando=nome, mese=str(i), differenza=float(q)) for i, q in mm.items()]
        for r in M[-2:]:
            r.update(cambiatori_annuo=annuo(cg), cambiatori_annuo_netto=annuo(cn), non_cambiatori_annuo=annuo(ng), universo_annuo=annuo(tg), spy_annuo=annuo(spy_r[u]),
                     cambiatori_discesa=discesa(cg), cambiatori_meno_spy=annuo(cg) - annuo(spy_r[u]), cambiatori_meno_universo=annuo(cg) - annuo(tg))
    pd.DataFrame(M).to_csv(RIS / "misura.csv", index=False); pd.DataFrame(Ma).to_csv(RIS / "misura_anni.csv", index=False); pd.DataFrame(Mm).to_csv(RIS / "misura_mesi.csv", index=False)
    # rimescolati
    L = []; o = U["500"]
    for k, seme in enumerate(SEMI):
        c = S.cambiatori(sim["R"].assign(cos=rimescola(sim["R"], seme)), rimescola(sim["R"], seme))[0]
        xk = dict(x); xk["V0"] = o.serie(o.pesi(S.stato(sim["R"], c, o.Z.cik, o.Z.g)[1]))[0]
        r = valuta(xk, base, spy_v)["V0"]; L.append(dict(seme=seme, **{q: r[q] for q in ("annuo", "differenza_base", "differenza_spy", "discesa", "anni_sopra_base", "t_differenza_base",
                                                          "prob_sharpe_spy", "prob_differenza_spy", "prob_sharpe_base", "prob_differenza_base", "c1", "c2", "c3", "passa")}))
        print("rimescolato", k + 1, round(r["differenza_base"] * 100, 2), r["passa"], flush=True)
    L = pd.DataFrame(L); L.to_csv(RIS / "rimescolati.csv", index=False)
    p95 = float(np.quantile(L.differenza_base, 0.95))
    info.update(rimescolati_passano=int(L.passa.sum()), rimescolati_c1=int(L.c1.sum()), rimescolati_c2=int(L.c2.sum()), rimescolati_c3=int(L.c3.sum()), differenza_vera=ris["V0"]["differenza_base"],
                percentile95_rimescolati=p95, rimescolati_media=float(L.differenza_base.mean()), rimescolati_sopra_la_vera=int((L.differenza_base >= ris["V0"]["differenza_base"]).sum()),
                prova_vale=bool(L.passa.sum() <= 1 and ris["V0"]["differenza_base"] > p95))
    # controllo dei prezzi: giorni oltre il 40% fra i titoli in cesta nei primi 500, con la mossa grezza accanto
    o = U["500"]; R = P[o.sims].ffill(); m = R.pct_change(fill_method=None)
    raw = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(D / "barre" / "raw_*.parquet")))]).drop_duplicates(["g", "sim"]).pivot(index="g", columns="sim", values="c").reindex(index=cal, columns=o.sims)
    rg = raw / raw.ffill().shift(1) - 1; E_ = []
    for k, ix in enumerate(o.righe):
        a, b = o.dec[k], o.dec[k + 1] if k + 1 < len(o.dec) else len(cal) - 1
        x = m[o.Z.sim.iloc[ix].tolist()].iloc[a + 1:b + 1]
        for c in x.columns[(x.abs() > 0.4).any()]:
            for g, q in x[c][x[c].abs() > 0.4].items(): E_.append(dict(sim=c, g=str(g.date()), rendimento_usato=float(q), mossa_grezza=float(rg.at[g, c]), peso_base=float(B["500"][0][k][o.sims.index(c)])))
    E_ = pd.DataFrame(E_).drop_duplicates(["sim", "g"]).sort_values(["g", "sim"]); E_.to_csv(RIS / "rendimenti_oltre_40.csv", index=False)
    info["rendimenti_oltre_40pc_500"] = len(E_)
    (RIS / "conto.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
    t = pd.DataFrame(ris.values()).set_index("versione")[["annuo", "discesa", "differenza_spy", "differenza_base", "anni_positivi", "t_robusto", "prob_sharpe_spy", "prob_differenza_spy", "prob_sharpe_base", "prob_differenza_base", "c1", "c2", "c3"]]
    print(t.T.to_string()); print(info)


if __name__ == "__main__":
    main()
