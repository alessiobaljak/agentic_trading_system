"""Prova 134: tendenza azione per azione (nuovo massimo, stop che sale). Regole in REGOLE.md, letture in AMBIGUITA.md.
Uso dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_134.prova
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import giornalieri_yahoo
from stock.ricerca.prova_001 import esame as es

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
INIZIO = pd.Timestamp("2017-01-01")
N_POS, TETTO, MIN_STORIA, FIN = 40, 0.05, 252, 42
COSTO_ALTO, COSTO_BASSO, SEC = 0.0005, 0.0002, 20.6e-6
DEBITO = 0.0675
SEME, N_CASO = 134, 200
VARIANTI = {  # k, somma massima, finestra del massimo (0 = dal 2016), SPY: None / "resto" / "intero", moltiplicatore dei pesi
    "V1": (10, 1.0, 0, None, 1.0), "V2": (10, 1.5, 0, None, 1.0), "V3": (5, 1.0, 0, None, 1.0),
    "V4": (10, 1.0, 252, None, 1.0), "V5": (10, 1.0, 0, "resto", 1.0), "V6": (10, 1.0, 0, "intero", 0.5)}


class Mercato:
    """Matrici giorni x titoli (un titolo = un tratto continuo di barre)."""

    def __init__(self, cartella="dati"):
        d = pd.read_pickle(QUI / cartella / "pulito.pkl")
        b, self.cal = d["barre"], d["cal"]
        T = len(self.cal)
        seg_unici, col = np.unique(b["seg"].to_numpy(), return_inverse=True)
        N = len(seg_unici)
        p = b["p"].to_numpy()
        self.T, self.N = T, N
        self.info = d
        primo = b.groupby("seg", sort=True).agg(simbolo=("simbolo", "first"), ent=("ent", "first"), p0=("p", "min"), p1=("p", "max"))
        self.simbolo, self.ent = primo["simbolo"].to_numpy(), primo["ent"].to_numpy()
        self.p1 = primo["p1"].to_numpy()

        def mat(v, vuoto=np.nan, tipo=float):
            m = np.full((T, N), vuoto, dtype=tipo)
            m[p, col] = v
            return m

        self.O, self.C = mat(b["o_a"].to_numpy()), mat(b["c_a"].to_numpy())
        c_raw = mat(b["c_r"].to_numpy(), np.nan, np.float32)
        dol = mat(b["dollari"].to_numpy(), 0.0, np.float64)

        # indicatori sulle barre del titolo (non sul calendario)
        g = b.groupby("seg", sort=False)
        cprev = g["c_a"].shift()
        tr = np.maximum(b["h_a"] - b["l_a"], np.maximum((b["h_a"] - cprev).abs(), (b["l_a"] - cprev).abs()))
        tr = tr.where(cprev.notna(), b["h_a"] - b["l_a"])
        rese = b["c_a"] / cprev - 1
        rol = lambda s: s.groupby(b["seg"], sort=False).rolling(FIN, min_periods=FIN)
        self.ATR = mat(rol(tr).mean().droplevel(0).reindex(b.index).to_numpy())
        self.VOL = mat(rol(rese).std().droplevel(0).reindex(b.index).to_numpy())
        storia = g.cumcount()
        max_prima = g["c_a"].cummax().groupby(b["seg"], sort=False).shift()
        max_252 = (g["c_a"].rolling(MIN_STORIA - 1, min_periods=MIN_STORIA - 1).max().droplevel(0).reindex(b.index)
                   .groupby(b["seg"], sort=False).shift())
        ok = storia >= MIN_STORIA
        self.NUOVO = {0: mat((ok & (b["c_a"] >= max_prima)).to_numpy(), False, bool),
                      252: mat((ok & (b["c_a"] >= max_252)).to_numpy(), False, bool)}
        self.STORIA_OK = mat(ok.to_numpy(), False, bool)

        # controvalore medio a 42 giorni di calendario (giorni senza scambi = 0)
        cs = np.vstack([np.zeros((1, N)), np.cumsum(dol, axis=0)])
        self.DOL42 = np.empty((T, N))
        for t in range(T):
            self.DOL42[t] = (cs[t + 1] - cs[max(0, t - FIN + 1)]) / FIN

        # universo del mese
        mese = self.cal.to_period("M")
        self.UNI = np.zeros((T, N), bool)
        self.TOP100 = np.zeros((T, N), bool)
        for m in mese.unique():
            gg = np.flatnonzero(mese == m)
            fine_prima = gg[0] - 1
            if fine_prima < FIN - 1:
                continue
            v = self.DOL42[fine_prima]
            amm = np.flatnonzero((c_raw[fine_prima] >= 10) & (v >= 20e6))
            amm = amm[np.argsort(-v[amm], kind="stable")][:1000]
            self.UNI[np.ix_(gg, amm)] = True
            self.TOP100[np.ix_(gg, amm[:100])] = True

        # valore per la valutazione: ultima chiusura nota
        self.Cf = pd.DataFrame(self.C).ffill().to_numpy()
        # «ultimo mese fermo» alla fine del tratto (per il caso -30%)
        self.fermo = np.zeros(N, bool)
        for n in range(N):
            x = self.C[:self.p1[n] + 1, n]
            x = x[~np.isnan(x)][-21:]
            self.fermo[n] = x.max() / x.min() - 1 <= 0.05

        spy = giornalieri_yahoo(["SPY"])["SPY"] if cartella == "dati" else pd.read_csv(QUI / cartella / "yahoo_SPY.csv", index_col=0, parse_dates=True)
        if "AdjOpen" not in spy:
            spy["AdjOpen"] = spy["Open"] * spy["AdjClose"] / spy["Close"]
        spy = spy.reindex(self.cal)
        assert spy["AdjClose"].notna().all()
        self.SO, self.SC = spy["AdjOpen"].to_numpy(float), spy["AdjClose"].to_numpy(float)
        if cartella == "dati":
            self.rf = contanti_giornalieri(self.cal).to_numpy()
        else:
            from stock.ricerca.chiuso_g1 import contanti
            self.rf = contanti(self.cal).to_numpy()


def pesi(vol: np.ndarray, lmax: float) -> np.ndarray:
    """Proporzionali a 1/volatilita', ciascuno al massimo TETTO, somma = min(lmax, TETTO x n)."""
    n = len(vol)
    if n == 0:
        return np.zeros(0)
    inv = 1.0 / np.maximum(vol, 1e-4)
    totale = min(lmax, TETTO * n)
    w = np.zeros(n)
    libero = np.ones(n, bool)
    resto = totale
    while libero.any():
        q = resto * inv[libero] / inv[libero].sum()
        sopra = q > TETTO + 1e-12
        idx = np.flatnonzero(libero)
        if not sopra.any():
            w[idx] = q
            break
        w[idx[sopra]] = TETTO
        resto -= TETTO * sopra.sum()
        libero[idx[sopra]] = False
    return w


