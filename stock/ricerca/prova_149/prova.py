"""Prova 149: biotecnologie sotto la cassa. Regole in REGOLE.md, letture in AMBIGUITA.md, controllo dei dati in VERIFICA.md.
Uso, dalla radice (prima: scarica.py, lega.py, copertura.py, segnali.py):  python3 -B -W ignore -m stock.ricerca.prova_149.prova
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024."""
from __future__ import annotations

import csv
import hashlib
import json
import pickle
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from stock.ricerca import contanti, vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_143 import prova as P143                 # solo la lettura delle serie promosse (correlazioni)
from stock.ricerca.prova_149 import lega as L, segnali as G

QUI, RIS = L.QUI, L.QUI / "risultati"
INIZIO = pd.Timestamp("2016-02-01")
DEBITO, PRESTITO, TASSA_SEC, LEVA_MAX = 0.0675, 0.03, 20.60e-6, 2.0
NOTA = "2° calcolo, raggruppamenti corretti: "          # il 1° calcolo (righe precedenti) è superato
COSTO_AZIONE, COSTO_FONDO = 0.0005 + 0.0025, 0.0005
BASE = {"fondo": 0.5, "parte": 0.5, "tetto": 0.03, "basso": 0.0, "alto": 0.75, "tenuta": 252, "corto": False}
VARIANTI = {"V1": {}, "V2": {"fondo": 0.0, "parte": 1.0, "corto": True}, "V3": {"fondo": 0.0, "parte": 1.0},
            "V4": {"alto": 0.5}, "V5": {"tenuta": 126}, "V6": {"basso": 1.0, "alto": 2.0}}
ACCANTO = {"V1_fuori_borsa_meno50": {"fuori_borsa": 0.5}, "V1_scarto_050": {"costo_azione": 0.0005 + 0.0050}}


def dati():
    cal, serie = pickle.load(open(L.DATI / "serie.pkl", "rb"))
    s = pd.read_csv(L.DATI / "segnali.csv.gz", parse_dates=["T"])
    s = s[(s["prezzo"] >= 1) & (s["volume_dollari"] >= 200000) & s["motivo"].fillna("").eq("") & (s["cassa_netta"] > 0)]
    return cal, serie, s


def titolo(d: pd.DataFrame, n: int) -> dict:
    """Indice di rendimento totale (chiusura e apertura) sul calendario; dividendo = salto fra rettifica «all» e «split» (lettura 24)."""
    x = d[["o_s", "c_s", "c_a", "c"]].dropna()
    pos = d.index.get_indexer(x.index)
    a = (x["c_a"] / x["c_s"]).to_numpy(float)
    cs, os_ = x["c_s"].to_numpy(float), x["o_s"].to_numpy(float)
    div = 1.0 - a[:-1] / a[1:]
    div[np.abs(div) < 0.002] = 0.0
    r = cs[1:] / cs[:-1] - 1 + div
    tr = np.r_[1.0, np.cumprod(1 + r)]
    C, O = np.full(n, np.nan), np.full(n, np.nan)
    C[pos], O[pos] = tr, tr * os_ / cs
    grezzo = np.full(n, np.nan)
    grezzo[pos] = x["c"].to_numpy(float)
    return {"C": C, "O": O, "Cf": pd.Series(C).ffill().to_numpy(), "ultimo": int(pos[-1]), "grezzo": grezzo}


def fondi(cal) -> dict:
    out = {}
    for s in ("SPY", "SSO", "XBI"):
        d = G.fondo(s).reindex(cal)
        assert d.loc[INIZIO:, ["o_a", "c_a"]].notna().all().all(), f"buchi in {s}"
        out[s] = (d["o_a"].to_numpy(float), d["c_a"].to_numpy(float))
    return out


def beta_paniere(mk, xbi_r, tenute, t) -> float:
    """Regressione sugli ultimi 252 giorni fino a t-1 del paniere (pesi uguali) su XBI."""
    if not tenute:
        return 0.0
    a = max(1, t - 252)
    m = np.vstack([mk[c]["C"][a - 1:t] for c in tenute])
    r = m[:, 1:] / m[:, :-1] - 1
    with np.errstate(all="ignore"):
        conta = (~np.isnan(r)).sum(0)
        y = np.where(conta > 0, np.nansum(r, 0) / np.maximum(conta, 1), np.nan)
    ok = ~np.isnan(y)
    x = xbi_r[a:t][ok]
    if ok.sum() < 60:
        return 1.0
    return float(np.clip(np.cov(y[ok], x)[0, 1] / np.var(x, ddof=1), 0.0, 2.0))


