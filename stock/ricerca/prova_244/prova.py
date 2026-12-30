"""Prova 244: le tre versioni, l'esame e i casi accanto. Scrive varianti.csv e risultati/."""
import hashlib, json, math, sys
import numpy as np, pandas as pd
from stock.ricerca.prova_244.casi import D, QUI
from stock.ricerca.prova_244.universo import calendario
from stock.ricerca.prova_244 import conto as K
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E

VERSIONI = {"V1": dict(tenuta=60, iwm=True), "V2": dict(tenuta=60, iwm=False), "V3": dict(tenuta=20, iwm=True)}


def dati():
    cal = calendario().index; sedute = cal[1:]
    U = pd.read_csv(D / "universo.csv", parse_dates=["entrata"])
    B = pd.read_parquet(D / "casi_barre.parquet"); G = dict(tuple(B[B.caso.isin(U.caso)].groupby(["caso", "serie"])))
    Y = {r.caso: K.serie(G[(r.caso, r.serie)], sedute, r.e, r.serie) for r in U.itertuples()}
    A = pd.read_parquet(D / "aste.parquet"); A = {(s, g): p for s, g, p in zip(A.serie, A.g, A.ap) if p and p > 0}
    return cal, sedute, U, Y, A


def posizioni(U, Y, A, sedute, tenuta, piu30=False, aste=True):
    out = []
    for r in U.itertuples():
        u = r.e + tenuta
        a0 = A.get((r.serie, sedute[r.e].strftime("%Y-%m-%d"))) if aste else None
        a1 = A.get((r.serie, sedute[u].strftime("%Y-%m-%d"))) if aste and u < len(sedute) else None
        p = K.posizione(Y[r.caso], r.e, tenuta, len(sedute), a0, a1, piu30)
        if p: out.append({**p, "caso": r.caso, "serie": r.serie})
    return out


def misure(r, spy):
    q = np.cumprod(1 + r.to_numpy()); s = np.cumprod(1 + spy.to_numpy())
    dd = lambda x: float((x / np.maximum.accumulate(np.r_[1, x])[1:] - 1).min())
    return dict(totale=float(q[-1] - 1), annuo=float(q[-1] ** (252 / len(q)) - 1), discesa=dd(q), sharpe=E.sharpe(r), spy_totale=float(s[-1] - 1), spy_annuo=float(s[-1] ** (252 / len(s)) - 1), spy_discesa=dd(s), spy_sharpe=E.sharpe(spy))


def punto1(m): return bool(m["totale"] > m["spy_totale"] and m["discesa"] >= m["spy_discesa"])


