"""Per ogni caso trova il simbolo nei documenti dell'emittente e lo prova sulle barre di Alpaca. Si interrompe e riprende.
Uso: python3 -m stock.ricerca.prova_349.simboli [quanti casi del 2019 per il controllo iniziale]"""
import json, re, sys, warnings
import pandas as pd
from stock.ricerca import contanti  # noqa: F401  (stessa cartella dei dati comuni)
from stock.ricerca.prova_349 import alpaca as A
from stock.ricerca.prova_349.casi import casi, testo
from stock.ricerca.prova_349.indici import D, sec

warnings.filterwarnings("ignore", category=DeprecationWarning)
FATTI, SERIE = D / "simboli.jsonl", D / "serie"
Q = "[\u201c\u201d\"'\u2018\u2019\x93\x94]"
VIRGOLETTE = re.compile(Q + r"\s?([A-Z]{1,6}(?:[ .\-/]?(?:PR|Pr|pr|P|p)[ .\-/]?[A-Z]?)?)[.,]?\s?" + Q)
NUDO = re.compile(r"(?:symbol|NYSE:|NASDAQ:|Nasdaq:)\s+([A-Z]{2,6}(?:[ .\-/]?(?:PR|Pr|pr|p)[ .\-/]?[A-Z])?)\b")


def norma(x):
    m = re.match(r"^([A-Z]{1,5})(?:[ .\-/](?:PR|Pr|pr|P|p)[ .\-/]?([A-Z])?|(?:pr|Pr|p)([A-Z]))$", x)
    if m: return f"{m.group(1)}.PR{m.group(2) or m.group(3) or ''}"
    m = re.match(r"^([A-Z]{1,4})PR([A-Z])$", x)                  # «MHPRD»: la forma senza spazi di MH PR D
    if m: return f"{m.group(1)}.PR{m.group(2)}"
    return x if re.match(r"^[A-Z]{1,6}$", x) else None


def candidati(t):
    t = t.replace("&#147;", "\u201c").replace("\x96", "-")
    out = []
    for m in re.finditer(r"[Ss]ymbol|SYMBOL|NYSE:|NASDAQ:|Nasdaq:|Ticker", t):
        pezzo = t[max(0, m.start() - 10):m.start() + 220]
        for x in VIRGOLETTE.findall(pezzo) + NUDO.findall(pezzo):
            n = norma(x)
            if n and n not in out and n not in ("NYSE", "NASDAQ", "THE", "A", "N", "NYSEA", "OTC", "CUSIP", "ISIN"): out.append(n)
    return out[:12]


def buoni(S, a8, provati):
    """Candidati con la prima barra da -7 a +45 giorni dal modulo e nessuna barra nei 30 giorni e oltre prima."""
    S = [s for s in S if s not in provati]
    provati |= set(S)
    out = {}
    asof = str((a8 + pd.Timedelta(days=45)).date())
    asof = min(asof, "2024-12-31")
    vivi = []                                   # prima una finestra corta (una richiesta per 100 simboli), poi la storia intera solo di chi nasce nella finestra
    for i in range(0, len(S), 100):
        w = A.giorni(S[i:i + 100], str(max(a8 - pd.Timedelta(days=45), pd.Timestamp("2016-01-01")).date()), min(str((a8 + pd.Timedelta(days=46)).date()), "2024-12-31"), asof=asof)
        vivi += [s for s, d in w.items() if any((d.g.iloc[j] - a8).days >= -7 and (j == 0 or (d.g.iloc[j] - d.g.iloc[j - 1]).days > 30) for j in range(len(d)))]
    for i in range(0, len(vivi), 4):
        for s, d in A.giorni(vivi[i:i + 4], asof=asof).items():
            stacco = d.g.diff().dt.days.fillna(0) > 30
            serie = stacco.cumsum()
            for _, p in d.groupby(serie):
                q = (p.g.iloc[0] - a8).days
                if -7 <= q <= 45 and p.g.iloc[0] >= pd.Timestamp("2016-01-05") and 10 <= p.c.iloc[0] <= 35:
                    out[s] = p; break
    return out


def radici():
    L = pd.read_parquet(D.parent / "legame_tutte.parquet")
    b = pd.read_parquet(D.parent / "barre_tutte.parquet", columns=["col", "simbolo"]).drop_duplicates("col")
    j = L[["cik", "col"]].merge(b, on="col")
    return j.groupby("cik").simbolo.apply(lambda s: sorted({x.split(".")[0] for x in s})[:4]).to_dict()


def legati():
    """Simboli di un titolo ordinario di un'altra società (per esempio la figlia appena scorporata): non sono la serie cercata."""
    L = pd.read_parquet(D.parent / "legame_tutte.parquet", columns=["col", "cik", "da"]); L = L[L.da >= "2016-03-01"]
    b = pd.read_parquet(D.parent / "barre_tutte.parquet", columns=["col", "simbolo"]).drop_duplicates("col")
    return L.merge(b, on="col").drop_duplicates("simbolo", keep=False).set_index("simbolo").cik.to_dict()


