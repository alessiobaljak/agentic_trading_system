"""Prova 61, controllo 1 sul calendario: 10 uscite a caso di occupazione americana e 10 canadese (seme 61) contro il primo dato pubblicato.
Americana: archivio delle versioni di St. Louis (PAYEMS com'era quel giorno). Canadese: bollettino del giorno dell'ente di statistica.
I testi scaricati restano in dati/p061/primi (mai nel repository)."""
import io, re, sys, time, html, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_061")
import voci

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p061/primi"); QUI.mkdir(parents=True, exist_ok=True)


def prendi(url: str, nome: str) -> str:
    f = QUI / nome
    if not f.exists():
        r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=40)
        f.write_bytes(r.read()); time.sleep(3)
    return f.read_text(encoding="utf-8", errors="replace")


def campione() -> pd.DataFrame:
    d = voci.leggi(); rng = np.random.default_rng(61); out = []
    for valuta, voce in (("USD", "Non-Farm Employment Change"), ("CAD", "Employment Change")):
        x = d[(d.Currency == valuta) & (d.Event == voce) & (d.giorno >= "2016-01-01")].sort_values("giorno")
        out.append(x.iloc[np.sort(rng.choice(len(x), 10, replace=False))])
    return pd.concat(out)


if __name__ == "__main__":
    righe = []
    for _, r in campione().iterrows():
        g = r.giorno; nota = ""; primo = float("nan"); cal = voci.pulito(r.Actual)
        try:
            if r.Currency == "USD":
                t = prendi(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=PAYEMS&vintage_date={g.date()}&cosd={(g - pd.Timedelta(days=120)).date()}&coed={g.date()}", f"us_{g.date()}.csv")
                s = pd.read_csv(io.StringIO(t), index_col=0, parse_dates=True).iloc[:, 0].dropna()
                primo = float(s.iloc[-1] - s.iloc[-2]); nota = f"mese {s.index[-1]:%Y-%m}"
            else:
                t = prendi(f"https://www150.statcan.gc.ca/n1/daily-quotidien/{g:%y%m%d}/dq{g:%y%m%d}a-eng.htm", f"ca_{g.date()}.html")
                testo = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).replace("\xa0", " ")
                i = testo.find("Labour Force Survey")
                nota = testo[max(i, 0):][:700]
        except Exception as e:
            nota = f"errore {type(e).__name__}"
        righe.append({"valuta": r.Currency, "giorno": str(g.date()), "calendario": r.Actual, "previsto": r.Forecast, "primo": primo, "nota": nota})
    out = pd.DataFrame(righe); out.to_csv(QUI / "primi.csv", index=False)
    for x in righe:
        if x["valuta"] == "USD": print(x["giorno"], x["calendario"], x["primo"], x["nota"])
        else:
            m = re.search(r"(Employment[^.]{0,200}\([^)]*\)[^.]{0,120}|Employment (was|held)[^.]{0,120}|(Following|After)[^.]{0,200}employment[^.]{0,120})", x["nota"])
            print(x["giorno"], x["calendario"], "|", m.group(0)[:170] if m else x["nota"][:170])
