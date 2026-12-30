"""Prova 252: ricerca a testo pieno della SEC (efts.sec.gov), moduli 8-K, 2016-2024. Al massimo 1 richiesta al secondo.
Uso: python3 -m stock.ricerca.prova_252.cerca  ->  dati/p252/trovati.csv"""
import time
from pathlib import Path
import pandas as pd, requests

D = Path(__file__).parents[1] / "dati" / "p252"; D.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FRASI = {"avviso": '"notice of redemption" "convertible" "conversion rate"', "provvisorio": '"provisional redemption" "convertible"'}


def chiedi(par):
    for k in range(12):
        time.sleep(1.15)
        try:
            r = requests.get("https://efts.sec.gov/LATEST/search-index", params=par, headers=UA, timeout=60)
            if r.status_code == 200:
                return r.json()
        except requests.RequestException:
            pass
        time.sleep(3 + 3 * k)
    raise RuntimeError(f"ricerca fallita: {par}")


def main():
    R = []
    for nome, q in FRASI.items():
        for anno in range(2016, 2025):
            da, tot = 0, None
            while tot is None or da < tot:
                j = chiedi({"q": q, "forms": "8-K", "dateRange": "custom", "startdt": f"{anno}-01-01", "enddt": f"{anno}-12-31", "from": da})
                h = j["hits"]; tot = h["total"]["value"]
                if tot >= 10000:
                    raise RuntimeError("oltre 10000 risultati: serve dividere")
                for x in h["hits"]:
                    s = x["_source"]; acc, doc = x["_id"].split(":", 1)
                    R.append(dict(frase=nome, anno=anno, acc=acc, documento=doc, cik=int(s["ciks"][0]), nome=s["display_names"][0],
                                  data=s["file_date"], form=s["form"], tipo=s.get("file_type", ""), voci=",".join(s.get("items") or []), sic=",".join(s.get("sics") or [])))
                if not h["hits"]:
                    break
                da += len(h["hits"])
            print(nome, anno, "documenti", tot, flush=True)
    d = pd.DataFrame(R).drop_duplicates(["acc", "documento"])
    d.to_csv(D / "trovati.csv", index=False)
    print("documenti", len(d), "depositi", d.acc.nunique(), "società", d.cik.nunique())


if __name__ == "__main__":
    main()
