"""Prova 136: periodo chiuso 2/1/2025 - 11/12/2026, solo V1 (finestra di dicembre 2025). Aperto una volta sola.
Stesso codice dello sviluppo (universo.py, prova.py): qui cambiano SOLO la fine dei dati, la cartella (dati_chiuso/), le operazioni
societarie 2025-2026, lo scarico di Yahoo con le date nuove e i contanti (chiuso_g1.py).
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_136.chiuso_2025_2026"""
import json
import shutil
import time
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as G, vault
from stock.ricerca.prova_136 import prova as P, scarica as S, universo as U

QUI = Path(__file__).resolve().parent
VECCHI = QUI / "dati"
NUOVI = QUI / "dati_chiuso"
RIS = QUI / "risultati"
FINE = "2026-12-11"
P131 = S.P131


def yahoo(simboli, cartella=NUOVI):
    import yfinance as yf
    for s in simboli:
        f = cartella / f"yahoo_{s}.csv"
        if f.exists():
            continue
        d = None
        for _ in range(3):
            d = yf.download(s, start="2024-12-01", end="2026-12-12", progress=False, auto_adjust=False)
            if d is not None and len(d):
                break
            time.sleep(2)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d.rename(columns={"Adj Close": "AdjClose"})
        if len(d):
            d.index = pd.DatetimeIndex(d.index).tz_localize(None)
        d.to_csv(f)


def operazioni():
    f = NUOVI / "operazioni.json"
    if f.exists():
        return
    out = json.loads((P131 / "operazioni.json").read_text())
    tipi = ",".join(["name_change", "forward_split", "reverse_split", "unit_split", "cash_merger", "stock_merger", "stock_and_cash_merger",
                     "redemption", "worthless_removal", "cash_dividend", "spin_off", "stock_dividend"])
    for da, a in (("2025-01-01", "2025-12-31"), ("2026-01-01", FINE)):
        pagina = None
        while True:
            par = {"types": tipi, "start": da, "end": a, "limit": 1000}
            if pagina:
                par["page_token"] = pagina
            j = S.get("https://data.alpaca.markets/v1/corporate-actions", par)
            for k, v in (j.get("corporate_actions") or {}).items():
                out.setdefault(k, []).extend(v)
            pagina = j.get("next_page_token")
            if not pagina:
                break
    f.write_text(json.dumps(out))


def scorpori():
    f = NUOVI / "scorpori.csv"
    if f.exists():
        return
    righe = []
    for e in json.loads((NUOVI / "operazioni.json").read_text()).get("spin_offs", []):
        if not "2025-01-01" <= e["ex_date"] <= "2026-01-31":
            continue
        x = S.barre([e["new_symbol"]], "raw", e["ex_date"], str((pd.Timestamp(e["ex_date"]) + pd.Timedelta(days=10)).date()), e["ex_date"])
        if x:
            righe.append((e["new_symbol"], e["ex_date"], x[0][2], x[0][1]))
    pd.DataFrame(righe, columns=["nuovo", "ex_date", "chiusura", "data_barra"]).to_csv(f, index=False)


def finestra_2025(cal):
    g = cal[(cal.year == 2025) & (cal.month == 12)]
    succ = cal[(cal.year == 2026) & (cal.month == 1)]
    return [("dic2025", "dic", 2025, cal[cal.year == 2025][0], g[-6], g[-5], succ[9], succ[min(19, len(succ) - 1)])]


