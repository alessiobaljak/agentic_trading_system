"""Prova 333: scarichi dalla SEC (una richiesta ogni 2 secondi). Si può interrompere e riprendere; diario in dati/p333/scarico.log.
python3 -m stock.ricerca.prova_333.scarica indice          -> indice DEF 14A del 2015 e mancate consegne di ottobre-dicembre 2015
python3 -m stock.ricerca.prova_333.scarica lista FILE      -> i documenti elencati in FILE (parquet con colonne cik, data, percorso), nell'ordine dato"""
import gzip, html, io, json, re, sys, zipfile
import pandas as pd

from stock.ricerca.prova_333.comune import D, TMP, UA, apri, diario
from stock.ricerca.prova_333.estrai import ritagli

PAGINA = "https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data"
TESTI = D / "testi.jsonl"


def indice():
    if not (D / "def14a_2015.parquet").exists():
        R = []
        for q in range(1, 5):
            r = apri(f"https://www.sec.gov/Archives/edgar/full-index/2015/QTR{q}/form.gz"); assert r is not None and r.status_code == 200, q
            for riga in gzip.decompress(r.content).decode("latin-1").splitlines():
                m = re.match(r"^(DEF 14A)\s{2,}(.+?)\s{2,}(\d+)\s+(\d{4}-\d{2}-\d{2})\s+(edgar/\S+)\s*$", riga)
                if m: R.append((int(m.group(3)), pd.Timestamp(m.group(4)), m.group(2), m.group(5)))
            diario("indice 2015", q, len(R))
        pd.DataFrame(R, columns=["cik", "data", "nome", "percorso"]).to_parquet(D / "def14a_2015.parquet", index=False)
    (D / "ftd").mkdir(exist_ok=True)
    voluti = [f"2015{m:02d}{h}" for m in (10, 11, 12) for h in "ab"]
    if all((D / "ftd" / f"a_{k}.parquet").exists() for k in voluti): return
    from stock.ricerca.prova_280.scarica import riduci
    from stock.ricerca.prova_333.dati import frazionamenti
    h = apri(PAGINA).content.decode("utf-8", "replace"); U = {}
    for u in re.findall(r'href="([^"]*cnsfails(?:20)\d{4}[ab][^"]*\.zip)"', h):
        U.setdefault(re.search(r"cnsfails(\d{6}[ab])", u).group(1), u if u.startswith("http") else "https://www.sec.gov" + u)
    for k in voluti:
        r = apri(U[k]); assert r.status_code == 200, k
        a, c = riduci(k, r.content, frazionamenti())
        a.to_parquet(D / "ftd" / f"a_{k}.parquet", index=False); c.to_parquet(D / "ftd" / f"c_{k}.parquet", index=False)
        diario("mancate consegne", k, len(a))


def testo_visibile(grezzo):
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", grezzo)
    t = re.sub(r"(?i)</?(p|div|tr|br|td|table|li|h\d)\b[^>]*>", " ", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t).replace("\xa0", " ").replace("​", "")
    return re.sub(r"\s+", " ", t)


def primo_documento(url, tetto=12_000_000):
    r = apri(url)
    if r is None or r.status_code != 200: return None
    pezzi, n, coda = [], 0, b""
    try:
        for c in r.iter_content(1 << 16):
            pezzi.append(c); n += len(c)
            if b"</DOCUMENT>" in coda + c or n > tetto: break
            coda = c[-16:]
    except Exception:
        return None
    finally:
        r.close()
    return b"".join(pezzi).split(b"</DOCUMENT>")[0].decode("latin-1")


def fatti():
    if not TESTI.exists(): return set()
    F = set()
    for r in TESTI.open():
        try: F.add(json.loads(r)["percorso"])
        except (ValueError, KeyError): pass
    return F


def lista(file):
    c = pd.read_parquet(file); gia = fatti(); c = c[~c.percorso.isin(gia)].drop_duplicates("percorso")
    diario("lista", file, "da scaricare", len(c))
    for i, x in enumerate(c.itertuples()):
        g = primo_documento("https://www.sec.gov/Archives/" + x.percorso)
        if g is None: diario("non scaricato", x.percorso); continue
        testa = g[:1500]; t = testo_visibile(g)
        riga = dict(percorso=x.percorso, cik=int(x.cik), data=str(x.data.date()), lettere=len(t), testa=re.sub(r"\s+", " ", testa),
                    annuali=len(re.findall(r"(?i)annual\s+(general\s+)?meeting", t)), speciali=len(re.findall(r"(?i)special\s+meeting\s+of", t)),
                    inizio=t[:3000], testo=ritagli(t))
        with TESTI.open("a") as h: h.write(json.dumps(riga) + "\n")
        if i % 200 == 0: diario("fatti", i, "di", len(c))
    diario("FINE lista", file)


if __name__ == "__main__":
    indice() if sys.argv[1] == "indice" else lista(sys.argv[2])
