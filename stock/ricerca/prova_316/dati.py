"""Universo di marzo (2016-2024), abbinamento comitati-società e numero di candidati. Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_316.dati universo | nomi | segnale | controllo"""
import json, re, sys, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.prova_288.universo import conti, FONDI
from stock.ricerca.prova_288.legami import nucleo, FIGLIE

QUI = Path(__file__).parent; D = QUI.parent / "dati"; P = D / "p316"
ANNI = range(2016, 2025)
MANO = QUI / "legami_a_mano.csv"          # nome (nucleo del comitato), cik (vuoto = non si lega; piu' numeri con «;»), nota
TAGLIO = re.compile(r"\(|\bPOLITICAL\b|\bPAC\b|\bEMPLOYEES?\b|\bFEDERAL\b|\bGOOD (?:GOVERNMENT|CITIZENSHIP)\b|\bSEPARATE SEGREGATED\b|\bCIVIC\b|\bCOMMITTEE\b|\bFUND\b|\bVOLUNTARY\b|\bVOLUNTEERS\b")


def barre_tutte():
    b = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    assert b.data.max() <= pd.Timestamp("2024-12-31")
    return b[b.dollari > 0]


def universo():
    b = barre_tutte()[["col", "simbolo", "data", "c_r", "dollari"]]
    giorni = pd.DatetimeIndex(sorted(b.data.unique()))
    tit = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False)
    fondi = set(tit.simbolo[tit.nome.str.contains(FONDI, regex=True)])
    L = pd.read_parquet(D / "legame_tutte.parquet")
    A, nomi = conti()
    righe = []
    for anno in ANNI:
        k = giorni[giorni <= pd.Timestamp(anno, 3, 31)]
        g, finestra = k[-1], k[-min(63, len(k)):]          # nel 2016 i giorni sono 61
        x = b[b.data.isin(finestra)]
        u = x.groupby(["col", "simbolo"], as_index=False).dollari.sum()
        u["dollari"] /= len(finestra)
        u = u.merge(x[x.data == g][["col", "c_r"]], on="col")
        u = u[(u.c_r >= 5) & ~u.simbolo.isin(fondi)]
        u = attacca_serie(u.assign(data=g), L=L)
        u = u[u.cik.notna()].copy(); u["cik"] = u.cik.astype("int64")
        fine = g + pd.Timedelta(hours=16)
        a = A[(A.accettato <= fine) & (A.ddate >= g - pd.DateOffset(months=18))]
        a = a.sort_values(["cik", "ddate", "accettato"]).groupby("cik").tail(1)
        u = u.merge(a[["cik", "value", "sic", "name"]], on="cik", how="inner")
        u = u[~u.sic.isin(["6770", "6221", "6726"])]
        u = u.sort_values(["dollari", "col"], ascending=[False, True]).drop_duplicates("cik").head(1000)
        u["fascia"] = pd.qcut(u.value.rank(method="first"), 5, labels=False)
        righe.append(u.assign(anno=anno, giorno=g).rename(columns={"value": "attivo", "name": "nome"}))
    U = pd.concat(righe, ignore_index=True)
    P.mkdir(parents=True, exist_ok=True)
    U.to_parquet(P / "universo.parquet", index=False)
    nomi[nomi.cik.isin(set(U.cik))].to_csv(P / "nomi_bilanci.csv", index=False)
    print("per anno", U.groupby("anno").size().to_dict(), "societa' diverse", U.cik.nunique())