def simula(M: Mercato, v: str, t0: int, t1: int, caso=None, ingressi_v1=None, meno30=False, costo_molt=1.0, dettaglio=False):
    k, lmax, finestra, spy_modo, molt = VARIANTI[v]
    nuovo = M.NUOVO[finestra]
    cassa = 1.0
    azioni: dict[int, float] = {}
    stop: dict[int, float] = {}
    vende: set[int] = set()
    bersaglio: dict[int, float] | None = None   # titolo -> peso, da eseguire all'apertura
    spy_az, spy_peso = 0.0, None
    E_prima = 1.0
    R = np.zeros(t1 - t0 + 1)
    conta = {"ingressi": 0, "uscite_stop": 0, "uscite_sparito": 0, "sparito_meno30": 0, "costi": 0.0, "debito": 0.0, "scambi": 0.0,
             "giorni": 0, "n_pos": 0.0, "esposizione": 0.0, "max_lordo": 0.0, "min_margine": 9.0, "segnali": 0, "scartati": 0}
    n_ingressi = np.zeros(M.T, int)
    ops, aperte = [], {}

    def scambia(n, delta_valore, t, prezzo):
        nonlocal cassa
        tasso = (COSTO_BASSO if (n < 0 or M.TOP100[t, n]) else COSTO_ALTO) * costo_molt
        costo = abs(delta_valore) * tasso + (-delta_valore * SEC if delta_valore < 0 else 0.0)
        cassa -= delta_valore + costo
        conta["costi"] += costo / E_prima
        conta["scambi"] += abs(delta_valore) / E_prima

    def chiudi(n, t, prezzo, motivo):
        val = azioni.pop(n) * prezzo
        scambia(n, -val, t, prezzo)
        stop.pop(n, None)
        vende.discard(n)
        conta["uscite_" + motivo] += 1
        if dettaglio:
            ing, pz = aperte.pop(n)
            ops.append((n, ing, t, pz, prezzo, motivo))

    for t in range(t0, t1 + 1):
        # interessi della notte
        giorni = (M.cal[t] - M.cal[t - 1]).days
        if cassa > 0:
            cassa *= 1 + M.rf[t]
        elif cassa < 0:
            x = -cassa * DEBITO * giorni / 360
            cassa -= x
            conta["debito"] += x / E_prima
        # apertura: ordini decisi ieri sera
        if bersaglio is not None:
            O = M.O[t]
            E = cassa + spy_az * M.SO[t] + sum(q * (O[n] if not math.isnan(O[n]) else M.Cf[t - 1, n]) for n, q in azioni.items())
            for n in [n for n in vende if not math.isnan(O[n])]:
                chiudi(n, t, O[n], "stop")
            for n, w in bersaglio.items():
                if math.isnan(O[n]) or n in vende:
                    continue
                if n not in azioni:
                    azioni[n] = 0.0
                    conta["ingressi"] += 1
                    n_ingressi[t - 1] += 1
                    if dettaglio:
                        aperte[n] = (t, O[n])
                else:
                    pass
                delta = w * E - azioni[n] * O[n]
                if delta:
                    scambia(n, delta, t, O[n])
                    azioni[n] += delta / O[n]
            for n in [n for n in stop if n not in azioni]:
                stop.pop(n)                       # acquisto annullato (nessuna barra)
            if spy_peso is not None:
                delta = spy_peso * E - spy_az * M.SO[t]
                if delta:
                    scambia(-1, delta, t, M.SO[t])
                    spy_az += delta / M.SO[t]
        # titoli spariti: ultima chiusura
        for n in [n for n in azioni if M.p1[n] == t and t < M.T - 1]:
            prezzo = M.C[t, n]
            if meno30 and not M.fermo[n]:
                prezzo *= 0.7
                conta["sparito_meno30"] += 1
            chiudi(n, t, prezzo, "sparito")
        # chiusura
        Cf = M.Cf[t]
        lordo = sum(q * Cf[n] for n, q in azioni.items()) + spy_az * M.SC[t]
        E = cassa + lordo
        R[t - t0] = E / E_prima - 1
        E_prima = E
        conta["giorni"] += 1
        conta["n_pos"] += len(azioni)
        conta["esposizione"] += lordo / E
        conta["max_lordo"] = max(conta["max_lordo"], lordo / E)
        if lordo > 0:
            conta["min_margine"] = min(conta["min_margine"], E / lordo)
        assert E > 0

        # segnali della sera: stop
        C = M.C[t]
        for n in azioni:
            if math.isnan(C[n]) or math.isnan(M.ATR[t, n]):
                continue
            stop[n] = max(stop.get(n, -1e18), C[n] - k * M.ATR[t, n])
            if C[n] < stop[n]:
                vende.add(n)
        tenuti = [n for n in azioni if n not in vende]
        posti = N_POS - len(tenuti)
        base = M.UNI[t] & M.STORIA_OK[t]
        if caso is None:
            cand = np.flatnonzero(M.UNI[t] & nuovo[t])
        else:
            cand = np.flatnonzero(base)
        if len(cand):
            gia = np.fromiter((c not in azioni for c in cand), bool, len(cand))
            cand = cand[gia & ~np.isnan(M.ATR[t, cand]) & ~np.isnan(M.VOL[t, cand])]
        if caso is None:
            conta["segnali"] += len(cand)
            scelti = cand[np.argsort(-M.DOL42[t, cand], kind="stable")][:max(posti, 0)]
            conta["scartati"] += len(cand) - len(scelti)
        else:
            q = min(int(ingressi_v1[t]), max(posti, 0), len(cand))
            scelti = caso.choice(cand, q, replace=False) if q else np.zeros(0, int)
        tutti = tenuti + [int(x) for x in scelti]
        for n in scelti:
            stop[int(n)] = C[n] - k * M.ATR[t, n]
        vol = np.array([M.VOL[t, n] if not math.isnan(M.VOL[t, n]) else _ultima(M.VOL, t, n) for n in tutti])
        w = pesi(vol, lmax) * molt
        bersaglio = dict(zip(tutti, w))
        if spy_modo == "resto":
            spy_peso = max(0.0, 1.0 - w.sum())
        elif spy_modo == "intero":
            spy_peso = 1.0
    conta["n_pos"] /= conta["giorni"]
    conta["esposizione"] /= conta["giorni"]
    anni = conta["giorni"] / 252
    for c in ("costi", "debito", "scambi"):
        conta[c + "_anno"] = conta.pop(c) / anni
    return pd.Series(R, index=M.cal[t0:t1 + 1]), conta, n_ingressi, ops


