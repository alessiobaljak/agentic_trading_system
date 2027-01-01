"""Prova 328: V1, V2, V3, lettura, segnale rimescolato e informazioni. Seme 328. Dati fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_328.prova"""
from __future__ import annotations
import csv, hashlib, json, math, traceback
from datetime import datetime, timezone
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_328.comune import D, DATI, QUI, ANNI
from stock.ricerca.prova_328.conto import Mercato, simula

SEME, GIRI = 328, 1000
VERSIONI = ("V1", "V2", "V3")
FALSI = {(2016, "CYH"), (2018, "SITC"), (2018, "SERV")}


def righe_di(g):
    return [(int(x.j), x.simbolo, int(x.posto)) for x in g.itertuples()]


def piani(S, cosa="V1", verso=1, peso=1.0, n=40, righe=None):
    out = []
    for a, g in S[S.cosa == cosa].groupby("anno"):
        out.append(dict(anno=a, verso=verso, e=int(g.e.iloc[0]), u=int(g.u.iloc[0]), peso=peso, n=n,
                        righe=righe[a] if righe is not None else righe_di(g)))
    return out


def scoperti(M, S, minimi, solo_facili=None):
    """Le vendite della V2, senza chi e' fermato dalla regola 201 (e, per informazione, senza i non facili da prestare)."""
    righe, saltate, difficili = {}, 0, 0
    for a, g in S[S.cosa == "V2"].groupby("anno"):
        e = int(g.e.iloc[0])
        tieni = []
        for x in g.itertuples():
            b = minimi[(minimi.anno == a) & (minimi.simbolo == x.simbolo)].set_index("giorno")
            fermo = False
            for i in (e - 1, e):
                d, p = str(M.K[i].date()), str(M.K[i - 1].date())
                if d in b.index and p in b.index and b.minimo[d] <= 0.9 * b.chiusura[p]:
                    fermo = True
            if fermo:
                saltate += 1
            elif solo_facili is not None and x.simbolo not in solo_facili:
                difficili += 1
            else:
                tieni.append((int(x.j), x.simbolo, int(x.posto)))
        righe[a] = tieni
    return piani(S, "V2", verso=-1, peso=0.5, n=20, righe=righe), saltate, difficili


def composto(x):
    return float(np.prod(1 + x) ** (252 / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + x)]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def criterio(x, spy):
    return composto(x) > composto(spy) and discesa(x) >= discesa(spy) - 1e-9          # AMBIGUITA 20


def registra(versione, stato, dati):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    imp = hashlib.sha256(b"".join((QUI / n).read_bytes() for n in ("prova.py", "conto.py", "prepara.py", "scarica.py"))).hexdigest()[:12]
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "versione", "stato", "seme", "impronta_codice", "rendimento_annuo", "discesa", "sharpe_oltre_contanti", "esito", "dettagli"])
        w.writerow([datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), versione, stato, SEME, imp,
                    dati.get("annuo", ""), dati.get("discesa", ""), dati.get("sharpe", ""), dati.get("esito", ""), dati.get("dettagli", "")])


def riassunto(info):
    medie = {k: (round(float(np.mean(info[k])), 4), round(float(np.min(info[k])), 4)) if info[k] else None for k in ("comprata", "venduta", "iwm")}
    return {k: v for k, v in info.items() if k not in ("comprata", "venduta", "iwm", "per_posizione", "finestre")} | {"quote_media_e_minima": medie}


