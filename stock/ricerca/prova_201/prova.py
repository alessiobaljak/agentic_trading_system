"""Prova 201 (REGOLE.md, AMBIGUITA.md). Uso: python3 -m stock.ricerca.prova_201.prova controlli | scarto | corri"""
import json, re, sys, traceback
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_200 import base as K, dati

QUI = Path(__file__).parent; RIS = QUI / "risultati"
VERSIONI = {"V0": dict(soglia=0.03, H=10, testimone=True), "V1": dict(soglia=0.05, H=10, testimone=True), "V2": dict(soglia=0.03, H=20, testimone=True), "V3": dict(soglia=0.03, H=10, testimone=False)}
PESO, POSTI, C_ASTA, SEME, GIRI, N_VERSIONI = 0.05, 10, 0.0005, 201, 200, 8


class Dati:
    def __init__(self):
        T = self.T = K.Tavola(); cal = T.cal; n, m = T.C.shape
        L = pd.read_csv(QUI / "legami.csv", keep_default_na=False).set_index("sim")
        o = K._tutti("ord"); o = o[(o.c > 0) & o.g.isin(cal)]; O = o.pivot(index="g", columns="sim", values="c").reindex(cal)
        self.nome = L.nome.to_dict(); self.co = [L.ordinaria.get(s, "") if L.ordinaria.get(s, "") in O.columns else "" for s in T.sim]
        S = pd.Series(T.spy, index=cal); s1 = (S / S.shift(1) - 1).to_numpy(); s5 = (S / S.shift(5) - 1).to_numpy()
        o1 = (O / O.shift(1) - 1).to_numpy(); o5 = (O / O.shift(5) - 1).to_numpy(); col = {s: k for k, s in enumerate(O.columns)}
        X1, X5, ha = np.full((n, m), np.nan), np.full((n, m), np.nan), np.zeros((n, m), bool)
        for j, c in enumerate(self.co):
            if c: k = col[c]; X1[:, j] = o1[:, k] - s1; X5[:, j] = o5[:, k] - s5; ha[:, j] = O[c].notna().to_numpy()
        pff = pd.Series(T.pff, index=cal); self.pff_r = (pff / pff.shift(1) - 1).to_numpy()
        p = T.prima
        self.senza_co = (np.isfinite(p) & (p >= 18) & (p <= 30) & (T.storia_prima >= 60) & (np.nan_to_num(T.med) >= 50000) & (T.DIV == 0) & T.B)
        self.senza_co[:T.i0] = False
        self.ha = ha; self.amm = self.senza_co & ha
        with np.errstate(invalid="ignore"):
            self.rel = T.C / p - 1 - self.pff_r[:, None]
            self.liquidi = (np.nan_to_num(T.C * T.V) >= 20000) & (np.nan_to_num(T.C) >= 15)
            self.fermo = (X1 >= -0.03) & (X5 >= -0.08)
        self.X1, self.X5 = X1, X5

    def eventi(self, soglia, testimone):
        """Lista di (t, col, caduta contro PFF)."""
        with np.errstate(invalid="ignore"): ev = self.amm & self.liquidi & (self.rel <= -soglia + 1e-12)
        if testimone: ev &= self.fermo
        ev[-1] = False
        return [(int(t), int(j), float(self.rel[t, j])) for t, j in zip(*np.nonzero(ev))]

    def ordini(self, eventi):
        """t+1 -> ordini in precedenza di caduta; senza barra in t+1 l'ordine si perde."""
        out = {}; persi = 0
        for t, j, caduta in sorted(eventi, key=lambda z: (z[0], z[2], self.T.sim[z[1]])):
            e = t + 1
            if not self.T.B[e, j]: persi += 1; continue
            px = self.T.AP[e, j] if self.T.AP[e, j] > 0 else self.T.C[e, j]
            chiave = self.co_di[j] if hasattr(self, "co_di") else self.co[j]
            out.setdefault(e, []).append((j, float(px), chiave, caduta, dict(evento=str(self.T.cal[t].date()), caduta=caduta, societa=chiave)))
        return out, persi


