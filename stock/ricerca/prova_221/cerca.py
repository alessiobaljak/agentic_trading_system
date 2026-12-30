"""Prova 221: ricerca a testo intero della SEC (8-K e allegati, 2016-2024), frasi fisse delle regole. Riprende da dove era arrivata.
Uso: python3 -m stock.ricerca.prova_221.cerca"""
import json, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_190.scarica import UA      # User-Agent generico del codice

D = Path(__file__).resolve().parents[1] / "dati" / "p221"; PEZZI = D / "ricerca"
FRASI = ["raises guidance", "raised its guidance", "raising guidance", "raising our guidance", "raises outlook", "raised its outlook", "raising our outlook",
         "increases guidance", "raises full-year", "raising its full-year", "raising our full-year", "raises its full-year", "raised its full-year", "raises fiscal year", "raising fiscal year"]
PAUSA = 1.1          # meno di 1 richiesta al secondo: un'altra prova usa la SEC nello stesso momento
S = requests.Session(); S.headers.update(UA); ultimo = [0.0]


def chiedi(par):
    """Fino a 5 tentativi sulle risposte d'errore (regole); 403/429 aspettano di più."""
    for t in range(6):
        time.sleep(max(0, PAUSA - (time.time() - ultimo[0]))); ultimo[0] = time.time()
        try: r = S.get("https://efts.sec.gov/LATEST/search-index", params=par, timeout=90)
        except requests.RequestException as e: print("rete", str(e)[:60], flush=True); time.sleep(10); continue
        try:
            if r.status_code == 200 and "hits" in r.json(): return r.json()["hits"]
        except ValueError: pass
        print("stato", r.status_code, par["q"], par["startdt"], par["from"], flush=True); time.sleep(120 if r.status_code in (403, 429) else 8 * (t + 1))
    raise SystemExit(f"FERMA: la SEC non risponde per {par}")


def periodo(frase, da, a):
    righe, k = [], 0
    while True:
        j = chiedi({"q": f'"{frase}"', "forms": "8-K", "dateRange": "custom", "startdt": da, "enddt": a, "from": k})
        tot = j["total"]["value"]
        if (j["total"]["relation"] != "eq" or tot >= 10000) and k == 0: return None
        for h in j["hits"]:
            s = h["_source"]; acc, nome = h["_id"].split(":", 1)
            righe.append(dict(acc=acc, file=nome, ciks=" ".join(s["ciks"]), forma=s["form"], tipo=s.get("file_type") or "", data=s["file_date"], voci=" ".join(s.get("items") or []),
                              nome=" | ".join(s.get("display_names") or []), frase=frase, totale=tot))
        k += len(j["hits"])
        if not j["hits"] or k >= tot: return righe


if __name__ == "__main__":
    PEZZI.mkdir(parents=True, exist_ok=True)
    for y in range(2016, 2025):
        for i, f in enumerate(FRASI):
            out = PEZZI / f"{y}_{i:02d}.json"
            if out.exists(): continue
            r = periodo(f, f"{y}-01-01", f"{y}-12-31")
            if r is None:
                r = []
                for m in pd.period_range(f"{y}-01", f"{y}-12", freq="M"):
                    x = periodo(f, str(m.start_time.date()), str(m.end_time.date())); assert x is not None, (f, m); r += x
            out.write_text(json.dumps(r)); print(y, f, len(r), flush=True)
    print("FINITO", flush=True)
