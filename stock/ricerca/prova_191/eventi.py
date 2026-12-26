"""Prova 191: dalle pagine trovate alle decisioni (società, farmaco, data). Solo testi, nessun prezzo.
Uso: python3 -m stock.ricerca.prova_191.eventi ore | menzioni | decisioni"""
import gzip, json, re, sys
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_191.scarica import D, T, chiedi

NY = "America/New_York"; P184 = D.parent / "p184"
MESI = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
M = r"(?:Jan(?:uary|\.)?|Feb(?:ruary|\.)?|Mar(?:ch|\.)?|Apr(?:il|\.)?|May|June?|Jun\.|July?|Jul\.|Aug(?:ust|\.)?|Sep(?:tember|t\.|\.)?|Oct(?:ober|\.)?|Nov(?:ember|\.)?|Dec(?:ember|\.)?)"
DATA = re.compile(rf"\b({M})\s*(\d{{1,2}})(?:st|nd|rd|th)?\s*,?\s*(20[12]\d)\b|\b(\d{{1,2}})(?:st|nd|rd|th)?[\s\-]+({M}),?[\s\-]+(20[12]\d)\b|\b(\d{{1,2}})/(\d{{1,2}})/(20[12]\d)\b")
ANCORA = re.compile(r"PDUFA|BsUFA|GDUFA|(?:target|goal)\s+action\s+date|action\s+date|goal\s+date|target\s+goal", re.I)
NO_IN_MEZZO = re.compile(r"advisory\s+committee|adcom|\bpanel\b|meeting|launch|\bdata\b|results|read-?out|expir|patent|conference|webcast|\bended\b|\bas of\b|maturity|record date|submit(?:ted)?\s+(?:on|in)\b|\bheld\b|scheduled to (?:review|discuss|meet)", re.I)
FINE_FRASE = re.compile(r"(?<!U\.S)(?<!Inc)(?<!Corp)(?<!Dr)(?<!Ltd)(?<!\bvs)(?<!\bNo)(?<!Jan)(?<!Feb)(?<!Aug)(?<!Sep)(?<!Sept)(?<!Oct)(?<!Nov)(?<!Dec)(?<!Mar)(?<!Apr)(?<!\bSt)\.\s+(?=[A-Z])")
ESTESA = re.compile(r"extend|extension|delay|postpone|new\s+(?:PDUFA|action|goal)|revised|moved", re.I)
STOP = set("""pdufa bsufa gdufa fda nda bla snda sbla anda usa nasdaq nyse inc llc ltd corp plc company announces announced announce exhibit ex-99 ex99 form press release
contact investor investors media relations forward-looking statements covid-19 covid19 sars-cov-2 il-2 il-6 pd-1 pd-l1 cd19 cd20 cd-19 cd-20 her2 her-2 us-based sec gaap ebitda ceo cfo
european japan china europe california massachusetts january february march april june july august september october november december quarter first second third fourth
new drug application biologics license user fee act prescription food administration target action goal date review priority standard orphan breakthrough therapy designation
phase clinical trial study patients treatment approval approved potential results data update financial reports highlights business corporate operating results about this that
accepted acceptance filing filed type class section related including expected under with from their which table none other health sciences pharmaceuticals therapeutics
pharma biopharma biotechnology medicines medical committee advisory safety efficacy supplemental regulatory commercial revenue total net loss income cash research development
indication adults children disease chronic acute severe cancer pain disorder syndrome infection injection tablets capsules oral solution suspension cream gel
keynote- keynote checkmate latam diego ibs-c ibs-d newton firefish copd nsclc hiv-1 adhd opioid update exhibit sunitinib-resistant outstanding management relapsed iqvia j-nda previously txmd
medicine vaccine insulin protein doctrine determine examine routine online baseline combine decline discipline""".split())
SUFF = (r"mab|nib|tide|siran|rsen|virsen|vir|ciclib|parib|zomib|caftor|gliptin|gliflozin|lukast|prazole|sartan|afil|parvovec|vec|leucel|cel|tecan|taxel|platin|trexed|orphine|codone|morphone|"
        r"butin|lisib|dustat|gepant|pitant|setron|triptan|mycin|cycline|floxacin|penem|fungin|conazole|bactam|toclax|xaban|gatran|racetam|steride|limus|stim|cept|kinra|grastim|poetin|"
        r"glutide|relin|pressin|tocin|parin|bicin|rubicin|dronate|statin|olol|pril|oxetine|azepam|azine|apine|idone|piprazole|fenacin|terol|onide|asone|olone|profen|coxib|caine|curium|"
        r"nitide|actide|alfa|beta|vant|cabtagene|nersen|meran|semide|ampanel|orexant|lisant|tegrast|elestrant|sertib|metinib|rafenib|citinib|brutinib|degrel|grel|mant|farant|stat|dipine|oxane|imod")
