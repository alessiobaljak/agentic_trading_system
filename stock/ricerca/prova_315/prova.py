"""Prova 315: specialisti stranieri (richieste H-1B per milione di beni). Regole: REGOLE.md; letture: AMBIGUITA.md.

    python3 -m stock.ricerca.prova_315.prova --controllo   # solo dati e conteggi delle scelte, nessun rendimento
    python3 -m stock.ricerca.prova_315.prova               # versioni A, B, C (registrate in varianti.csv), lettura, informazioni
Seme 315. Dati fino al 31/12/2024.
"""
from __future__ import annotations
import csv, hashlib, json, math, subprocess, sys, traceback
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.prova_315 import abbina as A

QUI = Path(__file__).parent
D = DATI / "p315"
SEME, GIRI, CAPITALE, FINE = 315, 1000, 10_000.0, pd.Timestamp("2024-12-31")
SEC, FINRA, FINRA_MAX = 20.60e-6, 0.000166, 8.30
ASTA, SCARTO_FONDO, PRESTITO, DEBITO = 0.0043, 0.0002, 0.03, 0.0675
VERSIONI = {"A": "SPY", "B": None, "C": "QQQ"}


# ------------------------------------------------------------------ dati
def prezzi(colonne: list):
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "dollari"],
                        filters=[("col", "in", colonne)])
    K = pd.DatetimeIndex(sorted(pd.read_parquet(DATI / "barre_tutte.parquet", columns=["data"]).data.unique()))
    b = b[(b.dollari > 0) & (b.data <= FINE)]
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(K).sort_index(axis=1) for k in ("o_a", "c_a", "c_r")}
    R = pd.read_csv(ELENCO, keep_default_na=False)          # correggi() lavora per simbolo (come la prova 272)
    col_di = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g > FINE or g not in K:
            continue
        for c in T["c_a"].columns[[x.split("~")[0] == {"UTX": "RTX"}.get(s, s) for x in T["c_a"].columns]]:
            if T["c_r"].at[g, c] > 0:
                col_di.setdefault(s, c)
    if col_di:
        inv = list(col_di)
        cc = pd.DataFrame({s: T["c_a"][col_di[s]] for s in inv})
        oo = pd.DataFrame({s: T["o_a"][col_di[s]] for s in inv})
        cc2, oo2 = correggi(cc, oo)
        for s in inv:
            T["c_a"][col_di[s]] = cc2[s]
    for k in T:
        vault.controlla_serie(T[k])
    return K, T["c_a"], T["c_r"]


def fondo(nome: str, K) -> pd.DataFrame:
    d = pd.read_csv(DATI / f"{nome}.csv", parse_dates=["Date"]).set_index("Date")
    d = d[d.index <= FINE]
    vault.controlla_serie(d)
    x = pd.DataFrame({"chiusura": d.Close, "tot": d["Adj Close"].pct_change()}).reindex(K)
    if x.isna().any().any():
        raise ValueError(f"{nome}: mancano giorni di borsa {list(x.index[x.isna().any(axis=1)][:5])}")
    return x


class Mercato:
    def __init__(self, colonne):
        self.K, C, R = prezzi(colonne)
        self.col = {c: i for i, c in enumerate(C.columns)}
        vivo = C.notna().to_numpy()
        self.ha = vivo
        self.ultimo = np.array([np.nonzero(vivo[:, j])[0].max() for j in range(vivo.shape[1])])
        self.c = C.ffill().to_numpy(float)
        self.r = R.ffill().to_numpy(float)
        self.fondi = {n: fondo(n, self.K) for n in ("SPY", "QQQ")}
        self.cont = contanti_giornalieri(self.K).to_numpy()
        self.giorni = np.r_[0, np.diff(self.K.values).astype("timedelta64[D]").astype(int)]
        mese = self.K.to_period("M")
        self.fine_mese = np.r_[mese[1:] != mese[:-1], True]
        self.scelte = {}                      # indice del giorno di esecuzione -> anno
        for a in range(2016, 2025):
            g = int(np.nonzero(self.K <= pd.Timestamp(a, 3, 31))[0].max())
            self.scelte[g + 1] = a


def tasse_vendita(azioni, valore):
    return valore * SEC + np.minimum(azioni * FINRA, FINRA_MAX)