def nomi_sec():
    """Nome di oggi e nomi passati dalla SEC: quelli gia' scaricati da un'altra prova, poi i mancanti, uno ogni 2 secondi."""
    U = pd.read_parquet(P / "universo.parquet", columns=["cik"])
    f = P / "nomi_sec.jsonl"
    if not f.exists():
        vecchi = D / "p288" / "nomi_sec.jsonl"
        f.write_text("".join(x + "\n" for x in vecchi.read_text().splitlines() if json.loads(x)[0] in set(U.cik)))
    fatti = {json.loads(x)[0] for x in f.read_text().splitlines()}
    mancano = sorted(set(int(x) for x in U.cik) - fatti); print("da chiedere", len(mancano), flush=True)
    s = requests.Session(); s.headers["User-Agent"] = "ricerca-azioni contatto@example.com"
    for c in mancano:
        time.sleep(2)
        r = s.get(f"https://data.sec.gov/submissions/CIK{c:010d}.json", timeout=60)
        if r.status_code == 404:
            riga = [c, []]
        else:
            r.raise_for_status(); j = r.json()
            riga = [c, [j.get("name")] + [z.get("name") for z in j.get("formerNames", []) if str(z.get("from", ""))[:4] <= "2024"]]
        with open(f, "a") as h:
            h.write(json.dumps(riga) + "\n")
    print("nomi SEC fatti")


def nomi_universo(U):
    N = {}
    b = pd.read_csv(P / "nomi_bilanci.csv")
    for c, n in zip(b.cik, b.name):
        N.setdefault(int(c), set()).add(nucleo(n))
    for x in (P / "nomi_sec.jsonl").read_text().splitlines():
        c, L = json.loads(x)
        N.setdefault(c, set()).update(nucleo(n) for n in L if n)
    A = {}          # nome di oggi e nomi dei bilanci: vincono sui «nomi di prima» (Travelers era un nome di Citigroup)
    for c, n in zip(b.cik, b.name):
        A.setdefault(int(c), set()).add(nucleo(n))
    for x in (P / "nomi_sec.jsonl").read_text().splitlines():
        c, L = json.loads(x)
        if L and L[0]: A.setdefault(c, set()).add(nucleo(L[0]))
    E = {}
    for anno, g in U.sort_values("dollari").groupby("anno"):          # la piu' scambiata scrive per ultima
        m = {}
        for nomi in (N, A):
            for c in g.cik:
                for n in nomi.get(int(c), ()):
                    k = n.replace(" ", "")
                    if len(k) >= 2: m[k] = int(c)
        E[anno] = m
    return E


def comitati():
    """Tutti i comitati di societa' dei cicli 2012-2024: (CMTE_ID, ciclo, nome societa' scritto, nome del comitato)."""
    return pd.concat([pd.read_parquet(P / f"cm_{a}.parquet").assign(ciclo=a) for a in range(2012, 2025, 2)], ignore_index=True)


def nomi_comitato(org, nome):
    """I nomi da provare, in ordine: la societa' collegata, poi (se manca o non si trova) il nome del comitato senza le parole del comitato."""
    R = []
    if str(org).strip().upper() not in ("", "NONE", "N/A"):
        R.append(nucleo(TAGLIO.split(str(org).upper())[0]))
    t = TAGLIO.split(str(nome).upper())[0].strip(" -,.'\"")
    if t: R.append(nucleo(t))
    q = re.split(r"\bOF (?:THE )?", str(nome).upper().split("(")[0])          # «PUBLIC AFFAIRS COMMITTEE OF THE PNC ...»
    if len(q) > 1: R.append(nucleo(TAGLIO.split(q[-1])[0]))
    return [x for x in dict.fromkeys(R) if x]


def cerca(nomi, m, mano, dentro):
    for n in nomi:
        if n in mano:
            L = mano[n]
            return next((z for z in L if z in dentro), None), "mano"
    for n in nomi:
        if n.replace(" ", "") in m: return m[n.replace(" ", "")], "nome"
    for n in nomi:
        w = n.split()
        for i in range(len(w) - 1, 0, -1):
            if set(w[i:]) <= FIGLIE | {"INC", "CORP", "CORPORATION", "CO", "LLC", "COMPANY"}:
                k = nucleo(" ".join(w[:i])).replace(" ", "")
                if len(k) >= 4 and k in m: return m[k], "controllata"
    return None, ""


