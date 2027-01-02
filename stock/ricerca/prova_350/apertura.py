"""Prova 350: apertura del 2025-2026, una volta sola, solo V0, stesso codice di conto.py (cambiano data di fine e file del periodo chiuso).
Uso: python3 -m stock.ricerca.prova_350.apertura parita | apri"""
import hashlib
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_350 import conto as C          # blocca la rete
from stock.ricerca.prova_176.conto_finale import prudente

B, E = C.B, C.E
QUI, DATI = C.QUI, C.DATI
INIZIO, ULTIMO = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-12-11")       # notti con g < ULTIMO, come g < 31/12 nel conto di sviluppo
TAVOLA = DATI / "p176x" / "tavola_completo.parquet"
CONTANTI_FERMI = C.contanti_giornalieri                                         # tasso fermo a fine 2024: usato dalle aperture della 176


def contanti_veri(indice):
    """Come contanti.contanti_giornalieri, con i buoni del Tesoro del periodo chiuso già in casa."""
    a = pd.read_csv(DATI / "p61_fred_DTB3.csv")
    b = pd.read_csv(DATI / "chiuso_fred_DTB3.csv")
    a.columns = b.columns = ["data", "tasso"]
    t = pd.concat([a[a.data <= "2024-12-31"], b[b.data > "2024-12-31"]])
    s = pd.to_numeric(t.tasso, errors="coerce")
    s.index = pd.to_datetime(t.data)
    s = s.dropna().sort_index()
    indice = pd.DatetimeIndex(indice)
    s = s.reindex(s.index.union(indice)).ffill().shift(1)
    return (s.reindex(indice) / 100 / 252).fillna(0.0)


def prepara_file():
    """VIX di sviluppo più quello del periodo chiuso, in una cartella temporanea: somme() non cambia."""
    a = pd.read_csv(DATI / "p34_yahoo_VIX.csv")
    b = pd.read_csv(DATI / "chiuso_g1_yahoo_VIX.csv")
    unito = pd.concat([a[["Date", "Close"]], b.loc[b.Date > a.Date.max(), ["Date", "Close"]]])
    cartella = Path(tempfile.mkdtemp())
    unito.to_csv(cartella / "p34_yahoo_VIX.csv", index=False)
    C.DATI = cartella
    B.FINE = ULTIMO


def tavola_chiusa(pulizia):
    Z = pd.read_parquet(TAVOLA)
    assert Z.g.max() <= ULTIMO
    if pulizia == "come la 350":
        P = B.pulita(Z)
    else:
        P = prudente(Z)
    return P[(P.g > INIZIO) & (P.g < ULTIMO)]


def prepara(pulizia="come la 350"):
    """conto.prepara() sulla tavola del periodo chiuso."""
    vecchia, vecchia_pronta = B.tavola, B.pronta
    B.tavola = lambda: None
    B.pronta = lambda Z, p=None: tavola_chiusa(pulizia)
    try:
        return C.prepara()
    finally:
        B.tavola, B.pronta = vecchia, vecchia_pronta


