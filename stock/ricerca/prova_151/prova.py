"""Prova 151: comprare i crolli d'apertura senza una notizia ufficiale, sopra uno SPY sempre investito. Regole: REGOLE.md; letture: AMBIGUITA.md.
Sviluppo 2016-2024. Lancio (una volta, registra le 6 varianti):  python3 -W ignore -m stock.ricerca.prova_151.prova
Con «secca» non registra e non salva nulla in risultati/.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_151 import scarica as sc

QUI, DATI, RIS, RIC = sc.QUI, sc.DATI, sc.QUI / "risultati", sc.RIC
SEME, PESO, POSTI = 151, 0.10, 10
SEC, PRESTITO = 0.0000206, 0.03
C_USCITA = {True: 1.3165289868313333e-05, False: 3.254962931529923e-05}   # prova 13, C_posizioni chiusura, prime 100 / altre
SEDICI = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "AMD", "AVGO", "NFLX", "PLTR", "MU", "COIN", "JPM", "LLY", "UNH"]
INIZIO = pd.Timestamp("2016-02-01")
ENTRATE = {"9:35": ("09:35", "09:40"), "9:31": ("09:31", "09:35"), "10:00": ("10:00", "10:05"),
           "riapertura": ("09:35", "10:05")}
VARIANTI = {
    "V1": "salto <= -4% senza 8-K/6-K: comprato",
    "V2": "salto <= -4%, tutti: comprato",
    "V3": "salto <= -4% con 8-K/6-K: venduto allo scoperto",
    "V4": "V1 comprato + salto >= +4% senza modulo venduto allo scoperto",
    "V5": "salto <= -8% senza modulo: comprato",
    "V6": "V2 sui soli 16 titoli del video",
}


def scarti() -> dict:
    """(fascia, anno) -> mezzo scarto della prova 30 alle 10:00."""
    d = pd.read_csv(RIC / "prova_030" / "risultati" / "costi_per_fascia.csv")
    d = d[d["finestra"].astype(str).str.startswith("10:00") & d["fascia"].str.startswith("rango")]
    d = d[d["anno"].astype(str).str.fullmatch(r"\d{4}")]
    return {(f, int(a)): float(v) for f, a, v in zip(d["fascia"], d["anno"], d["mezzo_scarto"])}


def fascia(rango: int) -> str:
    return "rango 1-25" if rango <= 25 else "rango 26-100" if rango <= 100 else "rango 101-250" if rango <= 250 else "rango 251-500"


def spy() -> pd.DataFrame:
    d = pd.read_csv(RIC / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    d = d[d.index <= vault.FINE_SVILUPPO]
    out = pd.DataFrame({"r": d["Adj Close"].pct_change(), "salto": d["Open"] / d["Close"].shift() - 1})
    # il dividendo del giorno non e' un salto: si toglie con il rapporto rettificato
    f = (d["Adj Close"] / d["Close"])
    out["salto"] = d["Open"] * f / (d["Close"].shift() * f.shift()) - 1
    return out[out.index >= INIZIO]


def minuti() -> pd.DataFrame:
    return pd.concat([pd.read_csv(f, parse_dates=["data"], dtype={"simbolo": str}, keep_default_na=False)
                      for f in sorted((DATI / "minuti").glob("*.csv.gz"))], ignore_index=True)


def prezzi_entrata(e: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aggiunge p_9:35, p_9:31, p_10:00 e spy_9:35 (ecc.) agli eventi. La serie al minuto e' quella la cui prima barra torna con
    l'apertura giornaliera vera (entro il 3%)."""
    m = minuti().sort_values(["data", "simbolo", "fonte", "ora"])
    s = m[m["simbolo"] == "SPY"].drop_duplicates(["data", "ora"])
    prima = m.groupby(["data", "simbolo", "fonte"], sort=False)["o"].first().rename("o1").reset_index()
    k = e[["data", "simbolo", "col", "o_r", "ent"]].merge(prima, on=["data", "simbolo"], how="left")
    k = k[((k["ent"] < 0) & (k["fonte"] == "oggi")) | ((k["ent"] >= 0) & (k["fonte"] != "oggi"))]
    k["scarto"] = (k["o1"] / k["o_r"] - 1).abs()
    k = k.sort_values("scarto").drop_duplicates(["data", "col"])
    k = k[k["scarto"] <= 0.03]
    e = e.merge(k[["data", "col", "fonte", "scarto"]], on=["data", "col"], how="left").rename(columns={"scarto": "scarto_apertura"})
    for nome, (a, b) in ENTRATE.items():
        f = m[(m["ora"] >= a) & (m["ora"] <= b)].drop_duplicates(["data", "simbolo", "fonte"])
        e = e.merge(f[["data", "simbolo", "fonte", "o"]].rename(columns={"o": f"p_{nome}"}), on=["data", "simbolo", "fonte"], how="left")
        g = s[(s["ora"] >= a) & (s["ora"] <= b)].drop_duplicates("data")
        e = e.merge(g[["data", "o"]].rename(columns={"o": f"spy_{nome}"}), on="data", how="left")
    # chiusura dello SPY di quel giorno alla stessa base delle barre (non rettificata)
    d = pd.read_csv(RIC / "dati" / "SPY.csv", parse_dates=["Date"])[["Date", "Close"]].rename(columns={"Date": "data", "Close": "spy_c"})
    return e.merge(d, on="data", how="left"), m


