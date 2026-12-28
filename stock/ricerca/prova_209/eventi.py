"""Prova 209 (REGOLE.md, AMBIGUITA.md): frazionamenti nei prezzi, società, data dell'annuncio nei depositi SEC. Nessun rendimento. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_209.eventi frazionamenti | annunci
La ricerca degli annunci è quella dell'aggiunta alle regole (seconda passata); la prima passata è in risultati/annunci.csv."""
import glob, gzip, html, json, re, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca import dati_comuni as dc, vault, legame as LG

QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; D = DATI / "p209"; RIS = QUI / "risultati"
FATTORI = [1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 50]
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FONDI = re.compile(r"\b(ETF|ETFs|ETN|ETNs|ProShares|Direxion|iShares|SPDR|Fund|Funds|Index)\b", re.I)


def flat(s): return re.sub(r"[^a-z0-9]", "", str(s).lower())


def parola(nome):
    p = [x for x in re.sub(r"\s+", " ", str(nome)).strip().split(" ") if x]
    if p and p[0].lower() == "the" and len(p) > 1: p = p[1:]
    return flat(p[0]) if p else ""


def percorso(s, adj):
    f = DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{adj}.csv.gz"
    return f if f.exists() else D / f.name


def leggi(s, adj):
    f = percorso(s, adj)
    if not f.exists(): return None
    d = pd.read_csv(f, usecols=["ora", "Close", "Volume"])
    d.index = pd.to_datetime(d.ora.str[:10]); d = d[~d.index.duplicated()].sort_index()
    return vault.taglia(d[(d.Close > 0) & (d.Volume > 0)])[["Close", "Volume"]]


def calendario():
    g = leggi("SPY", "all").index
    return g[g >= "2015-01-01"]


def simboli():
    return sorted(re.search(r"alpaca_(.+)_1Day_2015-01-01_2024-12-31_all", f).group(1) for f in glob.glob(str(DATI / "alpaca_*_1Day_2015-01-01_2024-12-31_all.csv.gz")))


def trova(s):
    a, g = leggi(s, "all"), leggi(s, "raw")
    if a is None or g is None: return []
    j = pd.concat([g.Close.rename("g"), a.Close.rename("a"), g.Volume.rename("v")], axis=1, join="inner")
    if len(j) < 2: return []
    k = (j.g / j.a).to_numpy(); q = k[:-1] / k[1:]; R = []
    for i in np.flatnonzero((q > 1.47) & (q < 51)):
        for f in FATTORI:
            if abs(q[i] / f - 1) <= 0.015:
                mossa = j.g.iat[i + 1] * f / j.g.iat[i] - 1
                if abs(mossa) < 0.2: R.append(dict(sim=s, giorno=j.index[i + 1], prima=j.index[i], fattore=f, rapporto=q[i], mossa=mossa, grezzo_prima=j.g.iat[i]))
    return R


def nomi_alpaca():
    out = {}
    for f in ("titoli_alpaca.csv", "p64_elenco.csv"):
        d = pd.read_csv(DATI / f, dtype=str, keep_default_na=False)
        for s, n in zip(d.simbolo, d.nome):
            if n.strip(): out.setdefault(s, n)
    return out


def frazionamenti():
    cal = calendario()
    with Pool(4) as p: R = [x for L in p.map(trova, simboli(), chunksize=40) for x in L]
    e = pd.DataFrame(R); e = e[cal.searchsorted(e.giorno) - cal.searchsorted(e.prima) <= 10]
    e = e[e.giorno.between("2016-01-01", "2024-12-31")].sort_values(["giorno", "sim"]).reset_index(drop=True)
    print("frazionamenti", len(e), e.giorno.dt.year.value_counts().sort_index().to_dict())
    big = []                                                        # conteggio delle regole: grezzo >= 20 e mediana 63 >= 20 milioni
    for r in e.itertuples():
        g = leggi(r.sim, "raw"); w = (g.Close * g.Volume)[:r.prima].iloc[-63:]
        big.append(bool(r.grezzo_prima >= 20 and len(w) == 63 and w.median() >= 2e7))
    e["grosso"] = big
    na = nomi_alpaca(); e["nome"] = [na.get(s, "") for s in e.sim]
    e = LG.attacca(e, g="prima")
    e["fonte_cik"] = np.where(e.cik.notna(), "legame", "")
    sec = {LG_sim(v["ticker"]): int(v["cik_str"]) for v in json.loads((DATI / "sec_company_tickers.json").read_text()).values()}
    for i in e.index[e.cik.isna()]:
        c = sec.get(e.at[i, "sim"])
        if c: e.at[i, "cik"] = c; e.at[i, "fonte_cik"] = "elenco SEC"
    e["fondo"] = e.nome.str.contains(FONDI)
    e.to_csv(RIS / "frazionamenti.csv", index=False)
    print("grossi", int(e.grosso.sum()), e[e.grosso].giorno.dt.year.value_counts().sort_index().to_dict())
    print("grossi per fonte", e[e.grosso].fonte_cik.value_counts().to_dict(), "| grossi fondi", int((e.grosso & e.fondo).sum()), "| tutti con società e non fondi", int((e.cik.notna() & ~e.fondo).sum()))