def main():
    cal, sedute, U, Y, A = dati(); F = K.fondi_quotati()[1]
    spy = pd.Series(F["SPY"][0][1:] / F["SPY"][0][:-1] - 1, index=sedute); c = contanti_giornalieri(sedute)
    R, extra, righe = {}, {}, []
    (QUI / "risultati").mkdir(exist_ok=True)
    for v, k in VERSIONI.items():
        for caso, opz in (("principale", {}), ("sospesi_+30", {"piu30": True}), ("debito_compensato", {"compensato": True}), ("apertura_barra", {"aste": False})):
            if caso == "apertura_barra" and v != "V1": continue
            P = posizioni(U, Y, A, sedute, k["tenuta"], opz.get("piu30", False), opz.get("aste", True))
            r, d = K.simula(P, cal, F, k["iwm"], opz.get("compensato", False), dettaglio=True)
            E_ = d.pop("operazioni"); O = pd.DataFrame(E_, columns=["entrata", "uscita", "caso", "serie", "nozionale", "netto", "mossa_titolo", "motivo"])
            es = np.array(d.pop("esposizione")); d.update(posizioni_medie=float(es[:, 0].mean()), posizioni_max=int(es[:, 0].max()), corto_medio=float(es[:, 1].mean()), corto_max=float(es[:, 1].max()), casi_apribili=len(P))
            R[(v, caso)] = r; extra[(v, caso)] = (d, O, misure(r, spy))
            if caso == "principale": O.to_csv(QUI / "risultati" / f"operazioni_{v}.csv", index=False)
    pd.DataFrame({f"{v}_{c_}": r for (v, c_), r in R.items()} | {"SPY": spy, "contanti": c}).to_csv(QUI / "risultati" / "serie_giornaliere.csv")
    sh = [E.sharpe(R[(v, "principale")] - c) for v in VERSIONI]; shd = [E.sharpe(R[(v, "principale")] - spy) for v in VERSIONI]
    out = {}
    for v in VERSIONI:
        r = R[(v, "principale")]; a = E.esame(r, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3); b = E.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        x = r - c; n = min(a["in_vigore"]["giorni_efficaci"], len(r)); m = a["misure"]
        t_tetto = m["sharpe"] * math.sqrt(n / 252); p_tetto = E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"]); sp_tetto = E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=a["confronto_spy"]["misure"]["sharpe"])
        composti = {int(y): float((1 + r[r.index.year == y]).prod() - (1 + c[c.index.year == y]).prod()) for y in range(2016, 2025)}
        out[v] = dict(misure=misure(r, spy), giudizio=giudizio(a), t=a["in_vigore"]["t_robusto"], giorni=len(r), giorni_efficaci=a["in_vigore"]["giorni_efficaci"], prob=a["in_vigore"]["probabilita"], sconto=a["esame"]["sconto"],
                      per_anno_somma=a["per_anno"], composto_oltre=composti, anni_perdita_composti=[y for y, z in composti.items() if not z > 0],
                      per_anno={int(y): [float((1 + r[r.index.year == y]).prod() - 1), float((1 + spy[spy.index.year == y]).prod() - 1)] for y in range(2016, 2025)},
                      prob_batte_spy=a["confronto_spy"]["probabilita_di_battere_lo_spy"], sharpe_oltre=m["sharpe"], spy_sharpe_oltre=a["confronto_spy"]["misure"]["sharpe"], prob_differenza_scontata=b["esame"]["sconto"]["probabilita"], sharpe_differenza=b["misure"]["sharpe"],
                      con_tetto=dict(giorni=n, t=t_tetto, prob=p_tetto, prob_scontata=a["esame"]["sconto"]["probabilita"], prob_batte_spy=sp_tetto))
    for (v, caso), (d, O, m) in extra.items():
        par = json.dumps({**VERSIONI[v], "caso": caso, "quota": K.QUOTA, "posti": K.POSTI, "capitale": K.CAPITALE}, sort_keys=True)
        costo = (d["costi"] + d["prestito"] + d["debito"])
        righe.append(dict(ora=pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), prova=244, variante=v, caso=caso, parametri=par, impronta=hashlib.sha256(par.encode()).hexdigest()[:12], scala="giornaliera", seme="", operazioni=len(O), giorni=len(sedute), **{k: round(z, 4) for k, z in m.items()}, punto1=punto1(m), costi_totali=round(costo, 2), **{k: (round(z, 4) if isinstance(z, float) else z) for k, z in d.items()},
                          operazioni_medie_netto=round(float(O.netto.mean()), 2) if len(O) else 0, esito=out[v]["giudizio"]["scritta"] if caso == "principale" else "informazione"))
    f = QUI / "varianti.csv"; pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    (QUI / "risultati" / "esame.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    for v in VERSIONI:
        o = out[v]; m = o["misure"]; print(v, {k: round(z, 3) for k, z in m.items()}); print("  ", o["giudizio"]["scritta"], "| t", round(o["t"], 2), "prob", round(o["prob"], 2), "sconto", round(o["sconto"]["probabilita"], 3), "batte", round(o["prob_batte_spy"], 3), "diff", round(o["prob_differenza_scontata"], 3), "n_eff", o["giorni_efficaci"], "/", o["giorni"], "comp", o["anni_perdita_composti"])


if __name__ == "__main__":
    main()