def simula(M: Mercato, picks: dict, copertura: str | None, prestito=PRESTITO, compensato=False, dettagli=True):
    """picks = {anno: [col]}. Rende i rendimenti giornalieri del conto (dal secondo giorno) e le misure di contorno."""
    n = len(M.K)
    if copertura:
        px, tot = M.fondi[copertura].chiusura.to_numpy(), M.fondi[copertura].tot.to_numpy()
    E_ = CAPITALE
    idx = np.empty(0, int); u = np.empty(0)          # titoli tenuti e quote (sui prezzi rettificati)
    ns = 0                                           # quote intere del fondo venduto
    r = np.zeros(n)
    info = dict(ordini=0, spese=0.0, prestito=0.0, interessi_debito=0.0, sparite=0, non_comprate=0, margine_min=np.inf,
                margine_sotto=0, lordo_max=0.0, giorni_lordo_oltre_2=0, gamba=[], posizioni={})
    L = 0.0
    for i in range(1, n):
        inizio = E_
        S = ns * px[i - 1] if copertura else 0.0
        debito = max(0.0, L - inizio - (S if compensato else 0.0))
        cassa = max(0.0, inizio - L)                 # il ricavato dei venduti non rende
        interesse = M.cont[i] * cassa
        costo_debito = DEBITO * debito * M.giorni[i] / 360
        g = interesse - costo_debito
        if len(u):
            L_nuovo = float(u @ M.c[i, idx])
            g += L_nuovo - L
            L = L_nuovo
        if ns:
            g -= ns * px[i - 1] * tot[i]
            costo_prestito = prestito * ns * px[i - 1] * M.giorni[i] / 365
            g -= costo_prestito
            info["prestito"] += costo_prestito
        info["interessi_debito"] += costo_debito
        spese = 0.0
        if len(u):                                   # chi e' sparito si chiude all'ultimo prezzo: resta in contanti
            via = (M.ultimo[idx] <= i) & (M.ultimo[idx] < n - 1)
            if via.any():
                v = u[via] * M.c[i, idx[via]]
                q = v / M.r[i, idx[via]]
                spese += float(np.sum(ASTA * q + tasse_vendita(q, v)))
                info["sparite"] += int(via.sum()); info["ordini"] += int(via.sum())
                idx, u = idx[~via], u[~via]
                L = float(u @ M.c[i, idx])
        scelta = i in M.scelte
        if scelta:
            anno = M.scelte[i]
            tutti = np.array([M.col[c] for c in picks[anno]], int)
            ok = M.ha[i, tutti] & (M.ultimo[tutti] >= i)
            nuovi = tutti[ok]
            info["non_comprate"] += int((~ok).sum())
            quota = (inizio + g - spese) / max(1, len(tutti))
            vecchio = dict(zip(idx, u * M.c[i, idx]))
            voluto = dict.fromkeys(nuovi, quota)
            for j in set(vecchio) | set(voluto):
                dv = voluto.get(j, 0.0) - vecchio.get(j, 0.0)
                if abs(dv) < 1e-9:
                    continue
                q = abs(dv) / M.r[i, j]
                spese += ASTA * q + (tasse_vendita(q, -dv) if dv < 0 else 0.0)
                info["ordini"] += 1
            idx = nuovi
            u = quota / M.c[i, idx]
            L = float(u @ M.c[i, idx]) if len(u) else 0.0
            info["posizioni"][anno] = int(len(u))
        if copertura and (scelta or M.fine_mese[i]) and (ns or len(u)):
            voluto = int(math.floor(L / px[i] + 1e-9))
            dn = voluto - ns
            if dn:
                q, v = abs(dn), abs(dn) * px[i]
                spese += SCARTO_FONDO * v + ASTA * q + (tasse_vendita(q, v) if dn > 0 else 0.0)
                info["ordini"] += 1
            ns = voluto
            if L > 0:
                info["gamba"].append(ns * px[i] / L)
        g -= spese
        info["spese"] += spese
        E_ = inizio + g
        r[i] = g / inizio
        S = ns * px[i] if copertura else 0.0
        minimo = 0.25 * L + 0.30 * S
        if minimo > 0:
            info["margine_min"] = min(info["margine_min"], E_ / minimo)
            info["margine_sotto"] += int(E_ < minimo)
        lordo = (L + S) / E_
        info["lordo_max"] = max(info["lordo_max"], lordo)
        info["giorni_lordo_oltre_2"] += int(lordo > 2.0001)
    info["finale"] = E_
    return pd.Series(r[1:], index=M.K[1:]), info


