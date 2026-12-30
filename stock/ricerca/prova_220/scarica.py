"""Prova 220: ricerca a testo pieno della SEC (8-K e allegati, 2016-2024), testo dei documenti, ora di deposito. Riprende da dove era arrivata.
Uso: python3 -m stock.ricerca.prova_220.scarica elenco | documenti | ore"""
import gzip, json, sys, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_190.scarica import UA, testo      # codice riusato: User-Agent generico e pulizia dell'HTML

D = Path(__file__).resolve().parent.parent / "dati" / "p220"; DOC = D / "testi"
FRASI = '"convertible senior notes" "pricing of"'; PAUSA = 0.6          # meno di 2 richieste al secondo
_ultimo = [0.0]; S = requests.Session(); S.headers.update(UA)


def prendi(url, prova=None, **k):
    """prova: funzione che dice se la risposta è buona (la SEC a volte risponde 200 con un errore interno)."""
    for t in range(12):
        a = PAUSA - (time.time() - _ultimo[0])
        if a > 0: time.sleep(a)
        _ultimo[0] = time.time()
        try: r = S.get(url, timeout=90, **k)
        except requests.RequestException as e:
            print("rete", str(e)[:80], flush=True); time.sleep(10); continue
        if r.status_code == 200 and (prova is None or prova(r)): return r
        if r.status_code == 404: return None
        print("stato", r.status_code, url[:90], flush=True); time.sleep(120 if r.status_code in (403, 429) else min(60, 5 * (t + 1)))
    return None


def _buona(r):
    try: return "hits" in r.json()
    except ValueError: return False


def elenco():
    R, mancati, mesi = [], [], {}
    for m in pd.period_range("2016-01", "2024-12", freq="M"):
        da, tot = 0, None; qui = []
        while tot is None or da < tot:
            r = prendi("https://efts.sec.gov/LATEST/search-index", _buona, params={"q": FRASI, "forms": "8-K", "dateRange": "custom", "startdt": str(m.start_time.date()), "enddt": str(m.end_time.date()), "from": da})
            if r is None: mancati.append((str(m), da)); break
            j = r.json()["hits"]; tot = j["total"]["value"]; assert j["total"]["relation"] == "eq"
            for h in j["hits"]:
                s = h["_source"]; acc, nome = h["_id"].split(":", 1)
                qui.append(dict(acc=acc, file=nome, ciks=" ".join(s["ciks"]), forma=s["form"], tipo=s.get("file_type", ""), data=s["file_date"], periodo=s.get("period_ending") or "", nome=" | ".join(s.get("display_names") or []), sic=" ".join(s.get("sics") or [])))
            if not j["hits"]: break
            da += len(j["hits"])
        mesi[str(m)] = (tot, len({(x["acc"], x["file"]) for x in qui})); R += qui; print(m, mesi[str(m)], flush=True)
    d = pd.DataFrame(R).drop_duplicates(["acc", "file"]); d.to_csv(D / "risultati_ricerca.csv", index=False); (D / "mesi.json").write_text(json.dumps(mesi))
    print("FINITO documenti", len(d), "depositi", d.acc.nunique(), "mancati", mancati)


def documenti():
    DOC.mkdir(parents=True, exist_ok=True); d = pd.read_csv(D / "risultati_ricerca.csv", dtype=str, keep_default_na=False); manca = []
    for k, x in enumerate(d.itertuples()):
        f = DOC / f"{x.acc}__{x.file}.txt.gz"
        if f.exists(): continue
        r = None
        for cik in x.ciks.split():
            r = prendi(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{x.acc.replace('-', '')}/{x.file}")
            if r is not None: break
        if r is None: manca.append((x.acc, x.file)); continue
        t = testo(r.content.decode("utf-8", "replace") if b"charset=windows-1252" not in r.content[:2000].lower() else r.content.decode("cp1252", "replace"))
        with gzip.open(f, "wt", encoding="utf-8") as g: g.write(t[:60000])
        if k % 250 == 0: print(k, "/", len(d), flush=True)
    print("FINITO documenti", len(d), "mancanti", len(manca), manca[:10])


def ore():
    """acceptanceDateTime da data.sec.gov/submissions per tutti i depositi trovati."""
    d = pd.read_csv(D / "risultati_ricerca.csv", dtype=str, keep_default_na=False).drop_duplicates("acc"); note, meta = {}, {}
    for k, (cik, g) in enumerate(d.groupby(d.ciks.str.split().str[0])):
        servono = set(g.acc); r = prendi(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json")
        if r is None: continue
        j = r.json(); meta[int(cik)] = dict(nome=j.get("name"), sic=j.get("sic"), borse=j.get("exchanges"), tipo=j.get("entityType"))
        blocchi = [j["filings"]["recent"]]; altri = [f["name"] for f in j["filings"].get("files", []) if f["filingTo"] >= "2016-01-01" and f["filingFrom"] <= "2025-01-10"]
        while True:
            for b in blocchi:
                for a, t in zip(b["accessionNumber"], b["acceptanceDateTime"]):
                    if a in servono and t: note[a] = t; servono.discard(a)
            if not servono or not altri: break
            x = prendi(f"https://data.sec.gov/submissions/{altri.pop()}"); blocchi = [x.json()] if x is not None else []
        if k % 100 == 0: print("cik", k, flush=True)
    d[["acc"]].assign(accettato=d.acc.map(note)).to_csv(D / "ore.csv", index=False); (D / "societa.json").write_text(json.dumps(meta))
    print("FINITO depositi", len(d), "senza ora", int(d.acc.map(note).isna().sum()))


if __name__ == "__main__": {"elenco": elenco, "documenti": documenti, "ore": ore}[sys.argv[1]]()
