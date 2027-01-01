"""Prova 339: dai depositi scaricati ai casi (regole 1-7). Nessun rendimento dopo d viene calcolato. I contratti firmati si chiedono alla SEC (riprendibile).
python3 -m stock.ricerca.prova_339.casi"""
import gzip, json, re, urllib.parse
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_339 import scarica as S
from stock.ricerca.prova_339.tavole import tavole, DATI

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_339")
FRASE = re.compile(r"non[\s\-‐‑‒–]*binding\s+(?:proposal|offer)|unsolicited\s+proposal", re.I)
PREZZO = re.compile(r"(?:US\s?)?\$\s?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
                    r"(?:\s*(?:to|and|-|–|—)\s*(?:US\s?)?\$\s?(\d+(?:\.\d+)?))?"
                    r"(?:\s*\([^)$]{0,60}\))?(?:,?\s*(?:net\s+)?in\s+cash,?)?\s*(?:per|a|for\s+each)\s+(?:(?:issued|outstanding|and)\s+){0,3}"
                    r"(?:(?:Class\s+[A-Z]\s+)?(?:common\s+|ordinary\s+|Company\s+)?share|ADS\b|American\s+Depositary\s+Share)", re.I)
SCARTO = re.compile(r"14a-8|(?:share|stock)holders?['’]?\s+proposals?"
                    r"|(?:acquire|acquisition\s+of|purchase\s+of)\s+(?:certain\s+|substantially\s+all\s+(?:of\s+)?)?(?:the\s+|its\s+|our\s+|of\s+the\s+)?(?:[\w'’\-]+\s+){0,4}?(?:assets|division|business\s+unit|segment)\b", re.I)


def prezzo_del_testo(P):
    """Il primo paragrafo con la frase che ha un prezzo per azione (suo, o del paragrafo prima o dopo) e non va scartato."""
    for i, p in enumerate(P):
        for f in FRASE.finditer(p):
            trovati = []
            for ordine, j in enumerate((i, i - 1, i + 1)):
                if not 0 <= j < len(P): continue
                for m in PREZZO.finditer(P[j]):
                    prima = P[j][max(0, m.start() - 40):m.start()].lower(); dopo = P[j][m.end():m.end() + 40].lower()
                    if re.search(r"(par|nominal)\s+value[^.$]{0,15}$", prima) or "dividend" in dopo or re.search(r"dividends? of[^.$]{0,15}$", prima): continue
                    v = float(m.group(1).replace(",", ""))
                    if m.group(2): v = min(v, float(m.group(2)))
                    dist = abs(m.start() - f.start()) if j == i else (len(P[j]) - m.start() if j < i else m.start())
                    trovati.append((ordine != 0, dist, j, v))
            if not trovati: continue
            _, _, j, v = min(trovati)
            if SCARTO.search(p) or SCARTO.search(P[j]): continue
            testo = p if j == i else (P[j] + " || " + p if j < i else p + " || " + P[j])
            return v, testo, f.group(0).lower()
    return None


def documenti():
    for c in S.colpi():
        adsh, nome = c["id"].split(":", 1)
        yield c, adsh, S.TESTI / f"{adsh}__{nome}.gz"