# ------------------------------------------------------------------ scelte
def settimanali(S: dict, posti: dict) -> dict:
    return {a: S[a].col.to_numpy()[A.scegli(S[a], posti[a])].tolist() for a in S}


def rimescola(S: dict, rng) -> dict:
    out = {}
    for a, g in S.items():
        p = g.posti.to_numpy().copy()
        for _, ix in g.groupby("settore", sort=True).indices.items():
            p[ix] = p[rng.permutation(ix)]
        out[a] = p
    return out


# ------------------------------------------------------------------ misure
def composto(x):
    return float(np.prod(1 + x) ** (252 / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + x)]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def criterio(x, spy):
    return composto(x) > composto(spy) and discesa(x) >= discesa(spy)


def registra(versione, stato, dati):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "versione", "stato", "seme", "commit", "impronta_codice", "rendimento_annuo", "discesa",
                        "sharpe_oltre_contanti", "esito", "dettagli"])
        commit = subprocess.run(["git", "-C", str(QUI), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        imp = hashlib.sha256(b"".join((QUI / n).read_bytes() for n in ("prova.py", "abbina.py", "universo.py"))).hexdigest()[:12]
        w.writerow([datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), versione, stato, SEME, commit, imp,
                    dati.get("annuo", ""), dati.get("discesa", ""), dati.get("sharpe", ""), dati.get("esito", ""), dati.get("dettagli", "")])


def carica():
    T, _, _ = A.abbina()
    S = A.abbinate(T)
    poche = {a: len(g) for a, g in S.items() if len(g) < 150}
    if poche:
        raise SystemExit(f"meno di 150 abbinate: {poche} - la prova si ferma")
    colonne = sorted(set().union(*[set(g.col) for g in S.values()]))
    Tp, _, _ = A.abbina(solo_pieno=True)
    Sp = A.abbinate(Tp)
    colonne = sorted(set(colonne).union(*[set(g.col) for g in Sp.values()]))
    return S, Sp, Mercato(colonne)


def controllo():
    S, Sp, M = carica()
    P = settimanali(S, {a: g.posti.to_numpy() for a, g in S.items()})
    righe = []
    for a, g in S.items():
        x = g.set_index("col").loc[P[a]].reset_index()
        for i, t in x.iterrows():
            righe.append([a, i + 1, t.simbolo, t.nome, t.settore, int(t.posti), round(float(t.attivo) / 1e6),
                          round(float(t.posti / (t.attivo / 1e6)), 3)])
    z = pd.DataFrame(righe, columns=["anno", "posto", "simbolo", "societa", "settore", "posti", "beni_milioni", "posti_per_milione"])
    z.to_csv(QUI / "scelte.csv", index=False)
    print("scelte per anno", z.groupby("anno").size().to_dict())
    print("settori (due cifre) piu presenti", z.settore.value_counts().head(8).to_dict())
    print("valore mediano posti per milione", z.groupby("anno").posti_per_milione.median().round(2).to_dict())
    print("prime 10 del 2016", z[z.anno == 2016].simbolo.head(10).tolist())
    print("prime 10 del 2024", z[z.anno == 2024].simbolo.head(10).tolist())
    Pp = settimanali(Sp, {a: g.posti.to_numpy() for a, g in Sp.items()})
    print("scelte comuni con il filtro tempo pieno", {a: len(set(P[a]) & set(Pp[a])) for a in P})


def principale():
    S, Sp, M = carica()
    P = settimanali(S, {a: g.posti.to_numpy() for a, g in S.items()})
    spy = M.fondi["SPY"].tot.iloc[1:]
    cont = pd.Series(M.cont, index=M.K).iloc[1:]
    X, I = {}, {}
    for v, cop in VERSIONI.items():
        try:
            X[v], I[v] = simula(M, P, cop)
        except Exception:
            registra(v, "errore", {"dettagli": traceback.format_exc()[-300:]})
            raise
    sh = [E.sharpe(X[v] - cont) for v in VERSIONI]
    shd = [E.sharpe(X[v] - spy) for v in VERSIONI]
    out = {"spy": {"annuo": composto(spy), "discesa": discesa(spy), "sharpe": E.sharpe(spy - cont), "sharpe_252": E.sharpe(spy),
                   "per_anno_composto": {int(a): float((1 + g).prod() - 1) for a, g in spy.groupby(spy.index.year)}}, "versioni": {}}
    for v in VERSIONI:
        x = X[v]
        es = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        gi = giudizio(es)
        dif = E.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        iv = es["in_vigore"]
        ne = min(iv["giorni_efficaci"], len(x))
        m = es["misure"]
        sh_spy = es["confronto_spy"]["misure"]["sharpe"]
        anni = {int(a): float((1 + g).prod() - (1 + cont.reindex(g.index)).prod()) for a, g in x.groupby(x.index.year)}
        d = x - spy
        md = E.misure(d)
        nd = min(dif["in_vigore"]["giorni_efficaci"], len(d))
        info = {k: (w if k not in ("gamba",) else {"media": float(np.mean(w)) if w else None, "minima": float(np.min(w)) if w else None})
                for k, w in I[v].items()}
        out["versioni"][v] = {
            "annuo": composto(x), "discesa": discesa(x), "sharpe_252": E.sharpe(x), "sharpe_oltre_contanti": m["sharpe"],
            "criterio": bool(criterio(x, spy)), "t_robusto": iv["t_robusto"], "t_giorni_veri": m["sharpe"] * math.sqrt(ne / 252),
            "giorni_efficaci": iv["giorni_efficaci"], "giorni": len(x),
            "probabilita_con_sconto": es["esame"]["sconto"]["probabilita"],
            "probabilita_senza_sconto": iv["probabilita"],
            "prob_sharpe_sopra_spy": es["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "prob_sharpe_sopra_spy_giorni_veri": E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=sh_spy),
            "prob_differenza_con_sconto": dif["esame"]["sconto"]["probabilita"],
            "sharpe_differenza": md["sharpe"], "giorni_efficaci_differenza": dif["in_vigore"]["giorni_efficaci"], "giorni_veri_differenza": nd,
            "anni_oltre_contanti_somma": es["per_anno"], "anni_oltre_contanti_composto": anni,
            "anni_in_perdita": gi["anni_in_perdita"], "anni_in_perdita_composto": [a for a, w in anni.items() if not w > 0],
            "anni_conto": {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)},
            "esame": gi["scritta"], "motivi": gi["motivi"], "info": info}
        registra(v, "eseguita", {"annuo": round(composto(x), 5), "discesa": round(discesa(x), 5), "sharpe": round(m["sharpe"], 3),
                                 "esito": gi["scritta"], "dettagli": f"finale {I[v]['finale']:.0f} $, spese {I[v]['spese']:.0f} $"})
    # segnale rimescolato
    rng = np.random.default_rng(SEME)
    passa = superato = 0
    annui = []
    for _ in range(GIRI):
        q = settimanali(S, rimescola(S, rng))
        x, _i = simula(M, q, "SPY")
        passa += criterio(x, spy)
        annui.append(composto(x))
        superato += composto(x) >= composto(X["A"])
    out["rimescolato"] = {"giri": GIRI, "criterio_passa": int(passa), "guadagno_superato_in": int(superato),
                          "annuo_mediano": float(np.median(annui)), "annuo_95": float(np.quantile(annui, .95))}
    # informazioni, non versioni
    extra = {}
    for nome, kw, pk in (("A prestito zero", dict(prestito=0.0), P), ("A prestito cinque volte", dict(prestito=0.15), P),
                         ("A debito compensato dal ricavato", dict(compensato=True), P)):
        x, i = simula(M, pk, "SPY", **kw)
        es = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        extra[nome] = {"annuo": composto(x), "discesa": discesa(x), "criterio": bool(criterio(x, spy)), "esame": giudizio(es)["scritta"]}
    out["informazioni"] = extra
    pd.DataFrame({**{f"versione_{v}": X[v] for v in X}, "SPY": spy, "contanti": cont}).to_csv(QUI / "rendimenti_giornalieri.csv")
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    print("SPY", round(out["spy"]["annuo"], 4), round(out["spy"]["discesa"], 4))
    for v, o in out["versioni"].items():
        print(v, f"annuo {o['annuo']:.4f} discesa {o['discesa']:.4f} sharpe {o['sharpe_oltre_contanti']:.2f} t {o['t_robusto']:.2f}/{o['t_giorni_veri']:.2f} "
              f"p {o['prob_sharpe_sopra_spy']:.3f}/{o['prob_differenza_con_sconto']:.3f} psc {o['probabilita_con_sconto']:.3f} anni- {o['anni_in_perdita']}")
    print("rimescolato", out["rimescolato"])


if __name__ == "__main__":
    controllo() if "--controllo" in sys.argv else principale()