def legami(U):
    """Per ogni anno della scelta: CMTE_ID -> cik (societa' nell'universo di quell'anno)."""
    E = nomi_universo(U)
    mano = pd.read_csv(MANO, keep_default_na=False) if MANO.exists() else pd.DataFrame(columns=["nome", "cik", "nota"])
    mano = {n: [int(float(z)) for z in str(c).split(";") if z] for n, c in zip(mano.nome, mano.cik)}
    C = comitati()
    R = []
    for anno in ANNI:
        dentro = set(int(c) for c in U.cik[U.anno == anno])
        x = C[C.ciclo.between(anno - 5, anno)]          # i cicli che coprono i 5 anni prima
        x = x.sort_values("ciclo", ascending=False).drop_duplicates(["CMTE_ID", "CONNECTED_ORG_NM", "CMTE_NM"])
        fatti = set()
        for r in x.itertuples():
            if r.CMTE_ID in fatti: continue
            c, come = cerca(nomi_comitato(r.CONNECTED_ORG_NM, r.CMTE_NM), E[anno], mano, dentro)
            if c is not None:
                fatti.add(r.CMTE_ID); R.append((anno, r.CMTE_ID, c, come, r.CONNECTED_ORG_NM, r.CMTE_NM))
    return pd.DataFrame(R, columns=["anno", "CMTE_ID", "cik", "come", "org", "comitato"])


def contributi():
    return pd.concat([pd.read_parquet(P / f"pas2_{a}.parquet") for a in range(2012, 2025, 2)], ignore_index=True).drop_duplicates()


def segnale():
    U = pd.read_parquet(P / "universo.parquet")
    L = legami(U); K = contributi()
    R = []
    for anno in ANNI:
        k = K[(K.DT >= pd.Timestamp(anno - 5, 1, 1)) & (K.DT <= pd.Timestamp(anno - 1, 12, 31))]
        x = k.merge(L[L.anno == anno][["CMTE_ID", "cik"]], on="CMTE_ID").groupby("cik").CAND_ID.nunique()
        u = U[U.anno == anno].copy()
        u["candidati"] = u.cik.map(x).fillna(0).astype(int)
        u["ha_comitato"] = u.cik.isin(set(L.cik[L.anno == anno]))
        R.append(u)
    S = pd.concat(R, ignore_index=True)
    S.to_parquet(P / "segnale.parquet", index=False)
    L.to_csv(QUI / "legami.csv", index=False)
    print("abbinate con almeno un candidato per anno", S[S.candidati > 0].groupby("anno").size().to_dict())
    print("per fascia (media)", S[S.candidati > 0].groupby(["anno", "fascia"]).size().groupby("fascia").mean().round(0).to_dict())
    S.sort_values(["anno", "fascia", "candidati", "dollari"], ascending=[True, True, False, False]).groupby(["anno", "fascia"]).head(10)[
        ["anno", "fascia", "simbolo", "cik", "nome", "candidati"]].to_csv(QUI / "scelte.csv", index=False)


def controllo():
    """Comitati non abbinati con piu' candidati (per i legami a mano) e 100 abbinamenti a caso."""
    U = pd.read_parquet(P / "universo.parquet"); L = pd.read_csv(QUI / "legami.csv"); K = contributi(); C = comitati()
    n = K.groupby("CMTE_ID").CAND_ID.nunique()
    x = C.sort_values("ciclo", ascending=False).drop_duplicates("CMTE_ID")
    x = x[~x.CMTE_ID.isin(set(L.CMTE_ID))].assign(n=lambda d: d.CMTE_ID.map(n).fillna(0)).sort_values("n", ascending=False)
    x[["n", "CONNECTED_ORG_NM", "CMTE_NM"]].head(400).to_csv(P / "non_abbinati.csv", index=False)
    u = U.drop_duplicates("cik").set_index("cik").nome
    y = L.drop_duplicates(["CMTE_ID", "cik"]).sample(100, random_state=316)
    y.assign(societa=y.cik.map(u))[["come", "org", "comitato", "societa"]].to_csv(QUI / "controllo_100.csv", index=False)
    print("non abbinati", len(x), "abbinamenti", len(L.drop_duplicates(["CMTE_ID", "cik"])))


if __name__ == "__main__":
    {"universo": universo, "nomi": nomi_sec, "segnale": segnale, "controllo": controllo}[sys.argv[1]]()