def LG_sim(s): return str(s).strip().upper().replace("/", ".").replace("-", ".")


# --- annunci ---------------------------------------------------------------
_ultimo = [0.0]


def get(url, **kw):
    for k in range(9):
        attesa = _ultimo[0] + 0.55 - time.time()
        if attesa > 0: time.sleep(attesa)
        _ultimo[0] = time.time()
        try: r = requests.get(url, headers=UA, timeout=60, **kw)
        except requests.RequestException: time.sleep(3 * (k + 1)); continue
        if r.status_code == 200: return r
        if r.status_code == 404: return None
        time.sleep(5 * (k + 1))
    raise RuntimeError(f"SEC non risponde: {url}")


PAROLE = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 10: "ten", 15: "fifteen", 20: "twenty", 25: "twenty[- ]five", 50: "fifty"}


def schema(f):
    n, m = (3, 2) if f == 1.5 else (int(f), 1)
    N = rf"(?:{n}|{PAROLE[n]})"; M = rf"(?:{m}(?:\.0+)?|{PAROLE[m]})"
    return re.compile(rf"(?<![\w.,-]){N}(?:\s*-\s*|\s+)(?:for|FOR|For)(?:\s*-\s*|\s+){M}(?![\w]|[.,]\d)|(?<![\w.,:-]){n}\s*:\s*{m}(?![\d:]|[.,]\d)", re.I)