def maschera(e: pd.DataFrame, v: str) -> pd.Series:
    """Lato della variante per ogni evento: +1 comprato, -1 venduto, 0 niente."""
    giu, su = e["salto"] <= -0.04, e["salto"] >= 0.04
    noto, mod = e["cik_trovato"], e["modulo"]
    lato = pd.Series(0, index=e.index)
    if v == "V1":
        lato[giu & noto & ~mod] = 1
    elif v == "V2":
        lato[giu] = 1
    elif v == "V3":
        lato[giu & noto & mod] = -1
    elif v == "V4":
        lato[giu & noto & ~mod] = 1
        lato[su & noto & ~mod] = -1
    elif v == "V5":
        lato[(e["salto"] <= -0.08) & noto & ~mod] = 1
    elif v == "V6":
        lato[giu & e["simbolo"].isin(SEDICI)] = 1
    lato[(lato < 0) & (e["o_r"] < 10)] = 0                     # niente corti sotto 10 $
    return lato


def operazioni(e: pd.DataFrame, v: str, sc_: dict, entrata="9:35", molt_entrata=2.0, uscita_fissa=None) -> pd.DataFrame:
    """I 10 posti del giorno (per classifica), poi il prezzo: se manca, il posto resta vuoto."""
    x = e.assign(lato=maschera(e, v))
    x = x[x["lato"] != 0].sort_values(["data", "rango"])
    x = x.groupby("data").head(POSTI).copy()
    x = x[x[f"p_{entrata}"].notna()].copy()
    x["lordo"] = x["lato"] * (x["c_r"] / x[f"p_{entrata}"] - 1)
    ci = np.array([molt_entrata * sc_[(fascia(r), d.year)] for r, d in zip(x["rango"], x["data"])])
    cu = np.array([C_USCITA[r <= 100] for r in x["rango"]]) if uscita_fissa is None else np.full(len(x), uscita_fissa)
    x["costo"] = ci + cu + SEC + np.where(x["lato"] < 0, PRESTITO / 360, 0.0)
    x["netto"] = x["lordo"] - x["costo"]
    return x


def conto(ops: pd.DataFrame, s: pd.DataFrame, colonna="netto") -> pd.Series:
    somma = (ops.groupby("data")[colonna].sum() * PESO).reindex(s.index).fillna(0.0)
    return s["r"] + somma


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x: pd.Series) -> float:
    q = (1 + x).cumprod()
    return float((q / np.maximum(q.cummax(), 1.0) - 1).min())


