"""Testi dei bilanci annuali (10-K, senza correzioni) depositati 2015-2024, ridotti a conteggi di parole. Per le prove 25 bis e 187.
Le pagine non si salvano. Per ogni documento e parte (T testo intero, B voce 1 attività, R voce 1A rischi, D voce 7 discussione della direzione):
  parole = impronta crc32 della parola (uint32), conti = quante volte (uint32), n = parole in tutto. Parola = solo lettere minuscole, almeno 3.
Società: quelle dei 1.500 titoli più scambiati di ogni giorno (tavole p176), legate al codice SEC dal simbolo scritto allora nei moduli 3/4/5.
Uso: python3 -m stock.ricerca.scarica_bilanci prova 20 | tutto      (riprende da dov'era; al massimo 7 richieste al secondo in tutto)
Uscita: dati/bilanci/pezzo_<k>_<n>.parquet (cik, acc, utc, parte, n, parole, conti) e dati/bilanci/errori_<k>.csv"""
import html, re, sys, time, zlib
from collections import Counter
from multiprocessing import Process
from pathlib import Path
import numpy as np, pandas as pd, requests

DATI = Path(__file__).parent / "dati"; D = DATI / "bilanci"; UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
PROCESSI, PAUSA, BLOCCO = 4, 0.57, 250                                            # 4 processi, ognuno al massimo 1,75 richieste al secondo
S = r"[\s\xa0.:\-–—|]*"
INIZIO = {"B": rf"\bitem{S}1{S}(?:description\s+of\s+)?business\b", "R": rf"\bitem{S}1a{S}risk\s+factors\b", "D": rf"\bitem{S}7{S}management.{{0,3}}s\s+discussion\b"}
FINE = {"B": rf"\bitem{S}(?:1a|1b|2){S}(?:risk\s+factors|unresolved|properties|description\s+of\s+propert)", "R": rf"\bitem{S}(?:1b|1c|2){S}(?:unresolved|cybersecurity|properties|description\s+of\s+propert)",
        "D": rf"\bitem{S}(?:7a|8){S}(?:quantitative|consolidated|financial\s+statements)"}


def elenco():
    from stock.ricerca.prova_184.scarica import moduli
    sim = set()
    for f in ("p176_500_sviluppo", "p176_sviluppo"): sim |= set(pd.read_parquet(DATI / f"{f}.parquet", columns=["sim"]).sim.unique())
    sim |= set(pd.read_parquet(DATI / "p176d" / "tavola.parquet", columns=["sim"]).sim.str.split("~").str[0].unique())
    m = moduli(); ciks = set(m[m.sim.isin(sim)].cik); d = pd.read_parquet(DATI / "depositi_sec" / "depositi.parquet")
    d = d[(d.form == "10-K") & d.cik.isin(ciks) & (d.utc >= "2015-01-01") & (d.utc < "2025-01-01T05:00:00") & (d.documento != "")]
    return d.drop_duplicates("acc").sort_values("acc")[["cik", "acc", "utc", "documento"]].reset_index(drop=True)


def testo(pagina):
    t = re.sub(r"(?is)<ix:header.*?</ix:header>|<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", pagina)
    t = re.sub(r"(?i)</(?:p|div|tr|td|h\d|li)>|<br[^>]*>", " ", t); t = re.sub(r"(?s)<[^>]*>", "", t)
    return re.sub(r"\s+", " ", html.unescape(t)).lower().replace("’", "'")


def parte(t, p):
    """Il pezzo più lungo fra un titolo d'inizio e il primo titolo di fine dopo di lui (così l'indice in testa non conta). Vuoto se non si trova o è sotto 200 parole."""
    fini = [m.start() for m in re.finditer(FINE[p], t)]; meglio = ""
    for m in re.finditer(INIZIO[p], t):
        f = next((x for x in fini if x > m.end()), None)
        if f and f - m.end() > len(meglio): meglio = t[m.end():f]
    return meglio if len(meglio.split()) >= 200 else ""


def conta(t):
    c = Counter(re.findall(r"[a-z]{3,}", t)); h = Counter()
    for w, n in c.items(): h[zlib.crc32(w.encode())] += n
    k = np.array(sorted(h), dtype="uint32"); return k, np.array([h[int(x)] for x in k], dtype="uint32")


def righe(x, pagina):
    t = testo(pagina); R = []
    for p in "TBRD":
        k, n = conta(t if p == "T" else parte(t, p)); R.append((x.cik, x.acc, x.utc, p, int(n.sum()), k.tobytes(), n.tobytes()))
    return R


def prendi(s, x):
    url = f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{x.acc.replace('-', '')}/{x.documento}"
    for k in range(5):
        try:
            r = s.get(url, headers=UA, timeout=90)
            if r.status_code == 200: return r.text
            if r.status_code == 404: return None
        except requests.RequestException: pass
        time.sleep(5 * 2 ** k)
    return None


def lavora(k, d):
    fatti = {a for f in D.glob(f"pezzo_{k}_*.parquet") for a in pd.read_parquet(f, columns=["acc"]).acc}; d = d[~d.acc.isin(fatti)]; n = len(list(D.glob(f"pezzo_{k}_*.parquet")))
    s, R, prima = requests.Session(), [], 0.0
    def salva():
        nonlocal R, n
        if R: pd.DataFrame(R, columns=["cik", "acc", "utc", "parte", "n", "parole", "conti"]).to_parquet(D / f"pezzo_{k}_{n:04d}.parquet", compression="zstd"); n += 1; R = []
    for i, x in enumerate(d.itertuples()):
        time.sleep(max(0.0, PAUSA - (time.time() - prima))); prima = time.time(); p = prendi(s, x)
        if p is None:
            with open(D / f"errori_{k}.csv", "a") as f: f.write(f"{x.cik},{x.acc},{x.documento}\n")
            continue
        R += righe(x, p)
        if len(R) >= 4 * BLOCCO: salva()
        if i % 500 == 0: print(time.strftime("%H:%M"), "processo", k, i, "su", len(d), flush=True)
    salva(); print("processo", k, "finito", flush=True)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True); d = elenco(); print("documenti", len(d), "società", d.cik.nunique(), flush=True)
    if sys.argv[1] == "prova":
        s = requests.Session()
        for x in d.sample(int(sys.argv[2]), random_state=25).itertuples():
            t0 = time.time(); p = prendi(s, x); t1 = time.time(); r = righe(x, p) if p else []
            print(x.cik, x.utc.date(), x.documento[:30], "pagina MB", round(len(p or "") / 1e6, 1), "parole", {a[3]: a[4] for a in r}, "s", round(t1 - t0, 1), round(time.time() - t1, 1), "KB", sum(len(a[5]) + len(a[6]) for a in r) // 1024, flush=True); time.sleep(.3)
    else:
        P = [Process(target=lavora, args=(k, d.iloc[k::PROCESSI])) for k in range(PROCESSI)]
        for p in P: p.start()
        for p in P: p.join()
        print("finito", sum(len(pd.read_parquet(f, columns=["acc"])) for f in D.glob("pezzo_*.parquet")) // 4)
