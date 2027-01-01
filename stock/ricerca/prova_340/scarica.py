"""Prova 340, passo 1: ricerca a testo intero della SEC (due frasi) e testo intero di ogni 8-K trovato. Solo depositi fino al 31/12/2024.
Una richiesta ogni 2 secondi. Si può interrompere e rilanciare: salta quello che c'è. Diario in dati/p340/diario.log.
    python3 -m stock.ricerca.prova_340.scarica"""
import gzip, html, json, re, time
from pathlib import Path
import pandas as pd, requests

DATI = Path(__file__).resolve().parent.parent / "dati" / "p340"
TESTI, PAGINE = DATI / "testi", DATI / "pagine"
FRASI = {"cassa": "%22special+cash+dividend%22+%22per+share%22+%22declared%22", "speciale": "%22special+dividend%22+%22per+share%22+%22declared%22"}
S = requests.Session()
S.headers.update({"User-Agent": "ricerca-azioni contatto@example.com"})
_ultima = [0.0]


def diario(*a):
    with open(DATI / "diario.log", "a") as f:
        f.write(time.strftime("%H:%M:%S ") + " ".join(map(str, a)) + "\n")


def prendi(url, json_=False):
    for k in range(30):
        time.sleep(max(0.0, _ultima[0] + 2.0 - time.time()))
        _ultima[0] = time.time()
        try:
            r = S.get(url, timeout=120)
            if r.status_code == 404:
                return None
            if r.status_code == 200:
                if not json_:
                    return r.text
                j = r.json()
                if "hits" in j:
                    return j["hits"]
        except (requests.RequestException, ValueError) as e:
            diario("errore", type(e).__name__, url[-70:])
        else:
            diario("rifiuto", r.status_code, url[-70:])
        time.sleep(min(20 * (k + 1), 120))
    raise RuntimeError("la SEC rifiuta: " + url)


def cerca():
    """Un file per frase e mese, dal 2015-09 (serve il primo annuncio dei casi di inizio 2016) al 2024-12."""
    PAGINE.mkdir(parents=True, exist_ok=True)
    for m in pd.period_range("2015-09", "2024-12", freq="M"):
        for nome, q in FRASI.items():
            f = PAGINE / f"{nome}_{m}.json"
            if f.exists():
                continue
            righe, n = [], 0
            while True:
                h = prendi(f"https://efts.sec.gov/LATEST/search-index?q={q}&forms=8-K&dateRange=custom&startdt={m.start_time.date()}&enddt={m.end_time.date()}&from={n}", True)
                for x in h["hits"]:
                    s = x["_source"]
                    righe.append(dict(adsh=s["adsh"], cik=int(s["ciks"][0]), form=s["form"], data=s["file_date"], nome=(s.get("display_names") or [""])[0], id=x["_id"]))
                n += len(h["hits"])
                if not h["hits"] or n >= h["total"]["value"]:
                    break
            f.write_text(json.dumps(righe))
            diario("cerca", nome, m, len(righe))


def trovati():
    d = pd.DataFrame([r for f in sorted(PAGINE.glob("*.json")) for r in json.loads(f.read_text())])
    assert d.data.max() <= "2024-12-31"
    return d.drop_duplicates("adsh").sort_values(["data", "adsh"]).reset_index(drop=True)


def piano(x):
    x = re.sub(r"(?is)<(script|style|ix:header).*?</\1>", " ", x)
    x = re.sub(r"[ \t\r\n\xa0]+", " ", x)
    x = re.sub(r"(?i)</(p|div|tr|li|h[1-6]|table)>|<br[^>]*>", "\n", x)
    x = html.unescape(re.sub(r"<[^>]+>", " ", x)).replace("\xa0", " ")
    x = re.sub(r"[ \t\r]+", " ", x)
    return re.sub(r"\n\s*\n+", "\n", x).strip()


def leggi(grezzo):
    """Dal deposito intero: ora di accettazione (New York), parole di fusione e scorporo in qualunque documento, testo di 8-K ed EX-99."""
    ora = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", grezzo)
    out = {"accettato": ora.group(1) if ora else "", "fusione": False, "scorporo": False, "documenti": []}
    for d in re.findall(r"(?s)<DOCUMENT>(.*?)</DOCUMENT>", grezzo):
        tipo = re.search(r"<TYPE>([^\n<]*)", d)
        tipo = tipo.group(1).strip() if tipo else ""
        nome = re.search(r"<FILENAME>([^\n<]*)", d)
        nome = (nome.group(1) if nome else "").lower()
        if tipo.startswith(("GRAPHIC", "ZIP", "EXCEL", "XML", "EX-101", "JSON")) or nome.endswith((".jpg", ".gif", ".png", ".pdf", ".xsd", ".xml", ".js", ".css", ".zip", ".xlsx")):
            continue
        t = piano(d.split("<TEXT>", 1)[-1])
        basso = re.sub(r"\s+", " ", t.lower())
        out["fusione"] |= "merger agreement" in basso
        out["scorporo"] |= bool(re.search(r"spin[- \u2010\u2011\u2013]?off", basso))
        if tipo.startswith(("8-K", "EX-99")):
            out["documenti"].append([tipo, t[:150000]])
    return out


def testi():
    TESTI.mkdir(parents=True, exist_ok=True)
    d = trovati()
    diario("depositi da leggere", len(d))
    for k, r in enumerate(d.itertuples()):
        f = TESTI / f"{r.adsh}.json.gz"
        if f.exists():
            continue
        g = prendi(f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{r.adsh.replace('-', '')}/{r.adsh}.txt")
        x = leggi(g) if g else {"accettato": "", "fusione": False, "scorporo": False, "documenti": [], "mancante": True}
        tmp = f.with_suffix(".parte")
        tmp.write_bytes(gzip.compress(json.dumps(x).encode()))
        tmp.rename(f)
        if k % 100 == 0:
            diario("testi", k, "di", len(d), r.data)
    diario("FINE")


if __name__ == "__main__":
    DATI.mkdir(parents=True, exist_ok=True)
    cerca()
    testi()
    print("fatto", len(trovati()))