def giudizio(serie: pd.Series, s: pd.DataFrame) -> dict:
    vault.controlla_serie(serie)
    cont = contanti_giornalieri(serie.index)
    r = es.esame(serie, confronto=s["r"], contanti=cont)
    iv, m = r["in_vigore"], r["misure"]
    exc = serie - cont
    n = len(exc)
    n_cap = min(n, iv["giorni_efficaci"])
    anni_c = {int(a): float((1 + g).prod() - 1) for a, g in serie.groupby(serie.index.year)}
    anni_spy = {int(a): float((1 + g).prod() - 1) for a, g in s["r"].groupby(s.index.year)}
    anni_exc = {int(a): float((1 + g).prod() - 1) for a, g in exc.groupby(exc.index.year)}
    beta = float(np.cov(serie, s["r"])[0, 1] / s["r"].var())
    diff = serie - s["r"]
    return {
        "giorni": n, "annuo_conto": composto(serie), "annuo_spy": composto(s["r"]), "discesa_conto": discesa(serie), "discesa_spy": discesa(s["r"]),
        "sharpe_oltre_contanti": m["sharpe"], "sharpe_spy": r["confronto_spy"]["misure"]["sharpe"], "t_robusto": iv["t_robusto"],
        "giorni_efficaci": iv["giorni_efficaci"], "t_robusto_con_tetto": m["sharpe"] * math.sqrt(n_cap / 252),
        "t_robusto_65": r["controllo_65_ritardi"]["t_robusto"], "probabilita_non_fortuna": iv["probabilita"],
        "prob_battere_spy": r["confronto_spy"]["probabilita_di_battere_lo_spy"], "anni_non_positivi": r["esame"]["anni_non_positivi"],
        "anni_non_positivi_composto": [a for a, v in anni_exc.items() if v <= 0], "motivi": r["esame"]["motivi"],
        "passa_esame": r["esame"]["passa_esame_e_confronto"],
        "criterio_proprietario": bool(composto(serie) > composto(s["r"]) and discesa(serie) >= discesa(s["r"])),
        "anni_conto": anni_c, "anni_spy": anni_spy, "anni_oltre_contanti": anni_exc, "beta": beta,
        "annuo_in_piu_somma": float(diff.mean() * 252), "t_in_piu": float(es.sharpe(diff) * math.sqrt(es.rapporto_robusto(diff, 20) * n / 252)),
    }


def registra(v, ops, g, note=""):
    if (RIS / "eventi_falsi.csv").exists():
        note = ("CORREZIONE dopo aver visto i primi rendimenti: tolti salti falsi e doppioni (risultati/eventi_falsi.csv). " + note).strip()
    f = QUI / "varianti.csv"
    par = {"regola": VARIANTI[v], "soglia": 0.04 if v != "V5" else 0.08, "peso": PESO, "posti": POSTI, "entrata": "9:35", "scarto": "2 x prova 30 10:00"}
    riga = {"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 151, "variante": v,
            "parametri": json.dumps(par, ensure_ascii=False), "impronta": hashlib.sha256(json.dumps(par, sort_keys=True).encode()).hexdigest()[:12],
            "scala": "in giornata (9:35 - chiusura)", "commit": "non letto (storia di git chiusa all'area)", "seme": SEME,
            "giorni": g["giorni"] if g else 0, "operazioni": len(ops) if ops is not None else 0}
    if g:
        riga |= {k: round(g[k], 4) for k in ("annuo_conto", "annuo_spy", "discesa_conto", "discesa_spy", "sharpe_oltre_contanti", "t_robusto",
                                               "probabilita_non_fortuna", "prob_battere_spy")}
        riga |= {"costo_medio_pb": round(float(ops["costo"].mean() * 1e4), 2), "lordo_medio_pb": round(float(ops["lordo"].mean() * 1e4), 2),
                 "esito": ("passa" if g["passa_esame"] else "non passa") + " esame; criterio " + ("si'" if g["criterio_proprietario"] else "no")}
    else:
        riga["esito"] = "interrotta da errore"
    riga["note"] = note
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def carica():
    e = pd.read_csv(DATI / "eventi.csv.gz", parse_dates=["data", "data_prima"], dtype={"simbolo": str}, keep_default_na=False)
    e = e[e["data"] >= INIZIO].reset_index(drop=True)
    falsi = RIS / "eventi_falsi.csv"                          # correzione fatta dopo i primi rendimenti (falsi.py)
    if falsi.exists():
        f = pd.read_csv(falsi, parse_dates=["data"], dtype={"col": str}, keep_default_na=False)
        via = set(zip(f["data"], f["col"]))
        e = e[[k not in via for k in zip(e["data"], e["col"])]].reset_index(drop=True)
    e, _ = prezzi_entrata(e)
    return e, spy(), scarti()


