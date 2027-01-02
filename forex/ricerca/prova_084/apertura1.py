"""La stessa idea all'apertura di casa: contro il movimento fatto mentre il mercato della valuta era chiuso, entrata quando riapre; corone, peso, rand, zloty, fiorino, corona ceca e le grandi."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute5 import *

GRUPPI = {"corone": (["SEK", "NOK"], 12, 3), "est": (["PLN", "HUF", "CZK"], 12, 3), "rand": (["ZAR"], 11, 3), "peso": (["MXN"], 16, 8), "europa": (["EUR", "GBP", "CHF"], 12, 3), "canada": (["CAD"], 17, 8), "yen": (["JPY"], 3, 19), "oceania": (["AUD", "NZD"], 1, 18)}

if __name__ == "__main__":
    righe = []
    for nome, (val, chiude, apre) in GRUPPI.items():
        for en in (apre, (apre + 1) % 24, (apre + 2) % 24):
            b = Banco(val, en=en); b7 = Banco(["EUR", "GBP", "AUD", "NZD", "JPY", "CHF", "CAD"], en=en); h = np.asarray(loc.hour); fuori = (h >= chiude) | (h < apre) if chiude > apre else (h >= chiude) & (h < apre)
            for rif in ("dollaro", "media"):
                m = b.mossa(fuori, 24, False) - (b7.mossa(fuori, 24, False).sum(1, keepdims=True) / 8 if rif == "media" else 0); z = -b.zeta(m, 4)
                for so in (0, 1, 1.5, 2, 2.5):
                    s = np.where(np.abs(z) > so, np.sign(z) * np.minimum(np.abs(z), 3), 0)
                    for te in (1, 2):
                        x, g, c, e = b.conto(s, te); m_ = misura(x, g, c, e); righe.append((nome, en, rif, so, te, m_["t"], m_["t-5"], m_["anno%"], m_["disc%"], round(g.mean() / g.std() * np.sqrt(len(g)), 1), m_["giorni"], min(m_["anni"]), *m_["anni"]))
    d = pd.DataFrame(righe, columns=["gruppo", "entra", "contro", "soglia", "tenuta", "t", "t5", "anno", "disc", "t lordo", "giorni", "min", *map(str, range(2016, 2021))]); print(len(d), "t>2:", int((d.t > 2).sum()), "sempre in guadagno:", int((d["min"] > 0).sum())); print(d.sort_values("t", ascending=False).groupby("gruppo").head(2).to_string(index=False)); print(d.groupby(["gruppo", "soglia"])["t lordo"].mean().unstack().round(1).to_string())