def _ultima(VOL, t, n):
    x = VOL[:t + 1, n]
    x = x[~np.isnan(x)]
    return float(x[-1]) if len(x) else 0.02


# ------------------------------------------------------------------ misure
def misure_conto(x: pd.Series) -> tuple[float, float]:
    eq = np.cumprod(1 + x.to_numpy())
    cima = np.maximum.accumulate(np.maximum(eq, 1.0))
    return float(eq[-1] ** (252 / len(x)) - 1), float((eq / cima - 1).min())


def valuta(x: pd.Series, spy: pd.Series, rf: pd.Series) -> dict:
    e = es.esame(x, confronto=spy, contanti=rf)
    ann, dd = misure_conto(x)
    ann_s, dd_s = misure_conto(spy)
    iv = e["in_vigore"]
    anni = {a: float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)}
    ex, es_ = x - rf, spy - rf
    return {"giorni": len(x), "annuo_conto": ann, "discesa": dd, "annuo_spy": ann_s, "discesa_spy": dd_s,
            "sharpe_oltre_contanti": e["misure"]["sharpe"], "sharpe_spy": e["confronto_spy"]["misure"]["sharpe"],
            "t_robusto": iv["t_robusto"], "prob_non_fortuna": iv["probabilita"],
            "prob_batte_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "anni_non_positivi": ",".join(map(str, e["esame"]["anni_non_positivi"])),
            "criterio_proprietario": bool(ann > ann_s and dd >= dd_s), "esame": bool(e["esame"]["passa_esame_e_confronto"]),
            "beta": float(np.cov(x, spy)[0, 1] / spy.var(ddof=1)), "corr_spy": float(x.corr(spy)),
            "a2018": anni.get(2018), "a2020": anni.get(2020), "a2022": anni.get(2022),
            "spy_sotto_2_media": float(x[spy < -0.02].mean()), "giorni_spy_sotto_2": int((spy < -0.02).sum()),
            "spy_media_in_quei_giorni": float(spy[spy < -0.02].mean()),
            "per_anno": anni, "per_anno_esame": e["per_anno"]}


