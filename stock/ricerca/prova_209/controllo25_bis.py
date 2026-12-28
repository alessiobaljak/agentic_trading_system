"""Prova 209, controllo 1 rifatto (REGOLE, aggiunta punto 4; AMBIGUITA 23): 25 eventi nuovi (seme 2092) e i 4 sbagliati. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_209.controllo25_bis"""
import random, re
import pandas as pd
from stock.ricerca.prova_209 import eventi as V

VECCHIA = re.compile(r"(effect|implement|approv|declar|propos)[^.]{0,200}stock[\s-]+split", re.I)


def main():
    o = pd.read_csv(V.RIS / "eventi_operabili2.csv"); o = o[o.stato == "ok"].reset_index(drop=True)
    letti = pd.read_csv(V.RIS / "lettura25_campione.csv"); visti = set(zip(letti.sim, letti.frazionamento))
    nuovi = [i for i, r in enumerate(o.itertuples()) if (r.sim, r.frazionamento) not in visti]
    idx = sorted(random.Random(2092).sample(nuovi, 25))
    c = o.iloc[idx][["sim", "deposito", "frazionamento"]]; c.to_csv(V.RIS / "lettura25bis_campione.csv", index=False)
    a = pd.read_csv(V.RIS / "annunci2.csv").set_index(["sim", "giorno"]); doc, prec = [], []; R = []
    for n, r in enumerate(c.itertuples(), 1):
        x = a.loc[(r.sim, r.frazionamento)]; split, dep = pd.Timestamp(r.frazionamento), pd.Timestamp(r.deposito); cik = int(x.cik)
        b = x.brano; m = b.find(str(x.rapporto_testo).replace("intenzione: ", ""))
        doc.append(f"--- {n}. {r.sim} deposito {r.deposito} frazionamento {r.frazionamento} fattore {x.fattore:g} {x.modulo} [{x.rapporto_testo}]\n" + b[max(m - 380, 0):m + 320])
        H = V.ricerca(cik, split - pd.Timedelta(days=200), dep - pd.Timedelta(days=1), moduli=None); k = 0; primo = None
        for h in H:
            if h["modulo"].startswith(("3", "4", "5", "SC 13", "13F", "144")) or k >= 30: continue
            t = V.scarica_doc(cik, h)
            if t is None: continue
            k += 1; v = V.cerca_annuncio(t, x.fattore)
            if v is None:
                w = VECCHIA.search(t)
                if w is None: continue
                v = ("solo frase", t[max(w.start() - 300, 0):w.end() + 300])
            primo = (h, v); break
        R.append(dict(n=n, sim=r.sim, deposito=r.deposito, trovati_prima=len(H), letti_prima=k, data_prima=primo[0]["data"] if primo else "", modulo=primo[0]["modulo"] if primo else ""))
        if primo: prec.append(f"--- {n}. {r.sim} (nostro {r.deposito}) | precedente {primo[0]['data']} {primo[0]['modulo']} [{primo[1][0]}]\n{primo[1][1][:750]}")
    (V.RIS / "lettura25bis_brani.txt").write_text("\n".join(doc)); (V.RIS / "controllo25bis_precedenti.txt").write_text("\n".join(prec))
    pd.DataFrame(R).to_csv(V.RIS / "controllo25bis_precedenti.csv", index=False)
    print("nuovi disponibili", len(nuovi), "| con un documento precedente", len(prec))
    print(a.loc[[k for k in a.index if k[0] in ("SSNC", "MCHP", "DXCM", "GME")], ["stato", "data", "modulo", "rapporto_testo"]].to_string())


main()