INN = re.compile(rf"\b[a-z]{{3,}}(?:{SUFF})(?:-[a-z]{{4}})?\b", re.I)
MARCHIO = re.compile(r"\b([A-Z][A-Za-z0-9\-]{2,})\s?(?:\(\w+\)\s?)?[®™]|\b([A-Z][A-Za-z0-9\-]{2,})(?=(?:TM|SM)\b)")
CODICE = re.compile(r"\b[A-Z]{1,6}-?[A-Z]?\d{2,6}[A-Za-z]?\b|\b[A-Z]{2,5}-\d{1,6}\b")
MAIUSC = re.compile(r"\b[A-Z][A-Z\-]{4,}\b")
PER = re.compile(r"(?:NDA|BLA|sNDA|sBLA|[Aa]pplication|PDUFA(?:\s+(?:goal|action|target|date))*)\)?\s+for\s+(?:its\s+|the\s+)?([A-Z][\w\-]{3,}|[a-z]{6,}(?:mab|nib|tide|sen|vir|siran|parin|caftor|gene|cel|lone|ine|one|ide|ant|lam|fil|ast))")


POSS = re.compile(r"\b([A-Z][A-Za-z\-]{4,})[’']s?\s+(?:approval|NDA|BLA|sNDA|sBLA|PDUFA|New Drug Application)")
GENERICO = re.compile(r"\b([A-Z][A-Za-z\-]{4,})\s*\((?=[a-z][a-z\-]{6,}(?:\s[a-z\-]+)*\))")


def data_di(m):
    try:
        if m[1]: return pd.Timestamp(int(m[3]), MESI[m[1][:3].lower()], int(m[2]))
        if m[5]: return pd.Timestamp(int(m[6]), MESI[m[5][:3].lower()], int(m[4]))
        return pd.Timestamp(int(m[9]), int(m[7]), int(m[8]))
    except ValueError:
        return None


def date_in(testo, giorno):
    """[(inizio ancora, inizio data, fine data, data)] per le date future (entro 425 giorni da `giorno`) legate a un'ancora."""
    t = testo.replace("\n", " ")
    date = [(m.start(), m.end(), data_di(m)) for m in DATA.finditer(t)]
    ancore = [(m.start(), m.end()) for m in ANCORA.finditer(t)]
    scelte = {}
    for i, (a, b, g) in enumerate(date):
        if g is None or not giorno < g <= giorno + pd.Timedelta(days=425):
            continue
        for x, y in ancore:
            if y <= a and a - y <= 220:
                mezzo, peso = t[y:a], a - y                                     # «PDUFA goal date of <data>»
                altre = [d for d in date if d[0] >= y and d[1] <= a]
                if altre and not re.search(r"\b(to|now|new)\b", t[altre[-1][1]:a]):
                    continue
            elif b <= x and x - b <= 100:
                mezzo, peso = t[b:x], (x - b) * 1.5 + 10                        # «<data> PDUFA date»
                if any(d[0] >= b and d[1] <= x for d in date) or not re.search(r"(as\s+(?:the|its)|\bas\b|is|the|\(|for|of)\s|^\s*[,\-–:]?\s*$", mezzo):
                    continue
            else:
                continue
            if NO_IN_MEZZO.search(mezzo) or FINE_FRASE.search(mezzo):
                continue
            if re.search(r"\bfrom\s*$", t[max(0, a - 8):a]) and re.match(r"\s*,?\s*to\s", t[b:b + 6]):
                continue                                                        # «from <vecchia> to <nuova>»
            if g not in scelte or peso < scelte[g][0]:
                scelte[g] = (peso, x, a, b)
    return t, [(v[1], v[2], v[3], g) for g, v in scelte.items()]