def main():
    M = Mercato()
    S = pd.read_parquet(D / "scelte.parquet")
    U = pd.read_parquet(D / "universo.parquet")
    minimi = pd.read_csv(D / "minimi.csv", keep_default_na=False)
    idx = M.K[1:]
    spy = M.fondi["SPY"].c_a.pct_change().iloc[1:]
    cont = pd.Series(M.cont[1:], index=idx)
    vault.controlla_serie(spy)
    corti, saltate, _ = scoperti(M, S, minimi)
    costruzione = {"V1": dict(piani=piani(S)), "V2": dict(piani=piani(S) + corti), "V3": dict(piani=piani(S, peso=0.5), spy=True)}
    X, I = {}, {}
    for v in VERSIONI:
        try:
            X[v], I[v] = simula(M, **costruzione[v])
        except Exception:
            registra(v, "errore", {"dettagli": traceback.format_exc()[-300:]})
            raise
    ripiego = {"richieste": len(M.usate), "barra_al_posto_dell_asta": len(M.ripiego)}
    sh = [E.sharpe(X[v] - cont) for v in VERSIONI]
    shd = [E.sharpe(X[v] - spy) for v in VERSIONI]
    out = {"spy": {"annuo": composto(spy), "discesa": discesa(spy), "sharpe_252": E.sharpe(spy), "sharpe_oltre_contanti": E.sharpe(spy - cont),
                   "per_anno": {int(a): float((1 + g).prod() - 1) for a, g in spy.groupby(spy.index.year)}},
           "prezzi": ripiego, "regola_201_saltate": saltate, "versioni": {}}
    for v in VERSIONI:
        x = X[v]
        es = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        gi = giudizio(es)
        d = x - spy
        dif = E.esame(d, sharpe_versioni=shd, n_versioni=3)
        iv, m = es["in_vigore"], es["misure"]
        ne = min(iv["giorni_efficaci"], len(x))
        sh_spy = es["confronto_spy"]["misure"]["sharpe"]
        md = E.misure(d)
        nd = min(dif["in_vigore"]["giorni_efficaci"], len(d))
        anni = {int(a): float((1 + g).prod() - (1 + cont.reindex(g.index)).prod()) for a, g in x.groupby(x.index.year)}
        t_veri = m["sharpe"] * math.sqrt(ne / 252)
        out["versioni"][v] = {
            "annuo": composto(x), "discesa": discesa(x), "sharpe_252": E.sharpe(x), "sharpe_oltre_contanti": m["sharpe"],
            "criterio": bool(criterio(x, spy)), "t_robusto": iv["t_robusto"], "t_giorni_veri": t_veri,
            "giorni": len(x), "giorni_efficaci": iv["giorni_efficaci"],
            "prob_esame_con_sconto": es["esame"]["sconto"]["probabilita"], "prob_senza_sconto": iv["probabilita"],
            "prob_sharpe_sopra_spy": es["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "prob_sharpe_sopra_spy_giorni_veri": E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=sh_spy),
            "prob_differenza_con_sconto": dif["esame"]["sconto"]["probabilita"],
            "sharpe_differenza": md["sharpe"], "giorni_efficaci_differenza": dif["in_vigore"]["giorni_efficaci"], "giorni_veri_differenza": nd,
            "anni_oltre_contanti_composto": anni, "anni_in_perdita": gi["anni_in_perdita"],
            "anni_in_perdita_composto": [a for a, w in anni.items() if not w > 0],
            "anni_conto": {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)},
            "esame": gi["scritta"], "motivi": gi["motivi"], "info": riassunto(I[v])}
        registra(v, "eseguita", {"annuo": round(composto(x), 5), "discesa": round(discesa(x), 5), "sharpe": round(m["sharpe"], 3),
                                 "esito": gi["scritta"], "dettagli": f"finale {I[v]['finale']:.0f} $, spese {I[v]['spese']:.0f} $, operazioni {I[v]['operazioni']}"})
    # i nove novembre della V1: conto e SPY sulla stessa finestra; media delle posizioni
    nov = {}
    P = pd.DataFrame(I["V1"]["per_posizione"], columns=["anno", "simbolo", "verso", "r"])
    for p in costruzione["V1"]["piani"]:
        a, b = M.K[p["e"]], M.K[p["u"]]
        f = (X["V1"].index >= a) & (X["V1"].index <= b)
        s = (X["V1"].index > a) & (X["V1"].index <= b)
        iwm = M.fondi["IWM"].c_a
        nov[p["anno"]] = {"conto": float((1 + X["V1"][f]).prod() - 1), "spy": float((1 + spy[s]).prod() - 1),
                          "iwm": float(iwm.iloc[p["u"]] / iwm.iloc[p["e"]] - 1), "titoli_media": float(P[P.anno == p["anno"]].r.mean())}
    out["novembre"] = nov
    # segnale rimescolato
    rng = np.random.default_rng(SEME)
    gruppi = {a: (g.j.to_numpy(), g.simbolo.to_numpy(), g.posto.to_numpy()) for a, g in U[U.cosa == "V1"].groupby("anno")}
    passa, annui, disc = 0, [], []
    for _ in range(GIRI):
        righe = {}
        for a, (j, s, po) in gruppi.items():
            k = rng.choice(len(j), 40, replace=False)
            righe[a] = [(int(j[i]), s[i], int(po[i])) for i in k]
        x, _i = simula(M, piani(S, righe=righe))
        passa += criterio(x, spy)
        annui.append(composto(x))
        disc.append(discesa(x))
    out["rimescolato"] = {"giri": GIRI, "criterio_passa": int(passa), "guadagno_superato_o_uguagliato_in": int(sum(a >= composto(X["V1"]) for a in annui)),
                          "annuo_mediano": float(np.median(annui)), "annuo_95": float(np.quantile(annui, .95)), "discesa_mediana": float(np.median(disc))}
    # informazioni, non versioni
    senza = {}
    for a, g in U[U.cosa == "V1"].groupby("anno"):
        g = g[~g.simbolo.map(lambda s: (a, s) in FALSI)].sort_values(["ytd", "col"]).head(40)
        senza[a] = righe_di(g)
    facili = pd.read_csv(DATI / "alpaca_titoli_2026-12-24.csv", keep_default_na=False)
    facili = set(facili.symbol[facili.easy_to_borrow.astype(str) == "True"])
    corti_f, _, difficili = scoperti(M, S, minimi, solo_facili=facili)
    extra = {
        "fine maggio (stessa regola)": dict(piani=piani(S, "maggio")),
        "V1 senza i tre falsi perdenti": dict(piani=piani(S, righe=senza)),
        "V3 senza i tre falsi perdenti": dict(piani=piani(S, peso=0.5, righe=senza), spy=True),
        "V2 senza i non facili da prestare": dict(piani=piani(S) + corti_f),
    }
    for v in VERSIONI:
        extra[f"{v} prestito zero"] = costruzione[v] | dict(prestito=0.0)
        extra[f"{v} prestito cinque volte"] = costruzione[v] | dict(prestito=0.15)
    extra["V3 debito compensato dal ricavato"] = costruzione["V3"] | dict(compensato=True)
    out["informazioni"] = {"V2 vendite non facili tolte": difficili}
    for nome, kw in extra.items():
        x, i = simula(M, **kw)
        es = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        out["informazioni"][nome] = {"annuo": composto(x), "discesa": discesa(x), "criterio": bool(criterio(x, spy)),
                                     "t": es["in_vigore"]["t_robusto"], "anni_in_perdita": giudizio(es)["anni_in_perdita"]}
    pd.DataFrame({**X, "SPY": spy, "contanti": cont}).to_csv(QUI / "rendimenti_giornalieri.csv")
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    print("SPY", round(out["spy"]["annuo"], 4), round(out["spy"]["discesa"], 4), "prezzi", ripiego, "saltate201", saltate)
    for v, o in out["versioni"].items():
        print(v, f"annuo {o['annuo']:.4f} dd {o['discesa']:.4f} sh {o['sharpe_oltre_contanti']:.2f} t {o['t_robusto']:.2f}/{o['t_giorni_veri']:.2f} pspy {o['prob_sharpe_sopra_spy']:.3f} "
              f"pdif {o['prob_differenza_con_sconto']:.3f} psc {o['prob_esame_con_sconto']:.3f} anni- {o['anni_in_perdita']} comp {o['anni_in_perdita_composto']}")
    print("rimescolato", out["rimescolato"])


if __name__ == "__main__":
    main()
