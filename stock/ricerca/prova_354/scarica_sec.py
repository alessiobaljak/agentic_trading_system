"""Prova 354: indici 424B4 2016-2024 e copertine dei prospetti (si può riprendere). SEC: 1 richiesta ogni 2 secondi.
Uso: python3 scarica_sec.py [indice|copertine|seconde]"""
import gzip, html, re, sys, time
from pathlib import Path
import pandas as pd, requests

RIC = Path(__file__).resolve().parents[1]
CASA = RIC / "dati" / "p354"; COP = CASA / "copertine"; COP.mkdir(parents=True, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "ricerca-azioni contatto@example.com"
_ultimo = [0.0]


def prendi(url, limite=None):
    for k in range(6):
        time.sleep(max(0, _ultimo[0] + 2.05 - time.time())); _ultimo[0] = time.time()
        try:
            with S.get(url, timeout=90, stream=True) as r:
                if r.status_code in (403, 429):
                    time.sleep(120 * (k + 1)); continue
                r.raise_for_status()
                pezzi, n = [], 0
                for p in r.iter_content(65536):
                    pezzi.append(p); n += len(p)
                    if limite and n >= limite:
                        break
                return b"".join(pezzi).decode("latin-1")
        except requests.RequestException:
            time.sleep(15 * (k + 1))
    raise RuntimeError("la SEC non risponde: " + url)


def pulisci(testo):
    """La stessa pulizia dello strumento di conteggio (conta_scout.py, leggi)."""
    t = re.sub(r"<[^>]+>", " ", testo); t = html.unescape(t).replace("\xa0", " "); t = re.sub(r"[\x80-\xff]+", " ", t)
    return re.sub(r"\s+", " ", t)


def indice():
    for anno in range(2016, 2025):
        f = CASA / f"idx{anno}.csv"
        if f.exists():
            continue
        R = []
        for q in (1, 2, 3, 4):
            for riga in prendi(f"https://www.sec.gov/Archives/edgar/full-index/{anno}/QTR{q}/form.idx").splitlines():
                if riga.startswith("424B4 "):
                    m = re.match(r"424B4\s+(.*?)\s+(\d+)\s+(\d{4}-\d\d-\d\d)\s+(\S+)", riga)
                    if m:
                        R.append(dict(nome=m[1], cik=int(m[2]), data=m[3], file=m[4]))
        pd.DataFrame(R).to_csv(f, index=False)
        print(anno, len(R), flush=True)


def tutte():
    d = pd.concat([pd.read_csv(CASA / f"idx{a}.csv").assign(anno=a) for a in range(2016, 2025)])
    return d.sort_values(["data", "file"]).reset_index(drop=True)


def nome_file(f):
    return COP / (f.split("/")[-1] + ".gz")


def scarica(elenco):
    fare = [f for f in elenco if not nome_file(f).exists()]
    print("da scaricare", len(fare), "su", len(elenco), flush=True)
    for i, f in enumerate(fare):
        try:
            t = pulisci(prendi("https://www.sec.gov/Archives/" + f, limite=500_000))[:60_000]
        except requests.HTTPError as e:
            print("errore", f, e, flush=True); continue
        tmp = nome_file(f).with_suffix(".parte")
        with gzip.open(tmp, "wt", encoding="utf-8") as g:
            g.write(t)
        tmp.rename(nome_file(f))
        if i % 200 == 0:
            print(i, time.strftime("%H:%M:%S"), flush=True)
    print("fatto", flush=True)


if __name__ == "__main__":
    cosa = sys.argv[1]
    if cosa == "indice":
        indice()
    elif cosa == "copertine":
        scarica(list(tutte().drop_duplicates(["cik", "anno"]).file))
    elif cosa == "elenco":
        scarica(Path(sys.argv[2]).read_text().split())
