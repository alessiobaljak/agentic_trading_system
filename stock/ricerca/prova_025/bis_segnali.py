"""Prova 25 bis: somiglianze, cambiatori, cesta (pesi) e i controlli 1 e 4. NESSUN rendimento: solo chiusure non rettificate x volume per i pesi.
Letture: AMBIGUITA_BIS.md. Uso: python3 -m stock.ricerca.prova_025.bis_segnali somiglianze | controlli"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_184.prova import legame
from stock.ricerca.vault import FINE_SVILUPPO

QUI = Path(__file__).parent; RIS = QUI / "risultati_bis"; DATI = QUI.parent / "dati"; D = DATI / "p025bis"; NY = "America/New_York"
GIORNO = np.timedelta64(1, "D"); TAVOLE = {"500": "p176_500_sviluppo", "1500": "p176_sviluppo"}
VERSIONI = {"V0": ("R", "cos", "500"), "V1": ("T", "cos", "500"), "V2": ("T", "jac", "500"), "V3": ("R", "cos", "1500")}
TETTO = 0.05


# ------------------------------------------------------------------ somiglianze
def coppie(cik, t):
    """Per ogni documento (ordinati per ora) l'indice del più recente della stessa società accettato 275-455 giorni prima, o -1."""
    prec = np.full(len(cik), -1); visti = {}
    for i in range(len(cik)):
        for j in reversed(visti.get(cik[i], [])):
            eta = (t[i] - t[j]) / GIORNO
            if eta > 455: break
            if eta >= 275: prec[i] = j; break
        visti.setdefault(cik[i], []).append(i)
    return prec


def coseno(ka, na, kb, nb, df, N):
    wa = na * np.log((1 + N) / (1 + df[ka])); wb = nb * np.log((1 + N) / (1 + df[kb]))
    _, a, b = np.intersect1d(ka, kb, assume_unique=True, return_indices=True)
    d = np.sqrt((wa @ wa) * (wb @ wb))
    return float(wa[a] @ wb[b] / d) if d > 0 else np.nan


def jaccard(ka, kb, df, N):
    ka, kb = ka[df[ka] <= 0.9 * N], kb[df[kb] <= 0.9 * N]
    comuni = len(np.intersect1d(ka, kb, assume_unique=True)); tutte = len(ka) + len(kb) - comuni
    return comuni / tutte if tutte else np.nan


def leggi_documenti(p):
    """Documenti 2014 (bilanci2_2014) e 2015-2024 (bilanci2), una volta ciascuno."""
    F = sorted(glob.glob(str(DATI / "bilanci2_2014" / "pezzo_*.parquet"))) + sorted(glob.glob(str(DATI / "bilanci2" / "pezzo_*.parquet")))
    d = pd.concat([x[x.parte == p] for x in (pd.read_parquet(f) for f in F)], ignore_index=True)
    return d.drop_duplicates("acc").sort_values(["utc", "acc"], kind="stable").reset_index(drop=True)


def firmatari(d):
    """Una riga per società firmataria e documento (depositi comuni). `doc` = posizione del documento."""
    dep = pd.read_parquet(DATI / "depositi_sec" / "depositi.parquet", columns=["cik", "acc", "form"])
    dep = dep[(dep.form == "10-K") & dep.acc.isin(set(d.acc))][["cik", "acc"]]
    base = d[["cik", "acc"]]
    r = pd.concat([base, dep], ignore_index=True).drop_duplicates(["cik", "acc"])
    pos = pd.Series(np.arange(len(d)), index=d.acc.to_numpy())
    r["doc"] = r.acc.map(pos).astype(int)
    return r.sort_values(["doc", "cik"]).reset_index(drop=True)


def parte_somiglianze(p):
    d = leggi_documenti(p)
    parole = [np.frombuffer(b, "uint32") for b in d.parole]; conti = [np.frombuffer(b, "uint32").astype("float64") for b in d.conti]
    voc = np.unique(np.concatenate(parole)); idx = [np.searchsorted(voc, k).astype("int32") for k in parole]
    t = d.utc.to_numpy().astype("datetime64[ns]"); pieno = d.n.to_numpy() > 0
    f = firmatari(d); doc = f.doc.to_numpy(); q = coppie(f.cik.to_numpy(), t[doc]); prec = np.where(q >= 0, doc[np.maximum(q, 0)], -1)
    di = {}
    for r, i in enumerate(doc): di.setdefault(int(i), []).append(r)
    df = np.zeros(len(voc), "int32"); N = 0; dentro = 0; fuori = 0; cos = np.full(len(f), np.nan); jac = np.full(len(f), np.nan)
    for i in range(len(d)):
        while dentro < len(d) and t[dentro] < t[i]:
            if pieno[dentro]: df[idx[dentro]] += 1; N += 1
            dentro += 1
        while fuori < dentro and t[fuori] < t[i] - 365 * GIORNO:
            if pieno[fuori]: df[idx[fuori]] -= 1; N -= 1
            fuori += 1
        fatti = {}
        for r in di.get(i, []):
            j = int(prec[r])
            if j < 0 or not pieno[i] or not pieno[j] or N < 1: continue
            if j not in fatti: fatti[j] = (coseno(idx[i], conti[i], idx[j], conti[j], df, N), jaccard(idx[i], idx[j], df, N) if p == "T" else np.nan)
            cos[r], jac[r] = fatti[j]
    out = f[["cik", "acc"]].copy(); out["utc"] = d.utc.to_numpy()[doc]; out["n"] = d.n.to_numpy()[doc]; out["prec"] = prec
    out["coppia"] = (prec >= 0) & pieno[doc] & np.where(prec >= 0, pieno[np.maximum(prec, 0)], False); out["cos"] = cos; out["jac"] = jac
    print(p, "documenti", len(d), "righe società-documento", len(out), "coppie", int(out.coppia.sum()), flush=True); return out


