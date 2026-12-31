"""Prova 275: scarica i tre file dei brevetti (PatentsView, Zenodo 15783125, CC BY 4.0) e l'elenco dei nomi delle società della SEC.
Uso: python3 -m stock.ricerca.prova_275.scarica"""
import hashlib, time
from pathlib import Path
import requests

G = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p275")
BASE = "https://zenodo.org/api/records/15783125/files/{}/content"
FILE = {"g_patent.tsv.zip": "f74fbde4b2adbf980b8e4ed5394f16d2", "g_assignee_disambiguated.tsv.zip": "7fa0f23627570ce599d81d6fbb97fb98",
        "g_cpc_current.tsv.zip": "8211b681c392b2810b5a848e1fcfa308"}


def scarica(url, f, ua):
    for k in range(5):
        try:
            with requests.get(url, headers={"User-Agent": ua}, stream=True, timeout=120) as r:
                r.raise_for_status()
                with open(f, "wb") as out:
                    for pezzo in r.iter_content(1 << 20):
                        out.write(pezzo)
            return
        except requests.RequestException as e:
            print("errore", type(e).__name__, str(e)[:100], flush=True); time.sleep(20 * (k + 1))
    raise RuntimeError("scarico fallito: " + f.name)


def main():
    G.mkdir(parents=True, exist_ok=True)
    for nome, md5 in FILE.items():
        f = G / nome
        if not f.exists():
            scarica(BASE.format(nome), f, "ricerca-azioni contatto@example.com")
        h = hashlib.md5()
        with open(f, "rb") as x:
            for p in iter(lambda: x.read(1 << 22), b""):
                h.update(p)
        print(nome, f.stat().st_size, "md5 giusto" if h.hexdigest() == md5 else "MD5 SBAGLIATO", flush=True)
        assert h.hexdigest() == md5
        time.sleep(2)
    n = G / "cik-lookup-data.txt"
    if not n.exists():
        scarica("https://www.sec.gov/Archives/edgar/cik-lookup-data.txt", n, "ricerca-azioni contatto@example.com")
    print("nomi SEC", n.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
