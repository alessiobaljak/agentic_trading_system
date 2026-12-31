"""Prova 305, controllo dei dati prima di ogni rendimento (nota della sessione): elenchi per almeno il 98% delle sedute 2016-2024; almeno il 95% delle pause `LUDP` di Nasdaq 2019-2024 presenti nell'elenco
della borsa di New York (stesso simbolo e giorno). Uso: python3 -m stock.ricerca.prova_305.controllo   (si può lanciare a scarico in corso: dice «provvisorio»)."""
import json, re
import pandas as pd
from stock.ricerca.prova_305 import comune as K


def main():
    S = K.sedute()
    fatti = [g for g in S if (K.C / "pause" / f"{g:%Y-%m-%d}.csv").exists()]
    out = {"sedute": len(S), "con_elenco": len(fatti), "quota_sedute": round(len(fatti) / len(S), 4), "finito": len(fatti) / len(S) >= 0.98}
    ny = pd.concat([pd.read_csv(f, keep_default_na=False, dtype=str) for f in sorted((K.C / "ny").glob("*.csv"))], ignore_index=True)
    ny["g"] = pd.to_datetime(ny["Halt Date"])
    nq = K.pause("LUDP")
    if len(nq):
        nq = nq[nq.g >= "2019-01-01"]
        pulisci = lambda s: re.sub(r"[^A-Z0-9]", "", s.upper())
        x = nq[["g", "IssueSymbol"]].drop_duplicates()
        luld = ny[ny.Reason.str.contains("LULD", case=False)]
        for nome, tab, f in (("luld", luld, str.upper), ("qualunque_causa", ny, str.upper), ("luld_senza_segni", luld, pulisci)):
            chiavi = set(zip(tab.g, tab.Symbol.map(f)))
            ok = pd.Series([(g, f(s)) in chiavi for g, s in zip(x.g, x.IssueSymbol)], index=x.index)
            out[nome] = round(float(ok.mean()), 4) if len(x) else None
            if nome == "luld" and len(x):
                out["per_anno"] = {int(a): [int(len(v)), round(float(v.mean()), 4)] for a, v in ok.groupby(x.g.dt.year)}
        out["coppie_2019_2024"] = int(len(x))
    out["righe_LUDP"] = int(len(K.pause("LUDP")))
    out["passa"] = bool(out["finito"] and out.get("luld", 0) and out["luld"] >= 0.95)
    (K.QUI / ("controllo.json" if out["finito"] else "controllo_provvisorio.json")).write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
