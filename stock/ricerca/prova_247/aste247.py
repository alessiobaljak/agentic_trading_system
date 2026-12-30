"""Asta d'apertura (Alpaca) dei giorni di entrata e di uscita per rottura, per gli accordi con scarto almeno 2%. Un titolo per richiesta, con asof."""
import json
from stock.ricerca.prova_247 import prezzi
from stock.ricerca.prova_247.dati247 import CAL, D, accordi
def main():
    F = D / "aste.json"; R = json.loads(F.read_text()) if F.exists() else {}; U, _ = accordi()
    for u in [u for u in U if u["scarto"] >= 0.02]:
        for k in [u["entra"]] + ([u["fine"]] if u["stato"] == "rotto" else []):
            g = str(CAL[k].date())
            for s in (u["sim"], u["simc"]):
                if f"{s}|{g}" in R: continue
                j = prezzi.chiedi("v2/stocks/auctions", dict(symbols=s, start=g, end=g + "T23:59:00Z", limit=1000, feed="sip", asof=u["acc"][:4] + "-" + u["acc"][4:6] + "-" + u["acc"][6:8]))
                L = [x for r in (j.get("auctions") or {}).get(s, []) if r["d"] == g for x in (r.get("o") or []) if x.get("p", 0) > 0]
                R[f"{s}|{g}"] = max(L, key=lambda x: x.get("s", 0))["p"] if L else None
    F.write_text(json.dumps(R)); print("aste", len(R), "mancanti", sum(v is None for v in R.values()))
if __name__ == "__main__": main()
