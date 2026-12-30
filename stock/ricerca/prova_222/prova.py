"""Prova 222: versioni A, B, C, rimescolati e parti fuori dal voto, 2016-2024. Regole in REGOLE.md, letture in AMBIGUITA.md."""
import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca import contanti, vault
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_222 import dati

QUI = Path(__file__).parent
BASE = 10_000.0
ASTA, SCARTO, SEC, FINRA, FINRA_MAX, DEBITO = 0.0043, 0.0002, 20.60e-6, 0.000166, 8.30, 0.0675
AB = {"SPY": 0.5, "QQQ": 0.5}


def vendita(q, p):
    return SEC * q * p + min(FINRA * q, FINRA_MAX) if q else 0.0


def simula(cal, P, eventi, cont, notte=2.0, giorno=1.0, pesi=AB, spy_fisso=False):
    """eventi = giorni dell'evento (la sera prima è la seduta precedente). Rende la serie giornaliera netta e il dettaglio."""
    X = {s: {c: P[s][c].to_numpy(float) for c in ("ap", "ch", "div", "p0931")} for s in P}
    ev = np.asarray(cal.isin(eventi)); c = cont.reindex(cal).fillna(0.0).to_numpy()
    E, q_spy, extra = BASE, 0, {}                       # E = valore del conto alla chiusura
    cassa = BASE                                        # usata solo dalla C
    info = dict(ordini=0, non_apribili=0, margine_min=np.inf, notte=[], giorno=[], eventi=[])
    valori = np.empty(len(cal))

    def ordine(q):
        info["ordini"] += 1
        if q == 0: info["non_apribili"] += 1

    def margine(valore_conto, richiesto):
        if richiesto: info["margine_min"] = min(info["margine_min"], valore_conto / richiesto)

    for t in range(len(cal)):
        if t:
            E0 = E
            if ev[t]:
                gg = (cal[t] - cal[t - 1]).days
                q = dict(extra)
                if spy_fisso: q["SPY"] = q.get("SPY", 0) + q_spy
                lungo = sum(n * X[s]["ch"][t - 1] for s, n in q.items())
                E -= max(0.0, lungo - E) * DEBITO / 360 * gg
                pnl = 0.0; spese = 0.0
                for s, n in q.items():
                    pnl += n * (X[s]["ap"][t] - X[s]["ch"][t - 1] + X[s]["div"][t])
                    spese += vendita(n, X[s]["ap"][t]) + ASTA * n
                    ordine(n)
                margine(E + pnl, 0.25 * sum(n * X[s]["ap"][t] for s, n in q.items()))
                E += pnl - spese; q_spy, extra = 0, {}
                parte_notte = E / E0 - 1; E1 = E
                if giorno:
                    corti = {s: int(giorno * w * E1 // X[s]["p0931"][t]) for s, w in pesi.items()}
                    for s, n in corti.items():
                        p, f = X[s]["p0931"][t], X[s]["ch"][t]
                        E += n * (p - f) - SCARTO * n * p - vendita(n, p) - ASTA * n
                        ordine(n); info["ordini"] += 1
                    for pr in ("p0931", "ch"):
                        margine(E if pr == "ch" else E1, sum(max(5 * n, 0.30 * n * X[s][pr][t]) for s, n in corti.items()))
                info["notte"].append(parte_notte); info["giorno"].append((E - E1) / E0)
                if spy_fisso:
                    q_spy = int(E // X["SPY"]["ch"][t]); E -= ASTA * q_spy; cassa = E - q_spy * X["SPY"]["ch"][t]; ordine(q_spy)
                info["eventi"].append(E / E0 - 1)
            elif spy_fisso:
                gg = (cal[t] - cal[t - 1]).days
                cassa += cassa * c[t] if cassa >= 0 else cassa * DEBITO / 360 * gg
                cassa += q_spy * X["SPY"]["div"][t]
                E = cassa + q_spy * X["SPY"]["ch"][t]
            else:
                E *= 1 + c[t]
        elif spy_fisso:
            q_spy = int(E // X["SPY"]["ch"][0]); E -= ASTA * q_spy; cassa = E - q_spy * X["SPY"]["ch"][0]; ordine(q_spy)
        if t + 1 != len(cal) and ev[t + 1]:               # entrata all'asta di chiusura della sera prima
            sopra = notte - 1.0 if spy_fisso else notte
            extra = {s: int(sopra * w * E // X[s]["ch"][t]) for s, w in pesi.items()}
            comm = ASTA * sum(extra.values()); E -= comm; cassa -= comm
            for n in extra.values(): ordine(n)
            margine(E, 0.25 * (sum(n * X[s]["ch"][t] for s, n in extra.items()) + q_spy * X["SPY"]["ch"][t]))
        assert E == E and E >= 1
        valori[t] = E
    v = pd.Series(valori, index=cal)
    x = v / v.shift(1) - 1
    x.iloc[1] = v.iloc[1] / BASE - 1                      # la spesa del primo acquisto di C sta nel primo rendimento
    return x.iloc[1:], info


def breve(x, s):
    m, n = es.misure(x), es.misure(s)
    return dict(totale=float((1 + x).prod() - 1), totale_spy=float((1 + s).prod() - 1), annuo=m["annuo_composto"], discesa=m["discesa_max"],
                annuo_spy=n["annuo_composto"], discesa_spy=n["discesa_max"],
                c1=bool(m["annuo_composto"] - n["annuo_composto"] > 0 and abs(m["discesa_max"]) <= abs(n["discesa_max"])))


def pb(valori, maschera=None):
    v = np.array(valori)
    return float(1e4 * np.mean(v if maschera is None else v[maschera]))


def main():
    if dati.controlli(): raise SystemExit("controllo dei dati fallito")
    cal, P, V, _ = dati.carica()
    vault.controlla_serie(pd.Series(0, index=cal), prova=222)
    terzi = [g for L in V.values() for _, t, g, _ in L if t]
    cont = contanti.contanti_giornalieri(cal)
    spy = ((P["SPY"].ch + P["SPY"]["div"]) / P["SPY"].ch.shift(1) - 1).iloc[1:]
    cx = cont.iloc[1:]
    versioni = {"A": dict(notte=2.0, giorno=1.0), "B": dict(notte=2.0, giorno=0.0), "C": dict(notte=2.0, giorno=0.0, spy_fisso=True)}
    S = {v: simula(cal, P, terzi, cont, **k) for v, k in versioni.items()}
    sh = [es.sharpe(S[v][0] - cx) for v in S]; shd = [es.sharpe(S[v][0] - spy) for v in S]
    R = {}
    for v, (x, info) in S.items():
        e = es.esame(x, spy, contanti=cx, sharpe_versioni=sh, n_versioni=3)
        d = es.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        g = giudizio(e)
        zero = simula(cal, P, terzi, cont * 0, **versioni[v])[0]
        p1 = e["confronto_spy"]["probabilita_di_battere_lo_spy"]; p2 = d["esame"]["sconto"]["probabilita"]
        R[v] = dict(breve(x, spy), sharpe=es.sharpe(x), sharpe_oltre=es.sharpe(x - cx), sharpe_oltre_spy=es.sharpe(spy - cx), p1=p1, p2=p2,
                    c2=bool(min(p1, p2) >= .8), t=e["in_vigore"]["t_robusto"], prob=e["esame"]["sconto"]["probabilita"], esame=g["scritta"],
                    anni_oltre={str(a): k for a, k in e["per_anno"].items()},
                    anni={str(a): float(k) for a, k in ((1 + x).groupby(x.index.year).prod() - 1).items()},
                    anni_spy={str(a): float(k) for a, k in ((1 + spy).groupby(spy.index.year).prod() - 1).items()},
                    annuo_senza_interessi=es.misure(zero)["annuo_composto"], finale=float(BASE * (1 + x).prod()), ordini=info["ordini"],
                    non_apribili=info["non_apribili"], margine_min=float(info["margine_min"]), evento_pb=pb(info["eventi"]),
                    notte_pb=pb(info["notte"]), giorno_pb=pb(info["giorno"]), eventi=len(info["eventi"]))
    giri = []                                             # criterio 3
    for seme in range(100):
        rng = np.random.default_rng(seme)
        scelti = []
        for L in V.values():
            altri = [g for _, t, g, _ in L if not t]
            scelti.append(altri[rng.integers(len(altri))])
        x, info = simula(cal, P, scelti, cont, **versioni["A"])
        giri.append(dict(breve(x, spy), seme=seme, evento_pb=pb(info["eventi"]), eventi=len(info["eventi"]), ordini=info["ordini"],
                         sharpe_oltre=es.sharpe(x - cx)))
    G = pd.DataFrame(giri)
    c3 = dict(passano_c1=int(G.c1.sum()), giri_sotto=int((G.evento_pb.to_numpy() - R["A"]["evento_pb"] < 0).sum()), media_pb=float(G.evento_pb.mean()),
              p95_pb=float(G.evento_pb.quantile(.95)), max_pb=float(G.evento_pb.max()), eventi_min=int(G.eventi.min()))
    c3["passa"] = bool(c3["passano_c1"] <= 5 and c3["giri_sotto"] >= 95)
    F = {}                                                # fuori dal voto
    for nome, k in (("solo giorno", dict(notte=0.0, giorno=1.0)), ("solo SPY", dict(pesi={"SPY": 1.0})), ("solo QQQ", dict(pesi={"QQQ": 1.0}))):
        x, info = simula(cal, P, terzi, cont, **{**versioni["A"], **k})
        F[nome] = dict(breve(x, spy), sharpe_oltre=es.sharpe(x - cx), evento_pb=pb(info["eventi"]), notte_pb=pb(info["notte"]),
                       giorno_pb=pb(info["giorno"]), ordini=info["ordini"])
    for nome, a, b in (("A 2016-2020", "2016", "2020"), ("A 2021-2024", "2021", "2024")):
        x = S["A"][0][a:b]; anni = set(range(int(a), int(b) + 1))
        i = np.array([g.year in anni for g in sorted(terzi)])
        F[nome] = dict(breve(x, spy[a:b]), sharpe_oltre=es.sharpe(x - cx[a:b]), eventi=int(i.sum()),
                       evento_pb=pb(S["A"][1]["eventi"], i), notte_pb=pb(S["A"][1]["notte"], i), giorno_pb=pb(S["A"][1]["giorno"], i))
    astab = {s: float(1e4 * (P[s].ap / P[s].bap - 1).abs().reindex(terzi).mean()) for s in P}
    ris = QUI / "risultati"; ris.mkdir(exist_ok=True)
    (ris / "risultati.json").write_text(json.dumps(dict(versioni=R, criterio3=c3, fuori_dal_voto=F, asta_barra_pb_eventi=astab), indent=1, ensure_ascii=False))
    pd.DataFrame({**{v: S[v][0] for v in S}, "SPY": spy, "contanti": cx}).to_csv(ris / "serie.csv.gz")
    G.to_csv(ris / "rimescolati.csv", index=False)
    registra(cal, R, F, giri)
    for v, r in R.items():
        print(v, " ".join(f"{k}={r[k]:.4f}" for k in ("annuo", "discesa", "sharpe_oltre", "p1", "p2", "t", "prob", "annuo_senza_interessi", "margine_min")), r["c1"], round(r["finale"]), r["non_apribili"])
        print("  ", r["esame"], "| evento/notte/giorno pb", round(r["evento_pb"], 1), round(r["notte_pb"], 1), round(r["giorno_pb"], 1))
    print("SPY", round(R["A"]["annuo_spy"], 4), round(R["A"]["discesa_spy"], 4), round(R["A"]["sharpe_oltre_spy"], 3))
    print("c3", c3)
    for n, f in F.items():
        print(n, " ".join(f"{k}={f[k]:.4f}" for k in ("annuo", "discesa", "sharpe_oltre")), " ".join(f"{k}={f[k]:.1f}" for k in ("evento_pb", "notte_pb", "giorno_pb")))


def registra(cal, R, F, giri):
    ora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def riga(v, par, seme, ordini, giorni, m, esito, note):
        return (f'{ora},222,{v},"{par}",giornaliera e 09:31,{seme},{ordini},{giorni},{m["totale"]:.5f},{m["totale_spy"]:.5f},'
                f'{m["discesa"]:.5f},{m["sharpe_oltre"]:.4f},{esito},"{note}"\n')
    n = len(cal) - 1
    par = {"A": "notte 2.0 + giorno venduto 1.0", "B": "solo notte 2.0", "C": "SPY sempre + 200% la notte prima"}
    with open(QUI / "varianti.csv", "a", encoding="utf-8") as f:
        for v, r in R.items():
            f.write(riga(v, par[v], "", r["ordini"], n, r, "calcolata", f'c1={r["c1"]} c2={r["c2"]}; {r["esame"]}'))
        for g in giri:
            f.write(riga("rimescolato", par["A"] + " in un venerdì a caso", g["seme"], g["ordini"], n, g, "controllo", f'c1={g["c1"]} evento_pb={g["evento_pb"]:.2f}'))
        for k, m in F.items():
            f.write(riga("fuori dal voto", k, "", m.get("ordini", ""), "", m, "informazione", "non è una versione"))


if __name__ == "__main__":
    main()
