"""Prova 140: controllo delle trappole sui titoli aggiunti tenuti da V1 (notti estreme, giorni corretti dalla pulizia)."""
import pandas as pd
Q = "/home/user/agentic_trading_system/stock/ricerca/"
for periodo, corr in (("sviluppo", Q + "prova_134/risultati/correzioni.csv"), ("chiuso", Q + "prova_140/risultati/chiuso_correzioni.csv")):
    p = pd.read_csv(Q + f"prova_140/risultati/posizioni_aggiunti_V1_{periodo}.csv.gz", parse_dates=["giorno"])
    p["s"] = p.col.str.split("~").str[0]
    c = pd.read_csv(corr, parse_dates=["data"])
    x = p.merge(c[["simbolo", "data", "regola", "resa_usata", "resa_rettificata"]], left_on=["s", "giorno"], right_on=["simbolo", "data"])
    x.to_csv(Q + f"prova_140/risultati/trappole_corretti_{periodo}.csv", index=False)
    g = p[p.notte.abs() > 0.3].sort_values("contributo")
    g.to_csv(Q + f"prova_140/risultati/trappole_notti_estreme_{periodo}.csv", index=False)
    print(periodo, "posizioni", len(p), "su giorni corretti", len(x), "notti oltre 30%", len(g), "loro contributo", round(float(g.contributo.sum()), 4),
          "contributo totale aggiunti", round(float(p.contributo.sum()), 4))
    if len(x):
        print(x[["giorno", "s", "lato", "notte", "resa_rettificata", "resa_usata"]].to_string(index=False))
    print(pd.concat([g.head(5), g.tail(5)])[["giorno", "s", "lato", "notte", "contributo"]].drop_duplicates().to_string(index=False))
