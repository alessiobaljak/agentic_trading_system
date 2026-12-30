"""Prova 250, passo 0: quote estere di ogni 10-K, universo di ogni fine mese, conteggi. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_250.dati -> dati/p250/{quote,universo}.parquet e prova_250/passo0.json"""
import glob, json, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import legame as LG
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_214.dati import lega, vietati                 # solo codice: legame sul pannello, nomi di fondi e titoli non ordinari
from stock.ricerca.prova_250.paesi import SOLO_STATI, STATI_CODICI
from stock.ricerca.prova_250.scarica import VOCI

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
D = DATI / "p250"
FINE = pd.Timestamp("2024-12-31")
INTERNAZIONALE = re.compile(r"(?i)^(total)?(non[._]?u\.?s|nonunitedstates|nondomestic|international|foreign|outside|overseas)|^(countries)?otherthan(the)?(unitedstates|us)")
CODICI_PAESE = {}
REGIONE = {}                                                            # paese senza fondo -> zona che lo contiene
for zona, nomi in {"EU": "NL IE BE PL RU NO SE DK FI PT GR CZ HU RO AT LU BG UA SK IS netherlands ireland belgium poland russia norway sweden denmark finland austria greece",
                   "AS": "MY ID TH PH VN PK NZ israel malaysia indonesia thailand philippines vietnam newzealand",
                   "LA": "CL AR CO PE VE CR PA GT DO EC UY argentina chile colombia peru"}.items():
    for n in nomi.split():
        REGIONE[n.lower()] = zona
REGIONE_FONDO = {"EWG": "EU", "EWU": "EU", "EWQ": "EU", "EWI": "EU", "EWP": "EU", "EWL": "EU", "EWJ": "AS", "MCHI": "AS", "EWA": "AS", "EWY": "AS",
                 "EWT": "AS", "EWH": "AS", "EWS": "AS", "INDA": "AS", "EWZ": "LA", "EWW": "LA", "EWC": "CA", "EZA": "AF"}
ZONA_CONTIENE = {"VGK": {"EU"}, "VPL": {"AS"}, "ILF": {"LA"}, "EEM": {"EM"}}
EMERGENTI = {"MCHI", "INDA", "EWZ", "EWW", "EWT", "EWY", "EZA"}


def contiene(zona_membro, fondo_zona, altri):
    """Una zona contiene un paese elencato? altri = righe (membro, classe, fondo) degli altri membri."""
    for m, c, f in altri:
        if c == "usa" and re.search(r"(?i)northamerica|americas|northandsouth", zona_membro) and re.fullmatch(r"(?i)us|usa|unitedstates.{0,3}", m):
            return True
        if c not in ("paese", "esterno"):
            continue
        r = REGIONE_FONDO.get(f) or REGIONE.get(m.lower())
        if c == "usa":
            continue
        if fondo_zona == "EEM" and f in EMERGENTI:
            return True
        if r and r in ZONA_CONTIENE.get(fondo_zona, set()):
            return True
        if re.search(r"(?i)northamerica|americas", zona_membro) and r in ("CA", "LA"):
            return True
    return False