def simula(p: dict, cal, mk, sig: pd.DataFrame, fo: dict, cont: np.ndarray):
    n = len(cal)
    i0 = int(cal.searchsorted(INIZIO))
    costo_az = p.get("costo_azione", COSTO_AZIONE)
    scelti = sig[(sig["rapporto"] >= p["basso"]) & (sig["rapporto"] < p["alto"] if p["basso"] == 0 else sig["rapporto"] <= p["alto"])]
    per_t = {cal.get_loc(T): list(g["cik"]) for T, g in scelti.groupby("T")}
    xbi_r = np.r_[np.nan, fo["XBI"][1][1:] / fo["XBI"][1][:-1] - 1]
    cassa, prima = 1.0, 1.0
    q, ingresso, qsso, qx = {}, {}, 0.0, 0.0                       # quote azioni, giorno d'ingresso, quote SSO, quote XBI (negative)
    righe, operazioni, aperte, forzate = [], [], {}, 0

    def scambia(dq, prezzo, costo):
        nonlocal cassa, pagato
        spesa = abs(dq) * prezzo * (costo + (TASSA_SEC if dq < 0 else 0.0))
        cassa -= dq * prezzo + spesa
        pagato += spesa

    def chiudi(c, t, prezzo, motivo, taglio=0.0):
        nonlocal cassa
        v = q.pop(c)
        cassa -= v * prezzo * taglio                              # solo nella lettura accanto «fuori borsa»
        scambia(-v, prezzo, costo_az)
        o = aperte.pop(c)
        o.update(uscita=cal[t].date(), motivo=motivo, giorni=t - ingresso[c],
                 resa=float(prezzo * (1 - taglio) * (1 - costo_az - TASSA_SEC) / (o.pop("prezzo_tr") * (1 + costo_az)) - 1))
        operazioni.append(o)

    for t in range(i0, n):
        pagato = 0.0
        # interessi sulle posizioni della chiusura di ieri
        if t > i0:
            lunghi_ieri = sum(q[c] * mk[c]["Cf"][t - 1] for c in q) + qsso * fo["SSO"][1][t - 1]
            corto_ieri = -qx * fo["XBI"][1][t - 1]
            eq_ieri = prima
            giorni = (cal[t] - cal[t - 1]).days
            if eq_ieri >= lunghi_ieri:
                cassa += (eq_ieri - lunghi_ieri) * cont[t]
            else:
                i = (lunghi_ieri - eq_ieri) * DEBITO * giorni / 360.0
                cassa -= i
                pagato += i
            i = corto_ieri * PRESTITO * giorni / 360.0
            cassa -= i
            pagato += i
        else:
            cassa += cassa * cont[t]
        mese = t == i0 or cal[t].month != cal[t - 1].month
        # uscite a scadenza, all'apertura
        for c in [c for c in q if t - ingresso[c] >= p["tenuta"] and not np.isnan(mk[c]["O"][t])]:
            chiudi(c, t, mk[c]["O"][t], "scadenza")
        if mese:
            nuovi = [c for c in per_t.get(t - 1, []) if c not in q and not np.isnan(mk[c]["O"][t])]
            for c in nuovi:
                q[c], ingresso[c] = 0.0, t
                aperte[c] = {"cik": c, "ingresso": cal[t].date(), "prezzo_tr": mk[c]["O"][t]}
            px = {c: (mk[c]["O"][t] if not np.isnan(mk[c]["O"][t]) else mk[c]["Cf"][t - 1]) for c in q}
            v = cassa + sum(q[c] * px[c] for c in q) + qsso * fo["SSO"][0][t] + qx * fo["XBI"][0][t]
            w = min(p["tetto"], p["parte"] / len(q)) if q else 0.0
            for c in sorted(q):
                if np.isnan(mk[c]["O"][t]):                        # senza barra non si scambia
                    continue
                dq = w * v / px[c] - q[c]
                scambia(dq, px[c], costo_az)
                q[c] += dq
            dq = p["fondo"] * v / fo["SSO"][0][t] - qsso
            scambia(dq, fo["SSO"][0][t], COSTO_FONDO)
            qsso += dq
            if p["corto"]:
                paniere = sum(q[c] * px[c] for c in q) / v
                b = beta_paniere(mk, xbi_r, list(q), t)
                corto = min(b * paniere, max(0.0, LEVA_MAX - paniere - p["fondo"]))
                dq = -corto * v / fo["XBI"][0][t] - qx
                scambia(dq, fo["XBI"][0][t], COSTO_FONDO)
                qx += dq
        # uscita dalla borsa, alla chiusura dell'ultima barra
        for c in [c for c in q if t == mk[c]["ultimo"] and mk[c]["ultimo"] < n - 20]:
            taglio = p.get("fuori_borsa", 0.0) if mk[c]["grezzo"][t] < 1 else 0.0
            chiudi(c, t, mk[c]["C"][t], "uscita dalla borsa" + (" sotto 1 $" if mk[c]["grezzo"][t] < 1 else ""), taglio)
        lunghi = sum(q[c] * mk[c]["Cf"][t] for c in q) + qsso * fo["SSO"][1][t]
        corto = -qx * fo["XBI"][1][t]
        eq = cassa + lunghi - corto
        if corto > 0 and eq < 0.30 * corto + 0.25 * lunghi:        # margine: chiusura forzata alla chiusura
            forzate += 1
            k = max(0.0, eq / (0.30 * corto + 0.25 * lunghi))
            for c in q:
                dq = q[c] * (k - 1)
                scambia(dq, mk[c]["Cf"][t], costo_az)
                q[c] += dq
            dq = qx * (k - 1)
            scambia(dq, fo["XBI"][1][t], COSTO_FONDO)
            qx += dq
            lunghi = sum(q[c] * mk[c]["Cf"][t] for c in q) + qsso * fo["SSO"][1][t]
            corto = -qx * fo["XBI"][1][t]
            eq = cassa + lunghi - corto
        if not eq > 0:
            raise RuntimeError(f"conto a zero il {cal[t].date()}")
        azioni = sum(q[c] * mk[c]["Cf"][t] for c in q)
        massimo = max((q[c] * mk[c]["Cf"][t] for c in q), default=0.0)
        righe.append((cal[t], eq / prima - 1, pagato / prima, len(q), azioni / eq, lunghi / eq, corto / eq, massimo / eq, cassa / eq))
        prima = eq
    for c, o in aperte.items():
        o.update(uscita=cal[n - 1].date(), motivo="aperta a fine dati", giorni=n - 1 - ingresso[c],
                 resa=float(mk[c]["Cf"][n - 1] / (o.pop("prezzo_tr") * (1 + costo_az)) - 1))
        operazioni.append(o)
    sim = pd.DataFrame(righe, columns=["data", "netto", "costo", "posizioni", "paniere", "lunghi", "corto", "massimo_titolo", "cassa"]).set_index("data")
    return sim, pd.DataFrame(operazioni), forzate


