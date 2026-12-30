"""Prova 227: segnale, conto giornaliero delle due versioni, lettura scritta prima, segnale rimescolato. Solo fino al 31/12/2024. Letture: AMBIGUITA.md.
    python3 -m stock.ricerca.prova_227.prova segnale    # solo i conteggi del segnale, nessun rendimento
    python3 -m stock.ricerca.prova_227.prova            # conto, lettura, risultati/ e varianti.csv"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_227 import comune as C
from stock.ricerca.prova_227.controlli import prezzi
from stock.ricerca.prova_227.scarica_prezzi import chiave

BASE, N, SOGLIA, SEME, GIRI = 10_000.0, 30, 0.05, 227, 100
COMM, SEC, TAF, TAF_MAX, PRESTITO, DEBITO = 0.0043, 20.60e-6, 0.000166, 8.30, 0.03, 0.0675


# ------------------------------------------------------------------ segnale
def leggi(f):
    with gzip.open(f, "rt") as h:
        return json.load(h)


def azioni(cik):
    f = C.DATI / "p22_sec" / f"fatti_{cik:010d}.json.gz"
    j = leggi(f) if f.exists() else leggi(C.D / "sec" / f"fatti_{cik:010d}.json.gz")["righe"]
    d = pd.DataFrame([(r[2], r[3], r[4]) for r in j if r[0] == "EntityCommonStockSharesOutstanding" and r[4] <= "2024-12-31"], columns=["end", "n", "filed"])
    d["end"], d["filed"] = pd.to_datetime(d.end), pd.to_datetime(d.filed)
    return d


def societarie():
    j = json.loads((C.D / "societarie.json").read_text()); out = {}
    for tipo, campo in (("spin_offs", "source_symbol"), ("stock_mergers", "acquirer_symbol"), ("stock_and_cash_mergers", "acquirer_symbol")):
        for a in j.get(tipo, []):
            out.setdefault(a.get(campo), []).append(pd.Timestamp(a.get("ex_date") or a.get("effective_date") or a.get("process_date")))
    return out


def segnale(P):
    """Candidati per ribilancio: g, sim, chiave, var. Più i conteggi degli scarti."""
    T, R = C.tavola(), C.ribilanci().set_index("segnale")
    SA = societarie(); FA, OK = {}, {}; righe, conti = [], []
    for g, x in T.groupby("g"):
        doppi = set(x.cik[x.cik.duplicated(keep=False)].dropna()); c = dict(g=g, membri=len(x), piu_classi=0, senza_numero=0, fusioni=0, oltre_5=0, senza_prezzo=0, candidati=0)
        for r in x.itertuples():
            cik = int(r.cik) if pd.notna(r.cik) else 0
            if r.cik in doppi:
                c["piu_classi"] += 1; continue
            if cik and cik not in FA:
                FA[cik] = azioni(cik); f = C.D / "sec" / f"k_{cik:010d}.json.gz"; OK[cik] = pd.to_datetime(leggi(f)["date"])
            d = FA.get(cik); d = d[(d.filed <= g) & (d.n > 0)] if d is not None else None
            if d is None or d.empty:
                c["senza_numero"] += 1; continue
            u = d.loc[d.end.idxmax()]; gap = (u.end - d.end).dt.days; p = d[(gap >= 50) & (gap <= 135)]
            if (g - u.filed).days > 135 or p.empty:
                c["senza_numero"] += 1; continue
            p = p.loc[((u.end - p.end).dt.days - 91).abs().idxmin()]
            eventi = SA.get(r.sim, [])
            if ((OK[cik] > p.end) & (OK[cik] <= g)).any() or any(p.end < t <= g for t in eventi):
                c["fusioni"] += 1; continue
            k_ = chiave(r.sim, r.asof); q = P.get(k_)
            e = R.at[g, "entrata"]
            if q is None or e not in q.index or not q.ch.get(e) > 0 or not q.raw.get(e) > 0:
                c["senza_prezzo"] += 1; continue
            s = (q.split / q.raw).dropna()
            def fatt(t):
                y = s[:t]; return y.iloc[-1] if len(y) else s.iloc[0]
            k = fatt(u.end) / fatt(p.end); k = 1.0 if abs(k - 1) < 0.005 else k
            var = u.n / (p.n * k) - 1
            if not abs(var) <= SOGLIA:
                c["oltre_5"] += 1; continue
            righe.append((g, r.sim, k_, var)); c["candidati"] += 1
        conti.append(c)
    return pd.DataFrame(righe, columns=["g", "sim", "chiave", "var"]), pd.DataFrame(conti)


def scelte(S):
    out = {}
    for g, x in S.groupby("g"):
        x = x.sort_values(["var", "sim"], ascending=[False, True])
        out[g] = (list(x.chiave[:N]), list(x.sort_values(["var", "sim"]).chiave[:N]))
    return out


# ------------------------------------------------------------------ conto
def rettificati():
    e = pd.read_csv(C.DATI.parent / "rettifiche_sbagliate.csv", keep_default_na=False)
    return {(s, pd.Timestamp(g)) for s, g in zip(e.simbolo, e.giorno)}


def matrici(P, cal):
    """Per ogni serie, sul calendario: prezzo (asta di chiusura, se manca la barra), rapporto di rendimento totale dal giorno prima, fattore dei frazionamenti."""
    ret = rettificati(); M = {}
    for k, q in P.items():
        q = q.reindex(cal[cal >= "2016-01-04"])
        p = q.ch.where(q.ch > 0, q.raw).where(lambda v: v > 0); f = (q["all"] / q.raw).where(lambda v: v > 0); s = (q.split / q.raw).where(lambda v: v > 0)
        noto = p.notna(); pf = p.ffill(); ff = f.ffill(); sf = s.ffill()
        rap = (pf / pf.shift(1)) * (ff / ff.shift(1))
        sim = k.split("@")[0]
        for s_, g in ret:
            if s_ == sim and g in rap.index and noto.get(g):
                rap.at[g] = q.ch[g] / q.ap[g] if q.ap.get(g) > 0 else 1.0
        M[k] = (pf.reindex(cal).to_numpy(float), rap.reindex(cal).fillna(1.0).to_numpy(float), sf.reindex(cal).to_numpy(float), noto.reindex(cal).fillna(False).to_numpy(bool))
    return M


def conto(sc, M, cal, c, R, rovescio=False, dettaglio=None):
    """Serie giornaliera del conto (da 10.000 $). sc = {segnale: (lunghi, corti)}."""
    giorni = cal[cal >= "2016-01-04"]; i0 = len(cal) - len(giorni); cv = c.to_numpy(float)
    azioni_ = {}                                        # indice del giorno -> [(lunghi, corti) oppure None = chiudi]
    for r in R.itertuples():
        if r.segnale not in sc:
            continue
        L, S = sc[r.segnale]; a, b, f = cal.get_loc(r.entrata), cal.get_loc(r.scadenza), cal.get_loc(r.fine)
        azioni_.setdefault(a, []).append((L, S))
        azioni_.setdefault(b, []).append(None)
        if rovescio:
            azioni_[b].append((S, L)); azioni_.setdefault(f, []).append(None)
    eq, cassa, pos = BASE, BASE, []                     # pos: [segno, chiave, valore, quote]
    out = np.zeros(len(giorni))
    for n, i in enumerate(range(i0, len(cal))):
        prima = eq
        if pos:
            dg = (cal[i] - cal[i - 1]).days
            corti = sum(p[2] for p in pos if p[0] < 0); lunghi = sum(p[2] for p in pos if p[0] > 0)
            spese = PRESTITO * corti * dg / 360 + DEBITO * max(0.0, lunghi - eq) * dg / 360
            cassa -= spese
            for p in pos:
                m = M[p[1]]
                nuovo = p[2] * m[1][i]
                if m[2][i] > 0 and m[2][i - 1] > 0:
                    p[3] *= m[2][i] / m[2][i - 1]
                p[2] = nuovo
            eq = cassa + sum(p[0] * p[2] for p in pos)
            richiesto = 0.0
            for p in pos:
                if p[0] > 0:
                    richiesto += 0.25 * p[2]
                else:
                    px = p[2] / p[3]
                    richiesto += max(5 * p[3], 0.30 * p[2]) if px >= 5 else max(2.5 * p[3], p[2])
            if eq < richiesto and dettaglio is not None:
                dettaglio["chiusure_forzate"] = dettaglio.get("chiusure_forzate", 0) + 1
            forza = eq < richiesto
            if dettaglio is not None:
                dettaglio["prestito"] = dettaglio.get("prestito", 0) + PRESTITO * corti * dg / 360 / prima
                dettaglio["debito"] = dettaglio.get("debito", 0) + DEBITO * max(0.0, lunghi - prima) * dg / 360 / prima
        else:
            cassa *= 1 + cv[i]; eq = cassa; forza = False
        lista = azioni_.get(i, [])
        if forza:
            lista = [None] + [z for z in lista if z is not None and False]
        for z in lista:
            if z is None:
                for segno, k, val, q in pos:
                    costo = COMM * q
                    if segno > 0:
                        costo += SEC * val + min(TAF * q, TAF_MAX); cassa += val - costo
                    else:
                        cassa -= val + costo
                    if dettaglio is not None:
                        dettaglio["costi_scambio"] = dettaglio.get("costi_scambio", 0) + costo / prima
                        if not M[k][3][i]:
                            dettaglio["uscite_senza_prezzo"] = dettaglio.get("uscite_senza_prezzo", 0) + 1
                pos = []; eq = cassa
            else:
                quota = eq / N
                for segno, lista_ in ((1, z[0]), (-1, z[1])):
                    for k in lista_:
                        px = M[k][0][i]
                        if not (px > 0 and M[k][3][i]):
                            if dettaglio is not None:
                                dettaglio["rovescio_senza_prezzo"] = dettaglio.get("rovescio_senza_prezzo", 0) + 1
                            continue
                        q = quota / px if segno > 0 else float(np.floor(quota / px))
                        if dettaglio is not None and segno < 0:
                            dettaglio.setdefault("corti", []).append(q * px / quota)
                        if q <= 0:
                            continue
                        val = q * px; costo = COMM * q
                        if segno > 0:
                            cassa -= val + costo
                        else:
                            costo += SEC * val + min(TAF * q, TAF_MAX); cassa += val - costo
                        pos.append([segno, k, val, q])
                        if dettaglio is not None:
                            dettaglio["costi_scambio"] = dettaglio.get("costi_scambio", 0) + costo / prima
                eq = cassa + sum(p[0] * p[2] for p in pos)
        out[n] = eq / prima - 1
    return pd.Series(out, index=giorni)


# ------------------------------------------------------------------ lettura
def spy(cal):
    s = vault.taglia(pd.read_csv(C.DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()["Adj Close"].pct_change()
    return s.reindex(cal[cal >= "2016-01-04"])


def criterio(m, ms):
    return bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"])


def main():
    out = C.QUI / "risultati"; out.mkdir(exist_ok=True)
    P = prezzi(); S, K = segnale(P)
    K.to_csv(out / "segnale_conteggi.csv", index=False); S.to_csv(out / "candidati.csv", index=False)
    print("ribilanci", len(K), "candidati min/mediana/max", K.candidati.min(), int(K.candidati.median()), K.candidati.max(), "| scarti medi:", K.drop(columns=["g", "candidati"]).mean().round(1).to_dict())
    if sys.argv[1:] == ["segnale"]:
        return
    cal = C.calendario(); R = C.ribilanci(); c = contanti_giornalieri(cal); M = matrici(P, cal); sc = scelte(S)
    B = spy(cal); ms = E.misure(B); cc = c.reindex(B.index)
    V, D = {}, {}
    for nome, rov in (("V1", False), ("V2", True)):
        D[nome] = {}; V[nome] = conto(sc, M, cal, c, R, rov, D[nome]); vault.controlla_serie(V[nome], prova=227)
    sh = [E.sharpe(V[n] - cc) for n in V]; shd = [E.sharpe(V[n] - B) for n in V]
    ris = {"spy": ms, "spy_sharpe_oltre_contanti": E.sharpe(B - cc), "spy_per_anno": E.per_anno(B)[1]}
    for nome, x in V.items():
        es = E.esame(x, confronto=B, contanti=c, sharpe_versioni=sh, n_versioni=2)
        dif = E.esame(x - B, sharpe_versioni=shd, n_versioni=2)
        composto = {int(a): float((1 + v).prod() - (1 + cc[v.index]).prod()) for a, v in x.groupby(x.index.year)}
        d = D[nome]; corti = d.pop("corti", [])
        ris[nome] = {"misure": E.misure(x), "finale": float(BASE * (1 + x).prod()), "per_anno": E.per_anno(x)[1], "per_anno_composto_oltre_interessi": composto,
                     "anni_in_perdita_composto": [a for a, v in composto.items() if not v > 0], "esame": es, "giudizio": giudizio(es), "differenza": dif,
                     "criterio": criterio(E.misure(x), ms), "corti_non_aperti": int(sum(1 for v in corti if v == 0)), "corti_tentati": len(corti), "esposizione_media_corta": float(np.mean(corti)), **d}
        x.rename("rendimento").to_csv(out / f"serie_{nome}.csv")
    rng = np.random.default_rng(SEME); passa, annui = 0, []
    for _ in range(GIRI):
        S2 = S.copy(); S2["var"] = S2.groupby("g")["var"].transform(lambda v: rng.permutation(v.to_numpy()))
        m = E.misure(conto(scelte(S2), M, cal, c, R)); passa += criterio(m, ms); annui.append(m["annuo_composto"])
    ris["rimescolato"] = {"giri": GIRI, "passa": passa, "annuo_mediano": float(np.median(annui)), "annuo_p95": float(np.quantile(annui, .95)), "quanti_sotto_V1": int(sum(a < ris["V1"]["misure"]["annuo_composto"] for a in annui))}
    (out / "risultati.json").write_text(json.dumps(ris, indent=1, default=float, ensure_ascii=False))
    # registro delle versioni: in sola aggiunta
    f = C.QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow("ora_utc prova versione parametri impronta scala seme ribilanci giorni annuo_composto discesa_max sharpe criterio esito note".split())
        for nome in V:
            par = json.dumps(dict(n=N, soglia=SOGLIA, entrata=-5, uscita=0, rovescio=nome == "V2", base=BASE), sort_keys=True); r = ris[nome]; m = r["misure"]
            w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 227, nome, par, hashlib.sha256(par.encode()).hexdigest()[:12], "giornaliera", SEME, len(sc), m["giorni"],
                        round(m["annuo_composto"], 5), round(m["discesa_max"], 5), round(m["sharpe"], 3), r["criterio"], r["giudizio"]["scritta"], "fissata" if nome == "V1" else ""])
    for nome in V:
        r = ris[nome]; m = r["misure"]; es = r["esame"]
        print(f"{nome}: annuo {m['annuo_composto']:.4f} discesa {m['discesa_max']:.4f} sharpe {m['sharpe']:.3f} finale {r['finale']:.0f} | t {es['in_vigore']['t_robusto']:.2f} p_sconto {es['esame']['sconto']['probabilita']:.3f} p_batte_spy {es['confronto_spy']['probabilita_di_battere_lo_spy']:.3f} p_diff {r['differenza']['esame']['sconto']['probabilita']:.3f}")
        print(f"  {r['giudizio']['scritta']} | anni persi composto {r['anni_in_perdita_composto']} | corti non aperti {r['corti_non_aperti']}/{r['corti_tentati']} espos.corta {r['esposizione_media_corta']:.3f}")
    print(f"SPY: annuo {ms['annuo_composto']:.4f} discesa {ms['discesa_max']:.4f} sharpe {ms['sharpe']:.3f} | rimescolato passa {ris['rimescolato']}")


if __name__ == "__main__":
    main()
