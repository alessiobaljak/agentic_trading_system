"""Prova 51: calcolo intero, letture, file dei risultati e registro delle versioni (aggiunta in coda).
Uso: PYTHONPATH=. python3 forex/ricerca/prova_051/esegui.py"""
import datetime as dt
import traceback
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as es
from forex.ricerca.prova_051 import calcola as ca

QUI = Path(__file__).parent
REG = QUI / "varianti.csv"


def registra(versione, stato, e=None, nota=""):
    ora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    if not REG.exists():
        REG.write_text("ora_utc,versione,stato,rendimento_annuo,sharpe,t_robusto,probabilita,anni_in_perdita,nota\n")
    v = ["", "", "", "", ""] if e is None else [f"{e['rendimento_annuo']:.5f}", f"{e['sharpe']:.3f}", f"{e['t_robusto']:.3f}", f"{e['probabilita']:.4f}",
                                                 " ".join(map(str, e["anni_in_perdita"]))]
    with REG.open("a") as f:
        f.write(",".join([ora, versione, stato, *v, nota]) + "\n")


def main():
    anni = list(range(2016, 2025))
    cal = dati.calendario()
    s, giorni = ca.segnali(anni)
    cb = ca.riunioni()
    gruppo_di = {v: ca.VERSIONI for v in ca.VERSIONI}
    ser, ser2, ops, vie, salt = {}, {}, [], {}, []
    for c in ca.TUTTE15:
        x, vie_c, sk = ca.operazioni(c, s, giorni, anni, cb)
        x2, _, _ = ca.operazioni(c, s, giorni, anni, cb, doppia=2.0)
        salt += sk
        for v in ca.VERSIONI:
            base = "A" if v == "C" else v
            k = (x.versione == base).to_numpy() & (x.ritardo.to_numpy() if v == "C" else True)
            ser[v, c] = ca.serie(x[k], cal)
            ser2[v, c] = ca.serie(x2[k], cal)
            y = x[k].copy()
            y["versione"] = v
            ops.append(y)
            vie[v, c] = (y.giorno.to_numpy(), vie_c[k])
        print(c, len(x), flush=True)
    ops = pd.concat(ops)
    salt = pd.DataFrame(salt, columns=["versione", "coppia", "giorno", "cosa"])
    salt.to_csv(QUI / "saltate.csv", index=False)

    letture = {v: (ca.GRUPPO, 0.25, v) for v in ca.VERSIONI}
    letture["quindici"] = (ca.TUTTE15, 0.2, "A")
    gruppi = {n: sum(ser[v, c] for c in g) * q for n, (g, q, v) in letture.items()}
    doppie = {n: sum(ser2[v, c] for c in g) * q for n, (g, q, v) in letture.items()}
    sh = {n: es.sharpe(gruppi[n]) for n in letture}
    esiti = {}
    for n in letture:
        vv = [sh[v] for v in ca.VERSIONI] + ([sh[n]] if n not in ca.VERSIONI else [])
        esiti[n] = es.esame(gruppi[n], vv)
        registra(n, "calcolata", esiti[n], "gruppo delle 12" if n in ca.VERSIONI else "lettura che non decide")
        pd.DataFrame({"giorno": cal.strftime("%Y-%m-%d"), "netto": gruppi[n].values}).to_csv(QUI / f"serie_{n}.csv", index=False, float_format="%.8f")

    # ogni coppia da sola (versione A, 1 volta il conto)
    shc = [es.sharpe(ser["A", c]) for c in ca.TUTTE15]
    righe = []
    for c in ca.TUTTE15:
        e = es.esame(ser["A", c], shc)
        o = ops[(ops.versione == "A") & (ops.coppia == c)]
        righe.append({"coppia": c, "operazioni": len(o), "rendimento_annuo": e["rendimento_annuo"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"],
                      "probabilita": e["probabilita"], "discesa": e["discesa_max"], "anni_in_perdita": len(e["anni_in_perdita"]), "mesi_in_guadagno": e["mesi_in_guadagno"],
                      "medio_lordo": o.lordo.mean(), "medio_netto": o.netto.mean(), "esame": e["scritta"]})
        registra(f"A {c} da sola", "calcolata", e, "lettura che non decide")
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    pd.DataFrame({c: ser["A", c] for c in ca.TUTTE15}).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f")

    for v in ca.VERSIONI:
        o = ops[ops.versione == v].sort_values(["entrata_utc", "coppia"])
        o = o[["giorno", "coppia", "lato", "entrata_utc", "uscita_utc", "lordo", "netto", "differenza", "scarto", "notte_incassata", "notte_pagata", "peggiore"]]
        o.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f", date_format="%Y-%m-%d %H:%M")

    # ---- riepiloghi a schermo e su file ----
    out = []
    P = lambda *a: out.append(" ".join(str(z) for z in a))
    anno = lambda x: x.index.year
    for n, (g, q, v) in letture.items():
        e, x, o = esiti[n], gruppi[n], ops[(ops.versione == v) & ops.coppia.isin(g)]
        con = np.cumprod(1 + x.values)
        P(f"== {n}: {e['scritta']}")
        P(f"operazioni {len(o)}, giorni con posizione {o.giorno.nunique()}, annuo {e['rendimento_annuo']:+.4%}, discesa {e['discesa_max']:.4%}, sharpe {e['sharpe']:.3f}, t {e['t_robusto']:.3f}, prob {e['probabilita']:.4f}, mesi {e['mesi_in_guadagno']:.1f}, conto finale {10000*con[-1]:.0f}, netto sommato {x.sum():+.4%}")
        P(f"medio lordo {o.lordo.mean():+.5%}, medio netto {o.netto.mean():+.5%}, differenza media {o.differenza.mean():.5%}, scarto medio {o.scarto.mean():.5%}, vincenti {(o.netto>0).mean():.3f}")
        P(f"somma sul conto: lordo {q*o.lordo.sum():+.4%}, differenza {q*o.differenza.sum():.4%}, scarto {q*o.scarto.sum():.4%}, notte incassata {q*o.notte_incassata.sum():.5%}, pagata {q*o.notte_pagata.sum():.5%}; operazioni con notte {int(((o.notte_incassata!=0)|(o.notte_pagata!=0)).sum())}")
        e2 = es.esame(doppie[n], [es.sharpe(doppie[n])])
        P(f"differenza doppia: annuo {e2['rendimento_annuo']:+.4%}, sharpe {e2['sharpe']:.3f}, anni in perdita {e2['anni_in_perdita']}")
        P("per anno (composto):", {a: f"{z:+.2%}" for a, z in e["per_anno"].items()})
        P("giorni speciali:", {d: f"{x.get(pd.Timestamp(d), 0.0):+.3%}" for d in ("2016-10-07", "2019-01-03", "2024-08-05")})
        # perdita nel giorno: somma al minuto
        tot = {}
        for c in g:
            gg, via = vie[v, c]
            for d, w in zip(gg, via):
                tot[d] = tot.get(d, 0) + q * w.astype(float)
        peg = min(tot, key=lambda d: tot[d].min())
        P(f"perdita peggiore dentro il giorno {tot[peg].min():+.3%} il {pd.Timestamp(peg).date()}; giorno chiuso peggiore {x.min():+.3%} il {x.idxmin().date()}; migliore {x.max():+.3%} il {x.idxmax().date()}")
        k = o.peggiore.idxmin() if False else int(np.argmin(o.peggiore.values))
        P(f"singola operazione, minimo dentro: {o.peggiore.iat[k]:+.3%} ({o.coppia.iat[k]} {o.giorno.iat[k].date()}); mediana {o.peggiore.median():+.3%}; leva massima {q*o.groupby('giorno').size().max():.2f}")
        for nome, maschera in (("borsa giu", o.lato < 0), ("borsa su", o.lato > 0)):
            z = o[maschera]
            P(f"{nome}: operazioni {len(z)}, medio lordo {z.lordo.mean():+.5%}, medio netto {z.netto.mean():+.5%}, sul conto {q*z.netto.sum():+.3%}; per anno", {int(a): f"{q*w:+.2%}" for a, w in z.groupby(z.giorno.dt.year).netto.sum().items()})
        for val in ("JPY", "CHF"):
            z = o[o.coppia.str[3:] == val]
            P(f"{val}: medio lordo {z.lordo.mean():+.5%}, medio netto {z.netto.mean():+.5%}, sul conto {q*z.netto.sum():+.3%}; per anno", {int(a): f"{q*w:+.2%}" for a, w in z.groupby(z.giorno.dt.year).netto.sum().items()})
        P("per valuta (sul conto):", {val: f"{q*o[o.coppia.str.contains(val)].netto.sum():+.3%}" for val in sorted({c[:3] for c in g} | {c[3:] for c in g})})
        P("per coppia (sul conto):", {c: f"{q*o[o.coppia==c].netto.sum():+.3%}" for c in g})
        P("operazioni per anno:", o.groupby(o.giorno.dt.year).size().to_dict())
        P("guadagno medio per anno lordo:", {int(a): f"{w:+.4%}" for a, w in o.groupby(o.giorno.dt.year).lordo.mean().items()})
        P("saltate per anno:", salt[(salt.versione == ("A" if v == "C" else v)) & salt.coppia.isin(g)].groupby(salt.giorno.dt.year).size().to_dict())
    P("scosse per anno:", s.groupby(s.giorno.dt.year).size().to_dict(), "giu:", s[s.verso < 0].groupby(s.giorno.dt.year).size().to_dict())
    P("blocco della scossa (T di New York):", {f"{(570+15*(b+1))//60}:{(570+15*(b+1))%60:02d}": int(n) for b, n in s.blocco.value_counts().sort_index().items()})
    (QUI / "riepilogo.txt").write_text("\n".join(out) + "\n")
    ops[(ops.notte_incassata != 0) | (ops.notte_pagata != 0)][["versione", "coppia", "giorno", "lato", "entrata_utc", "uscita_utc", "netto_prezzo", "netto", "notte_incassata", "notte_pagata"]].to_csv(QUI / "notti.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    try:
        main()
    except Exception as errore:
        registra("tutte", "interrotta da un errore", nota=type(errore).__name__)
        traceback.print_exc()
        raise SystemExit(1)
