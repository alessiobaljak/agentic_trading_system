"""Prova 152: vendere allo scoperto con un ordine limite i crolli d'apertura con un modulo della SEC. Regole: REGOLE.md; letture: AMBIGUITA.md.
Sviluppo 2016-2024. Lancio (registra):  python3 -W ignore -m stock.ricerca.prova_152.prova
"""
from __future__ import annotations

import datetime
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_151 import prova as p151, scarica as sc

QUI = Path(__file__).resolve().parent
RIS, MINUTI = QUI / "risultati", QUI / "dati" / "minuti"
SEME, MARGINE, PRESTITO, SCARTO_SPY = 152, 1.0005, 0.03, 0.0002
ORE = ("09:35", "09:31", "09:40")
VARIANTI = {
    "V1": "salto <= -4% con modulo, ordine limite di vendita (versione fissata)",
    "V2": "solo moduli con i risultati trimestrali (8-K voce 2.02 o 6-K)",
    "V3": "solo gli altri moduli",
    "V4": "V1 con lo stesso importo di SPY comprato alle 10:05 e venduto in chiusura",
    "V5": "V1 con 5% per titolo, al massimo 20",
    "V6": "controllo: stessa regola sui crolli senza modulo",
}


def trimestrali(e: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Per ogni evento: (ha un modulo, ha un modulo coi risultati), rifatti dai file della SEC."""
    legami = pd.read_csv(sc.DATI / "evento_cik.csv.gz", parse_dates=["data"])
    legami = legami.merge(e[["data", "col", "data_prima"]], on=["data", "col"])
    mod = {}
    for c in legami["cik"].unique():
        j = json.loads(gzip.open(sc.DATI / "moduli" / f"{c:010d}.json.gz", "rt").read())
        m = [x for x in j["moduli"] if x[0] in ("8-K", "6-K")]
        ore = pd.to_datetime([x[1] for x in m], utc=True).tz_convert(sc.NY).tz_localize(None) if m else pd.DatetimeIndex([])
        tri = np.array([x[0] == "6-K" or "2.02" in str(x[4]).split(",") for x in m], dtype=bool)
        mod[c] = (ore.to_numpy(), tri)
    ha, tr = {}, {}
    for t in legami.itertuples():
        ore, tri = mod[t.cik]
        dentro = (ore >= np.datetime64(t.data_prima + pd.Timedelta("16h"))) & (ore <= np.datetime64(t.data + pd.Timedelta("9h30m")))
        k = (t.data, t.col)
        ha[k] = ha.get(k, False) or bool(dentro.any())
        tr[k] = tr.get(k, False) or bool(tri[dentro].any())
    chiavi = list(zip(e["data"], e["col"]))
    return pd.Series([ha.get(k, False) for k in chiavi], e.index), pd.Series([tr.get(k, False) for k in chiavi], e.index)


def barre_minuto() -> pd.DataFrame:
    return pd.concat([pd.read_csv(f, parse_dates=["data"], dtype={"simbolo": str}, keep_default_na=False)
                      for f in sorted(MINUTI.glob("*.csv.gz"))], ignore_index=True)


def serie_evento(e: pd.DataFrame, m: pd.DataFrame) -> pd.DataFrame:
    """Le barre della serie giusta di ogni evento (punto 4): colonne data, col, ora, o, h, l, c."""
    m = m.sort_values(["data", "simbolo", "fonte", "ora"])
    prima = m.groupby(["data", "simbolo", "fonte"], sort=False)["o"].first().rename("o1").reset_index()
    k = e[["data", "simbolo", "col", "o_r", "ent"]].merge(prima, on=["data", "simbolo"])
    k = k[((k["ent"] < 0) & (k["fonte"] == "oggi")) | ((k["ent"] >= 0) & (k["fonte"] != "oggi"))].copy()
    k["scarto"] = (k["o1"] / k["o_r"] - 1).abs()
    k = k[k["scarto"] <= 0.03].sort_values("scarto", kind="stable").drop_duplicates(["data", "col"])
    return k[["data", "col", "simbolo", "fonte"]].merge(m, on=["data", "simbolo", "fonte"])[["data", "col", "ora", "o", "h", "l", "c"]]


def ordine(barre: pd.DataFrame, ora: str) -> pd.DataFrame:
    """Per ogni evento: ultimo prezzo prima di `ora` (dalle 9:30) e massimo delle barre da `ora` alle 10:04."""
    prima = barre[(barre["ora"] >= "09:30") & (barre["ora"] < ora)].sort_values("ora").groupby(["data", "col"])["c"].last().rename("ultimo")
    dopo = barre[(barre["ora"] >= ora) & (barre["ora"] <= "10:04")].groupby(["data", "col"])["h"].max().rename("massimo")
    return pd.concat([prima, dopo], axis=1).reset_index()


def carica():
    e, s, _ = p151.carica()
    e = e[(e["salto"] <= -0.04) & e["cik_trovato"] & (e["c_r_prima"] >= 10)].reset_index(drop=True)
    ha, tr = trimestrali(e)
    assert (ha == e["modulo"]).all(), "il modulo rifatto non torna con quello della 151"
    e["trimestrale"] = tr
    m = barre_minuto()
    b = serie_evento(e, m)
    e = e.merge(b[["data", "col"]].drop_duplicates().assign(con_serie=True), on=["data", "col"], how="left")
    e["con_serie"] = e["con_serie"].eq(True)
    for ora in ORE:
        o = ordine(b, ora).rename(columns={"ultimo": f"ultimo_{ora}", "massimo": f"massimo_{ora}"})
        e = e.merge(o, on=["data", "col"], how="left")
    spy = m[(m["simbolo"] == "SPY") & (m["fonte"] == "oggi") & (m["ora"] >= "10:05") & (m["ora"] <= "10:09")]
    spy = spy.sort_values("ora").drop_duplicates("data")[["data", "o"]].rename(columns={"o": "spy_1005"})
    return e.merge(spy, on="data", how="left"), s


def scelta(e: pd.DataFrame, v: str) -> pd.Series:
    if v in ("V1", "V4", "V5"):
        return e["modulo"]
    if v == "V2":
        return e["modulo"] & e["trimestrale"]
    if v == "V3":
        return e["modulo"] & ~e["trimestrale"]
    return ~e["modulo"]


def ordini(e: pd.DataFrame, v: str, ora="09:35", margine=MARGINE, prestito=PRESTITO) -> pd.DataFrame:
    """Gli ordini messi (dopo i posti), eseguiti o no. netto = 0 se non eseguito."""
    peso, posti = (0.05, 20) if v == "V5" else (0.10, 10)
    x = e[scelta(e, v) & e[f"ultimo_{ora}"].notna()].sort_values(["data", "rango"]).groupby("data").head(posti).copy()
    x["L"] = x[f"ultimo_{ora}"] + 0.01
    x["eseguito"] = (x[f"massimo_{ora}"] >= x["L"] * margine).fillna(False).astype(bool)
    x["corto"] = 1 - x["c_r"] / x["L"]                              # lordo del corto da L alla chiusura (anche se non eseguito)
    cu = np.array([p151.C_USCITA[r <= 100] for r in x["rango"]])
    x["costo"] = np.where(x["eseguito"], cu + p151.SEC + prestito / 360, 0.0)
    x["lordo"] = np.where(x["eseguito"], x["corto"], 0.0)
    x["netto"] = x["lordo"] - x["costo"]
    x["peso"] = peso
    x["spy_netto"] = 0.0
    if v == "V4":
        g = x["spy_c"] / x["spy_1005"] - 1 - SCARTO_SPY - p151.C_USCITA[True] - p151.SEC
        x["spy_netto"] = np.where(x["eseguito"], g.fillna(0.0), 0.0)
    return x


def conto(x: pd.DataFrame, s: pd.DataFrame) -> pd.Series:
    somma = ((x["netto"] + x["spy_netto"]) * x["peso"]).groupby(x["data"]).sum().reindex(s.index).fillna(0.0)
    return s["r"] + somma


def misura(x: pd.DataFrame, s: pd.DataFrame) -> tuple[dict, pd.Series]:
    serie = conto(x, s)
    g = p151.giudizio(serie, s)
    f = x[x["eseguito"]]
    g |= {"ordini": len(x), "eseguiti": len(f), "quota_eseguiti": len(f) / len(x), "giorni_con_operazioni": int(f["data"].nunique()),
          "lordo_medio_pb": float(f["lordo"].mean() * 1e4), "costo_medio_pb": float(f["costo"].mean() * 1e4),
          "netto_medio_pb": float(f["netto"].mean() * 1e4), "positivi": float((f["netto"] > 0).mean()),
          "costo_annuo_sul_conto": float((f["costo"] * f["peso"]).sum() / len(s) * 252),
          "corto_eseguiti_pb": float(f["corto"].mean() * 1e4), "corto_non_eseguiti_pb": float(x.loc[~x["eseguito"], "corto"].mean() * 1e4)}
    return g, serie


def registra(v: str, g: dict | None, par: dict, note: str):
    f = QUI / "varianti.csv"
    riga = {"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 152, "variante": v,
            "parametri": json.dumps(par, ensure_ascii=False), "impronta": hashlib.sha256(json.dumps(par, sort_keys=True).encode()).hexdigest()[:12],
            "scala": "in giornata (9:35 - chiusura)", "commit": "non letto (storia di git chiusa all'area)", "seme": SEME}
    campi = ("giorni", "ordini", "eseguiti", "quota_eseguiti", "annuo_conto", "annuo_spy", "discesa_conto", "discesa_spy", "sharpe_oltre_contanti",
             "t_robusto", "t_robusto_con_tetto", "probabilita_non_fortuna", "prob_battere_spy", "lordo_medio_pb", "costo_medio_pb")
    riga |= {k: (round(float(g[k]), 4) if g else "") for k in campi}
    riga["esito"] = (("passa" if g["passa_esame"] else "non passa") + " esame; criterio " + ("si'" if g["criterio_proprietario"] else "no")) if g \
        else "interrotta da errore"
    riga["note"] = note
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def parametri(v, ora="09:35", margine=MARGINE, prestito=PRESTITO):
    return {"regola": VARIANTI[v], "soglia": 0.04, "peso": 0.05 if v == "V5" else 0.10, "posti": 20 if v == "V5" else 10, "ora_ordine": ora,
            "limite": "ultimo + 0,01", "margine": margine, "scadenza": "10:05", "prestito": prestito}


def periodo(serie, s, m) -> dict:
    x, y = serie[m], s["r"][m]
    return {"annuo_conto": p151.composto(x), "annuo_spy": p151.composto(y), "discesa_conto": p151.discesa(x), "discesa_spy": p151.discesa(y),
            "sharpe_oltre_contanti": p151.es.sharpe(x - p151.contanti_giornalieri(x.index))}


def main():
    RIS.mkdir(exist_ok=True)
    e, s = carica()
    ris, serie, tutte = {}, {"SPY": s["r"]}, []
    for v in VARIANTI:
        try:
            x = ordini(e, v)
            g, ser = misura(x, s)
        except Exception as err:
            registra(v, None, parametri(v), repr(err)[:200])
            raise
        registra(v, g, parametri(v), "variante delle regole")
        ris[v], serie[v] = g, ser
        tutte.append(x.assign(variante=v))

    # ------------------------------------------------ accanto (non giudicano)
    acc = []
    for nome, kw, nota in (("margine 1,000", dict(margine=1.0), "accanto"), ("margine 1,0015", dict(margine=1.0015), "accanto"),
                           ("prestito 20%", dict(prestito=0.20), "accanto"),
                           ("ordine alle 9:31", dict(ora="09:31"), "accanto NON previsto dalle regole (trappola 45)"),
                           ("ordine alle 9:40", dict(ora="09:40"), "accanto NON previsto dalle regole (trappola 45)")):
        for v in (["V1"] if "ordine" in nome else list(VARIANTI)):
            try:
                g, _ = misura(ordini(e, v, **kw), s)
            except Exception as err:
                registra(f"{v} {nome}", None, parametri(v, **kw), repr(err)[:200])
                raise
            registra(f"{v} {nome}", g, parametri(v, **kw), nota)
            acc.append({"variante": v, "caso": nome} | {k: g[k] for k in (
                "quota_eseguiti", "eseguiti", "annuo_conto", "discesa_conto", "sharpe_oltre_contanti", "t_robusto", "t_robusto_con_tetto",
                "prob_battere_spy", "netto_medio_pb", "passa_esame", "criterio_proprietario")})
    pd.DataFrame(acc).to_csv(RIS / "accanto_varianti.csv", index=False)

    per, dieci, sotto = [], [], []
    for v, x in zip(VARIANTI, tutte):
        ser = serie[v]
        for nome, m in (("2016-2022", ser.index.year <= 2022), ("2023-2024", ser.index.year >= 2023)):
            per.append({"variante": v, "parte": nome} | periodo(ser, s, m))
        ev = ser - s["r"]
        migliori = ev.sort_values(ascending=False).index[:10]
        senza = ser.copy()
        senza[migliori] = s["r"][migliori]
        dieci.append({"variante": v, "annuo_senza_10": p151.composto(senza), "discesa_senza_10": p151.discesa(senza),
                      "annuo_spy": p151.composto(s["r"]), "parte_eventi_nei_10": float(ev[migliori].sum()), "parte_eventi_totale": float(ev.sum())})
        for nome, m in (("salto <= -10%", x["salto"] <= -0.10), ("salto > -10%", x["salto"] > -0.10)):
            y = x[m]
            f = y[y["eseguito"]]
            sotto.append({"variante": v, "parte": nome, "ordini": len(y), "eseguiti": len(f), "quota_eseguiti": len(f) / len(y),
                          "lordo_pb": f["lordo"].mean() * 1e4, "netto_pb": f["netto"].mean() * 1e4,
                          "corto_non_eseguiti_pb": y.loc[~y["eseguito"], "corto"].mean() * 1e4,
                          "somma_annua_sul_conto": float((f["netto"] * f["peso"]).sum() / len(s) * 252)})
    pd.DataFrame(per).to_csv(RIS / "accanto_periodi.csv", index=False)
    pd.DataFrame(dieci).to_csv(RIS / "accanto_senza_10.csv", index=False)
    pd.DataFrame(sotto).to_csv(RIS / "accanto_sotto_10.csv", index=False)

    z = e[e["modulo"]]
    conteggi = {"eventi_con_modulo": len(z), "senza_serie_al_minuto": int((~z["con_serie"]).sum()),
                "con_serie_ma_senza_prezzo_prima_delle_9:35": int((z["con_serie"] & z["ultimo_09:35"].isna()).sum()),
                "ordini_V1_senza_barre_nella_finestra": int(tutte[0]["massimo_09:35"].isna().sum()),
                "ordini_V1_con_prezzo_gia_a_-10%_(regola_201)": int((tutte[0]["ultimo_09:35"] / tutte[0]["c_r_prima"] - 1 <= -0.10).sum()),
                "eseguiti_V4_senza_barra_SPY": int((tutte[3]["eseguito"] & tutte[3]["spy_1005"].isna()).sum()),
                "eventi_con_chiusura_prima>=10_ma_apertura<10": int((z["o_r"] < 10).sum())}
    r = pd.DataFrame(serie)
    vault.controlla_serie(r)
    r.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    pd.concat(tutte)[["variante", "data", "col", "simbolo", "ent", "rango", "salto", "modulo", "trimestrale", "ultimo_09:35", "massimo_09:35", "L",
                      "eseguito", "c_r", "corto", "lordo", "costo", "netto", "spy_netto", "peso"]].to_csv(RIS / "operazioni.csv.gz", index=False)
    (RIS / "misure.json").write_text(json.dumps({"varianti": ris, "conteggi": conteggi}, indent=1, ensure_ascii=False, default=float))
    g = ris["V1"]
    print(f"SPY {g['annuo_spy']*100:.2f}% disc {g['discesa_spy']*100:.1f}% Sh {g['sharpe_spy']:.2f}")
    for v, g in ris.items():
        print(f"{v} ord {g['ordini']} eseg {g['quota_eseguiti']*100:.1f}% annuo {g['annuo_conto']*100:.2f}% disc {g['discesa_conto']*100:.1f}% "
              f"Sh {g['sharpe_oltre_contanti']:.2f} t {g['t_robusto']:.2f}/{g['t_robusto_con_tetto']:.2f} prob>SPY {g['prob_battere_spy']:.2f} "
              f"netto {g['netto_medio_pb']:.1f}pb es/non {g['corto_eseguiti_pb']:.0f}/{g['corto_non_eseguiti_pb']:.0f} "
              f"esame {'si' if g['passa_esame'] else 'no'} crit {'si' if g['criterio_proprietario'] else 'no'}")
    print(conteggi)


if __name__ == "__main__":
    main()
