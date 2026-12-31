"""Legame cliente-società e spesa di ogni anno (punti 7-9 di AMBIGUITA.md). Nessun rendimento qui."""
import json, re
from pathlib import Path
import pandas as pd

QUI = Path(__file__).parent; TAB = QUI / "tabelle"
P = QUI.parent / "dati" / "p288"
MANO = TAB / "legami_a_mano.csv"          # colonne: nucleo (nome del cliente reso uguale), cik (vuoto = non si lega), nota
FORME = {"INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "COMPANIES", "LTD", "LIMITED", "LLC", "LLP", "LP", "PLC", "HOLDINGS", "HOLDING", "GROUP", "NV", "SA", "AG", "AND", "THE", "DE"}
FIGLIE = {"SERVICES", "SERVICE", "USA", "US", "AMERICA", "AMERICAS", "NORTH", "CLIENT", "CORPORATE", "MANAGEMENT", "OPERATIONS", "OPERATING", "INTERNATIONAL", "UNITED", "STATES", "OF"}
SUB = re.compile(r"\bON BEHALF OF\b|\bOBO\b|\bO/B/O\b|\(FOR ")


def nucleo(s):
    """Nome reso uguale: senza segni, sigle dello Stato, forma giuridica, «the», «and subsidiaries» e parentesi."""
    s = str(s).upper()
    s = re.sub(r"[/\\][A-Z ]{2,5}[/\\]?\s*$", " ", s)
    s = re.sub(r"\([^)]*\)?|\[[^\]]*\]", " ", s)
    s = re.split(r"\bFORMERLY\b|\bF/K/A\b|\bFKA\b|\bPKA\b|\bDBA\b|\bD/B/A\b|(?:\bAND|&) (?:(?:ITS|VARIOUS) )?(?:SUBSIDIAR|SUBSID\b|AFFILIAT)", s)[0]
    s = s.replace("&", " AND ").replace(".COM", " COM").replace(".", "").replace("'", "")
    w = re.sub(r"[^A-Z0-9]+", " ", s).split()
    while w and w[0] == "THE": w = w[1:]
    while len(w) > 1 and w[-1] in FORME: w = w[:-1]
    return " ".join(w)


def vecchio_nome(s):
    m = re.search(r"(?:FORMERLY(?: KNOWN AS)?|F/K/A|FKA)\s+([^)\]]+)", str(s).upper())
    return nucleo(m.group(1)) if m else ""


def moduli():
    """Tutti i moduli scaricati, l'ultima versione per depositante, cliente, anno e trimestre (lo scarico ha già tagliato al 31 marzo di Y+1)."""
    R = []
    for anno in range(2015, 2024):
        f = P / f"moduli_{anno}.jsonl"
        if not f.exists(): continue
        with open(f) as h:
            R += [json.loads(x) for x in h]
    d = pd.DataFrame(R, columns=["uuid", "tipo", "anno", "periodo", "income", "expenses", "dt", "rid", "rnome", "cid", "cnome"]).drop_duplicates("uuid")
    d["income"] = pd.to_numeric(d.income, errors="coerce"); d["expenses"] = pd.to_numeric(d.expenses, errors="coerce")
    d["dt"] = pd.to_datetime(d.dt, format="ISO8601", utc=True).dt.tz_convert("America/New_York")
    assert ((d.dt.dt.year < d.anno + 1) | ((d.dt.dt.year == d.anno + 1) & (d.dt.dt.month <= 3))).all(), "modulo depositato dopo il 31 marzo"
    return d.sort_values("dt").drop_duplicates(["rid", "cid", "anno", "periodo"], keep="last")


def nomi_universo(U):
    """{anno della scelta: {nucleo: cik}} e {anno: {nome senza spazi: cik}}; con due società uguali vince la più scambiata."""
    N = {}
    b = pd.read_csv(P / "nomi_bilanci.csv")
    for c, n in zip(b.cik, b.name):
        N.setdefault(int(c), set()).add(nucleo(n))
    for x in (P / "nomi_sec.jsonl").read_text().splitlines():
        c, L = json.loads(x)
        N.setdefault(c, set()).update(nucleo(n) for n in L if n)
    E, doppi = {}, set()
    for anno, g in U.sort_values("dollari").groupby("anno"):          # la più scambiata scrive per ultima
        m = {}
        for c in g.cik:
            for n in N.get(int(c), ()):
                if len(n) >= 2:
                    k = n.replace(" ", "")
                    if k in m and m[k] != c: doppi.add((anno, k, m[k], c))
                    m[k] = int(c)
        E[anno] = m
    return E, N, doppi


def lega(d, U):
    """Aggiunge a ogni modulo `nucleo`, `cik` (della società nell'universo dell'anno della scelta) e `come`."""
    E, N, _ = nomi_universo(U)
    mano = pd.read_csv(MANO, keep_default_na=False) if MANO.exists() else pd.DataFrame(columns=["nucleo", "cik", "nota"])
    mano = {n: [int(float(z)) for z in str(c).split(";") if z] for n, c in zip(mano.nucleo, mano.cik)}       # più numeri = la società si è riorganizzata: vale quello nell'universo di quell'anno
    dentro = {a + 1: set() for a in range(2015, 2024)}
    for a, c in zip(U.anno, U.cik): dentro[a].add(int(c))
    d = d.copy(); d["nucleo"] = d.cnome.map({s: nucleo(s) for s in d.cnome.unique()})
    d["sub"] = d.cnome.str.upper().str.contains(SUB, regex=True)
    chiavi = d[["cnome", "nucleo", "anno"]].drop_duplicates()
    esito = {}
    for cnome, n, anno in chiavi.itertuples(index=False):
        m = E.get(anno + 1, {}); c, come = None, ""
        if n in mano:
            L = mano[n]; c, come = next((z for z in L if z in dentro.get(anno + 1, ())), L[0] if L else None), "mano"
        elif n.replace(" ", "") in m:
            c, come = m[n.replace(" ", "")], "nome"
        elif (v := vecchio_nome(cnome)) and v.replace(" ", "") in m:
            c, come = m[v.replace(" ", "")], "nome di prima"
        else:
            w = n.split()
            for i in range(len(w) - 1, 0, -1):
                if set(w[i:]) <= FIGLIE and len("".join(w[:i])) >= 4 and "".join(w[:i]) in m:
                    c, come = m["".join(w[:i])], "controllata"; break
        esito[(cnome, anno)] = (c, come)
    k = list(zip(d.cnome, d.anno))
    d["cik"] = pd.array([esito[x][0] for x in k], dtype="Int64"); d["come"] = [esito[x][1] for x in k]
    return d


def spese(d):
    """Spesa dell'anno per chiave (cik se legata, altrimenti il nome): `expenses` se c'è un deposito in proprio, altrimenti somma degli `income`."""
    d = d[~d["sub"]].copy()
    d["chiave"] = d.cik.astype("string").fillna("n:" + d.nucleo)
    g = d.groupby(["anno", "chiave"])
    t = g.agg(proprio=("expenses", "sum"), consulenti=("income", "sum"), ha_proprio=("expenses", "count"), nome=("cnome", "first"), cik=("cik", "first"), moduli=("uuid", "size"))
    t["spesa"] = t.proprio.where(t.ha_proprio > 0, t.consulenti)
    return t.reset_index()
