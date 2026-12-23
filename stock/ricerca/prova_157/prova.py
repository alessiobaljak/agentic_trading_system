"""Prova 157: entrate negli S&P 400 e 600 comprate fino al giorno dell'ingresso, sopra uno SPY intero. Regole: REGOLE.md; letture: AMBIGUITA.md.

    python3 -W ignore -m stock.ricerca.prova_157.prova --piano                 # solo conteggi (date), nessun rendimento
    python3 -W ignore -m stock.ricerca.prova_157.prova                         # 6 varianti e misure accanto, registrate in varianti.csv
    python3 -W ignore -m stock.ricerca.prova_157.prova --rimescola 0 250       # rimescolamenti da 0 a 249
    python3 -W ignore -m stock.ricerca.prova_157.prova --lettura               # unisce i rimescolamenti e scrive la lettura
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import traceback
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_157 import dati_prova as D

QUI = Path(__file__).resolve().parent
RIS, DATI = QUI / "risultati", QUI / "dati"
REGISTRO = QUI / "varianti.csv"
COMUNI = QUI.parent / "dati"
COMM, SEC, SCARTO_TIT, SCARTO_ETF, SCARTO_ALTO = 0.0005, 0.0000206, 0.0002, 0.0001, 0.0010
TASSO, PESO, CAPITALE, SEME, N_RIM = 0.0675, 0.10, 10_000.0, 157, 1000
ETF = {"400": "IJH", "600": "IJR"}
SCALA = "sedute di borsa; ordine all'apertura dopo l'annuncio, vendita alla chiusura prima dell'ingresso (1-14 sedute); conto giornaliero 2017-2024"
VAR = {
    "V1": {"classi": ["pura"], "coperta": True, "posti": 5, "entrata": "apertura", "sposta": 0},
    "V2": {"classi": ["pura"], "coperta": False, "posti": 10, "entrata": "apertura", "sposta": 0},
    "V3": {"classi": ["migrazione_basso"], "coperta": True, "posti": 5, "entrata": "apertura", "sposta": 0},
    "V4": {"classi": ["pura", "migrazione_basso", "migrazione_alto"], "coperta": True, "posti": 5, "entrata": "apertura", "sposta": 0},
    "V5": {"classi": ["pura"], "coperta": True, "posti": 5, "entrata": "chiusura", "sposta": 0},
    "V6": {"classi": ["pura"], "coperta": True, "posti": 5, "entrata": "apertura", "sposta": 20},
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni", "annuo_conto", "annuo_spy",
           "discesa_conto", "discesa_spy", "parte_aggiunta_annua", "aggiunta_2017_2020", "aggiunta_2021_2024", "sharpe_oltre_contanti", "t_robusto", "prob_non_fortuna",
           "prob_battere_spy", "netto_per_evento", "costi_annui", "interessi_annui", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
@lru_cache(maxsize=1)
def mercato() -> dict:
    cal = D.calendario()
    spy = vault.taglia(pd.read_csv(COMUNI / "SPY.csv", index_col=0, parse_dates=True)).sort_index().reindex(cal)
    m = {"cal": cal, "i0": int(cal.searchsorted(pd.Timestamp("2017-01-01"))),
         "SPY": {"O": (spy["Open"] * spy["Adj Close"] / spy["Close"]).to_numpy(float), "C": spy["Adj Close"].to_numpy(float)},
         "giorni_cal": np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]}
    assert cal.max() <= vault.FINE_SVILUPPO
    for s in ("IJH", "IJR"):
        d = {}
        for agg in ("all", "raw"):
            b = pd.read_csv(COMUNI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{agg}.csv.gz", index_col=0)
            b.index = pd.to_datetime(b.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
            vault.controlla_serie(b)
            d[agg] = b.reindex(cal)
        m[s] = serie(d["all"], cal)
        m[s]["rO"], m[s]["rC"] = d["raw"]["Open"].to_numpy(float), d["raw"]["Close"].to_numpy(float)
    return m


def serie(b: pd.DataFrame, cal) -> dict:
    """Aperture e chiusure sul calendario: chiusura riportata avanti, apertura mancante = chiusura di ieri."""
    vault.controlla_serie(b)
    b = b.reindex(cal)
    c = b["Close"].ffill()
    return {"O": b["Open"].fillna(c.shift(1)).to_numpy(float), "C": c.to_numpy(float), "barra": b["Close"].notna().to_numpy()}


@lru_cache(maxsize=None)
def titolo(simbolo: str, asof: str) -> tuple:
    return (serie(D.barre(simbolo, asof, "all"), mercato()["cal"]),)


@lru_cache(maxsize=1)
def tabella() -> pd.DataFrame:
    return D.eventi(mercato()["cal"])


# ------------------------------------------------------------------ piano (solo date)
def candidati(var: str, spost: dict | None = None) -> tuple[list, dict]:
    """Posizioni (tin, X) prima del limite dei posti. spost = {riga: sedute} dei rimescolamenti (sposta tutta la finestra)."""
    p, m = VAR[var], mercato()
    n_cal, i0 = len(m["cal"]), m["i0"]
    t = tabella()
    t = t[(t["esito"] == "tenuto") & t["classe"].isin(p["classi"])]
    out, info = [], {"eventi": len(t), "tenuta_zero": 0, "fuori_periodo": 0, "senza_barra": 0, "stesso_giorno": 0}
    for r in t.itertuples():
        iA, iE = int(r.iA), int(r.iE)
        tin, X = iA + 1, max(iE - 1, iA + 1)
        if p["sposta"]:
            tin, X = iE + p["sposta"], iE + p["sposta"] + (X - tin)
        if p["entrata"] == "chiusura" and X <= tin:
            info["tenuta_zero"] += 1; continue
        if spost is not None:
            d = spost.get(r.Index)
            if d is None:
                continue
            tin, X = tin + d, X + d
        if tin < i0 or X >= n_cal:
            info["fuori_periodo"] += 1; continue
        tt = titolo(r.entra, str(r.E.date()))[0]
        if not (tt["barra"][tin] and tt["barra"][X]):
            info["senza_barra"] += 1; continue
        info["stesso_giorno"] += int(r.n == 1)
        out.append({"riga": r.Index, "tin": tin, "X": X, "A": r.A, "E": r.E, "iA": iA, "indice": str(r.indice), "simbolo": r.entra, "classe": r.classe, "tit": tt})
    out.sort(key=lambda q: (q["tin"], q["A"], q["E"], q["indice"], q["simbolo"]))
    return out, info


def piano(var: str, spost: dict | None = None) -> tuple[list, dict]:
    pos, info = candidati(var, spost)
    tenute = []
    for q in pos:
        if sum(1 for a in tenute if a["X"] >= q["tin"]) >= VAR[var]["posti"]:
            continue
        tenute.append(q)
    info["saltati_posti"], info["tenuti"] = len(pos) - len(tenute), len(tenute)
    return tenute, info


# ------------------------------------------------------------------ conto
def simula(var: str, tenute: list, scarto: float = SCARTO_TIT, capitale: float = CAPITALE, intere: bool = True, costi: bool = True, tasso: float = TASSO):
    p, m = VAR[var], mercato()
    cal, gc = m["cal"], m["giorni_cal"]
    spyC = m["SPY"]["C"]
    f = 1.0 if costi else 0.0
    c_tit, c_etf, sec = f * (COMM + scarto), f * (COMM + SCARTO_ETF), f * SEC
    entrano = {}
    for k, q in enumerate(tenute):
        entrano.setdefault(q["tin"], []).append((k, q))
    n_ev = len(tenute)
    ev_pnl, ev_costo, ev_nom, ev_cop = np.zeros(n_ev), np.zeros(n_ev), np.zeros(n_ev), np.zeros(n_ev)
    eq, S, K, aperte = 1.0, 1.0, 0.0, []
    storia_K = [0.0, 0.0]
    n = len(cal) - m["i0"]
    out = np.zeros((n, 6))
    for j, t in enumerate(range(m["i0"], len(cal))):
        eq_prec = eq
        interesse = max(-storia_K[-2], 0.0) * tasso / 360.0 * gc[t]
        K -= interesse
        costo_g, ordine = 0.0, False
        nuove = []
        for k, q in entrano.get(t, []):
            O = p["entrata"] == "apertura"
            prezzo = q["tit"]["O" if O else "C"][t]
            nom = PESO * eq_prec
            pos = {"k": k, "q": q, "u": nom / prezzo, "ult": prezzo, "h": 0.0, "hult": 0.0, "arr": None}
            c = nom * c_tit
            K -= nom + c
            ev_nom[k] = nom
            if p["coperta"]:
                e = m[ETF[q["indice"]]]
                grezzo = e["rO" if O else "rC"][t]
                val = np.floor(nom * capitale / grezzo) * grezzo / capitale if intere else nom
                pe = e["O" if O else "C"][t]
                pos.update({"h": val / pe, "hult": pe, "arr": e})
                ch = val * (c_etf + sec)
                K -= ch; c += ch
                ev_cop[k] = val / nom
            ev_costo[k] += c; costo_g += c
            nuove.append(pos)
            ordine = True
        S *= spyC[t] / spyC[t - 1]
        T, resta = 0.0, []
        for a in aperte + nuove:
            q, k = a["q"], a["k"]
            px = q["tit"]["C"][t]
            ev_pnl[k] += a["u"] * (px - a["ult"]); a["ult"] = px
            if a["h"]:
                pe = a["arr"]["C"][t]
                var_h = a["h"] * (pe - a["hult"])
                K -= var_h; ev_pnl[k] -= var_h; a["hult"] = pe
            if t == q["X"]:
                val = a["u"] * px
                c = val * (c_tit + sec)
                if a["h"]:
                    c += a["h"] * a["hult"] * c_etf
                K += val - c
                ev_costo[k] += c; costo_g += c; ordine = True
            else:
                T += a["u"] * px; resta.append(a)
        aperte = resta
        if ordine:
            delta = (S + T + K) - S
            c = abs(delta) * c_etf + max(-delta, 0.0) * sec
            delta -= c
            K -= delta + c
            S += delta
            costo_g += c
        eq = S + T + K
        storia_K.append(K)
        out[j] = (eq / eq_prec - 1, spyC[t] / spyC[t - 1] - 1, costo_g / eq_prec, interesse / eq_prec, len(aperte), (T + S) / eq)
    df = pd.DataFrame(out, columns=["x", "spy", "costi", "interessi", "posizioni", "lungo"], index=cal[m["i0"]:])
    vault.controlla_serie(df)
    ev = pd.DataFrame([{"simbolo": q["simbolo"], "indice": q["indice"], "classe": q["classe"], "A": q["A"].date(), "E": q["E"].date(), "ingresso": cal[q["tin"]].date(),
                        "uscita": cal[q["X"]].date(), "lordo": ev_pnl[i] / ev_nom[i], "costi": ev_costo[i] / ev_nom[i], "netto": (ev_pnl[i] - ev_costo[i]) / ev_nom[i],
                        "copertura": ev_cop[i]} for i, q in enumerate(tenute)])
    return df, ev


# ------------------------------------------------------------------ misure
def annuo(x) -> float:
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def base(d: pd.DataFrame) -> dict:
    a = d["x"] - d["spy"]
    m1, m2 = a[d.index <= "2020-12-31"], a[d.index >= "2021-01-01"]
    r = {"annuo": annuo(d["x"]), "annuo_spy": annuo(d["spy"]), "dd": discesa(d["x"]), "dd_spy": discesa(d["spy"]), "agg_tot": float(a.sum()),
         "agg_annua": float(a.mean() * 252), "agg1": float(m1.sum()), "agg2": float(m2.sum())}
    r["criterio"] = bool(r["annuo"] > r["annuo_spy"] and r["dd"] >= r["dd_spy"] - 1e-9)
    return r


def misura(d: pd.DataFrame, ev: pd.DataFrame) -> dict:
    r = base(d)
    c = contanti_giornalieri(d.index)
    ex = E.esame(d["x"], d["spy"], contanti=c)
    a = d["x"] - d["spy"]
    anni = len(d) / 252
    t_agg = float(a.mean() / a.std(ddof=1) * np.sqrt(E.rapporto_robusto(a, E.RITARDI) * len(a))) if a.std() > 0 else 0.0
    r.update({"sharpe": ex["misure"]["sharpe"], "sharpe_spy": ex["confronto_spy"]["misure"]["sharpe"], "t_robusto": ex["in_vigore"]["t_robusto"],
              "prob": ex["in_vigore"]["probabilita"], "prob_spy": ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
              "anni_non_positivi": ex["esame"]["anni_non_positivi"], "passa_esame": ex["esame"]["passa_esame_e_confronto"], "motivi": ex["esame"]["motivi"],
              "t_parte_aggiunta": t_agg, "costi_annui": float(d["costi"].sum() / anni), "interessi_annui": float(d["interessi"].sum() / anni),
              "giorni": len(d), "giorni_con_posizioni": int((d["posizioni"] > 0).sum()), "max_posizioni": int(d["posizioni"].max()),
              "eventi": len(ev), "netto_evento": float(ev["netto"].mean()), "lordo_evento": float(ev["lordo"].mean()), "costo_evento": float(ev["costi"].mean()),
              "netto_mediano": float(ev["netto"].median()), "quota_in_guadagno": float((ev["netto"] > 0).mean()), "copertura_media": float(ev["copertura"].mean()),
              "per_anno": {int(y): {"conto": float((1 + g["x"]).prod() - 1), "spy": float((1 + g["spy"]).prod() - 1), "aggiunta": float((g["x"] - g["spy"]).sum())}
                           for y, g in d.groupby(d.index.year)}})
    return r


def registra(variante: str, par: dict, r: dict | None, esito: str, note: str = "") -> None:
    nuovo = not REGISTRO.exists()
    testo = json.dumps(par, sort_keys=True, ensure_ascii=False)
    riga = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 157, "variante": variante, "parametri": testo,
            "impronta_parametri": hashlib.sha1(testo.encode()).hexdigest()[:10], "scala_di_tempo": SCALA, "commit": "regole 74de0c5 (dal brief); codice non salvato",
            "seme": SEME, "esito": esito, "note": note}
    if r:
        g = lambda k: round(r[k], 5) if k in r and isinstance(r[k], float) else r.get(k, "")
        riga.update({"giorni": g("giorni"), "operazioni": g("eventi"), "annuo_conto": g("annuo"), "annuo_spy": g("annuo_spy"), "discesa_conto": g("dd"),
                     "discesa_spy": g("dd_spy"), "parte_aggiunta_annua": g("agg_annua"), "aggiunta_2017_2020": g("agg1"), "aggiunta_2021_2024": g("agg2"),
                     "sharpe_oltre_contanti": g("sharpe"), "t_robusto": g("t_robusto"), "prob_non_fortuna": g("prob"), "prob_battere_spy": g("prob_spy"),
                     "netto_per_evento": g("netto_evento"), "costi_annui": g("costi_annui"), "interessi_annui": g("interessi_annui"),
                     "anni_non_positivi": ",".join(map(str, r.get("anni_non_positivi", [])))})
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow(riga)


def mostra_piano() -> None:
    righe = ["Prova 157: eventi per variante (solo date, nessun rendimento)"]
    for v in VAR:
        ten, info = piano(v)
        righe.append(f"{v}: {info}")
        d = pd.DataFrame([{"k": f"{q['indice']} {q['classe']}", "anno": mercato()["cal"][q["tin"]].year} for q in ten])
        righe.append(d.groupby(["k", "anno"]).size().unstack(fill_value=0).to_string())
    (RIS / "piano.txt").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))


ACCANTO = {"scarto010": {"scarto": SCARTO_ALTO}, "conto100000": {"capitale": 100_000.0}, "quote_frazionate": {"intere": False},
           "lordo_senza_costi_e_debito": {"costi": False, "tasso": 0.0}}


def principale() -> None:
    RIS.mkdir(exist_ok=True)
    tutto, ris_ev = {}, []
    giorni = {}
    for v, p in VAR.items():
        for nome, kw in [("base", {})] + list(ACCANTO.items()):
            etichetta = v if nome == "base" else f"{v}_{nome}"
            try:
                ten, info = piano(v)
                d, ev = simula(v, ten, **kw)
                r = misura(d, ev)
                r["piano"] = info
                tutto[etichetta] = r
                if nome == "base":
                    giorni[v] = d["x"]; giorni["SPY"] = d["spy"]
                    ev.insert(0, "variante", v); ris_ev.append(ev)
                registra(etichetta, {**p, **kw}, r, ("controllo" if v == "V6" else "passa il criterio" if r["criterio"] else "non passa il criterio")
                         if nome == "base" else "accanto", f"esame 001: {'passa' if r['passa_esame'] else 'non passa'}; {'; '.join(r['motivi'])}")
            except Exception as e:
                registra(etichetta, {**p, **kw}, None, "FALLITA", f"{e!r} {traceback.format_exc(limit=2)}".replace("\n", " ")[:300])
                print(etichetta, "FALLITA", repr(e))
    ev = pd.concat(ris_ev)
    ev.round(5).to_csv(RIS / "eventi_rendimenti.csv", index=False)
    pd.DataFrame(giorni).round(7).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    ev["anno"] = pd.to_datetime(ev["E"]).dt.year
    spacc = []
    for chiavi in (["indice"], ["classe"], ["anno"], ["indice", "classe"]):
        g = ev.groupby(["variante"] + chiavi)[["lordo", "netto"]].agg(["mean", "count"])
        spacc.append(g.round(5).to_string())
    (RIS / "per_indice_classe_anno.txt").write_text("\n\n".join(spacc) + "\n", encoding="utf-8")
    (RIS / "varianti.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for k, r in tutto.items():
        print(f"{k}: n {r['eventi']} ann {r['annuo']*100:.2f} spy {r['annuo_spy']*100:.2f} dd {r['dd']*100:.1f}/{r['dd_spy']*100:.1f} agg/anno {r['agg_annua']*100:.2f} "
              f"({r['agg1']*100:.1f}|{r['agg2']*100:.1f}) crit {int(r['criterio'])} netto/ev {r['netto_evento']*100:.2f} t_agg {r['t_parte_aggiunta']:.2f}") if "_" not in k or k.startswith("V1") else None


# ------------------------------------------------------------------ rimescolamenti
def estrai(k: int) -> tuple[dict, int]:
    rng = np.random.default_rng([SEME, k])
    m = mercato()
    n_cal, i0 = len(m["cal"]), m["i0"]
    pos, _ = candidati("V1")
    spost, persi = {}, 0
    for q in pos:
        for _ in range(500):
            d = int(rng.integers(20, 251)) * (1 if rng.random() < 0.5 else -1)
            a, b = q["tin"] + d, q["X"] + d
            if a >= i0 and b < n_cal and q["tit"]["barra"][a] and q["tit"]["barra"][b]:
                spost[q["riga"]] = d; break
        else:
            persi += 1
    return spost, persi


def rimescola(da: int, a: int) -> None:
    f = RIS / f"rimescolamenti_{da:04d}_{a:04d}.csv"
    righe = []
    for k in range(da, a):
        spost, persi = estrai(k)
        ten, _ = piano("V1", spost)
        r = base(simula("V1", ten)[0])
        t6, _ = piano("V6", spost)
        r6 = base(simula("V6", t6)[0])
        righe.append({"k": k, "eventi": len(ten), "persi": persi, **{n: r[n] for n in ("annuo", "dd", "agg_tot", "agg_annua", "agg1", "agg2")},
                      "criterio": int(r["criterio"]), "v6_agg": r6["agg_tot"]})
    pd.DataFrame(righe).to_csv(f, index=False)
    print(f.name, len(righe))


def lettura() -> None:
    d = pd.concat([pd.read_csv(f) for f in sorted(RIS.glob("rimescolamenti_*.csv"))]).drop_duplicates("k").sort_values("k")
    assert len(d) == N_RIM
    ris = json.loads((RIS / "varianti.json").read_text(encoding="utf-8"))
    v1, v6 = ris["V1"], ris["V6"]
    p95 = float(d["agg_tot"].quantile(0.95))
    punti = {"1_criterio": v1["criterio"], "2_parte_aggiunta_2017_2020_positiva": v1["agg1"] > 0, "3_parte_aggiunta_2021_2024_positiva": v1["agg2"] > 0,
             "4_sopra_95_percentile": v1["agg_tot"] > p95, "5_V6_non_guadagna": v6["agg_tot"] <= 0}
    tre = (d["criterio"] == 1) & (d["agg1"] > 0) & (d["agg2"] > 0)
    sopra = d["agg_tot"] > p95
    out = {"punti": punti, "interessante": all(punti.values()), "p95_agg_tot": p95, "p50_agg_tot": float(d["agg_tot"].median()), "agg_tot_V1": v1["agg_tot"],
           "rango_V1": float((d["agg_tot"] < v1["agg_tot"]).mean()), "rango_V6": float((d["agg_tot"] < v6["agg_tot"]).mean()),
           "passa_criterio": float(d["criterio"].mean()), "passa_criterio_e_due_meta": float(tre.mean()),
           "lettura_intera_v6_spostata": int((tre & sopra & (d["v6_agg"] <= 0)).sum()),
           "lettura_intera_v6_vera": int((tre & sopra).sum()) if punti["5_V6_non_guadagna"] else 0,
           "v6_spostata_non_guadagna": float((d["v6_agg"] <= 0).mean()), "eventi_medi": float(d["eventi"].mean()), "persi_medi": float(d["persi"].mean())}
    (RIS / "lettura.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    d.round(6).to_csv(RIS / "rimescolamenti.csv", index=False)
    for f in RIS.glob("rimescolamenti_[0-9]*.csv"):
        f.unlink()
    registra("rimescolamenti_V1", {"n": N_RIM, "spostamento": "20-250 sedute, segno a caso, per evento"}, None, "caso",
             f"95 percentile parte aggiunta {p95:.5f}; V1 {v1['agg_tot']:.5f} (rango {out['rango_V1']:.3f}); lettura intera passa {out['lettura_intera_v6_spostata']}/1000")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    if "--piano" in sys.argv:
        mostra_piano()
    elif "--rimescola" in sys.argv:
        i = sys.argv.index("--rimescola")
        rimescola(int(sys.argv[i + 1]), int(sys.argv[i + 2]))
    elif "--lettura" in sys.argv:
        lettura()
    else:
        principale()