def anni_composti(x):
    return {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)}


def breve(r, spy, cont_s) -> dict:
    ex = es.esame(r, spy, contanti=cont_s)
    m, s = es.misure(r), es.misure(spy.reindex(r.index))
    return {"giorni": len(r), "annuo_conto": m["annuo_composto"], "discesa": m["discesa_max"], "annuo_spy": s["annuo_composto"],
            "discesa_spy": s["discesa_max"], "volatilita": m["volatilita"], "sharpe_oltre_contanti": ex["misure"]["sharpe"],
            "sharpe_spy_oltre_contanti": ex["confronto_spy"]["misure"]["sharpe"], "t_robusto": ex["in_vigore"]["t_robusto"],
            "probabilita": ex["in_vigore"]["probabilita"], "prob_batte_spy": ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "anni_non_positivi": ex["esame"]["anni_non_positivi"], "anni_composto_oltre": ex["per_anno_composto"], "motivi": ex["esame"]["motivi"],
            "passa_esame": ex["esame"]["passa_esame_e_confronto"],
            "criterio_proprietario": bool(m["annuo_composto"] > s["annuo_composto"] and m["discesa_max"] >= s["discesa_max"])}


def misura(sim, ops, forzate, spy, cont_s) -> dict:
    r = sim["netto"]
    m = breve(r, spy, cont_s)
    crollo = spy < -0.02
    anni = len(r) / es.GIORNI
    sotto = r[r.index >= "2022-01-01"]
    m.update({"anni_conto": anni_composti(r), "anni_spy": anni_composti(spy), "beta": float(np.cov(r, spy)[0, 1] / spy.var()),
              "giorni_spy_sotto_2": int(crollo.sum()), "media_nei_crolli": float(r[crollo].mean()), "media_spy_nei_crolli": float(spy[crollo].mean()),
              "costi_anno": float(sim["costo"].sum() / anni), "operazioni": len(ops), "societa": int(ops["cik"].nunique()) if len(ops) else 0,
              "uscite_dalla_borsa": int(ops["motivo"].str.startswith("uscita").sum()) if len(ops) else 0,
              "resa_media_operazione": float(ops["resa"].mean()) if len(ops) else 0.0,
              "resa_mediana_operazione": float(ops["resa"].median()) if len(ops) else 0.0,
              "posizioni_medie": float(sim["posizioni"].mean()), "posizioni_max": int(sim["posizioni"].max()),
              "paniere_medio": float(sim["paniere"].mean()), "massimo_titolo": float(sim["massimo_titolo"].max()),
              "lunghi_max": float(sim["lunghi"].max()), "corto_medio": float(sim["corto"].mean()), "chiusure_forzate": forzate,
              "dal_2022": breve(sotto, spy[spy.index >= "2022-01-01"], cont_s[cont_s.index >= "2022-01-01"])})
    return m