def chiave(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def farmaci(t, x, a, azienda):
    """(farmaco più vicino all'ancora o alla data, tutti i nomi vicini)."""
    fuori = STOP | {w.lower() for w in re.findall(r"[A-Za-z\-]+", azienda)}
    centro = (x + a) // 2; da = max(0, centro - 700); pezzo = t[da:centro + 350]
    cand = []
    for schema, costo in ((MARCHIO, 0), (CODICE, 30), (INN, 20), (PER, 0), (POSS, 0), (GENERICO, 10), (MAIUSC, 250)):
        for m in schema.finditer(pezzo):
            n = next((g for g in m.groups() if g), m.group(0)) if m.groups() else m.group(0)
            if n.lower() in fuori or len(chiave(n)) < 3 or chiave(n) in fuori or re.match(r"(NCT|FY|Q[1-4]|EX|CIK)\d", n):
                continue
            if re.match(r"(?:-\d+)?\s+(?:trial|study|studies)\b", pezzo[m.end():m.end() + 12]):
                continue                                                        # nome di uno studio
            pos = da + m.start(); dist = centro - pos if pos < centro else (pos - centro) * 1.5
            if FINE_FRASE.search(pezzo[min(pos, centro) - da:max(pos, centro) - da]):
                costo_frase = 200
            else:
                costo_frase = 0
            titolo = 150 if chiave(n) in chiave(t[:500]) else 0
            cand.append((dist + costo + costo_frase - titolo, n))
    if not cand:                                                                 # titolo del comunicato
        for schema in (MARCHIO, CODICE, INN):
            for m in schema.finditer(t[:900]):
                n = next((g for g in m.groups() if g), m.group(0)) if m.groups() else m.group(0)
                if n.lower() not in fuori and chiave(n) not in fuori:
                    cand.append((2000 + m.start(), n))
    cand.sort()
    return (cand[0][1] if cand else ""), sorted({chiave(n) for d, n in cand if d <= 500} | ({chiave(cand[0][1])} if cand else set()))


def ore():
    """Ora di accettazione (UTC) di ogni deposito trovato."""
    d = pd.read_csv(D / "trovati.csv"); d = d.drop_duplicates("acc")[["acc", "cik"]]
    p = pd.read_parquet(P184 / "depositi.parquet", columns=["acc", "utc"]).drop_duplicates("acc")
    d = d.merge(p, on="acc", how="left"); manca = d[d.utc.isna()]
    print("depositi", len(d), "senza ora in casa", len(manca), "società", manca.cik.nunique(), flush=True)
    trovate = {}
    for cik, g in manca.groupby("cik"):
        serve = set(g.acc)
        j = chiedi(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()
        pagine = [j["filings"]["recent"]]
        altri = list(j["filings"].get("files", []))
        while True:
            for q in pagine:
                for acc, t in zip(q["accessionNumber"], q["acceptanceDateTime"]):
                    if acc in serve:
                        trovate[acc] = pd.Timestamp(t[:19]); serve.discard(acc)
            if not serve or not altri:
                break
            pagine = [chiedi("https://data.sec.gov/submissions/" + altri.pop()["name"]).json()]
    d["utc"] = d.utc.fillna(d.acc.map(trovate))
    d[["acc", "utc"]].to_csv(D / "ore.csv", index=False)
    print("ancora senza ora", int(d.utc.isna().sum()))


def menzioni():
    d = pd.read_csv(D / "trovati.csv").drop_duplicates(["acc", "file"])
    ore_ = pd.read_csv(D / "ore.csv", parse_dates=["utc"]).set_index("acc").utc
    R = []; letti = 0
    for x in d.itertuples():
        f = T / f"{x.acc}__{x.file}.txt.gz"
        if not f.exists() or pd.isna(ore_.get(x.acc)):
            continue
        letti += 1
        ny = ore_[x.acc].tz_localize("UTC").tz_convert(NY).tz_localize(None)
        with gzip.open(f, "rt", encoding="utf-8") as g:
            testo = g.read()
        azienda = x.nome.split("  (")[0]
        t, trovate = date_in(testo, ny.normalize())
        for anc, a, b, g in trovate:
            prim, nomi = farmaci(t, anc, a, azienda)
            R.append({"cik": x.cik, "nome": azienda, "acc": x.acc, "file": x.file, "noto": ny, "data": g, "farmaco": prim, "nomi": " ".join(nomi),
                      "estesa": bool(ESTESA.search(t[max(0, min(anc, a) - 250):b + 100])), "pos": a,
                      "brano": t[max(0, min(anc, a) - 300):max(anc + 40, b) + 120]})
    m = pd.DataFrame(R).sort_values(["cik", "noto", "data"])
    m.to_csv(D / "menzioni.csv.gz", index=False)
    print("documenti letti", letti, "con almeno una data", m.drop_duplicates(["acc", "file"]).shape[0], "menzioni", len(m), "società", m.cik.nunique())


def lega(g: pd.DataFrame) -> list[dict]:
    """Menzioni di una società in ordine di conoscenza -> decisioni, con la storia delle date annunciate."""
    out = []
    for r in g.sort_values(["noto", "data"]).itertuples():
        nomi = set(str(r.nomi).split()); prim = chiave(str(r.farmaco)) if isinstance(r.farmaco, str) else ""
        stessa = [d for d in out if d["storia"][-1][1] == r.data]
        aperte = [d for d in out if d["storia"][-1][1] > r.noto.normalize() and abs((r.data - d["storia"][-1][1]).days) <= 200]
        uguali = [d for d in aperte if (prim and prim in d["prim"]) or (d["prim"] & nomi)]
        if stessa:
            d = next((d for d in stessa if (prim in d["prim"]) or (d["prim"] & nomi)), stessa[0])
        elif uguali:
            d = min(uguali, key=lambda d: abs((r.data - d["storia"][-1][1]).days))
            d["storia"].append((r.noto, r.data))
        else:
            rinvio = [d for d in aperte if 30 <= (r.data - d["storia"][-1][1]).days <= 130] if r.estesa else []
            if len(rinvio) == 1:
                d = rinvio[0]; d["storia"].append((r.noto, r.data))
            else:
                d = {"cik": r.cik, "nome": r.nome, "farmaco": r.farmaco, "prim": set(), "nomi": set(), "storia": [(r.noto, r.data)],
                     "acc": r.acc, "file": r.file, "brano": r.brano}
                out.append(d)
        if prim: d["prim"].add(prim)
        d["nomi"] |= nomi
    return out


def decisioni():
    m = pd.read_csv(D / "menzioni.csv.gz", parse_dates=["noto", "data"])
    R = [d for _, g in m.groupby("cik") for d in lega(g)]
    t = pd.DataFrame([{"id": i, "cik": d["cik"], "nome": d["nome"], "farmaco": d["farmaco"], "nomi": " ".join(sorted(d["prim"] | d["nomi"])),
                       "noto": d["storia"][0][0], "data_prima": d["storia"][0][1], "data": d["storia"][-1][1],
                       "storia": json.dumps([(str(a), str(b.date())) for a, b in d["storia"]]), "acc": d["acc"], "file": d["file"], "brano": d["brano"]} for i, d in enumerate(R)])
    t.to_csv(D / "decisioni.csv.gz", index=False)
    print("decisioni", len(t), "con rinvio o anticipo", int((t.data != t.data_prima).sum()), "senza farmaco", int(t.farmaco.isna().sum()))
    print(t.data.dt.year.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    {"ore": ore, "menzioni": menzioni, "decisioni": decisioni}[sys.argv[1]]()