def main(secca=False):
    RIS.mkdir(exist_ok=True)
    e, s, sc_ = carica()
    ris, serie, tutte = {}, {"SPY": s["r"]}, []
    for v in VARIANTI:
        ops = None
        try:
            ops = operazioni(e, v, sc_)
            x = conto(ops, s)
            g = giudizio(x, s)
        except Exception as err:
            if not secca:
                registra(v, ops, None, note=repr(err)[:200])
            raise
        g |= {"operazioni": len(ops), "giorni_con_operazioni": int(ops["data"].nunique()), "costo_medio_pb": float(ops["costo"].mean() * 1e4),
              "lordo_medio_pb": float(ops["lordo"].mean() * 1e4), "netto_medio_pb": float(ops["netto"].mean() * 1e4),
              "positivi": float((ops["netto"] > 0).mean()), "costo_annuo_sul_conto": float(ops["costo"].sum() * PESO / len(s) * 252),
              "eventi_senza_prezzo": int(maschera(e, v).ne(0).mul(e["p_9:35"].isna()).sum()),
              "annuo_senza_costi": composto(conto(ops, s, "lordo"))}
        ris[v], serie[v] = g, x
        tutte.append(ops.assign(variante=v))
        if not secca:
            registra(v, ops, g)
    if secca:
        for v, g in ris.items():
            print(v, g["operazioni"], round(g["annuo_conto"] * 100, 2), round(g["discesa_conto"] * 100, 1), round(g["t_robusto"], 2))
        return
    r = pd.DataFrame(serie)
    vault.controlla_serie(r)
    r.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    pd.concat(tutte)[["variante", "data", "col", "simbolo", "lato", "rango", "salto", "modulo", "p_9:35", "c_r", "lordo", "costo", "netto"]] \
        .to_csv(RIS / "operazioni.csv.gz", index=False)
    (RIS / "misure.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False, default=float))
    print(f"SPY stessi giorni: {ris['V1']['annuo_spy']*100:.2f}% l'anno, discesa {ris['V1']['discesa_spy']*100:.1f}%, Sharpe oltre i contanti {ris['V1']['sharpe_spy']:.2f}")
    for v, g in ris.items():
        print(f"{v} op {g['operazioni']} annuo {g['annuo_conto']*100:.2f}% disc {g['discesa_conto']*100:.1f}% Sh {g['sharpe_oltre_contanti']:.2f} "
              f"t {g['t_robusto']:.2f} prob>SPY {g['prob_battere_spy']:.2f} netto/op {g['netto_medio_pb']:.1f}pb costo {g['costo_medio_pb']:.1f}pb "
              f"esame {'si' if g['passa_esame'] else 'no'} crit {'si' if g['criterio_proprietario'] else 'no'}")


if __name__ == "__main__":
    main("secca" in sys.argv)
