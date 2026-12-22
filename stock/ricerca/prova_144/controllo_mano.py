"""Prova 144, passo 2: elenco dei 50 eventi coperti a caso (seme 144) con le prove dell'identita' del simbolo (nomi dei «fails», CUSIP,
prezzi). Nessun rendimento. Lancio: python3 -B -W ignore -m stock.ricerca.prova_144.controllo_mano"""
import pandas as pd
from stock.ricerca.prova_144 import copertura as C

t = pd.read_csv(C.QUI / "copertura_eventi.csv", keep_default_na=False)
camp = t[t["unito"] != ""].sample(50, random_state=144).sort_values("data_D")
ftd = C.leggi_ftd()
righe = []
for r in camp.itertuples():
    D = pd.Timestamp(r.data_D)
    g = ftd[(ftd["simbolo"] == r.unito) & (ftd["data"] <= D + pd.Timedelta(days=30)) & (ftd["data"] > D - pd.Timedelta(days=400))]
    righe.append({"societa": r.societa, "cik": r.cik, "D": r.data_D, "simbolo": r.unito, "fonte_ftd": r.ftd, "fonte_documento": r.A_documento,
                  "fonte_nomi": r.per_nome, "nomi_ftd_del_simbolo": " | ".join(sorted(g["nome"].unique())[:4]), "prezzo_ftd_vicino_D": g[g["data"] <= D]["prezzo"].tail(1).squeeze() if (g["data"] <= D).any() else ""})
d = pd.DataFrame(righe)
d.to_csv(C.QUI / "risultati" / "controllo_mano_campione.csv", index=False)
for r in d.itertuples():
    print(f"{r.Index:2d} {r.D} {r.simbolo:6s} {r.societa[:34]:34s} || {r.nomi_ftd_del_simbolo[:70]} | {r.fonte_ftd or '-'}/{r.fonte_documento or '-'}/{r.fonte_nomi or '-'}")
