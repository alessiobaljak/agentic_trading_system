"""Prova 147: dai pezzi di testo agli eventi (società, efficacia, rapporto, gruppo). Nessun prezzo, nessun rendimento.
Uso: python3 -m stock.ricerca.prova_147.eventi      ->  eventi.csv e risultati/documenti_letti.csv"""
import gzip, json, re, collections
from pathlib import Path
import pandas as pd
from stock.ricerca import legame as LG

QUI = Path(__file__).resolve().parent; D = QUI.parent / "dati" / "p147"; RIS = QUI / "risultati"

SU = re.compile(r"\bround(?:ed|ing|s)?(?:[\s-]+\w+){0,2}?[\s-]+up(?:ward)?\b|\bround(?:ed)?[\s-]?up\b", re.I)
FRAZ = re.compile(r"fraction", re.I)
INTERO = re.compile(r"whole (?:share|number)|(?:next|nearest) (?:whole |full )?(?:share|number)|one (?:whole |full )?share|full share", re.I)
SPLIT = re.compile(r"reverse (?:stock |share )?split|stock split|share consolidation|reverse split", re.I)
MEZZO = re.compile(r"(?:one[- ]half|0?\.5\b|\bhalf\b)[^.;]{0,80}round|round[^.;]{0,60}(?:one[- ]half|0?\.5 )|up or down|down or up|even halves|rounded down", re.I)
ALTRO = re.compile(r"exercise price|warrant|option|conver(?:sion|tible|ted into)|to the nearest (?:whole )?cent|adjustment factor|preferred", re.I)
SOCI = re.compile(r"stockholder|shareholder|holder of record|holders? of (?:the )?(?:company's )?common|fractional shares? (?:of common stock )?(?:will|shall) be issued", re.I)
DEPOS = re.compile(r"participant[- ]level|level of (?:each |the )?(?:DTC )?participant|DTC participant|depository (?:participant )?level|DTC level|level of (?:the )?(?:Depository|DTC)|per participant", re.I)
TITOL = re.compile(r"beneficial (?:owner|holder)|beneficially own", re.I)
CASSA = re.compile(r"cash (?:payment )?in lieu|in lieu of [^.]{0,120}(?:cash|paid in cash)|paid in cash for (?:any |such )?fraction", re.I)
FUORI = re.compile(r"\bOTC(?:QB|QX| ?Pink| Markets| Bulletin| marketplace|:)", re.I)

# esclusioni nate dal primo controllo a mano (AMBIGUITA 16)
NON_SPLIT = re.compile(r"exchange ratio|merger consideration|merger sub|spin[- ]?off|distribution ratio|you would have received|\bemployee\b|previously disclosed to|company capital stock|parent common stock", re.I)
PASSATO = re.compile(r"\b(?:were|was|been) rounded|effectuated", re.I)
SCELTA = re.compile(r"(?:whether|either|elect)\b[^.]{0,250}\bcash\b|\bcash\b[^.]{0,120}\bor\b[^.]{0,80}round", re.I)
AVANTI = re.compile(r"reverse\s*/\s*forward|reverse[\s-]+(?:stock )?split[^.]{0,80}(?:followed|immediately)[^.]{0,80}forward (?:stock )?split|forward split[^.]{0,120}immediately (?:after|following)", re.I)
INTERVALLO = re.compile(r"between|range|not less|no less|up to|at least|not more|maximum", re.I)
MESI = "January|February|March|April|May|June|July|August|September|October|November|December"
DATA = re.compile(rf"\b({MESI})\s+(\d{{1,2}})(?:st|nd|rd|th)?\s*,?\s+(20\d\d)", re.I)
NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
       "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "twenty-five": 25, "thirty": 30, "thirty-five": 35, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
       "seventy-five": 75, "eighty": 80, "ninety": 90, "one hundred": 100, "hundred": 100, "two hundred": 200}
PAR = "|".join(sorted(NUM, key=len, reverse=True))
N_ = rf"(?:(?:{PAR})(?:[\s-](?:one|two|three|four|five|six|seven|eight|nine)\b)?\s*(?:\(([\d,]+)\))?|([\d,]+(?:\.\d+)?))"
RAPP = re.compile(rf"(?<![\w.,])(?:one|1)(?:\.0+)?\s*(?:\(1\)\s*)?(?:(?:new )?share\s*)?[\s-]*(?:-\s*)?for(?:\s*-\s*|\s+)(?:each |every )?({N_})|(?<![\w.,:])1\s*:\s*(\d{{1,3}})(?![\d:.])", re.I)


