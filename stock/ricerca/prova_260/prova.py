"""Prova 260: conto, tre versioni, esame, rimescolato. Regole in REGOLE.md, letture in AMBIGUITA.md. Solo dati fino al 31/12/2024."""
import csv
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[2]))
sys.path.insert(0, str(QUI))
from segnale import carica, segnale                                    # noqa: E402
from stock.ricerca.contanti import contanti_giornalieri                # noqa: E402
from stock.ricerca.giudizio import giudizio                            # noqa: E402
from stock.ricerca.prova_001 import esame as E                         # noqa: E402
from stock.ricerca.vault import controlla_serie                        # noqa: E402

CAPITALE, SEME, GIRI = 10_000.0, 260, 1000
VERSIONI = {"V1": (0.5, 1.5), "V2": (0.0, 1.0), "V3": (0.0, 1.5)}       # (peso con notti alte, peso altrimenti)
TASSA_SEC, FINRA, FINRA_MAX, REGISTRO_SCAMBI, ASTA = 20.60e-6, 0.000166, 8.30, 0.000003, 0.0043
DEBITO, MARGINE = 0.0675, 0.30
RIS = QUI / "risultati"


def spese(q, prezzo):
    """q = azioni comprate (positive) o vendute (negative) in asta."""
    c = abs(q) * (ASTA + REGISTRO_SCAMBI)
    if q < 0:
        c += TASSA_SEC * (-q) * prezzo + min(FINRA * (-q), FINRA_MAX)
    return c


class Mercato:
    def __init__(self, d, da, a, c):
        i0, i1 = d.index.searchsorted(pd.Timestamp(da)), d.index.searchsorted(pd.Timestamp(a), side="right")
        v = d.iloc[i0:i1]
        self.indice = v.index
        self.O, self.C, self.L, self.D = (v[k].to_numpy(float) for k in ("Open", "Close", "Low", "dividendo"))
        self.c = c.reindex(v.index).to_numpy(float)
        self.q = [str(x) for x in v.index.to_period("Q")]
        self.notti = np.r_[0, np.diff(v.index.values).astype("timedelta64[D]").astype(int)]
        spy = (d["Adj Close"] / d["Adj Close"].shift(1) - 1).reindex(v.index)
        spy.iloc[0] = v["Close"].iloc[0] / v["Open"].iloc[0] - 1            # stessa asta della strategia
        self.spy = spy


def conto(m, pesi, stati, prosegue_da=None):
    """pesi = (notti alte, altrimenti); stati = {trimestre: notti alte}. prosegue_da = (peso, chiusura): conto già in posizione."""
    cassa, azioni, peso, prima = CAPITALE, 0, None, CAPITALE
    if prosegue_da:
        peso, chiusura = prosegue_da
        azioni = int(peso * CAPITALE // chiusura)
        cassa = CAPITALE - azioni * chiusura
    valori = np.empty(len(m.O))
    s = {"operazioni": 0, "spese_aste": 0.0, "interessi_debito": 0.0, "interessi_contanti": 0.0, "dividendi": 0.0,
         "chiusure_forzate": 0, "margine_minimo_chiusura": 1.0, "margine_minimo_basso": 1.0, "leva_massima": 0.0, "eseguiti": []}
    for i in range(len(m.O)):
        if cassa < 0:
            interesse = -cassa * DEBITO * m.notti[i] / 360.0
            cassa -= interesse; s["interessi_debito"] += interesse
        cassa += azioni * m.D[i]; s["dividendi"] += azioni * m.D[i]
        nuovo = pesi[0] if stati[m.q[i]] else pesi[1]
        if nuovo != peso and (i == 0 or m.q[i] != m.q[i - 1]):
            O = m.O[i]
            q = int(nuovo * (cassa + azioni * O) // O) - azioni
            if q:
                costo = spese(q, O)
                cassa -= q * O + costo; azioni += q
                s["operazioni"] += 1; s["spese_aste"] += costo
                s["eseguiti"].append((str(m.indice[i].date()), q, O, round(costo, 4)))
            peso = nuovo
        if cassa > 0:
            g = cassa * m.c[i]; cassa += g; s["interessi_contanti"] += g
        valore = cassa + azioni * m.C[i]
        if azioni:
            r = valore / (azioni * m.C[i])
            s["margine_minimo_chiusura"] = min(s["margine_minimo_chiusura"], r)
            s["margine_minimo_basso"] = min(s["margine_minimo_basso"], (cassa + azioni * m.L[i]) / (azioni * m.L[i]))
            s["leva_massima"] = max(s["leva_massima"], 1 / r)
            if r < MARGINE:
                costo = spese(-azioni, m.C[i])
                cassa += azioni * m.C[i] - costo; azioni = 0
                s["operazioni"] += 1; s["spese_aste"] += costo; s["chiusure_forzate"] += 1
                valore = cassa
        valori[i] = valore
    rend = pd.Series(valori / np.r_[prima, valori[:-1]] - 1, index=m.indice)
    s["valore_finale"] = float(valori[-1])
    return rend, s


def semplici(x):
    eq = np.r_[1.0, np.cumprod(1 + x.to_numpy(float))]
    return {"totale": float(eq[-1] - 1), "annuo": float(eq[-1] ** (252 / len(x)) - 1),
            "discesa": float((eq / np.maximum.accumulate(eq) - 1).min())}


def criterio(a, b):
    return bool(a["totale"] > b["totale"] and a["discesa"] >= b["discesa"])


def mai_sopra(ris, giorni, sr_spy=None):
    iv, mm = ris["in_vigore"], ris["misure"]
    n = min(iv["giorni_efficaci"], giorni)
    out = {"giorni_efficaci": n, "t": mm["sharpe"] * math.sqrt(n / 252), "probabilita": E.prob_non_fortuna(mm["sharpe"], n, mm["asimmetria"], mm["curtosi"])}
    if sr_spy is not None:
        out["probabilita_battere_spy"] = E.prob_non_fortuna(mm["sharpe"], n, mm["asimmetria"], mm["curtosi"], soglia_annua=sr_spy)
    return out


def composti(x, c):
    return {int(a): float((1 + g).prod() - (1 + c.reindex(g.index)).prod()) for a, g in x.groupby(x.index.year)}


def registra(variante, parametri, giorni, operazioni, misure, esito, note):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    p = json.dumps(parametri, sort_keys=True)
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta", "scala", "commit", "seme", "giorni", "operazioni", "misure", "esito", "note"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 260, variante, p, hashlib.sha256(p.encode()).hexdigest()[:12],
                    "trimestre, conto giorno per giorno", "non letto", SEME, giorni, operazioni, json.dumps(misure), esito, note])