def indice(adsh, cik):
    f = S.INDICI / f"{adsh}.htm.gz"
    if not f.exists():
        b = S.leggi(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{adsh.replace('-', '')}/{adsh}-index.htm")
        if b is None: return None, []
        with gzip.open(f, "wb") as g: g.write(b)
    t = gzip.open(f, "rt", errors="replace").read()
    ora = re.search(r"Accepted</div>\s*<div class=\"info\">\s*([\d\- :]+)", t)
    sogg = re.findall(r"\(Subject\).{0,500}?CIK=(\d+)", t, re.S)
    return (pd.Timestamp(ora.group(1).strip()) if ora else None), [int(x) for x in sogg]


def contratti(cik, dal, al):
    f = S.D / "contratti.jsonl"; chiave = f"{cik}|{dal}|{al}"
    if f.exists():
        for r in open(f):
            j = json.loads(r)
            if j["chiave"] == chiave: return j["colpi"]
    colpi, da = [], 0
    while True:
        p = {"q": '"Agreement and Plan of Merger"', "forms": "8-K", "ciks": f"{cik:010d}", "dateRange": "custom", "startdt": dal, "enddt": al, "from": da}
        b = S.leggi("https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(p))
        if b is None: raise SystemExit("ricerca dei contratti fallita " + chiave)
        j = json.loads(b); h = j["hits"]["hits"]; da += len(h)
        colpi += [dict(adsh=x["_source"]["adsh"], data=x["_source"]["file_date"], voci=x["_source"].get("items") or [], ciks=x["_source"]["ciks"]) for x in h]
        if not h or da >= j["hits"]["total"]["value"]: break
    with open(f, "a") as g: g.write(json.dumps(dict(chiave=chiave, colpi=colpi)) + "\n")
    return colpi


def main():
    conta = {}
    dep = pd.read_parquet(DATI / "p184" / "depositi.parquet", columns=["acc", "utc"]).drop_duplicates("acc").set_index("acc").utc
    G = tavole(); K = G["K"]; C, R, V = G["T"]["c"], G["T"]["r"], G["T"]["v"]; iwm = G["iwm"]
    L = pd.read_parquet(DATI / "legame_tutte.parquet")
    legame = {c: x for c, x in L.groupby("cik")}

    def seduta(ora):
        g = ora.normalize(); i = K.searchsorted(g)
        if i < len(K) and K[i] == g and (ora.hour, ora.minute) < (15, 30): return i
        return K.searchsorted(g, side="right")

    grezzi = []
    for c, adsh, f in documenti():
        conta["1 documenti"] = conta.get("1 documenti", 0) + 1
        if not f.exists(): conta["documenti mancanti"] = conta.get("documenti mancanti", 0) + 1; continue
        x = prezzo_del_testo(gzip.open(f, "rt").read().split("\n"))
        if x is None: continue
        grezzi.append(dict(adsh=adsh, doc=c["id"].split(":", 1)[1], form=c["form"], tredici="13D" in c["form"], data=c["file_date"], ciks=[int(k) for k in c["ciks"]],
                           nomi=c["display_names"], prezzo=x[0], testo=x[1], frase=x[2]))
    conta["2 documenti con prezzo per azione"] = len(grezzi); conta["2b depositi con prezzo"] = len({g["adsh"] for g in grezzi})
    righe, fatti = [], set()
    scarti = dict.fromkeys(["senza soggetto o ora", "fuori calendario", "senza serie di prezzi", "fondo", "senza barre a d-6", "rapporto fuori 1-2,5", "sotto 5 $", "scambi sotto 1 milione", "salto sotto 5%"], 0)

    def scarta(m, adsh):
        scarti[m] += 1

    for g in sorted(grezzi, key=lambda g: (g["data"], g["adsh"], not g["doc"].lower().count("ex"), g["doc"])):
        if g["adsh"] in fatti: continue
        ora, soggetti = None, g["ciks"]
        if g["tredici"]:
            ora, soggetti = indice(g["adsh"], g["ciks"][0])
        elif g["adsh"] in dep.index:
            ora = pd.Timestamp(dep[g["adsh"]]).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
        else:
            ora, _ = indice(g["adsh"], g["ciks"][0])
        if ora is None or not soggetti: scarta("senza soggetto o ora", g["adsh"]); fatti.add(g["adsh"]); continue
        i = seduta(ora)
        if not 25 <= i < len(K): scarta("fuori calendario", g["adsh"]); fatti.add(g["adsh"]); continue
        cand = []
        for cik in soggetti:
            x = legame.get(cik)
            if x is None: continue
            x = x[(x.da <= K[i - 6]) & (x.a >= K[i - 6]) & x.col.isin(C.columns)]
            cand = [(cik, col) for col in x.col]
            if cand: break
        if not cand: scarta("senza serie di prezzi", g["adsh"]); fatti.add(g["adsh"]); continue
        liq = {col: V[col].iloc[i - 25:i - 5].median() for _, col in cand}
        cik, col = max(cand, key=lambda z: np.nan_to_num(liq[z[1]]))
        sim = G["nomi"][col]; nome = next((n for n in g["nomi"] if f"{cik:010d}" in n), g["nomi"][0])
        if sim in G["fondi"] or re.search(r"\bFund\b|\bETF\b|\bETN\b", nome, re.I): scarta("fondo", g["adsh"]); fatti.add(g["adsh"]); continue
        r6, c6, cd = R[col].iloc[i - 6], C[col].iloc[i - 6], C[col].iloc[i]
        if not (r6 > 0 and c6 > 0 and cd > 0) or V[col].iloc[i - 25:i - 5].count() < 15: scarta("senza barre a d-6", g["adsh"]); continue
        rapporto = g["prezzo"] / r6
        if not 1.0 <= rapporto <= 2.5: scarta("rapporto fuori 1-2,5", g["adsh"]); continue          # un altro documento dello stesso deposito può avere il prezzo giusto
        if r6 < 5: scarta("sotto 5 $", g["adsh"]); fatti.add(g["adsh"]); continue
        if not liq[col] >= 1e6: scarta("scambi sotto 1 milione", g["adsh"]); fatti.add(g["adsh"]); continue
        salto = (cd / c6 - 1) - (iwm.iloc[i] / iwm.iloc[i - 6] - 1)
        if not salto >= 0.05: scarta("salto sotto 5%", g["adsh"]); fatti.add(g["adsh"]); continue
        fatti.add(g["adsh"])
        righe.append(dict(adsh=g["adsh"], doc=g["doc"], form=g["form"], data=g["data"], ora=str(ora), i=i, d=str(K[i].date()), cik=cik, col=col, simbolo=sim, nome=nome[:80],
                          prezzo=g["prezzo"], chiusura=float(r6), rapporto=float(rapporto), salto=float(salto), scambi=float(liq[col]), frase=g["frase"], testo=g["testo"][:3000]))
    conta.update({"scarto: " + k: v for k, v in scarti.items()}); conta["3 depositi che passano 2, 3, 5, 6"] = len(righe)
    buoni, ultimo, visti = [], {}, {}
    nc = 0
    for r in sorted(righe, key=lambda r: (r["i"], r["ora"])):
        i = r["i"]; dep_g = pd.Timestamp(r["data"])
        dal = (dep_g - pd.Timedelta(365, "D")).strftime("%Y-%m-%d"); al = min(dep_g + pd.Timedelta(220, "D"), pd.Timestamp("2024-12-31")).strftime("%Y-%m-%d")
        prima, firma = False, None
        for h in contratti(r["cik"], dal, al):
            if "1.01" not in h["voci"]: continue
            a = h["adsh"]
            if a in dep.index: ora = pd.Timestamp(dep[a]).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
            else: ora = indice(a, r["cik"])[0]
            if ora is None: ora = pd.Timestamp(h["data"] + " 17:00")
            k = seduta(ora)
            if k <= i: prima = True
            elif firma is None or k < firma: firma = k
        if prima: nc += 1; continue
        if r["cik"] in ultimo and (dep_g - ultimo[r["cik"]]).days <= 365: continue
        ultimo[r["cik"]] = dep_g; r["firma"] = -1 if firma is None else int(firma); buoni.append(r)
    conta["scarto: contratto già firmato (depositi)"] = nc; conta["4 casi finali (una volta ogni 365 giorni)"] = len(buoni)
    B = pd.DataFrame(buoni); B.to_csv(QUI / "casi.csv", index=False)
    (QUI / "imbuto.json").write_text(json.dumps(conta, indent=1, ensure_ascii=False))
    print(json.dumps(conta, ensure_ascii=False)); print(B.d.str[:4].value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