def somiglianze():
    D.mkdir(exist_ok=True)
    for p in "RT": parte_somiglianze(p).to_parquet(D / f"somiglianze_{p}.parquet")


# ------------------------------------------------------------------ cambiatori
def cambiatori(s, val):
    """val = somiglianze (NaN senza coppia), s ordinata per ora. Cambiatore se sotto il 20° percentile delle coppie dei 365 giorni prima
    (almeno 100; ogni coppia distinta di documenti conta una volta, anche se vale per più società)."""
    t = s.utc.to_numpy().astype("datetime64[ns]"); v = np.asarray(val, float); out = np.zeros(len(s), bool); poche = 0
    primo = ~s.duplicated(["acc", "prec"]).to_numpy() if "prec" in s.columns else np.ones(len(s), bool)
    base = np.where(primo, v, np.nan)
    for i in np.flatnonzero(~np.isnan(v)):
        a, b = np.searchsorted(t, t[i] - 365 * GIORNO, "left"), np.searchsorted(t, t[i], "left")
        w = base[a:b]; w = w[~np.isnan(w)]
        if len(w) < 100: poche += 1; continue
        out[i] = v[i] < np.quantile(w, 0.2)
    return out, poche


def stato(s, camb, cik, g):
    """Per ogni riga (società cik, giorno g): l'ultimo 10-K accettato entro le 15:30 di New York di g, se ha al massimo 455 giorni.
    Torna (ha coppia, è cambiatore)."""
    ny = s.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None).astype("datetime64[ns]")
    a = pd.DataFrame({"t": ny.to_numpy(), "cik": s.cik.to_numpy(), "coppia": s.coppia.to_numpy(float), "camb": np.asarray(camb, float)}).sort_values("t", kind="stable")
    z = pd.DataFrame({"taglio": pd.DatetimeIndex(g).astype("datetime64[ns]") + pd.Timedelta(hours=15, minutes=30), "cik": np.asarray(cik, "int64"), "i": np.arange(len(g))}).sort_values("taglio", kind="stable")
    r = pd.merge_asof(z, a, left_on="taglio", right_on="t", by="cik", tolerance=pd.Timedelta(days=455)).sort_values("i")
    return r.coppia.fillna(0).to_numpy(bool), r.camb.fillna(0).to_numpy(bool)


# ------------------------------------------------------------------ cesta
def pesi_tetto(m, tetto=TETTO):
    """Proporzionali a m, nessuno oltre il tetto, l'eccesso ridistribuito in proporzione. Somma 1."""
    m = np.nan_to_num(np.asarray(m, float)); w = m / m.sum(); fermi = np.zeros(len(w), bool)
    for _ in range(100):
        oltre = (w > tetto + 1e-12) & ~fermi
        if not oltre.any(): break
        fermi |= oltre; resto = 1 - tetto * fermi.sum()
        w = np.where(fermi, tetto, m * resto / m[~fermi].sum())
    return w


def controvalore(simboli, cal):
    """Mediana a 252 sedute, fino al giorno prima, di chiusura non rettificata x volume (almeno 20 giorni)."""
    d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(D / "barre" / "raw_*.parquet")))])
    assert d.g.max() <= FINE_SVILUPPO
    x = d.assign(dv=d.c * d.v).drop_duplicates(["g", "sim"]).pivot(index="g", columns="sim", values="dv")
    return x.reindex(index=cal, columns=simboli).astype("float64").rolling(252, min_periods=20).median().shift(1)


def decisioni(u):
    """Una riga per titolo dell'universo all'ultima seduta di ogni mese: g, sim, cik."""
    Z = pd.read_parquet(DATI / f"{TAVOLE[u]}.parquet", columns=["g", "sim"])
    cal = calendario(); fine = pd.Series(cal, index=cal).groupby(cal.to_period("M")).max()
    Z = Z[Z.g.isin(set(fine)) & (Z.g < cal[-1])].reset_index(drop=True); Z["cik"] = legame(Z); return Z


def calendario():
    d = pd.concat([pd.read_parquet(f, columns=["sim", "g"]) for f in sorted(glob.glob(str(D / "barre" / "raw_*.parquet")))])
    return pd.DatetimeIndex(sorted(d.g.unique()))


