"""Prova 305, controllo dei dati prima di ogni rendimento (seconda nota della sessione, al posto di quello della prima): (a) elenchi di Nasdaq per almeno il 98% delle sedute 2016-2018; (b) su 30 sedute del
2019-2024 (seme 305) almeno il 95% delle pause di Nasdaq è anche nell'elenco di New York e almeno il 95% di quelle di New York è in quello di Nasdaq (stesso simbolo, giorno e ora entro 2 minuti).
Senza terzo tentativo. Uso: python3 -m stock.ricerca.prova_305.controllo   (a scarico in corso scrive controllo_provvisorio.json senza le quote: non si guarda a metà)."""
import json
import numpy as np, pandas as pd
from stock.ricerca.prova_305 import comune as K
from stock.ricerca.prova_305.scarica_pause import sedute_del_controllo


def quota(a, b):
    """Quante righe di a hanno in b una pausa con stesso giorno e simbolo e ora entro 2 minuti (righe vere o false)."""
    per = {k: v.to_numpy() for k, v in b.groupby(["g", "s"]).sec}
    return pd.Series([bool(len(per.get((r.g, r.s), [])) and np.abs(per[(r.g, r.s)] - r.sec).min() <= 120) for r in a.itertuples()], index=a.index, dtype=bool)


def pronte(d):
    d = d.assign(s=d.IssueSymbol.map(K.nudo), sec=pd.to_timedelta(d.HaltTime, errors="coerce").dt.total_seconds())
    return d.drop_duplicates(["g", "s", "sec"])[["g", "s", "sec"]]


def main():
    S = [f"{g:%Y-%m-%d}" for g in K.sedute()]
    fatta = lambda g: (K.C / "pause" / f"{g}.csv").exists()
    vecchie, prove = [g for g in S if g < "2019-01-01"], sedute_del_controllo(S)
    finito = (K.C / "diario.txt").read_text().count("SCARICO COMPLETO") > 0
    out = {"sedute_2016_2018": len(vecchie), "con_elenco": sum(map(fatta, vecchie)), "quota_sedute": round(sum(map(fatta, vecchie)) / len(vecchie), 4),
           "sedute_del_controllo_con_elenco": sum(map(fatta, prove)), "sedute_del_controllo": prove, "finito": finito}
    if finito:
        giorni = [pd.Timestamp(g) for g in prove if fatta(g)]
        n, y = K.pause_nasdaq(), K.pause_ny()
        n, y = pronte(n[n.g.isin(giorni)]), pronte(y[y.g.isin(giorni)])
        ny_ok, yn_ok = quota(n, y), quota(y, n)
        out.update(pause_nasdaq=len(n), pause_new_york=len(y), nasdaq_in_new_york=round(float(ny_ok.mean()), 4), new_york_in_nasdaq=round(float(yn_ok.mean()), 4),
                   per_seduta={f"{g:%Y-%m-%d}": [int((n.g == g).sum()), int(ny_ok[n.g == g].sum()), int((y.g == g).sum()), int(yn_ok[y.g == g].sum())] for g in giorni})
        out["passa"] = bool(out["quota_sedute"] >= 0.98 and len(giorni) == 30 and out["nasdaq_in_new_york"] >= 0.95 and out["new_york_in_nasdaq"] >= 0.95)
    else:
        out["passa"] = False
    (K.QUI / ("controllo.json" if finito else "controllo_provvisorio.json")).write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out.items() if k not in ("per_seduta", "sedute_del_controllo")})


if __name__ == "__main__":
    main()
