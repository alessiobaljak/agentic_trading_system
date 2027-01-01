"""Prova 338: i ricavi mensili delle società di Taiwan (borsa principale e mercato OTC), 2013 - novembre 2024, da FinMind (raccolta pubblica, senza registrazione, al massimo 300 richieste l'ora).
Il sito della borsa di Taiwan (mopsov.twse.com.tw) vieta gli scarichi automatici nel suo robots.txt: non si usa. Una richiesta ogni 15 secondi, una per società; si può interrompere e riprendere. Nessun prezzo.
Uso: python3 -m stock.ricerca.prova_338.scarica   ->  dati/p338/societa.csv e dati/p338/ricavi/{codice}.csv, diario dati/p338/scarico.log"""
import time
from pathlib import Path
import pandas as pd, requests

D = Path(__file__).resolve().parents[1] / "dati" / "p338"; RICAVI = D / "ricavi"; URL = "https://api.finmindtrade.com/api/v4/data"
PAUSA = 15.0; _ultima = [0.0]; UA = {"User-Agent": "ricerca-azioni/1.0 (script)"}
ELETTRONICA = {"電子工業", "半導體業", "電子零組件業", "光電業", "電腦及週邊設備業", "通信網路業", "其他電子業", "其他電子類", "資訊服務業", "電子通路業", "電子通路類"}          # solo i settori dell'elettronica (nota in REGOLE.md)


def diario(*a):
    with open(D / "scarico.log", "a") as h: h.write(time.strftime("%F %T ", time.gmtime()) + " ".join(map(str, a)) + "\n")


def chiedi(**p):
    for k in range(200):
        time.sleep(max(0.0, PAUSA - (time.time() - _ultima[0]))); _ultima[0] = time.time()
        try: r = requests.get(URL, params=p, headers=UA, timeout=90)
        except requests.RequestException as e: diario("errore", type(e).__name__); time.sleep(min(1800, 60 * (k + 1))); continue
        if r.status_code == 200 and r.json().get("msg") == "success": return pd.DataFrame(r.json()["data"])
        diario("risposta", r.status_code, r.text[:120].replace("\n", " ")); time.sleep(600 if r.status_code in (402, 429) else min(1800, 60 * (k + 1)))
    raise RuntimeError("la fonte non risponde: mi fermo")


def main():
    RICAVI.mkdir(parents=True, exist_ok=True); S = D / "societa.csv"
    if not S.exists():
        s = chiedi(dataset="TaiwanStockInfo"); s = s[s.type.isin(["twse", "tpex"]) & s.stock_id.str.fullmatch(r"[1-9]\d{3}")]
        s.sort_values(["stock_id", "date"]).to_csv(S, index=False)
    s = pd.read_csv(S, dtype=str); codici = sorted(s[s.industry_category.isin(ELETTRONICA)].stock_id.unique()); diario("società", len(codici))
    for n, c in enumerate(codici, 1):
        f = RICAVI / f"{c}.csv"
        if f.exists(): continue
        d = chiedi(dataset="TaiwanStockMonthRevenue", data_id=c, start_date="2013-01-01", end_date="2024-12-31")
        (d[["date", "revenue", "revenue_month", "revenue_year"]] if len(d) else pd.DataFrame(columns=["date", "revenue", "revenue_month", "revenue_year"])).to_csv(f, index=False)
        if n % 50 == 0: diario(n, "di", len(codici), c, len(d), "mesi")
    diario("SCARICO COMPLETO", len(codici), "società")


if __name__ == "__main__":
    main()
