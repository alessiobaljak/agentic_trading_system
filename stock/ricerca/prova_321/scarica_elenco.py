"""Prova 321: elenco dei divieti di vendita allo scoperto di Nasdaq, un file per seduta 2016-2024. Un file ogni 6 secondi, uno solo alla volta, riprende da dove era.
403 o pagina al posto dell'elenco: pausa di 10 minuti; tre rifiuti di fila: stop. Uso: setsid nohup python3 -m stock.ricerca.prova_321.scarica_elenco &"""
import fcntl, time, sys
from pathlib import Path
import pandas as pd, requests

BASE = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D, OUT = BASE / "p321", BASE / "p321" / "elenco"
URL = "https://www.nasdaqtrader.com/dynamic/symdir/shorthalts/shorthalts{}.txt"


def giorni():
    g = pd.to_datetime(pd.read_csv(BASE / "SPY.csv", usecols=["Date"]).Date)
    return [x.strftime("%Y%m%d") for x in g[(g >= "2016-01-01") & (g <= "2024-12-31")]]


def main():
    lucchetto = open(D / "tmp" / "elenco.lock", "w"); fcntl.flock(lucchetto, fcntl.LOCK_EX | fcntl.LOCK_NB)
    OUT.mkdir(parents=True, exist_ok=True); rifiuti, ultima = 0, 0.0
    mancanti = D / "elenco_mancanti.txt"
    gia = set(mancanti.read_text().split()) if mancanti.exists() else set()
    for g in giorni():
        f = OUT / f"{g}.txt"
        if f.exists() or g in gia:
            continue
        errori = 0
        while True:
            time.sleep(max(0, 6 - (time.time() - ultima))); ultima = time.time()
            try:
                r = requests.get(URL.format(g), headers={"User-Agent": "ricerca-azioni contatto@example.com"}, timeout=60)
            except requests.RequestException as e:
                errori += 1; print(g, "errore di rete", type(e).__name__, flush=True)
                if errori >= 10:
                    sys.exit("STOP: rete")
                time.sleep(30); continue
            if r.status_code == 200 and r.text.lstrip("\ufeff").startswith("Symbol,"):
                (D / "tmp" / "parziale.txt").write_text(r.text); (D / "tmp" / "parziale.txt").rename(f); rifiuti = 0
                break
            if r.status_code == 404:
                with open(mancanti, "a") as m:
                    m.write(g + "\n")
                print(g, "404", flush=True); break
            rifiuti += 1; print(g, "rifiuto", r.status_code, r.headers.get("content-type"), flush=True)
            if rifiuti >= 3:
                sys.exit("STOP: tre rifiuti di fila")
            time.sleep(600)
    print("FINITO", flush=True)


if __name__ == "__main__":
    main()