def registra(variante, parametri, m, conta, note, esito="ok"):
    f = QUI / "varianti.csv"
    campi = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni",
             "operazioni", "costi_anno", "debito_anno", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti",
             "t_robusto", "anni_non_positivi", "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]
    pj = json.dumps(parametri, sort_keys=True, ensure_ascii=False)
    r = {c: m.get(c, "") for c in campi}
    r.update({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 134, "variante": variante, "parametri": pj,
              "impronta_parametri": hashlib.sha1(pj.encode()).hexdigest()[:10],
              "scala_di_tempo": "giorni di borsa; segnale alla chiusura, ordine all'apertura dopo; conto su 252 giorni",
              "commit": "non committato (regole committate dalla sessione principale)", "seme": SEME,
              "operazioni": conta.get("ingressi", ""), "costi_anno": conta.get("costi_anno", ""), "debito_anno": conta.get("debito_anno", ""),
              "esito": esito, "note": note})
    nuovo = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, campi)
        if nuovo:
            w.writeheader()
        w.writerow(r)


def parametri(v, **altro):
    k, lmax, finestra, spy, molt = VARIANTI[v]
    return {"v": v, "k": k, "somma_massima": lmax, "massimo": finestra or "dal 2016", "spy": spy, "peso": molt, **altro}