def rapporti(t):
    out = []
    for m in RAPP.finditer(t):
        v = m.group(2) or m.group(3) or m.group(4)
        if v is None:
            p = re.sub(r"\s*\(.*", "", m.group(1).lower()).strip()
            v = NUM.get(p)
            if v is None:
                q = re.split(r"[\s-]", p); v = sum(NUM.get(x, 0) for x in q) or None
        try: v = float(str(v).replace(",", ""))
        except (ValueError, TypeError): continue
        if 1 < v <= 5000: out.append(v)
    return out


def classifica(t):
    """(segno, gruppo, brano): segno = 'su' (clausola di arrotondamento in su), 'depositari', 'cassa' o ''."""
    a = AVANTI.search(t)
    if a: return "cassa", "cassa", t[max(a.start() - 200, 0):a.end() + 200]       # raggruppa e riframmenta: chi ha 1 quota viene pagato
    buoni = []
    for m in SU.finditer(t):
        w = t[max(m.start() - 450, 0):m.end() + 300]
        a = max(t.rfind(". ", 0, m.start()), t.rfind("[...]", 0, m.start()), m.start() - 500); b = t.find(". ", m.end()); b = m.end() + 300 if b < 0 or b - m.end() > 400 else b
        frase = t[max(a, 0):b + 1]; vicino = t[max(m.start() - 250, 0):m.end() + 150]
        if not (FRAZ.search(vicino) and (INTERO.search(vicino) or re.search(r"shares?", frase, re.I))): continue
        if MEZZO.search(frase): continue
        if ALTRO.search(frase) and not SOCI.search(frase): continue
        if not SPLIT.search(t[max(m.start() - 2500, 0):m.end() + 1500]): continue
        if NON_SPLIT.search(frase) or PASSATO.search(frase) or SCELTA.search(frase): continue
        buoni.append((m.start(), frase, w))
    if buoni:
        tutto = " ".join(w for _, _, w in buoni)
        brano = max((f for _, f, _ in buoni), key=lambda f: bool(DEPOS.search(f)) * 2 + bool(TITOL.search(f)))
        if DEPOS.search(tutto): return "depositari", "depositari", brano
        return "su", "titolare" if TITOL.search(tutto) else "non dice", brano
    for m in CASSA.finditer(t):
        w = t[max(m.start() - 300, 0):m.end() + 200]
        if FRAZ.search(w) and SPLIT.search(t[max(m.start() - 2500, 0):m.end() + 1500]) and not re.search(r"warrant|merger|exchange ratio", w, re.I): return "cassa", "cassa", w
    return "", "", ""


def data_testo(t, deposito):
    """Data di efficacia scritta nel testo: prima quella «split-adjusted», poi «effective»; fra -10 e +200 giorni dal deposito."""
    voti = collections.Counter()
    for m in DATA.finditer(t):
        try: g = pd.Timestamp(f"{m.group(1)} {m.group(2)} {m.group(3)}")
        except ValueError: continue
        if not -10 <= (g - deposito).days <= 200: continue
        prima = t[max(m.start() - 220, 0):m.start()]; dopo = t[m.end():m.end() + 160]
        if re.search(r"(?:after|following|at) the close|close of (?:business|trading|the market)|\b(?:[4-9]|1[01])(?::\d\d)? ?p\.?m", prima[-90:] + dopo[:60], re.I): voti[g + pd.offsets.BDay(1)] += 1
        elif re.search(r"split[- ]adjusted|post[- ](?:reverse[- ])?split|commencement of trading|open(?:ing)? of (?:trading|the market)|market open|beg[ia]ns? trading", prima[-220:] + dopo, re.I): voti[g] += 10
        elif re.search(r"effective|take effect", prima[-120:] + dopo[:60], re.I) and SPLIT.search(t[max(m.start() - 600, 0):m.end() + 300]): voti[g] += 1
    if not voti: return pd.NaT
    g = max(voti, key=lambda k: (voti[k], k))
    return g + pd.offsets.BDay(0)


