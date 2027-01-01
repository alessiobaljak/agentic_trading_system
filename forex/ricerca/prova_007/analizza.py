"""Esegue le versioni dichiarate, salva serie e operazioni, registra in varianti.csv, scrive le tabelle in dati/p007/tabelle.txt."""
import subprocess, traceback
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import esame as E, vault
from forex.ricerca.prova_007 import calcola as m

Q = Path(__file__).parent
VOCI = ("cambio", "differenza", "scarto", "incassati", "pagati")
REG = Q / "varianti.csv"


def registra(**r):
    nuovo = not REG.exists()
    campi = "quando_utc versione finestre commit doppia stato sharpe t_robusto probabilita rendimento_annuo discesa_max anni_in_perdita motivo".split()
    r = {"quando_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"),
         "commit": subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=Q, text=True).strip(), **r}
    pd.DataFrame([r]).reindex(columns=campi).to_csv(REG, mode="a", header=nuovo, index=False)


def main():
    ris = {}
    for nome, doppia in (("A", 1.0), ("B", 1.0), ("C", 1.0), ("A", 2.0)):
        try:
            ris[(nome, doppia)] = m.salva_versione(nome, doppia)
        except Exception:
            registra(versione=nome, finestre=str(m.VERSIONI[nome]), doppia=doppia, stato="errore", motivo=traceback.format_exc()[-200:])
            raise
    sh = [E.sharpe(ris[(n, 1.0)][0]["netto"]) for n in "ABC"]
    testo = []
    for (nome, doppia), (g, ops, ordini, info) in ris.items():
        x = g["netto"]
        vault.controlla_serie(x)
        r = E.esame(x, sh)
        registra(versione=nome, finestre=str(m.VERSIONI[nome]), doppia=doppia, stato="eseguita" if doppia == 1 else "contorno (differenza doppia)",
                 **{k: round(r[k], 4) for k in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max")},
                 anni_in_perdita=" ".join(map(str, r["anni_in_perdita"])), motivo=r["scritta"])
        if doppia == 1:
            x.rename("netto").to_csv(Q / f"serie_{nome}.csv", float_format="%.10f")
            ops[["coppia", "lato", "entrata_utc", "uscita_utc", *VOCI, "netto"]].to_csv(Q / f"operazioni_{nome}.csv", index=False, float_format="%.8f")
        testo.append(f"\n=== versione {nome} differenza x{doppia:.0f} ===\n{r['scritta']}")
        testo.append(f"sharpe {r['sharpe']:.3f} t {r['t_robusto']:.3f} prob {r['probabilita']:.3f} giorni {r['giorni']} efficaci {r['giorni_efficaci']} "
                     f"rend/anno {r['rendimento_annuo']:.4f} discesa {r['discesa_max']:.4f} capitale finale {info['capitale_finale']:.0f} netto somma {x.sum():.4f}")
        testo.append(f"operazioni {len(ops)} ordini {len(ordini)} (x3: {int((ordini['mult'] > 1).sum())}) settimane {info['settimane']} forti {info['forti']} "
                     f"valute fuori {info['valute_fuori']} saltati prezzo {len(info['saltati_prezzo'])} leva max apertura {info['leva_max_apertura']:.3f} chiusura {info['leva_max_chiusura']:.3f} "
                     f"scambiato medio/settimana (in volte il conto) {np.mean(info['scambiato']):.3f} vincenti {float((ops['netto'] > 0).mean()):.3f}")
        testo.append(f"saltati: {info['saltati_prezzo']}")
        anno = g.index.year
        voci = pd.DataFrame({k: g[[c for c in g if c.endswith('_' + k)]].sum(axis=1) for k in VOCI})
        t = voci.groupby(anno).sum()
        t["somma"] = g["netto"].groupby(anno).sum()
        t["composto"] = (1 + g["netto"]).groupby(anno).prod() - 1
        t.loc["tot"] = t.sum()
        testo.append((t * 100).round(2).to_string())
        coppie = pd.DataFrame({c: {k: g[f"{c}_{k}"].sum() for k in VOCI} for c in m.COPPIA}).T
        coppie["netto"] = coppie.sum(axis=1)
        coppie["quota"] = coppie["netto"] / coppie["netto"].sum()
        testo.append("per valuta (% sommata)\n" + (coppie * 100).round(2).to_string())
        pa = pd.DataFrame({c: g[[f"{c}_{k}" for k in VOCI]].sum(axis=1) for c in m.COPPIA}).groupby(anno).sum()
        testo.append("per valuta e anno\n" + (pa * 100).round(2).to_string())
        for d in ("2016-10-07", "2019-01-03", "2024-08-05"):
            riga = g.loc[d]
            testo.append(f"{d}: netto {riga['netto'] * 100:.2f}% pesi " + " ".join(f"{c} {riga[c + '_peso']:+.2f}" for c in m.COPPIA))
        testo.append(f"peggior giorno {x.idxmin().date()} {x.min() * 100:.2f}% migliore {x.idxmax().date()} {x.max() * 100:.2f}%")
        testo.append(f"senza 2022: sharpe {E.sharpe(x[x.index.year != 2022]):.3f} somma {x[x.index.year != 2022].sum():.4f}")
    (m.DOVE / "tabelle.txt").write_text("\n".join(testo))


if __name__ == "__main__":
    main()
    print("fatto")