COLONNE = ("ora_utc,prova,variante,parametri,impronta_parametri,scala_di_tempo,commit,seme,giorni,operazioni,costi_anno,annuo_conto,discesa,"
           "annuo_spy,discesa_spy,sharpe_oltre_contanti,t_robusto,anni_non_positivi,prob_batte_spy,criterio_proprietario,esame,esito,note").split(",")


def registra(riga: dict) -> None:
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def carica():
    cal, serie, sig = dati()
    n = len(cal)
    mk = {c: titolo(serie[c], n) for c in sig["cik"].unique()}
    fo = fondi(cal)
    cont = contanti.contanti_giornalieri(cal).to_numpy(float)
    return cal, serie, sig, mk, fo, cont


def main() -> None:
    cal, serie, sig, mk, fo, cont = carica()
    i0 = int(cal.searchsorted(INIZIO))
    spy = pd.Series(fo["SPY"][1], index=cal).pct_change().iloc[i0:]
    cont_s = pd.Series(cont, index=cal).iloc[i0:]
    ris, giornaliere = {}, {}
    for nome, cambi in {**VARIANTI, **ACCANTO}.items():
        p = {**BASE, **cambi}
        par = json.dumps(p, sort_keys=True)
        base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 149, "variante": nome, "parametri": par,
                "impronta_parametri": hashlib.sha256(par.encode()).hexdigest()[:10], "scala_di_tempo": "decisione mensile, conto giornaliero",
                "commit": "codice non ancora salvato", "seme": "nessuno"}
        try:
            sim, ops, forzate = simula(p, cal, mk, sig, fo, cont)
            vault.controlla_serie(sim)
            m = misura(sim, ops, forzate, spy, cont_s)
        except Exception as e:
            registra({**base, "esito": "FALLITA", "note": repr(e)[:300]})
            raise
        ris[nome], giornaliere[nome] = m, sim["netto"]
        ops["simbolo"] = [serie[c].attrs["simboli"][0] for c in ops["cik"]] if len(ops) else []
        ops.to_csv(RIS / f"operazioni_{nome}.csv", index=False)
        sim.to_csv(RIS / f"conto_{nome}.csv")
        registra({**base, "giorni": m["giorni"], "operazioni": m["operazioni"], **{k: f"{m[k]:.4f}" for k in (
            "costi_anno", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "prob_batte_spy")},
            "anni_non_positivi": " ".join(map(str, m["anni_non_positivi"])), "criterio_proprietario": m["criterio_proprietario"],
            "esame": m["passa_esame"], "esito": "accanto (informazione)" if nome in ACCANTO else
            ("passa esame e criterio" if m["passa_esame"] and m["criterio_proprietario"] else "non passa"), "note": NOTA + "; ".join(m["motivi"])})
    for nome, c in P143.correlazioni({k: v for k, v in giornaliere.items()}).items():
        for k, v in c.items():
            ris[k].setdefault("correlazioni", {})[nome] = v
    d = pd.DataFrame(giornaliere)
    d["SPY"] = spy
    vault.controlla_serie(d)
    d.to_csv(RIS / "rendimenti_giornalieri.csv")
    (RIS / "risultati.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False), encoding="utf-8")
    for nome, m in ris.items():
        print(f"{nome[:12]:12s} n={m['operazioni']:4d} {m['annuo_conto']*100:5.1f}% (SPY {m['annuo_spy']*100:4.1f}) dd {m['discesa']*100:5.1f} "
              f"({m['discesa_spy']*100:5.1f}) sh {m['sharpe_oltre_contanti']:.2f} t {m['t_robusto']:.2f} P {m['prob_batte_spy']:.2f} "
              f"neg {m['anni_non_positivi']} es {m['passa_esame']} cr {m['criterio_proprietario']} c {m['costi_anno']*100:.2f}%")


if __name__ == "__main__":
    main()