def simboli_testo(t):
    s = re.findall(r"(?:Nasdaq|NASDAQ|NYSE(?: American| MKT)?|OTCQB|OTCQX|OTC(?: ?Pink)?)(?: (?:Capital|Global(?: Select)?) Market)?\s*:\s*([A-Z]{1,5})\b", t)
    s += re.findall(r"(?:trading symbol|symbol|ticker)\s*,?\s*(?:of |is |will (?:be|remain) )?[\"“'‘(]\s*([A-Z]{1,5})\s*[\"”'’.,)]", t)
    s += re.findall(r"Common (?:Stock|Shares)[^|]{0,60}?\b([A-Z]{2,5})\b\s+(?:The )?(?:Nasdaq|NASDAQ|New York Stock Exchange|NYSE)", t)
    return [x for x in s if x not in {"THE", "OTC", "NYSE", "LLC", "INC", "SEC", "CUSIP", "NEW", "USD", "NONE"}]


def calendario():
    f = QUI.parent / "dati" / "alpaca_SPY_1Day_2015-01-01_2024-12-31_all.csv.gz"
    d = pd.to_datetime(pd.read_csv(f, usecols=["ora"]).ora.str[:10])
    return pd.DatetimeIndex(sorted(d[d <= "2024-12-31"].unique()))


def letti():
    r = pd.read_csv(D / "risultati_ricerca.csv", parse_dates=["data"]).set_index("id"); T = {}
    with gzip.open(D / "documenti.jsonl.gz", "rt") as g:
        for l in g: y = json.loads(l); T[y["id"]] = y
    R = []
    for i, x in r.iterrows():
        y = T.get(i, {}); t = y.get("testo") or ""
        segno, gruppo, brano = classifica(t)
        d = data_testo(t, x.data); q = rapporti(t)
        nomi = [s.strip() for m in re.finditer(r"\(([A-Z0-9., \-]+)\)\s+\(CIK", str(x.nomi)) for s in m.group(1).split(",")]
        R.append(dict(id=i, data=x.data, cik=int(x.cik), modulo=x.modulo, nome=str(x.nomi).split(" (CIK")[0][:60], segno=segno, gruppo=gruppo, data_testo=d,
                      n_testo=collections.Counter(q).most_common(1)[0][0] if q else None, sim_testo=";".join(dict.fromkeys(simboli_testo(t + " " + y.get("inizio", "")))),
                      sim_sec=";".join(nomi), fuori=bool(FUORI.search(t + " " + y.get("inizio", ""))), n_frase="" if INTERVALLO.search(brano) else ";".join(str(v) for v in rapporti(brano)), brano=brano[:900]))
    return pd.DataFrame(R)