def controlli():
    S = {p: pd.read_parquet(D / f"somiglianze_{p}.parquet") for p in "RT"}
    C = {}
    for v, (p, mis, u) in VERSIONI.items():
        if (p, mis) not in C: C[(p, mis)] = cambiatori(S[p], S[p][mis])
    cal = calendario()
    # voce dei rischi trovata, per anno
    voce = S["R"].drop_duplicates("acc").pipe(lambda z: z.groupby(z.utc.dt.year).n.apply(lambda x: float((x > 0).mean())))
    cop, quote, settori, righe = [], [], [], {}
    sic = pd.read_csv(DATI / "p184" / "settori.csv", dtype=str, keep_default_na=False); sic = {int(c): v.zfill(4)[:2] for c, v in zip(sic.cik, sic.sic) if v}
    def divisione(x):
        if not x: return "senza codice"
        n = int(x)
        for a, b, nome in ((1, 9, "agricoltura"), (10, 14, "miniere e petrolio"), (15, 17, "costruzioni"), (20, 39, "industria manifatturiera"), (40, 49, "trasporti e servizi pubblici"),
                           (50, 51, "ingrosso"), (52, 59, "dettaglio"), (60, 67, "finanza e immobili"), (70, 89, "servizi"), (91, 99, "pubblica amministrazione")):
            if a <= n <= b: return nome
        return "altro"
    for u in TAVOLE:
        Z = decisioni(u); med = controvalore(sorted(Z.sim.unique()), cal)
        Z["m"] = med.to_numpy()[cal.get_indexer(Z.g), med.columns.get_indexer(Z.sim)]
        senza_peso = int(Z.m.isna().sum()); Z["w"] = 0.0
        for g, ix in Z.groupby("g").indices.items(): Z.iloc[ix, Z.columns.get_loc("w")] = pesi_tetto(Z.m.iloc[ix])
        righe[u] = dict(righe=len(Z), con_societa=float((Z.cik >= 0).mean()), senza_peso=senza_peso, prima=str(Z.g.min().date()), ultima=str(Z.g.max().date()))
        anno = Z.g.dt.year
        for v, (p, mis, uu) in VERSIONI.items():
            if uu != u: continue
            ha, camb = stato(S[p], C[(p, mis)][0], Z.cik, Z.g)
            x = pd.DataFrame({"g": Z.g, "w": Z.w, "ha": ha, "camb": camb, "sim": Z.sim, "cik": Z.cik})
            m = x.assign(wh=x.w * x.ha, wc=x.w * x.camb).groupby("g").agg(peso_coppia=("wh", "sum"), quota_titoli=("camb", "mean"), peso_cambiatori=("wc", "sum"), titoli=("camb", "size"), cambiatori=("camb", "sum"), con_coppia=("ha", "mean"))
            a = m.groupby(m.index.year).mean()
            for y, r in a.iterrows(): cop.append(dict(versione=v, universo=u, parte=p, anno=y, peso_con_coppia=r.peso_coppia, titoli_con_coppia=r.con_coppia, voce_trovata=float(voce.loc[y]) if p == "R" else 1.0))
            for g, r in m.iterrows(): quote.append(dict(versione=v, g=str(g.date()), titoli=int(r.titoli), cambiatori=int(r.cambiatori), quota=r.quota_titoli, peso=r.peso_cambiatori))
            c = x[x.camb]; due = c.cik.map(sic); divi = due.map(lambda s: divisione(s) if isinstance(s, str) else "senza codice")
            tutti = x.cik.map(sic).map(lambda s: divisione(s) if isinstance(s, str) else "senza codice")
            for nome, n in divi.value_counts().items(): settori.append(dict(versione=v, settore=nome, quota_dei_cambiatori=n / len(c), quota_dell_universo=float((tutti == nome).mean())))
            per_mese = c.assign(s=divi.to_numpy()).groupby("g").s.agg(lambda s: s.value_counts().iloc[0] / len(s))
            righe[f"{v}_mesi_un_settore_oltre_meta"] = f"{int((per_mese > 0.5).sum())} su {len(per_mese)}"
            righe[f"{v}_sic2_massimo"] = {k: round(float(q), 3) for k, q in (due.value_counts().head(3) / len(c)).items()}
            righe[f"{v}_documenti_con_meno_di_100_coppie"] = C[(p, mis)][1]
    cop = pd.DataFrame(cop); cop.to_csv(RIS / "controllo_copertura_completi.csv", index=False); pd.DataFrame(quote).to_csv(RIS / "controllo_cambiatori_mese_completi.csv", index=False)
    pd.DataFrame(settori).to_csv(RIS / "controllo_cambiatori_settore_completi.csv", index=False)
    voce.rename("quota_con_voce").to_csv(RIS / "controllo_voce_rischi_completi.csv")
    pd.Series(righe, dtype=object).to_json(RIS / "controllo_universo_completi.json", indent=1, force_ascii=False)
    print(cop.pivot(index="anno", columns="versione", values="peso_con_coppia").round(3).to_string()); print(righe)


if __name__ == "__main__": {"somiglianze": somiglianze, "controlli": controlli}[sys.argv[1]]()