def pulisci(testo):
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", testo)
    t = re.sub(r"(?i)</?(p|div|br|tr|table|li|h\d|td)\b[^>]*>", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    t = re.sub("[\u2010-\u2015\u2212]", "-", t)
    return re.sub(r"\s+", " ", t)


def cerca_rapporto(t, f):
    """(posizione, pezzo di testo) del primo rapporto entro 300 caratteri da «stock split», altrimenti None."""
    ancore = [(a.start(), a.end()) for a in re.finditer(r"stock[\s-]+split", t, re.I)]
    if not ancore: return None
    for m in schema(f).finditer(t):
        for a, z in ancore:
            if max(m.start() - z, a - m.end(), 0) <= 300:
                i = min(a, m.start()); j = max(z, m.end())
                return m.group(0), t[max(i - 350, 0):j + 350]
    return None


FRASI = ['"stock split"', '"forward split"', '"split of"']
MODULI = "8-K,PRE 14A,DEF 14A,DEFA14A"
ANCORE = re.compile(r"stock[\s-]+split|forward[\s-]+split|\bsplit of\b", re.I)
INTENZIONE = re.compile(r"\b(approved|declared|announced|intends|plans|proposal|proposed|request|seek)\b", re.I)
CONTRATTO = re.compile(r"in the event of|any stock split|adjusted for|equitably adjust|similar transaction|recapitalization", re.I)


def cerca_annuncio(t, f):
    """(come, pezzo di testo) del primo passo valido (REGOLE, aggiunta punto 2; AMBIGUITA 18-20), altrimenti None."""
    s = schema(f)
    for a in ANCORE.finditer(t):
        i, j = max(a.start() - 300, 0), a.end() + 300; w = t[i:j]
        if re.search(r"\breverse\b", w, re.I): continue
        m = s.search(w)
        if m: return m.group(0), t[max(i - 100, 0):j + 100]
        v = INTENZIONE.search(w)
        if v and not CONTRATTO.search(w): return "intenzione: " + v.group(0).lower(), t[max(i - 100, 0):j + 100]
    return None


def ricerca(cik, da_giorno, a_giorno, moduli=MODULI):
    H = {}
    for q in FRASI:
        da = 0
        while True:
            par = {"q": q, "ciks": f"{cik:010d}", "dateRange": "custom", "startdt": str(da_giorno.date()), "enddt": str(a_giorno.date()), "from": da}
            if moduli: par["forms"] = moduli
            j = get("https://efts.sec.gov/LATEST/search-index", params=par).json()["hits"]
            for h in j["hits"]: H[h["_id"]] = h
            da += len(j["hits"])
            if not j["hits"] or da >= j["total"]["value"] or da >= 500: break
    out = [dict(data=h["_source"]["file_date"], adsh=h["_source"]["adsh"], file=h["_id"].split(":", 1)[1], tipo=h["_source"].get("file_type", ""), modulo=h["_source"].get("form", ""),
                seq=h["_source"].get("sequence", 0), nomi=" | ".join(h["_source"].get("display_names", []))) for h in H.values()]
    return sorted(out, key=lambda x: (x["data"], x["adsh"], int(x["seq"] or 0)))


def scarica_doc(cik, h):
    if not re.search(r"\.(htm|html|txt)$", h["file"], re.I): return None
    x = get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{h['adsh'].replace('-', '')}/{h['file']}")
    return None if x is None else pulisci(x.text)


def uno(r):
    cik = int(r.cik); doc = ricerca(cik, r.giorno - pd.Timedelta(days=200), r.giorno); letti = 0
    out = dict(sim=r.sim, giorno=str(r.giorno.date()), fattore=r.fattore, cik=cik, trovati=len(doc), letti=0, stato="nessun documento")
    for h in doc:
        t = scarica_doc(cik, h)
        if t is None: continue
        letti += 1; out["letti"] = letti; out["stato"] = "senza annuncio"
        v = cerca_annuncio(t, r.fattore)
        if v is None: continue
        if r.fonte_cik != "legame" and parola(r.nome) not in flat(h["nomi"]): out["stato"] = "nome non coincide"; return out
        out.update(stato="ok" if pd.Timestamp(h["data"]) < r.giorno else "giorno del frazionamento", data=h["data"], adsh=h["adsh"], file=h["file"], tipo=h["tipo"], modulo=h["modulo"],
                   depositante=h["nomi"], rapporto_testo=v[0], brano=v[1])
        return out
    return out


def annunci():
    e = pd.read_csv(RIS / "frazionamenti.csv", parse_dates=["giorno", "prima"])
    D.mkdir(parents=True, exist_ok=True); f = D / "annunci2.jsonl"; fatti = {}
    if f.exists():
        for x in f.read_text().splitlines(): y = json.loads(x); fatti[(y["sim"], y["giorno"])] = y
    prima = pd.read_csv(RIS / "annunci.csv")                      # gli stessi candidati della prima ricerca
    chiavi = set(zip(prima.sim, prima.giorno))
    cand = [r for r in e[e.cik.notna() & ~e.fondo].itertuples() if (r.sim, str(r.giorno.date())) in chiavi]
    print("candidati", len(cand), "già fatti", len(fatti), flush=True)
    t0 = time.time()
    for r in cand:
        k = (r.sim, str(r.giorno.date()))
        if k in fatti: continue
        if time.time() - t0 > 520: print("pausa", flush=True); break
        o = uno(r)
        with f.open("a") as g: g.write(json.dumps(o) + "\n")
        fatti[k] = o
    A = pd.DataFrame([fatti[(r.sim, str(r.giorno.date()))] for r in cand if (r.sim, str(r.giorno.date())) in fatti])
    A.to_csv(RIS / "annunci2.csv", index=False)
    print("fatti", len(A), "di", len(cand), A.stato.value_counts().to_dict(), "| letti", int(A.letti.sum()), "| moduli", A[A.stato == "ok"].modulo.value_counts().to_dict())


if __name__ == "__main__": {"frazionamenti": frazionamenti, "annunci": annunci}[sys.argv[1]]()