def quote():
    T = pd.read_csv(QUI / "paesi.csv", keep_default_na=False).set_index("membro")[["classe", "fondo"]]
    classi = {m: (c, f) for m, c, f in T.itertuples()}
    s = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(D / "sub_*.parquet")))]).drop_duplicates("adsh")
    n = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(D / "num_*.parquet")))])
    n = n.merge(s[["adsh", "period"]], on="adsh")
    n = n[n.ddate == n.period].sort_values("iprx").drop_duplicates(["adsh", "tag", "uom", "membro"])
    ha_righe = set(n.adsh)
    R, conta = [], {"senza_membri": 0, "senza_totale": 0, "tolti_internazionali": 0, "tolte_zone": 0, "scartati_oltre_105": 0, "voce": {}}
    ordine = {v: i for i, v in enumerate(VOCI)}
    for adsh, x in n.groupby("adsh", sort=False):
        m = x[(x.membro != "") & (x.value > 0)]
        if m.empty:
            conta["senza_membri"] += 1
            continue
        tot = x[(x.membro == "") & (x.value > 0)]
        scelta = None
        for tag, uom in sorted(set(zip(m.tag, m.uom)), key=lambda k: (ordine[k[0]], k[1] != "USD")):
            t = tot[(tot.tag == tag) & (tot.uom == uom)]
            if len(t):
                scelta = (tag, uom, t.value.iloc[0])
                break
        if scelta is None:
            for tag, uom in sorted(set(zip(m.tag, m.uom)), key=lambda k: (ordine[k[0]], k[1] != "USD")):
                t = tot[tot.uom == uom].assign(o=lambda d: d.tag.map(ordine)).sort_values("o")
                if len(t):
                    scelta = (tag, uom, t.value.iloc[0])
                    break
        if scelta is None:
            conta["senza_totale"] += 1
            continue
        tag, uom, totale = scelta
        conta["voce"][tag] = conta["voce"].get(tag, 0) + 1
        y = m[(m.tag == tag) & (m.uom == uom)]
        stati = len(set(y.membro) & SOLO_STATI) >= 2
        righe = []
        for mem, v in zip(y.membro, y.value):
            c, f = classi[mem]
            if stati and mem in STATI_CODICI:
                c, f = "usa", ""
            if c != "ignora":
                righe.append((mem, c, f, v / totale))
        if sum(r[3] for r in righe) > 1.05:
            prima = len(righe)
            righe = [r for r in righe if not (r[1] == "esterno" and INTERNAZIONALE.search(r[0]))]
            conta["tolti_internazionali"] += len(righe) < prima
        if sum(r[3] for r in righe) > 1.05:
            tre = [r[:3] for r in righe]
            via = {r[0] for r in righe if (r[1] == "zona" or (r[1] == "usa" and re.search(r"(?i)northamerica|americas|northandsouth", r[0])))
                   and contiene(r[0], r[2], [q for q in tre if q[0] != r[0] and q[1] != "zona"])}
            righe = [r for r in righe if r[0] not in via]
            conta["tolte_zone"] += bool(via)
        if not righe or sum(r[3] for r in righe) > 1.05:
            conta["scartati_oltre_105"] += 1
            continue
        for mem, c, f, q in righe:
            R.append((adsh, mem, f, q))
    Q = pd.DataFrame(R, columns=["adsh", "membro", "fondo", "quota"])
    # i 10-K che contano: tutti gli originali, le rettifiche solo se portano voci di ricavo
    s = s[(s.form == "10-K") | s.adsh.isin(ha_righe)].copy()
    s["cik"] = s.cik.astype("int64")
    s["accettato"] = pd.to_datetime(s.accepted, errors="coerce")
    s["periodo"] = pd.to_datetime(s.period, format="%Y%m%d", errors="coerce")
    s = s.dropna(subset=["accettato", "periodo"])
    s = s[s.accettato < FINE + pd.Timedelta(days=1)]
    est = Q[Q.fondo != ""].groupby("adsh").quota.sum()
    s["estero"] = s.adsh.map(est)
    s["ha_dati"] = s.adsh.isin(set(Q.adsh))
    s.loc[s.ha_dati, "estero"] = s.loc[s.ha_dati, "estero"].fillna(0.0)
    return s[["adsh", "cik", "name", "form", "accettato", "periodo", "estero", "ha_dati"]], Q, conta