def costruiti(r, comuni, visti, a8, provati, altrui):
    base = list(dict.fromkeys(comuni + [x for x in visti if "." not in x and len(x) <= 4]))[:3]
    L = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    S = [f"{x}{y}" for x in base if len(x) <= 4 for y in L] + [f"{x}N{y}" for x in base if len(x) <= 3 for y in L]
    if r.tipo == "privilegiato": S += [f"{x}.PR{y}" for x in base for y in [""] + list(L)]
    trovati = buoni([x for x in S if altrui.get(x, r.cik) == r.cik], a8, provati)
    return {s: p for s, p in trovati.items() if 23.5 <= p.c.iloc[0] <= 26.5}


def da_mille(t, copertina):
    """Il documento di QUESTA obbligazione (stessa cedola) la dice in tagli da 1.000 $ o più e mai da 25 $: non c'è la serie da cercare."""
    c = re.search(r"(\d{1,2}\.\d{2,3}) ?%", copertina)
    if not c or c.group(1) not in t or re.search(r"\$ ?25(\.00)?(?![\d,]|\.\d)", t): return False
    return bool(re.search(r"(denominations? of|multiples of) (\$|US\$|U\.S\.\$) ?(1,000|2,000|100,000|150,000|200,000)", t))


def uno(r, m, rad, altrui):
    a8 = pd.Timestamp(r.data); g = m.get(r.cik)
    comuni = rad.get(r.cik, [])
    d = g[(g.data >= a8 - pd.Timedelta(days=45)) & (g.data <= a8 + pd.Timedelta(days=12))].copy()
    d["dist"] = (d.data - a8).dt.days.abs()
    pro = d[d.forma.str.startswith("424") | (d.forma == "FWP")].assign(o=lambda x: (x.forma != "FWP").astype(int)).sort_values(["o", "dist"])
    pro = pd.concat([pro[pro.o == 0].head(2), pro[pro.o == 1].head(3)])
    otto = d[(d.forma == "8-K") & (d.data >= a8 - pd.Timedelta(days=25))].sort_values("dist").head(3)
    provati, trovati, visti, letti, forza = set(comuni), {}, [], 0, False
    primi = [r.file] + list(pro.file)
    for k, file in enumerate(primi + list(otto.file)):
        if trovati: break
        if k == len(primi):                                   # dopo 8-A e prospetti: le forme costruite dalla radice del titolo ordinario
            trovati.update(costruiti(r, comuni, visti, a8, provati, altrui)); forza = bool(trovati)
            if trovati: break
        t = testo(sec("https://www.sec.gov/Archives/" + file, 600000)); letti += 1
        c = [x for x in candidati(t) if altrui.get(x, r.cik) == r.cik]; visti += [x for x in c if x not in visti]
        trovati.update(buoni(c, a8, provati))
        if not trovati and r.tipo == "obbligazione" and da_mille(t, r.copertina): return {}, visti, letti, False
    if not trovati and not len(otto): trovati.update(costruiti(r, comuni, visti, a8, provati, altrui)); forza = bool(trovati)
    return trovati, visti, letti, forza


def main(prova=0):
    SERIE.mkdir(exist_ok=True)
    o = casi(); o = o[o.tipo.isin(["privilegiato", "obbligazione"])].sort_values(["data", "file"])
    o = o[~((o.tipo == "obbligazione") & (o.copertina.str.count(r"[Dd]ue (?:[A-Z][a-z]+ \d{1,2}, )?20\d\d") >= 3))]      # tanti tagli: obbligazioni da 1.000, mai da 25 $
    if prova: o = o[o.file.isin(pd.read_csv(D / "casi_privilegiati_2019.csv").file)].sample(prova, random_state=349)
    m = {c: g for c, g in pd.read_parquet(D / "moduli.parquet").groupby("cik")}
    rad = radici()
    altrui = legati()
    fatti = {json.loads(l)["file"] for l in FATTI.open()} if FATTI.exists() else set()
    with FATTI.open("a") as f:
        for n, r in enumerate(o[~o.file.isin(fatti)].itertuples()):
            trovati, visti, letti, forza = uno(r, m, rad, altrui)
            S = []
            for s, p in trovati.items():
                nome = f"{s}_{p.g.iloc[0].date()}"; p.to_parquet(SERIE / f"{nome}.parquet"); S.append(nome)
            f.write(json.dumps(dict(file=r.file, cik=int(r.cik), data=r.data, tipo=r.tipo, nome=r.nome, serie=S, visti=visti[:15], letti=letti, costruito=forza)) + "\n"); f.flush()
            if prova or n % 100 == 0: print(n, r.data, r.nome[:30], S, flush=True)
    print("fatto", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