def corsa(D, ordini, H, h, modo="riferimento"):
    """riferimento: mezzo scarto sempre; doppie: il doppio; aste: 0,05% in asta, mezzo scarto fuori."""
    if modo == "aste":
        compra = lambda p, a: p * (1 + (C_ASTA if a else h)); vendi = lambda p, a: p * (1 - (C_ASTA if a else h))
    else:
        c = h * (2 if modo == "doppie" else 1); compra = lambda p, a: p * (1 + c); vendi = lambda p, a: p * (1 - c)
    return K.simula(D.T, ordini, H, lambda val, pagato, prezzo, d: int(PESO * val // pagato), compra, vendi, posti=POSTI)


def tutte(D, E_, h, modi=("riferimento", "doppie")):
    out = {m: {} for m in modi}
    for v, p in VERSIONI.items():
        o = D.ordini(E_[v])[0]
        for m in modi: out[m][v] = corsa(D, o, p["H"], h, m)
    return out


def eventi_tutti(D): return {v: D.eventi(p["soglia"], p["testimone"]) for v, p in VERSIONI.items()}


def controlli():
    D = Dati(); T = D.T; out = {}; rng = np.random.default_rng(SEME)
    out["ammessi_coppie"] = int(D.senza_co.sum()); out["con_ordinaria"] = float(D.amm.sum() / D.senza_co.sum())
    out["titoli_ammessi"] = int(D.senza_co.any(0).sum()); out["titoli_ammessi_con_ordinaria"] = int(D.amm.any(0).sum())
    out["con_ordinaria_per_anno"] = {int(a): float(D.amm[T.cal.year == a].sum() / D.senza_co[T.cal.year == a].sum()) for a in range(2017, 2025)}
    mai = np.flatnonzero(D.amm.any(0)); tutti = pd.read_csv(dati.R / "dati" / "titoli_alpaca.csv", keep_default_na=False).set_index("simbolo").nome
    pd.DataFrame([dict(sim=T.sim[j], nome=D.nome[T.sim[j]][:110], ordinaria=D.co[j], nome_ordinaria=tutti.get(D.co[j], "")[:80]) for j in rng.choice(mai, 30, replace=False)]).to_csv(RIS / "controllo1_legami.csv", index=False)
    ev = eventi_tutti(D)
    for v, L in ev.items():
        o, persi = D.ordini(L)
        out[f"eventi_{v}"] = dict(totale=len(L), per_anno=pd.Series([T.cal[t].year for t, _, _ in L]).value_counts().sort_index().to_dict(), giorni=len({t for t, _, _ in L}), senza_barra_t1=persi,
                                  con_asta_t1=int(sum(T.AP[e, x[0]] > 0 for e, l in o.items() for x in l)))
    c = K.cedole(); S = []
    for i in rng.choice(len(ev["V0"]), min(30, len(ev["V0"])), replace=False):
        t, j, caduta = ev["V0"][i]; s = T.sim[j]; g = T.cal[t]; x = c[(c.sim == s) & (c.g < g)].sort_values("g").tail(6)
        passo = float(x.g.diff().dt.days.median()) if len(x) > 2 else np.nan; da = (g - x.g.iloc[-1]).days if len(x) else np.nan
        mm = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|percent)", D.nome[s], re.I); cedola = float(x.importo.iloc[-1]) if len(x) else (float(mm.group(1)) * 25 / 400 if mm else np.nan)
        calo = float(T.prima[t, j] - T.C[t, j]); asta = T.AP[t, j]
        periodo = 30.4 if passo < 45 else 91.3
        dove = bool(len(x) == 0 or min(abs(da - k * periodo) for k in (1, 2, 3)) <= (4 if periodo < 45 else 11))
        simile = bool(cedola == cedola and 0.7 <= calo / cedola <= 1.5)
        S.append(dict(sim=s, giorno=str(g.date()), prima=float(T.prima[t, j]), chiusura=float(T.C[t, j]), calo_dollari=round(calo, 3), cedola_attesa=cedola, giorni_dall_ultima=da, passo=passo, asta=float(asta),
                      ultime_cedole=" ".join(str(d.date()) for d in x.g.tail(4)), caduta_contro_pff=caduta, ordinaria_contro_spy=float(D.X1[t, j]), controvalore=float(T.C[t, j] * T.V[t, j]),
                      sospetto_cedola=bool(dove and simile), sospetto_stampa=bool(asta > 0 and abs(T.C[t, j] / asta - 1) > 0.02)))
    pd.DataFrame(S).to_csv(RIS / "controllo2_eventi.csv", index=False)
    out["sospetti_cedola"] = sum(x["sospetto_cedola"] for x in S); out["sospetti_stampa"] = sum(x["sospetto_stampa"] for x in S)
    out["data_massima"] = str(T.cal.max().date())
    json.dump(out, open(RIS / "controlli.json", "w"), indent=1, default=int)
    for k, v in out.items(): print(k, v)


def scarto():
    D = Dati(); o = D.ordini(D.eventi(0.03, True))[0]; casi = [(x[0], e) for e, L in o.items() for x in L]
    d = K.mezzo_scarto(D.T, casi, SEME); d.to_csv(RIS / "scarto_casi.csv", index=False); m = float(d.mezzo.median())
    json.dump(dict(casi_possibili=len(set(casi)), estratti=len(d), con_quotazione=int(d.mezzo.notna().sum()), mediana=m, media=float(d.mezzo.mean()), quartili=[float(d.mezzo.quantile(.25)), float(d.mezzo.quantile(.75))], usato=max(m, 0.0025)), open(RIS / "scarto.json", "w"), indent=1)
    print(open(RIS / "scarto.json").read())


def sesta(t):
    """Guadagno in dollari della gamba (spese, cedole, debito) senza le 10 operazioni migliori."""
    return float(t.dollari.sum() - t.dollari.nlargest(10).sum())


def rimescola(D, ev, rng):
    out = {}; T = D.T
    for v, L in ev.items():
        nuovi = []
        for t, j, caduta in L:
            pool = np.flatnonzero(D.amm[t]); pool = pool[pool != j]
            if len(pool): nuovi.append((t, int(rng.choice(pool)), caduta))
        out[v] = nuovi
    return out


def lettura(D, ev, h, spy_r, cont, altre=((), ()), modi=("riferimento", "doppie")):
    S = tutte(D, ev, h, modi)
    return (S, *K.valuta(S["riferimento"], S["doppie"], spy_r, cont, N_VERSIONI, *altre))


def corri():
    try:
        D = Dati(); T = D.T; h = json.load(open(RIS / "scarto.json"))["usato"]; ev = eventi_tutti(D)
        idx = T.cal[T.i0:]; spy_r = (pd.Series(T.spy, index=T.cal).pct_change()).loc[idx]; cont = contanti_giornalieri(idx)
        S, Mis, sh, sh_d = lettura(D, ev, h, spy_r, cont, modi=("riferimento", "doppie", "aste"))
        for x in S["riferimento"].values(): vault.controlla_serie(x[0])
    except Exception:
        for v, p in VERSIONI.items(): K.registra(QUI, "201", v, p, {}, "FALLITA", traceback.format_exc(limit=4).replace("\n", " | ")[:500])
        raise
    extra = {}
    for v, s in S["riferimento"].items():
        t = K.tabella_operazioni(T, s[3]); t.to_csv(RIS / f"operazioni_{v}.csv", index=False)
        a = S["aste"][v]; ta = K.tabella_operazioni(T, a[3]); ta.to_csv(RIS / f"operazioni_aste_{v}.csv", index=False)
        dic = t.entrata.str[5:7] == "12"
        extra[v] = dict(sopra_pff=K.con_errore(t, "sopra_pff"), netto=K.con_errore(t, "netto"), netto_mediana=float(t.netto.median()), sopra_pff_mediana=float(t.sopra_pff.median()), vinte=float((t.netto > 0).mean()),
                        dollari=float(t.dollari.sum()), dollari_senza_10=sesta(t), dieci_migliori=float(t.dollari.nlargest(10).sum()), interessi=float(t.interesse.sum()), aperte=sum(p["aperta"] for p in s[3]),
                        forzate=int(t.forzata.sum()), con_asta_entrata=float(t.asta_entrata.mean()), con_asta_uscita=float(t.asta_uscita.mean()), cedole_incassate=int((t.cedole > 0).sum()),
                        dicembre=K.con_errore(t[dic], "sopra_pff"), non_dicembre=K.con_errore(t[~dic], "sopra_pff"),
                        per_anno={a_: dict(n=len(g), sopra_pff=float(g.sopra_pff.mean()), netto=float(g.netto.mean()), dollari=float(g.dollari.sum())) for a_, g in t.groupby(t.entrata.str[:4])},
                        aste=dict(annuo=K.annuo(a[0]), discesa=K.discesa(a[0]), operazioni=len(a[3]), sopra_pff=K.con_errore(ta, "sopra_pff"), netto=K.con_errore(ta, "netto"), sharpe_oc=K.sharpe_oc(a[0], cont)))
    for v, r in Mis.items():
        x = extra[v]; r["sopra_pff"] = x["sopra_pff"]["media"]; r["sopra_pff_errore"] = x["sopra_pff"]["errore"]; r["dollari_senza_10"] = x["dollari_senza_10"]; r["annuo_aste"] = x["aste"]["annuo"]
        r["c6"] = bool(x["dollari_senza_10"] > 0); r["passa"] = all(r[f"c{i}"] for i in range(1, 7))
        K.registra(QUI, "201", v, dict(VERSIONI[v], mezzo_scarto=h, peso=PESO, posti=POSTI), r, ("passa" if r["passa"] else "non passa") if v == "V0" else "solo riportata", "condizioni 1-6 " + "".join(str(int(r[f"c{i}"])) for i in range(1, 7)))
        K.registra(QUI, "201", v + "_aste", dict(VERSIONI[v], mezzo_scarto=h, asta=C_ASTA), dict(x["aste"] | dict(sopra_pff=x["aste"]["sopra_pff"]["media"], netto=x["aste"]["netto"]["media"], giorni=len(idx))), "senza peso", "stessa versione con le aste a 0,05%")
    anni = pd.DataFrame({v: s[0].groupby(idx.year).apply(K.comp) for v, s in S["riferimento"].items()} | {"SPY": spy_r.groupby(idx.year).apply(K.comp)}); anni.to_csv(RIS / "anni.csv")
    serie = pd.DataFrame({v: s[0] for v, s in S["riferimento"].items()} | {f"{v}_gamba": s[1] for v, s in S["riferimento"].items()} | {f"{v}_aperti": s[2] for v, s in S["riferimento"].items()} | {"SPY": spy_r, "contanti": cont})
    vault.controlla_serie(serie); serie.to_csv(RIS / "serie.csv.gz")
    intero = E.esame(S["riferimento"]["V0"][0], spy_r, contanti=cont, sharpe_versioni=sh, n_versioni=N_VERSIONI)
    json.dump(dict(versioni=Mis, operazioni=extra, esame_V0=intero, sharpe=sh, sharpe_differenze=sh_d), open(RIS / "misure.json", "w"), indent=1, default=float)
    rng = np.random.default_rng(SEME); Z = []
    for k in range(1, GIRI + 1):
        Sr, m, _, _ = lettura(D, rimescola(D, ev, rng), h, spy_r, cont); m = m["V0"]
        m["passa_1_5"] = all(m[f"c{i}"] for i in range(1, 6))
        Z.append(dict(giro=k, **{c: m[c] for c in ("annuo", "discesa", "annuo_in_piu", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "c1", "c2", "c3", "c4", "c5", "passa_1_5", "operazioni")}))
        K.registra(QUI, "201", f"rimescolati_{k}", dict(VERSIONI["V0"], titolo="a caso fra gli ammessi"), m, "passa 1-5" if m["passa_1_5"] else "non passa 1-5", "controllo a caso, non è una versione", SEME)
    Z = pd.DataFrame(Z); Z.to_csv(RIS / "rimescolati.csv", index=False)
    r = dict(giri=len(Z), passano=int(Z.passa_1_5.sum()), annuo_medio=float(Z.annuo.mean()), annuo_95=float(Z.annuo.quantile(.95)), annuo_V0=Mis["V0"]["annuo"], giri_sopra_V0=int((Z.annuo >= Mis["V0"]["annuo"]).sum()), operazioni_medie=float(Z.operazioni.mean()))
    json.dump(r, open(RIS / "rimescolati.json", "w"), indent=1)
    print(pd.DataFrame(Mis).T[["annuo", "annuo_spy", "discesa", "discesa_spy", "anni_sopra", "prob_sharpe_con_sconto", "prob_differenza_con_sconto", "annuo_alte", "c1", "c2", "c3", "c4", "c5", "c6"]].to_string())
    print(r)


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    {"controlli": controlli, "scarto": scarto, "corri": corri}[sys.argv[1]]()