def main():
    M = Mercato()
    vault.controlla_serie(M.cal)
    t0 = int(np.searchsorted(M.cal, INIZIO))
    t1 = M.T - 1
    rf = pd.Series(M.rf, index=M.cal)[t0:t1 + 1]
    spy = pd.Series(M.SC, index=M.cal).pct_change()[t0:t1 + 1]
    RIS.mkdir(exist_ok=True)
    serie, riepilogo, ingressi_v1 = {}, {}, None
    for v in VARIANTI:
        try:
            x, c, ni, ops = simula(M, v, t0, t1, dettaglio=True)
        except Exception as err:
            registra(v, parametri(v), {}, {}, f"errore: {err!r}", "errore")
            raise
        m = valuta(x, spy, rf)
        serie[v], riepilogo[v] = x, {**m, **c}
        registra(v, parametri(v), m, c, "variante dichiarata")
        pd.DataFrame([(M.simbolo[n], str(M.cal[a].date()), str(M.cal[b].date()), pa, pb, mot, pb / pa - 1) for n, a, b, pa, pb, mot in ops],
                     columns=["simbolo", "ingresso", "uscita", "prezzo_ingresso", "prezzo_uscita", "motivo", "resa"]
                     ).to_csv(RIS / f"operazioni_{v}.csv", index=False)
        if v == "V1":
            ingressi_v1 = ni
        print(v, round(m["annuo_conto"], 4), round(m["discesa"], 4), flush=True)
    pd.DataFrame({**serie, "SPY": spy, "contanti": rf}).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")

    for v in VARIANTI:   # accanto: -30% sugli spariti non fermi
        x, c, _, _ = simula(M, v, t0, t1, meno30=True)
        m = valuta(x, spy, rf)
        riepilogo[v + " -30%"] = {**m, **c}
        registra(v + "-meno30", parametri(v, spariti="-30% se non fermo"), m, c, "caso accanto previsto dalle regole")

    righe = []
    seme = np.random.SeedSequence(SEME).spawn(N_CASO)
    for i in range(N_CASO):
        x, c, _, _ = simula(M, "V1", t0, t1, caso=np.random.default_rng(seme[i]), ingressi_v1=ingressi_v1)
        ann, dd = misure_conto(x)
        righe.append({"giro": i, "annuo_conto": ann, "discesa": dd, "sharpe_oltre_contanti": es.sharpe(x - rf),
                      "ingressi": c["ingressi"], "n_pos": c["n_pos"], "esposizione": c["esposizione"]})
    a = pd.DataFrame(righe)
    a.to_csv(RIS / "controllo_caso.csv", index=False)
    q = {k: {p: float(a[k].quantile(p / 100)) for p in (5, 50, 95)} for k in ("annuo_conto", "discesa", "sharpe_oltre_contanti", "ingressi")}
    pct = {k: float((a[k] < riepilogo["V1"][k]).mean()) for k in ("annuo_conto", "sharpe_oltre_contanti", "discesa")}
    registra("CASO-200", parametri("V1", ingressi="a caso", giri=N_CASO),
             {"giorni": t1 - t0 + 1, "annuo_conto": q["annuo_conto"][50], "discesa": q["discesa"][50],
              "sharpe_oltre_contanti": q["sharpe_oltre_contanti"][50]}, {"ingressi": q["ingressi"][50]},
             f"mediana di 200; percentile di V1: annuo {pct['annuo_conto']:.2f}, sharpe {pct['sharpe_oltre_contanti']:.2f}")
    (RIS / "riepilogo.json").write_text(json.dumps({"varianti": riepilogo, "caso": {"quantili": q, "percentile_V1": pct},
                                                    "conti_pulizia": M.info["conti"]}, indent=1, default=float))
    pd.DataFrame(riepilogo).T.drop(columns=["per_anno", "per_anno_esame"]).to_csv(RIS / "riepilogo.csv")
    print("caso", {k: round(v[50], 4) for k, v in q.items()}, pct)


if __name__ == "__main__":
    main()