def main():
    L = letti(); L.to_csv(D / "documenti_letti.csv", index=False)
    cal = calendario()
    ca = pd.read_csv(QUI.parent / "prova_109" / "dati" / "eventi_reverse_split.csv", parse_dates=["ex_date"], keep_default_na=False, dtype={"symbol": str})
    ca["n"] = ca.old_rate / ca.new_rate; ca = ca[ca.n > 1]
    per_sim = {s: x for s, x in ca.groupby("symbol")}
    leg = LG.legame()
    sec = collections.defaultdict(list)
    for v in json.loads((QUI.parent / "dati" / "sec_company_tickers.json").read_text()).values(): sec[int(v["cik_str"])].append(v["ticker"].replace("-", "."))
    E = []; senza = []
    for cik, x in L.groupby("cik"):
        x = x.sort_values(["data", "id"])
        if not x.segno.isin(["su", "depositari"]).any(): continue
        forti = [s for col in ("sim_sec", "sim_testo") for v in x[col] for s in str(v).split(";") if s] + sec.get(cik, [])
        lg = leg[leg.cik == cik]
        S = []
        for s in dict.fromkeys(forti + list(lg.sim)):
            if s not in per_sim: continue
            for r in per_sim[s].itertuples():
                suoi = lg[lg.sim == s]
                # il simbolo vale se i documenti cadono vicino al raggruppamento
                if not ((x.data >= r.ex_date - pd.Timedelta(days=365)) & (x.data <= r.ex_date + pd.Timedelta(days=30))).any(): continue
                if s not in forti and not ((suoi.da <= r.ex_date) & (suoi.a >= r.ex_date)).any(): continue
                td = x.data_testo.dropna(); vic = bool(len(td) and (abs((td - r.ex_date).dt.days) <= 5).any())
                S.append(dict(eff=r.ex_date, n=r.n, sim=s, fonte="alpaca", vic=vic, forza=(s in forti) * 2 + vic))
        date = []
        for r in sorted(S, key=lambda r: (-r["forza"], r["eff"])):          # una riga per raggruppamento (simboli doppi)
            if all(abs((r["eff"] - q["eff"]).days) > 20 for q in date): date.append(r)
        # raggruppamenti scritti solo nel testo
        for y in x[x.data_testo.notna() & x.segno.isin(["su", "depositari"])].sort_values("data", ascending=False).itertuples():
            if all(abs((y.data_testo - q["eff"]).days) > 120 for q in date):
                date.append(dict(eff=y.data_testo, n=None, sim=next((s for s in forti), ""), fonte="testo", vic=True, forza=0))
        usati = set()
        for q in sorted(date, key=lambda q: q["eff"]):
            eff = q["eff"]; i = cal.searchsorted(eff)
            if not ("2016-01-01" <= str(eff.date()) <= "2024-12-31") or i < 1 or i >= len(cal): continue
            eff = cal[i]; ultimo = cal[i - 1]
            vicini = x[(x.data >= eff - pd.Timedelta(days=365)) & (x.data <= eff + pd.Timedelta(days=30)) & ~x.id.isin(usati) & (x.segno != "")]
            if not vicini.segno.isin(["su", "depositari"]).any(): continue
            usati |= set(vicini[vicini.data < eff].id)
            prima = vicini[vicini.data < ultimo]
            passati = [z["eff"] for z in date if 20 < (eff - z["eff"]).days <= 400]
            if len(prima): prima = prima[[not any(-5 <= (d - z).days <= 45 for z in passati) for d in prima.data]]
            n = q["n"]
            if n is None:
                v = vicini.n_testo.dropna(); n = float(v.iloc[-1]) if len(v) else None
            tn = x[x.id.isin(vicini.id)].n_testo.dropna()
            base = dict(cik=cik, nome=x.nome.iloc[-1], sim=q["sim"], efficacia=eff.date(), ultimo_giorno=ultimo.date(), n=n, fonte=q["fonte"],
                        n_testo=float(tn.iloc[-1]) if len(tn) else None, data_testo_ok=q["vic"], fuori_testo=bool(vicini.fuori.any()),
                        anticipo_una_seduta_in_piu=bool((vicini[vicini.data < cal[max(i - 2, 0)]].segno == "su").any()))
            if n is not None and len(prima):
                prima = prima[[not f or any(abs(float(v) / n - 1) < .02 for v in str(f).split(";")) for f in prima.n_frase]]
            if not len(prima): E.append(dict(base, esito="scartato", motivo="clausola di un altro raggruppamento" if ((vicini.data < ultimo) & vicini.segno.isin(["su", "depositari"])).any() else "modulo non depositato in tempo", gruppo="", doc="", deposito="", brano="")); continue
            y = prima.iloc[-1]
            motivo = {"su": "", "depositari": "solo livello dei depositari", "cassa": "contanti al posto delle frazioni"}[y.segno]
            E.append(dict(base, esito="scartato" if motivo else "tenuto", motivo=motivo, gruppo=y.gruppo, doc=y.id, deposito=y.data.date(), brano=y.brano))
        if not date: senza.append(cik)
    E = pd.DataFrame(E).sort_values(["efficacia", "cik"]).reset_index(drop=True)
    E.loc[E.n.isna() & (E.esito == "tenuto"), ["esito", "motivo"]] = ["scartato", "rapporto non letto"]
    E.to_csv(QUI / "eventi.csv", index=False)
    print("documenti", len(L), "segno", L.segno.value_counts().to_dict())
    print("società con clausola", L[L.segno.isin(["su", "depositari"])].cik.nunique(), "| senza raggruppamento trovato", len(senza))
    print("eventi", len(E), "| esiti", E.esito.value_counts().to_dict()); print("motivi", E[E.esito == "scartato"].motivo.value_counts().to_dict())
    k = E[E.esito == "tenuto"]; print("tenuti: fonte", k.fonte.value_counts().to_dict(), "| gruppo", k.gruppo.value_counts().to_dict())
    print("per anno", pd.to_datetime(k.efficacia).dt.year.value_counts().sort_index().to_dict())
    a = k[(k.fonte == "alpaca") & k.n_testo.notna()]; print("rapporto testo=Alpaca", round(float((abs(a.n_testo / a.n - 1) < .02).mean()), 3), len(a), "| data testo entro 5 g", round(float(k[k.fonte == "alpaca"].data_testo_ok.mean()), 3))


if __name__ == "__main__": main()
