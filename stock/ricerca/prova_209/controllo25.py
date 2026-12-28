"""Prova 209, controllo 1: per i 25 annunci a caso, c'è un documento SEC di QUALSIASI tipo, precedente, che parla già di quel frazionamento? Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_209.controllo25"""
import re
import pandas as pd
from stock.ricerca.prova_209 import eventi as V


def main():
    c = pd.read_csv(V.RIS / "lettura25_campione.csv"); a = pd.read_csv(V.RIS / "annunci.csv").set_index(["sim", "giorno"]); R = []; testo = []
    for n, r in enumerate(c.itertuples(), 1):
        x = a.loc[(r.sim, r.frazionamento)]; split, dep = pd.Timestamp(r.frazionamento), pd.Timestamp(r.deposito)
        j = V.get("https://efts.sec.gov/LATEST/search-index", params={"q": '"stock split"', "ciks": f"{int(x.cik):010d}", "dateRange": "custom",
                  "startdt": str((split - pd.Timedelta(days=200)).date()), "enddt": str((dep - pd.Timedelta(days=1)).date())}).json()["hits"]["hits"]
        H = sorted(j, key=lambda h: h["_source"]["file_date"]); letti = 0; primo = None
        for h in H:
            s = h["_source"]; f = h["_id"].split(":", 1)[1]
            if s["form"].startswith(("3", "4", "5", "SC 13", "13F", "144")) or not re.search(r"\.(htm|html|txt)$", f, re.I) or letti >= 12: continue
            d = V.get(f"https://www.sec.gov/Archives/edgar/data/{int(x.cik)}/{s['adsh'].replace('-', '')}/{f}")
            if d is None: continue
            letti += 1; t = V.pulisci(d.text); v = V.cerca_rapporto(t, x.fattore)
            if v is None:          # senza rapporto: si tiene comunque il primo brano che parla di un frazionamento futuro
                m = re.search(r"(effect|implement|approv|declar|propos)[^.]{0,200}stock[\s-]+split", t, re.I)
                if m is None: continue
                v = ("(senza rapporto)", t[max(m.start() - 300, 0):m.end() + 300])
            primo = (s["file_date"], s["form"], v[0], v[1]); break
        R.append(dict(n=n, sim=r.sim, deposito=r.deposito, trovati_prima=len(H), data_prima=primo[0] if primo else "", tipo=primo[1] if primo else "", rapporto=primo[2] if primo else ""))
        if primo: testo.append(f"--- {n}. {r.sim} (nostro deposito {r.deposito}) | precedente {primo[0]} {primo[1]} {primo[2]}\n{primo[3][:750]}")
    pd.DataFrame(R).to_csv(V.RIS / "controllo25_precedenti.csv", index=False); (V.RIS / "controllo25_precedenti.txt").write_text("\n".join(testo))
    print("con un documento precedente:", len(testo), "su", len(R))


main()