def pannello():
    d = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo", "col", "data", "o_a", "c_a", "c_r", "v_a", "dollari"])
    d = d[(d.data <= FINE) & (d.v_a > 0) & (d.c_a > 0) & (d.c_r > 0) & (d.o_a > 0)]
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    cal = y.index[(y.index >= "2016-01-04") & (y.index <= FINE)]
    d = d[~d.simbolo.isin(vietati()) & d.simbolo.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?")]
    return d, cal, y


if __name__ == "__main__":
    S, Q, conta = quote()
    S.to_parquet(D / "filings.parquet", index=False)
    Q.to_parquet(D / "quote.parquet", index=False)
    print("moduli", len(S), "con quote", int(S.ha_dati.sum()), {k: v for k, v in conta.items() if k != "voce"}, flush=True)
    d, cal, y = pannello()
    CR = d.pivot(index="data", columns="col", values="c_r").reindex(cal)
    L = lega(CR)
    L.to_parquet(D / "legame_pannello.parquet", index=False)
    print("legame:", L.tipo.value_counts().to_dict(), flush=True)
    dol = d.pivot(index="data", columns="col", values="dollari").reindex(cal)
    media = dol.fillna(0).rolling(63).mean()
    fine = pd.Series(cal, index=cal.to_period("M")).groupby(level=0).max()
    fine = fine[(cal.get_indexer(fine) >= 62) & (fine.index <= pd.Period("2024-11"))]
    x = media.loc[fine.to_numpy()].stack().rename("dol").reset_index()
    x.columns = ["g", "sim", "dol"]
    px = CR.loc[fine.to_numpy()].stack().rename("grezzo").reset_index()
    px.columns = ["g", "sim", "grezzo"]
    x = x.merge(px, on=["g", "sim"])
    x = x[(x.grezzo >= 5) & (x.dol > 0)].reset_index(drop=True)
    x = LG.attacca(x, L)
    # quanto delle 1000 piu' scambiate resta senza societa'
    pos = x.groupby("g").dol.rank(ascending=False)
    senza = float(x[pos <= 1000].cik.isna().mean())
    nomi_senza = x[(pos <= 1000) & x.cik.isna()].sim.str.split("~").str[0].value_counts().head(30).to_dict()
    x = x[x.cik.notna()].copy()
    x["cik"] = x.cik.astype("int64")
    x = x.sort_values(["g", "dol", "sim"], ascending=[True, False, True]).drop_duplicates(["g", "cik"])
    f = S.sort_values(["periodo", "accettato"]).reset_index(drop=True)
    per_cik = {c: z for c, z in f.groupby("cik")}
    righe = []
    for r in x.itertuples(index=False):
        z = per_cik.get(r.cik)
        if z is None:
            continue
        chiusura = r.g + pd.Timedelta(hours=16)
        v = z[(z.accettato <= chiusura) & (z.accettato >= r.g - pd.DateOffset(months=18))]
        if len(v):
            u = v.iloc[-1]
            righe.append((r.g, r.sim, r.cik, r.dol, r.grezzo, u.adsh, u.estero, bool(u.ha_dati)))
    U = pd.DataFrame(righe, columns=["g", "sim", "cik", "dol", "grezzo", "adsh", "estero", "ha_dati"])
    U = U.sort_values(["g", "dol", "sim"], ascending=[True, False, True])
    U = U.groupby("g").head(1000).copy()
    U["posto"] = U.groupby("g").cumcount()
    U["ammessa"] = U.ha_dati & (U.estero >= .2 - 1e-9)
    U.to_parquet(D / "universo.parquet", index=False)
    n = U.groupby("g").ammessa.sum()
    dal17 = n[n.index >= "2017-01-01"]
    E = U[U.ammessa].merge(Q[Q.fondo != ""], on="adsh")
    passo0 = {
        "archivi": [json.loads(l) for l in open(D / "passo0_archivi.jsonl")],
        "conteggi_quote": conta, "moduli_10K": len(S), "moduli_con_quote": int(S.ha_dati.sum()),
        "legame": L.tipo.value_counts().to_dict(), "quota_top1000_per_scambi_senza_societa": senza, "senza_societa_frequenti": nomi_senza,
        "universo_per_mese": {str(k.date()): int(v) for k, v in U.groupby("g").size().items()},
        "ammesse_per_mese": {str(k.date()): int(v) for k, v in n.items()},
        "dal_2017_mesi": int(len(dal17)), "dal_2017_mesi_sotto_150": int((dal17 < 150).sum()),
        "quota_con_dati_per_anno": {int(a): float(z.ha_dati.mean()) for a, z in U.groupby(U.g.dt.year)},
        "quota_ammesse_per_anno": {int(a): float(z.ammessa.mean()) for a, z in U.groupby(U.g.dt.year)},
        "quota_estera_in_ACWX": float(E.quota[E.fondo == "ACWX"].sum() / E.quota.sum()),
        "membri_esteri_in_ACWX": float((E.fondo == "ACWX").mean()),
        "quota_estera_per_fondo": {k: round(float(v), 4) for k, v in (E.groupby("fondo").quota.sum() / E.quota.sum()).sort_values(ascending=False).items()},
    }
    (QUI / "passo0.json").write_text(json.dumps(passo0, indent=1))
    print("senza societa' nelle 1000:", round(senza, 3), list(nomi_senza)[:20])
    print("universo min/max", min(passo0["universo_per_mese"].values()), max(passo0["universo_per_mese"].values()), "ammesse min/med/max", int(n.min()), int(n.median()), int(n.max()))
    print("dal 2017 mesi", len(dal17), "sotto 150:", int((dal17 < 150).sum()))
    print("con dati", passo0["quota_con_dati_per_anno"])
    print("ACWX", passo0["quota_estera_in_ACWX"], passo0["quota_estera_per_fondo"])