def main():
    motivo = ("V1 passa il criterio del proprietario sullo sviluppo (+16,6% contro +14,4% dello SPY, discesa uguale -33,7%); "
              "l'esame non passa (t 2,62, 2022 negativo). Apertura chiesta dal brief della prova 136.")
    if not vault.aperta(136):
        vault.segna_apertura(136, motivo)
    NUOVI.mkdir(exist_ok=True)
    # unici cambiamenti: date, cartella, scarichi
    vault.FINE_SVILUPPO = pd.Timestamp(FINE)
    S.FINE = FINE
    S.DATI = U.DATI = P.DATI = NUOVI
    S.yahoo = yahoo
    S.finestre = finestra_2025
    P.INIZIO = pd.Timestamp("2025-01-02")
    P.contanti_giornalieri = G.contanti
    shutil.copy(VECCHI / "elenco.csv", NUOVI / "elenco.csv")
    (NUOVI / "elenco_cef.csv").write_text("simbolo,nome\n")
    operazioni()
    S.P131 = NUOVI
    yahoo(["SPY", "IWM", "MUB"])
    cal = S.calendario()
    scorpori()
    el = pd.read_csv(NUOVI / "elenco.csv", dtype=str, keep_default_na=False)
    tutti = sorted(el[el["fondo"] == "0"]["simbolo"])
    for nome, mese, y, primo, sesto, quinto, u10, u20 in finestra_2025(cal):
        asof = str(quinto.date())
        f1 = NUOVI / f"p1_{nome}_raw.csv.gz"
        S.salva(f1, tutti, "raw", str((sesto - pd.Timedelta(days=100)).date()), str(sesto.date()), asof)
        u = U.S.universo_grezzo(cal, el.assign(fondo=el["fondo"].astype(int)), f1, sesto)
        for agg in ("raw", "split"):
            S.salva(NUOVI / f"a_{nome}_{agg}.csv.gz", u, agg, f"{y}-01-01", "2026-01-31", asof, lotto=100)
    fin, registro, conteggi, el = U.controllo_yahoo()
    M = P.Mercato()
    idx, spy, c = M.idx, M.r["SPY"], M.c
    assert idx[0] == pd.Timestamp("2025-01-02") and idx[-1] <= pd.Timestamp(FINE)
    pl, info = P.piani(M, "V1")
    sim = P.simula(M, pl, True)
    x = sim["x"]
    vault.controlla_serie(pd.Series(x, index=idx), prova=136)
    m = P.misure(x, spy, c, idx)
    # controllo dichiarato: 30 a caso, stessa finestra
    f = M.fin[0]
    g = P.gamba_titoli(M, f, sorted(f["titoli"]), "u10")
    Pm = g["P"][:, g["B"]]
    rng = np.random.default_rng(P.SEME)
    caso = np.array([Pm[-1, rng.choice(Pm.shape[1], 30, replace=False)].mean() - 1 for _ in range(1000)])
    v1 = info[0]["rend_titoli"]
    anni = len(idx) / P.GIORNI
    P.registra("V1_periodo_chiuso", {"v": "V1", "dal": "2025-01-02", "al": str(idx[-1].date()), "extra": "apertura unica"}, m,
               {"operazioni_anno": round(info[0]["comprati"] * 2 / anni, 1), "costi_anno": round(float(sim["costo"].sum() / anni), 5),
                "debito_anno": round(float(sim["debito"].sum() / anni), 5), "prestito_anno": 0}, "periodo chiuso 2025-2026, aperto una volta")
    P.registra("V1_periodo_chiuso_a_caso", {"v": "V1", "n": 1000, "seme": P.SEME}, None, {"giorni": len(idx)},
               f"controllo sul periodo chiuso: titoli {v1:.4f}, mediana a caso {np.median(caso):.4f}, percentile {(caso < v1).mean():.3f}")
    esito = {**{k: v for k, v in m.items()}, "finestra": info[0], "a_caso_mediana": float(np.median(caso)), "a_caso_p95": float(np.percentile(caso, 95)),
             "percentile_V1": float((caso < v1).mean()), "universo_medio": float(Pm[-1].mean() - 1), "margine": sim["margine"], "conteggi": conteggi}
    json.dump(esito, open(RIS / "chiuso_2025_2026.json", "w"), indent=1, default=str)
    pd.DataFrame({"V1": x, "SPY": spy, "contanti": c}, index=idx).to_csv(RIS / "chiuso_2025_2026_giornaliero.csv", index_label="Date", float_format="%.8f")
    nomi = dict(zip(el["simbolo"], el["nome"]))
    righe = []
    for i, s in enumerate(U.peggiori(f)):
        p10, comprato, sparito, ultimo = P.percorso_titolo(f, s, "u10")
        righe.append({"posto": i + 1, "simbolo": s, "nome": nomi.get(s, ""), "perdita": f["titoli"][s]["perdita"], "prezzo": f["titoli"][s]["prezzo"],
                      "rend_u10": float(p10[-1] - 1), "comprato": int(comprato), "sparito": int(sparito), "yahoo": f["titoli"][s]["yahoo"]})
    pd.DataFrame(righe).to_csv(RIS / "chiuso_2025_2026_posizioni.csv", index=False)
    pd.DataFrame(registro).to_csv(RIS / "chiuso_2025_2026_errori_dati.csv", index=False)
    print(f"V1 {m['annuo']:+.4f} dd {m['discesa']:+.4f} | SPY {m['annuo_spy']:+.4f} dd {m['discesa_spy']:+.4f} | crit {m['criterio']} sh {m['sharpe']:.2f} "
          f"anni {m['anni']} | titoli {v1:+.4f} SPY finestra {info[0]['rend_SPY']:+.4f} a caso {np.median(caso):+.4f} pct {(caso < v1).mean():.3f}")


if __name__ == "__main__":
    main()
