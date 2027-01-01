"""Prova 037: versioni A, B, C e letture informative. Scrive serie, ordini, per valuta e registro delle versioni."""
import json, subprocess
import numpy as np
import pandas as pd
from forex.ricerca import esame
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_037 import motore as M

QUI = M.QUI
commit = subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True, cwd=QUI).stdout.strip()


def registra(nome, tipo, e=None, nota=""):
    riga = {"ora_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), "commit": commit, "versione": nome, "tipo": tipo, "nota": nota}
    if e:
        riga.update({k: round(e[k], 6) for k in ("rendimento_annuo", "discesa_max", "sharpe", "t_robusto", "probabilita", "mesi_in_guadagno")})
        riga.update({"versioni_contate": e["versioni"], "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])), "esito": e["scritta"]})
    f = QUI / "varianti.csv"
    colonne = ["ora_utc", "commit", "versione", "tipo", "rendimento_annuo", "discesa_max", "sharpe", "t_robusto", "probabilita", "versioni_contate",
               "mesi_in_guadagno", "anni_in_perdita", "esito", "nota"]
    pd.DataFrame([riga], columns=colonne).to_csv(f, mode="a", header=not f.exists(), index=False)


def controlli_dati(P, sg_giorni):
    r = {}
    for v in P["p16"].columns:
        e = P["eta16"][v]; e16 = e[e.index >= "2016-01-01"]
        r[v] = {"giorni_prezzo16_vecchio_oltre_30min": int((e16 > 30).sum()), "giorni_senza_prezzo_nel_giorno": int((e16 > 23 * 60).sum()),
                "decisioni_prezzo16_oltre_5min": int((e.reindex(sg_giorni) > 5).sum()), "eta_max_decisioni_min": float(e.reindex(sg_giorni).max())}
    return pd.DataFrame(r).T


def gira(P, nome, tipo, valute, versione, quali=(1, 1), **kw):
    sg = M.segnali(P, valute, versione)
    G, O, info = M.simula(P, valute, M.bersagli(sg, valute, quali), dentro=True, **kw)
    x = G["netto"].copy(); controlla_serie(x)
    return x, G, O, info, sg


P = M.prepara(M.CON_LIRA)
base = {k: gira(P, k, "versione", M.VALUTE, k) for k in ("A", "B", "C")}
sh = {k: esame.sharpe(base[k][0]) for k in base}
info_run = {
    "A_lira": gira(P, "A_lira", "informativa", M.CON_LIRA, "A"),
    "A_lira20": gira(P, "A_lira20", "informativa", M.CON_LIRA, "A", extra_lira=0.20),
    "A_diff_doppia": gira(P, "A_diff_doppia", "informativa", M.VALUTE, "A", molt_diff=2.0),
    "A_solo_dollaro": gira(P, "A_solo_dollaro", "informativa", M.VALUTE, "A", quali=(1, 0)),
    "A_solo_interessi": gira(P, "A_solo_interessi", "informativa", M.VALUTE, "A", quali=(0, 1)),
    "A_cambio_del_momento": gira(P, "A_cambio_del_momento", "informativa", M.VALUTE, "A", cambio_momento=True),
}
sintesi, righe_valuta = {}, []
for nome, (x, G, O, info, sg) in {**base, **info_run}.items():
    vers = [sh["A"], sh["B"], sh["C"]]
    if nome not in sh: vers[0] = esame.sharpe(x)
    e = esame.esame(x, vers)
    registra(nome, "versione" if nome in sh else "informativa", e)
    anni = G.index.year
    anno = lambda c: G[c].groupby(anni).sum()
    prima = anno("prezzo") + anno("differenziale")
    valute = M.CON_LIRA if "lira" in nome else M.VALUTE
    for v in valute:
        righe_valuta.append({"versione": nome, "valuta": v, "prezzo": G["vp_" + v].sum(), "interessi_incassati": G["vi_" + v].sum(), "interessi_pagati": G["vo_" + v].sum(),
                             "di_cui_margine_e_sovrapprezzo": G["vm_" + v].sum(), "differenza": G["vd_" + v].sum(), "scarto": G["vs_" + v].sum(), "netto": G["v_" + v].sum()})
    voci = ["netto", "prezzo", "differenziale", "margine", "interessi_incassati", "interessi_pagati", "differenza", "scarto"]
    sintesi[nome] = {"esame": e, "info": {**info, "peggiore_dentro": [info["peggiore_dentro"][0], str(info["peggiore_dentro"][1])]},
                     "totali": {c: float(G[c].sum()) for c in voci}, "per_anno_voci": {c: anno(c).to_dict() for c in voci}, "prima_delle_spese_per_anno": prima.to_dict(),
                     "giorni_ricordo": {d: float(x.get(pd.Timestamp(d), np.nan)) for d in ("2016-10-07", "2019-01-03", "2024-08-05")},
                     "giorno_peggiore": [str(x.idxmin().date()), float(x.min())], "conto_finale": float(10000 * np.prod(1 + x)),
                     "scambio_medio_per_decisione": float(O["scambiato"].abs().sum() / O["ora_utc"].dt.date.nunique())}
    if nome in ("A", "B", "C"):
        x.rename_axis("giorno").rename("netto").to_csv(QUI / f"serie_{nome}.csv", float_format="%.10f")
        tieni = O[(O[["quantita_valuta", "scambiato", "prezzo", "interessi", "differenza", "scarto"]].abs() > 0).any(axis=1)]
        tieni.rename(columns={"prezzo": "guadagno_dal_cambio", "differenza": "guadagno_differenza", "scarto": "guadagno_scarto", "interessi": "guadagno_interessi"}).to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False, float_format="%.8f")
        alt = M.segnali(P, M.VALUTE, nome, somma=True)
        sintesi[nome]["segni_diversi_con_somma"] = int(sum((np.sign(alt[d][0]) != np.sign(sg[d][0])) + (np.sign(alt[d][1]) != np.sign(sg[d][1])) for d in sg))
        sintesi[nome]["decisioni"] = len(sg)
        sintesi[nome]["pesi_zero"] = int(sum((sg[d][0] == 0) + (sg[d][1] == 0) for d in sg))
pd.DataFrame(righe_valuta).to_csv(QUI / "per_valuta.csv", index=False, float_format="%.8f")
cd = controlli_dati(P, sorted(base["A"][4]))
cd.to_csv(M.TMP / "controllo_dati.csv")
(M.TMP / "sintesi.json").write_text(json.dumps(sintesi, indent=1, default=float))
print("fatto")
