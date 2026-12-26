"""Prova 195: copertura e controlli 1-3, prima di ogni rendimento. Uso: python3 -m stock.ricerca.prova_195.controlli uno | altri"""
import json, sys, time
import numpy as np, pandas as pd, requests
from stock.ricerca.prova_195 import dati as A

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}; C = A.D / "concept"


def concetto(cik, tag):
    C.mkdir(exist_ok=True); f = C / f"{cik}_{tag}.json"
    if not f.exists():
        for k in range(4):
            time.sleep(1.0 + 3 * k); r = requests.get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/us-gaap/{tag}.json", headers=UA, timeout=60)
            if r.ok or r.status_code == 404: break
        if r.status_code != 404: r.raise_for_status()
        f.write_text(r.text if r.ok else "{}")
    return json.loads(f.read_text()).get("units", {}).get("USD", [])


def venti_concept(cik, giorno, d8k):
    """I 20 utili trimestrali rifatti da companyconcept (altro codice: durate vere, data di deposito), da t-4 indietro."""
    tri, anni = {}, {}
    for tag in ("ProfitLoss", "NetIncomeLoss"):                     # NetIncomeLoss scrive per ultimo
        for x in sorted(concetto(cik, tag), key=lambda z: (z["filed"], z["accn"])):
            if "start" not in x or x["filed"] > str(giorno.date()): continue
            a, b = pd.Timestamp(x["start"]), pd.Timestamp(x["end"]); n = (b - a).days
            fine = (b - pd.Timedelta(days=15)) + pd.offsets.MonthEnd(0)          # fine mese piu' vicina, come nei file della SEC
            if 70 <= n <= 120: tri[fine] = x["val"]
            elif 340 <= n <= 385 and x["form"].startswith("10-K"): anni[fine] = x["val"]
    def vicina(d, ins):
        c = [k for k in ins if abs((k - d).days) <= 20]; return min(c, key=lambda k: abs((k - d).days)) if c else None
    s = dict(tri)
    for f, v in sorted(anni.items()):
        tre = [vicina(f - pd.offsets.MonthEnd(k), tri) for k in (3, 6, 9)]
        if all(t is not None for t in tre): s[f] = v - sum(tri[t] for t in tre)
    c = [f for f in s if -5 <= (d8k - f).days <= 115]
    if not c: return None
    f0 = max(c); out = [s[f0]]; u = f0
    for k in range(1, 20):
        t = next((q for m in (3, 2, 4) if (q := vicina(u - pd.offsets.MonthEnd(m), s)) is not None), None)
        if t is None: return None
        out.append(s[t]); u = t
    return f0, np.array(out, float)


def uno():
    cal, calx = A.calendario(); E = pd.read_parquet(A.D / "attesi_V0.parquet"); E = E[(E.anno >= 2017) & E.punti.notna()]
    rng = np.random.default_rng(195); ciks = rng.choice(np.sort(E.cik.unique()), 30, replace=False); com = set(int(c) for c in ciks)
    soc = {c: A.Societa(x) for c, x in A.fatti().items() if c in com}; R = []
    for c in ciks:
        g = E[E.cik == c]; r = g.iloc[int(rng.integers(len(g)))]; T = A.chiusura(cal[r.d]); s = soc[int(c)].serie(T); seq = A.venti(s, int(r.mese)); mio = np.array([s[m] for m in seq])
        v = venti_concept(int(c), cal[r.d], r.prima_8k); riga = dict(cik=int(c), sim=r["sim"], giorno=str(cal[r.d].date()), punti=r.punti)
        if v is None: R.append(dict(riga, esito="non rifatto", valori_diversi=20, ordine_uguale=False, punti_rifatti=np.nan)); continue
        f0, z = v; p = pd.Series(z).rank().to_numpy(); q = pd.Series(mio).rank().to_numpy(); pz = float(p[[0, 4, 8, 12, 16]].mean())
        stessa = np.datetime64(f0, "D") == A.fine_mese(int(r.mese))
        R.append(dict(riga, esito="ok" if stessa and np.array_equal(p, q) else ("altro trimestre" if not stessa else "ordine diverso"), valori_diversi=int((np.abs(z - mio) > 0.5).sum()),
                      ordine_uguale=bool(stessa and np.array_equal(p, q)), punti_rifatti=pz))
    R = pd.DataFrame(R); R.to_csv(A.QUI / "controllo1.csv", index=False)
    print("controllo 1: ordine identico", int(R.ordine_uguale.sum()), "su 30 | punteggio uguale", int((abs(R.punti - R.punti_rifatti) < 1e-9).sum()), "| valori tutti uguali", int((R.valori_diversi == 0).sum()))
    print(R[~R.ordine_uguale].to_string(index=False))


def altri():
    cal, calx = A.calendario(); tutto = {}
    for v in A.VERSIONI:
        E = pd.read_parquet(A.D / f"attesi_{v}.parquet"); tutto[v] = E
    E = tutto["V0"]; E17 = E[(E.anno >= 2016) & (E.anno <= 2024)]
    cop = E17.groupby("anno").agg(attesi=("cik", "size"), con_punteggio=("punti", "count"), alti=("alto", "sum"))
    cop["quota"] = (cop.con_punteggio / cop.attesi).round(3); cop["alti_gia_usciti"] = E17[E17.alto].groupby("anno").gia_uscito.sum(); cop.to_csv(A.QUI / "copertura.csv"); print(cop.to_string())
    for v, X in tutto.items():
        X = X[(X.anno >= 2017) & (X.anno <= 2024)]; print(v, "quota minima per anno", round(X.groupby("anno").punti.apply(lambda s: s.notna().mean()).min(), 3), "alti minimi per anno", int(X.groupby("anno").alto.sum().min()))
    J = E[(E.anno >= 2017) & (E.anno <= 2024) & E.mese.notna()]; J = J[J.i < len(cal) + 20]
    vero = J.vero.map(lambda t: np.nan if pd.isna(t) else calx.searchsorted(t.normalize())); dist = (vero - J.i).abs(); noto = J.i + 60 < len(cal)
    ha = vero.notna() & (vero - J.i <= 40)
    print("controllo 2: entro 5 sedute, fra gli annunci veri (entro 40 sedute dalla attesa):", round(float((dist[ha] <= 5).mean()), 4), "su", int(ha.sum()),
          "| contando i mancati:", round(float((dist[noto] <= 5).mean()), 4), "su", int(noto.sum()), "| senza limite di 40:", round(float((dist[vero.notna()] <= 5).mean()), 4))
    for v, X in tutto.items():
        T = pd.Series([A.chiusura(cal[d]) for d in X.d], index=X.index)
        assert (X.d < len(cal)).all() and (T <= pd.Timestamp("2024-12-31 16:00")).all()
    S = E[E.alto & (E.anno >= 2017) & (E.anno <= 2024)]; g = pd.Series([calx[e] for e in S.e])
    mesi = g.groupby([g.dt.year, g.dt.month]).size().unstack(fill_value=0); mesi.to_csv(A.QUI / "conteggi_mesi.csv"); print("alti per anno e mese (V0)"); print(mesi.to_string())


if __name__ == "__main__": {"uno": uno, "altri": altri}[sys.argv[1]]()
