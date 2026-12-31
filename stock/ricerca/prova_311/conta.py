"""Passo 5: conta i casi (lettura a mano delle 22 società con il piano nei primi 30.000 caratteri) e registra le versioni. Nessun rendimento."""
import re
import pandas as pd
from stock.ricerca.prova_311.comune import DATI, QUI
from stock.ricerca.prova_311.segna import testo

P = re.compile(r"(?i)plan\s+of[\w, ]{0,40}?(liquidation|dissolution)")
# lette a mano (anche le società trovate con la terza frase): il piano compare solo in clausole di cambio di controllo o nel curriculum di un consigliere
NO = {791908: "clausola di cambio di controllo", 884144: "curriculum di un consigliere", 1414475: "clausola di cambio di controllo",
      10254: "curriculum di un dirigente", 1600626: "parla di un piano futuro, non lo mette ai voti",
      1011006: "Altaba: registrata come fondo (si chiama «the Fund»), i fondi sono esclusi"}
DUBBIE = {1104188: "scioglimento della holding americana di Sohu con consegna di azioni della capogruppo: nessun contante"}

c = pd.read_parquet(DATI / "candidati.parquet").drop_duplicates(["cik", "adsh"]).sort_values(["cik", "data", "adsh"])
R = {}
for r in c.itertuples():
    if P.search(testo(r.adsh)["testo"][:30000]):
        R.setdefault(r.cik, []).append(r)
righe = []
for cik, g in sorted(R.items()):
    d = next((x for x in g if x.form.startswith("DEF")), None)
    righe.append(dict(cik=cik, nome=g[0].nome, primo=g[0].data, modulo=g[0].form, col=g[0].col, prezzo_e_scambi=bool(g[0].passa), definitivo=d.data if d else "",
                      prezzo_e_scambi_definitivo=bool(d is not None and d.passa), vale=cik not in NO, nota=NO.get(cik, DUBBIE.get(cik, ""))))
s = pd.DataFrame(righe)
s.to_csv(QUI / "scelte.csv", index=False)
v = s[s.vale]
v1, v3 = int(v.prezzo_e_scambi.sum()), int(v.prezzo_e_scambi_definitivo.sum())
print("società con il piano nell'avviso", len(s), "che chiedono di approvarlo", len(v), "con prezzo e scambi: V1/V2", v1, "V3", v3, "per anno", v[v.prezzo_e_scambi].primo.str[:4].value_counts().sort_index().to_dict())
pd.DataFrame([dict(versione=k, descrizione=t, casi=n, stato="non eseguita: meno di 20 casi (non misurabile)", data="2026-12-31, seconda ricerca con la frase plan of liquidation") for k, t, n in
              (("V1", "senza borsa sotto, contanti con interessi (fissata)", v1), ("V2", "SPY sotto", v1), ("V3", "solo dal documento definitivo", v3))]).to_csv(QUI / "varianti.csv", mode="a", index=False, header=not (QUI / "varianti.csv").exists())