def main():
    RIS.mkdir(exist_ok=True)
    d = carica()
    t = segnale(d)
    stati = {r.vale_dal_trimestre: bool(r.notti_alte) for r in t.itertuples()}
    indice = d.loc["2016-01-01":"2024-12-31"].index
    c = contanti_giornalieri(indice)
    assert np.allclose(c.to_numpy(), d.loc[indice, "contanti"].to_numpy())
    m = Mercato(d, "2016-01-01", "2024-12-31", c)
    controlla_serie(m.spy)
    spy, sem_spy = m.spy, semplici(m.spy)

    serie, info = {}, {}
    for k, pesi in VERSIONI.items():
        serie[k], info[k] = conto(m, pesi, stati)
    nomi = list(VERSIONI)
    sh = [E.sharpe(serie[k] - c) for k in nomi]
    diff = {k: serie[k] - spy for k in nomi}
    sh_diff = [E.sharpe(diff[k]) for k in nomi]

    out = {"spy": {**sem_spy, "sharpe": E.sharpe(spy - c), "per_anno_composto": {int(a): float((1 + g).prod() - 1) for a, g in spy.groupby(spy.index.year)}},
           "versioni": {}}
    pd.DataFrame({**serie, "SPY": spy, "contanti": c}).to_csv(RIS / "serie_giornaliere.csv")
    for k in nomi:
        x = serie[k]
        controlla_serie(x)
        ris = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
        g = giudizio(ris)
        rd = E.esame(diff[k], sharpe_versioni=sh_diff, n_versioni=3)
        comp = composti(x, c)
        sem = semplici(x)
        s = info[k]
        anni = len(x) / 252
        v = {**sem, "sharpe": ris["misure"]["sharpe"], "valore_finale": s["valore_finale"], "giorni": len(x), "operazioni": s["operazioni"],
             "costo_annuo_medio_su_capitale_medio": float((s["spese_aste"] + s["interessi_debito"]) / anni / (CAPITALE * np.cumprod(1 + x)).mean()),
             "conto": s, "criterio_1": criterio(sem, sem_spy),
             "probabilita_battere_spy": ris["confronto_spy"]["probabilita_di_battere_lo_spy"],
             "probabilita_differenza_scontata": rd["esame"]["sconto"]["probabilita"],
             "t_robusto": ris["in_vigore"]["t_robusto"], "probabilita": ris["in_vigore"]["probabilita"],
             "probabilita_scontata": ris["esame"]["sconto"]["probabilita"], "giorni_efficaci": ris["in_vigore"]["giorni_efficaci"],
             "controllo_65": ris["controllo_65_ritardi"], "esame": g["scritta"], "anni_in_perdita": g["anni_in_perdita"],
             "anni_composti_oltre_interessi": comp, "anni_in_perdita_composti": [a for a, q in comp.items() if not q > 0],
             "per_anno_somma_oltre_interessi": ris["per_anno"],
             "per_anno_conto": {int(a): float((1 + gr).prod() - 1) for a, gr in x.groupby(x.index.year)},
             "capati": mai_sopra(ris, len(x), ris["confronto_spy"]["misure"]["sharpe"]),
             "differenza": {"sharpe": rd["misure"]["sharpe"], "t_robusto": rd["in_vigore"]["t_robusto"], "giorni_efficaci": rd["in_vigore"]["giorni_efficaci"]}}
        out["versioni"][k] = v
        registra(k, {"peso_notti_alte": VERSIONI[k][0], "peso_altrimenti": VERSIONI[k][1], "finestra": 252, "isteresi_punti": 0.1, "da": "2016", "a": "2024"},
                 len(x), s["operazioni"], {q: v[q] for q in ("totale", "annuo", "discesa", "sharpe", "t_robusto", "probabilita_scontata",
                                                             "probabilita_battere_spy", "probabilita_differenza_scontata")},
                 g["scritta"], "fissata" if k == "V1" else "riportata")

    # conto che prosegue dalla chiusura del 31/12/2015 (solo informazione)
    prima = d.loc[:"2015-12-31"]
    peso_prima = VERSIONI["V1"][0] if stati["2015Q4"] else VERSIONI["V1"][1]
    xp, _ = conto(m, VERSIONI["V1"], stati, prosegue_da=(peso_prima, float(prima["Close"].iloc[-1])))
    spy_p = (d["Adj Close"] / d["Adj Close"].shift(1) - 1).reindex(indice)
    out["informazione_conto_che_prosegue"] = {"V1": semplici(xp), "spy": semplici(spy_p)}

    # rimescolato (V1)
    seq = t[t.vale_dal_trimestre <= "2024Q4"]
    trim, valori = list(seq.vale_dal_trimestre), seq.notti_alte.to_numpy(bool)
    n = len(valori)
    blocchi = [np.arange(i, min(i + 4, n)) for i in range(0, n, 4)]
    rng = np.random.default_rng(SEME)
    memoria = {}

    def prova_sequenza(perm):
        st = dict(zip(trim, perm))
        chiave = tuple(bool(st[q]) for q in sorted({*m.q}))
        if chiave not in memoria:
            y, _ = conto(m, VERSIONI["V1"], st)
            sem = semplici(y)
            memoria[chiave] = (criterio(sem, sem_spy), sem["totale"] > sem_spy["totale"], sem["discesa"] >= sem_spy["discesa"], sem["totale"])
        return memoria[chiave]

    out["rimescolato"] = {"trimestri": n}
    for nome, fabbrica in (("scorrimento", lambda: np.roll(valori, int(rng.integers(1, n)))),
                           ("blocchi_di_4", lambda: valori[np.concatenate([blocchi[j] for j in rng.permutation(len(blocchi))])])):
        esiti = [prova_sequenza(fabbrica()) for _ in range(GIRI)]
        vero = out["versioni"]["V1"]["totale"]
        out["rimescolato"][nome] = {"giri": GIRI, "passa_criterio_1": sum(e[0] for e in esiti), "solo_rendimento": sum(e[1] for e in esiti),
                                    "solo_discesa": sum(e[2] for e in esiti), "rendono_almeno_quanto_V1": sum(e[3] >= vero for e in esiti)}

    # 1994-2015, solo informazione
    primo = t.vale_dal_trimestre.iloc[0]
    inizio = d.index[d.index.to_period("Q") == pd.Period(primo, "Q")][0]
    mv = Mercato(d, inizio, "2015-12-31", d["contanti"])
    sv = semplici(mv.spy)
    out["informazione_1994_2015"] = {"da": str(inizio.date()), "spy": {**sv, "sharpe": E.sharpe(mv.spy - d["contanti"].reindex(mv.indice))}}
    for k, pesi in VERSIONI.items():
        y, s = conto(mv, pesi, stati)
        out["informazione_1994_2015"][k] = {**semplici(y), "sharpe": E.sharpe(y - d["contanti"].reindex(mv.indice)), "operazioni": s["operazioni"],
                                            "criterio_1": criterio(semplici(y), sv), "margine_minimo_chiusura": s["margine_minimo_chiusura"],
                                            "chiusure_forzate": s["chiusure_forzate"]}

    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    s = out["spy"]
    print(f"SPY tot {s['totale']:.3f} annuo {s['annuo']:.4f} discesa {s['discesa']:.4f} sharpe {s['sharpe']:.3f}")
    for k, v in out["versioni"].items():
        print(f"{k} tot {v['totale']:.3f} annuo {v['annuo']:.4f} dd {v['discesa']:.4f} sh {v['sharpe']:.3f} t {v['t_robusto']:.2f} p {v['probabilita']:.3f} pSc {v['probabilita_scontata']:.3f} "
              f"pSPY {v['probabilita_battere_spy']:.3f} pDiff {v['probabilita_differenza_scontata']:.3f} neff {v['giorni_efficaci']}/{v['giorni']} op {v['operazioni']} fin {v['valore_finale']:.0f}")
        ca = v["capati"]
        print(f"   {v['esame']} | composti {v['anni_in_perdita_composti']} | capati t {ca['t']:.2f} p {ca['probabilita']:.3f} pSPY {ca['probabilita_battere_spy']:.3f}")
    print("rimescolato", {k: v for k, v in out["rimescolato"].items() if k != "trimestri"} and
          {k: (v["passa_criterio_1"], v["solo_rendimento"], v["solo_discesa"]) for k, v in out["rimescolato"].items() if k != "trimestri"})
    print("prosegue", out["informazione_conto_che_prosegue"])


if __name__ == "__main__":
    try:
        main()
    except Exception as errore:
        registra("tutte", {}, 0, 0, {}, "errore", repr(errore)[:200])
        raise