def parita():
    prepara_file()
    assert vault.aperta(350)
    out = {}
    veri = (C.AZIONE, C.FINRA, C.FINRA_MAX)
    C.contanti_giornalieri = CONTANTI_FERMI
    # A: originale con commissione (serie salvata dalla prova 194: 0,0043 $, senza FINRA, 0,01% in più, contanti fermi)
    z = pd.read_csv(QUI.parent / "prova_194" / "risultati" / "serie.csv.gz", header=0, names=["periodo", "versione", "data", "r"], dtype={"versione": str})
    z = z[(z.periodo == "chiuso") & (z.versione == "176")]
    salvata = pd.Series(z.r.to_numpy(float), index=pd.to_datetime(z.data))
    base = (C.K, C.FETTA, B.K, B.FETTA)                  # la 194 usa 30.000 $ e fette da 600 $: solo per questa parità
    C.K, C.FETTA, B.K, B.FETTA = 3e4, 600.0, 3e4, 600.0
    f, d = prepara()
    C.FINRA = C.FINRA_MAX = 0.0
    x, _ = C.conto(d, np.ones(len(d["cal"])), 1e-4)
    out["A"] = confronta(x, salvata)
    C.K, C.FETTA, B.K, B.FETTA = base
    # B: originale senza commissione (prova 176, conto_finale: pulizia «prudente»), senza e con 0,01%
    s = pd.read_csv(QUI.parent / "prova_176" / "risultati" / "serie_conto_finale.csv.gz")
    s.columns = ["periodo", "riga", "data", "r"]
    C.AZIONE = 0.0
    f, d = prepara("prudente")
    for nome, extra in (("B0", 0.0), ("B1", 1e-4)):
        y = s[(s.periodo == "chiuso") & (s.riga == f"10 mila $, leva 1, +{1e4 * extra:g} pb per lato")]
        x, _ = C.conto(d, np.ones(len(d["cal"])), extra)
        salvata_b = pd.Series(y.r.to_numpy(float), index=pd.to_datetime(y.data))
        out[nome] = confronta(x, salvata_b[salvata_b.index < ULTIMO])          # l'11/12/2026 non ha l'apertura dopo: si toglie
        out[nome]["giorno_tolto"] = {str(g.date()): float(v) for g, v in salvata_b[salvata_b.index >= ULTIMO].items()}
    C.AZIONE, C.FINRA, C.FINRA_MAX = veri
    (QUI / "parita_apertura.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print("parita'", k, v)


def confronta(x, salvata):
    stessi = x.index.equals(salvata.index)
    scarto = float(np.abs(x - salvata.reindex(x.index)).max())
    return {"giorni": len(x), "giorni_salvati": len(salvata), "stessi_giorni": bool(stessi), "differenza_massima": scarto, "passa": bool(stessi and scarto <= 1e-8)}


def apri():
    assert vault.aperta(350)
    assert all(v["passa"] for v in json.loads((QUI / "parita_apertura.json").read_text()).values()), "parita' non passate"
    assert not (QUI / "apertura.csv.gz").exists(), "il periodo chiuso si apre una volta sola"
    prepara_file()
    C.contanti_giornalieri = contanti_veri
    f, d = prepara()
    cal = d["cal"]
    c = pd.Series(d["c"], index=cal)
    m, data = C.somme(cal)
    assert (data < cal).all()
    y = pd.read_csv(DATI / "chiuso_yahoo_SPY.csv", parse_dates=["Date"]).set_index("Date").AdjClose
    y = y[y.index <= ULTIMO]
    spy = (y.shift(-1) / y - 1).reindex(cal)
    assert spy.notna().all()
    mm = {"V0": m["V0"], "originale": np.ones(len(cal)), "V0_fissa": np.full(len(cal), m["V0"].mean())}
    X, D = {}, {}
    for k, a in mm.items():
        X[k], D[k] = C.conto(d, a)
        X[f"{k}|+0,01%"] = C.conto(d, a, 1e-4)[0]
    X["SPY"] = spy
    C.contanti_giornalieri = CONTANTI_FERMI
    _, df = prepara()
    for k, a in mm.items():
        X[f"{k}|contanti fermi a fine 2024"] = C.conto(df, a)[0]
    pd.DataFrame({**X, "contanti": c, "m_V0": m["V0"], "vix_data": data}).to_csv(QUI / "apertura.csv.gz")

    T = {}
    for k, x in X.items():
        anni, oltre = B.composti(x), B.composti(x - c)
        T[k] = {"annuo": 100 * B.annuo(x), "discesa": 100 * B.discesa(x), "totale": 100 * float((1 + x).prod() - 1), "mesi_su_100": B.mesi(x)[0], "mesi": B.mesi(x)[1],
                "sharpe_oltre_contanti": E.sharpe(x - c), "notte_peggiore": 100 * float(x.min()),
                **{str(a): 100 * v for a, v in anni.items()}, **{f"oltre_{a}": 100 * v for a, v in oltre.items()}}
    a = D["V0"]
    dettagli = {"m_per_anno": {int(k): float(v) for k, v in a.m.groupby(a.index.year).mean().items()}, "m_medio": float(a.m.mean()), "notti_sopra_1": float((a.m > 1).mean()),
                "lordo_massimo": float(a.lordo.max()), "notti_tagliate": int(a.tagliata.sum()), "comprato_massimo": float(a.comprato.max()),
                "commissioni_dollari_anno": float(a.com.mean() * 252), "interessi_dollari_anno": float(a.interessi.mean() * 252),
                "notti": len(cal), "prima": str(cal[0].date()), "ultima": str(cal[-1].date()),
                "posizioni_senza_rendimento": int(np.isnan(f.y.to_numpy()).sum())}
    mesi = pd.DataFrame({k: (1 + X[k]).groupby(X[k].index.to_period("M")).prod() - 1 for k in ("V0", "originale", "V0_fissa", "SPY")}) * 100
    v, s = X["V0"], X["SPY"]
    anni = B.composti(v)
    cond = {"piu_dello_SPY": {"passa": bool(B.annuo(v) > B.annuo(s)), "V0": B.annuo(v), "SPY": B.annuo(s)},
            "discesa_non_peggiore": {"passa": bool(B.discesa(v) >= B.discesa(s)), "V0": B.discesa(v), "SPY": B.discesa(s)},
            "2025_in_guadagno": {"passa": bool(anni[2025] > 0), "V0": anni[2025]},
            "2026_in_guadagno": {"passa": bool(anni[2026] > 0), "V0": anni[2026]}}
    (QUI / "apertura.json").write_text(json.dumps({"tabella": T, "dettagli": dettagli, "mesi": {str(k): r for k, r in mesi.round(2).to_dict("index").items()}, "condizioni": cond}, indent=1))
    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    R = []
    for k, x in X.items():
        if k == "SPY":
            continue
        nome, _, lettura = k.partition("|")
        par = {"versione": nome, "periodo": "2025-2026", "lettura": lettura or "base", "conto": C.K, "asta_per_azione": C.AZIONE, "finra": C.FINRA, "prestito": C.Q.PRESTITO, "debito": C.DEBITO}
        R.append(dict(ora_utc=ora, prova=350, variante=nome, parametri=json.dumps(par), impronta=hashlib.sha256(json.dumps(par, sort_keys=True).encode()).hexdigest()[:12],
                      scala="notte (chiusura-apertura)", commit="non letto", seme="nessuno", giorni=len(x), annuo_composto=round(B.annuo(x), 4), discesa=round(B.discesa(x), 4),
                      sharpe_oltre_contanti=round(E.sharpe(x - c), 3), esito="apertura, decide" if k == "V0" else "apertura, accanto"))
    pd.DataFrame(R).to_csv(QUI / "varianti.csv", mode="a", header=False, index=False)
    for k, q in cond.items():
        print(k, q)


if __name__ == "__main__":
    {"parita": parita, "apri": apri}[sys.argv[1]]()
