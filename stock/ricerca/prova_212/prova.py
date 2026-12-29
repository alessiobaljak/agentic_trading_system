"""Prova 212: le tre versioni, la lettura, il segnale rimescolato, il paniere PCEF. Solo 2016-2024.
Lancio dalla radice: python3 -B -m stock.ricerca.prova_212.prova"""
import hashlib, json, sys, warnings
import numpy as np
import pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, misure, prob_non_fortuna
from stock.ricerca.prova_018.conto import soglia_sharpe
from stock.ricerca.rettifiche import correggi, sospetti
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_212.comune import QUI
from stock.ricerca.prova_212.eventi import barre

SEC, FINRA, C_FONDO, C_SPY = 20.6e-6, 0.000166, 0.0005, 0.0002
SEDUTE, GIRI = {"V1": 40, "V2": 20, "V3": 40}, 1000


def dati():
    t = pd.read_csv(QUI / "eventi.csv", parse_dates=["E", "annuncio", "entrata"])
    u = t[t.motivo.isna()].reset_index(drop=True)
    spy_a, spy_r = barre("SPY", "2024-12-31", "all"), barre("SPY", "2024-12-31", "raw")
    giorni = spy_a.index
    chiavi = sorted({(x.sim, x["asof"]) for _, x in u.iterrows()})
    col = {f"{s}|{a}": barre(s, a, "all").c for s, a in chiavi}
    C = pd.DataFrame(col).reindex(giorni)
    R = pd.DataFrame({f"{s}|{a}": barre(s, a, "raw").c for s, a in chiavi}).reindex(giorni)
    strani = [(k, *y) for k in C for y in sospetti(*[z.dropna() for z in (C[k], R[k])])]
    # rettifiche.correggi lavora per simbolo
    C.columns = [k.split("|")[0] for k in C.columns]
    if C.columns.is_unique:
        C = correggi(C, mercato=spy_a.c.pct_change())
    C.columns = list(col)
    u["k"] = [f"{x.sim}|{x['asof']}" for _, x in u.iterrows()]
    u["c"] = [C.columns.get_loc(k) for k in u.k]
    return u, giorni, spy_a.c.to_numpy(), spy_r.c.to_numpy(), C.to_numpy(float), R.ffill().to_numpy(float), strani


def conto(ev, giorni, S, Sr, C, Cf, R, durata, costi=True):
    """ev: lista di (i_entrata, colonna, scambio). Rende la serie giornaliera del conto e le operazioni."""
    n = len(giorni); k = 1.0 if costi else 0.0
    entrate = {}
    for e in sorted(ev, key=lambda z: (z[0], -z[2])):
        entrate.setdefault(e[0], []).append(e)
    spy_q = 1.0 / S[0]; aperti = []; V = np.empty(n); ops = []; V[0] = 1.0
    for i in range(n):
        for p in [p for p in aperti if p[2] <= i]:
            col, q, _, ie, speso = p
            f = q * Cf[i, col]
            netto = f * (1 - k * (C_FONDO + SEC + FINRA / R[i, col]))
            spy_q += netto * (1 - k * C_SPY) / S[i]
            aperti.remove(p); ops.append((ie, i, col, netto / speso - 1))
        for ie, col, _ in entrate.get(i, []):
            if len(aperti) >= 5:
                continue
            tot = spy_q * S[i] + sum(p[1] * Cf[i, p[0]] for p in aperti)
            a = min(0.10 * tot, spy_q * S[i])
            spy_q -= a / S[i]
            netto = a * (1 - k * (C_SPY + SEC + FINRA / Sr[i]))
            q = netto * (1 - k * C_FONDO) / Cf[i, col]
            aperti.append((col, q, min(i + durata, n - 1) if i + durata <= n - 1 else n, i, a))
        V[i] = spy_q * S[i] + sum(p[1] * Cf[i, p[0]] for p in aperti)
    for col, q, _, ie, speso in aperti:          # ancora aperti il 31/12/2024: segnati all'ultimo prezzo
        ops.append((ie, n - 1, col, q * Cf[-1, col] / speso - 1))
    return pd.Series(V, giorni).pct_change().dropna(), ops


def pressione(i_ann, i_E, col, S, Cf):
    a, b = max(i_ann - 1, 0), i_E
    r = Cf[b, col] / Cf[a, col] - 1
    return bool(np.isfinite(r) and r - (S[b] / S[a] - 1) <= -0.03)


def versioni(E, giorni, S, Sr, C, Cf, R):
    """E: tabella con i_ent, c, scambio, i_ann, i_E."""
    tutti = [(x.i_ent, x.c, x.scambio) for x in E.itertuples()]
    premuti = [(x.i_ent, x.c, x.scambio) for x in E.itertuples() if pressione(x.i_ann, x.i_E, x.c, S, Cf)]
    return {v: conto(premuti if v == "V3" else tutti, giorni, S, Sr, C, Cf, R, d) for v, d in SEDUTE.items()}, {"V1": len(tutti), "V2": len(tutti), "V3": len(premuti)}


def lettura(X, spy, c):
    mv = {v: misure(x) for v, x in X.items()}; ms = misure(spy)
    sh = [esame(X[v], contanti=c, sharpe_versioni=None)["misure"]["sharpe"] for v in X]
    e = esame(X["V1"], confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
    iv, m = e["in_vigore"], e["misure"]
    spy_sh = e["confronto_spy"]["misure"]["sharpe"]
    p2 = prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=spy_sh + soglia_sharpe(sh, 3))
    diff = {v: X[v] - spy for v in X}
    shd = [misure(d)["sharpe"] for d in diff.values()]
    ed = esame(diff["V1"], sharpe_versioni=shd, n_versioni=3)
    p3 = ed["esame"]["sconto"]["probabilita"]
    uno = mv["V1"]["annuo_composto"] > ms["annuo_composto"] and mv["V1"]["discesa_max"] >= ms["discesa_max"]
    return dict(c1=bool(uno), c2=bool(p2 >= 0.8), c3=bool(p3 >= 0.8), p2=p2, p3=p3, e=e, ed=ed, sh=sh, shd=shd, mv=mv, ms=ms)


def main():
    warnings.filterwarnings("ignore")
    u, giorni, S, Sr, C, R, strani = dati()
    Cf = pd.DataFrame(C).ffill().to_numpy()
    u["i_ent"] = giorni.get_indexer(u.entrata)
    u["i_ann"] = giorni.searchsorted(u.annuncio)
    u["i_E"] = giorni.searchsorted(u.E, side="right") - 1
    assert (u.i_ent >= 0).all() and (u.i_E < u.i_ent).all()
    spy = pd.Series(S, giorni).pct_change().dropna()
    controlla_serie(spy)
    c = contanti_giornalieri(spy.index)
    V, numero = versioni(u, giorni, S, Sr, C, Cf, R)
    X = {v: V[v][0] for v in V}
    with warnings.catch_warnings():
        L = lettura(X, spy, c)
    lordo = conto([(x.i_ent, x.c, x.scambio) for x in u.itertuples()], giorni, S, Sr, C, Cf, R, 40, costi=False)[0]
    # per evento, contro il paniere PCEF (solo informazione)
    pcef = barre("PCEF", "2024-12-31", "all").c.reindex(giorni).ffill().to_numpy()
    righe = []
    for x in u.itertuples():
        for v, d in (("V1", 40), ("V2", 20)):
            j = min(x.i_ent + d, len(giorni) - 1)
            f, p, s = (Z[j] / Z[x.i_ent] - 1 for Z in (Cf[:, x.c], pcef, S))
            righe.append(dict(versione=v, sim=x.sim, E=x.E.date(), entrata=x.entrata.date(), fondo=f, pcef=p, spy=s, meno_pcef=f - p, meno_spy=f - s,
                              premuto=pressione(x.i_ann, x.i_E, x.c, S, Cf)))
    ev = pd.DataFrame(righe); ev.to_csv(QUI / "risultati" / "per_evento.csv", index=False)
    pd.DataFrame({**X, "SPY": spy}).to_csv(QUI / "risultati" / "serie.csv")
    # segnale rimescolato
    rng = np.random.default_rng(212); n = len(giorni); conta = dict(c1=0, tre=0, c2=0, c3=0); annui = []
    for g in range(GIRI):
        E = u.copy(); ie, ia, iE = E.i_ent.to_numpy().copy(), E.i_ann.to_numpy().copy(), E.i_E.to_numpy().copy()
        for k, x in enumerate(E.itertuples()):
            for _ in range(1000):
                sp = int(rng.integers(60, 251)) * int(rng.choice([-1, 1])); j = x.i_ent + sp
                if 0 <= j and j + 40 <= n - 1 and x.i_ann + sp >= 1 and np.isfinite(C[j, x.c]):
                    break
            else:
                raise RuntimeError("evento senza spostamenti validi " + x.sim)
            ie[k] += sp; ia[k] += sp; iE[k] += sp
        E["i_ent"], E["i_ann"], E["i_E"] = ie, ia, iE
        W = versioni(E, giorni, S, Sr, C, Cf, R)[0]
        l = lettura({v: W[v][0] for v in W}, spy, c)
        conta["c1"] += l["c1"]; conta["c2"] += l["c2"]; conta["c3"] += l["c3"]; conta["tre"] += l["c1"] and l["c2"] and l["c3"]
        annui.append(l["mv"]["V1"]["annuo_composto"])
        if g % 200 == 0:
            print("giro", g, flush=True, file=sys.stderr)
    # registro delle versioni
    R_ = []
    for v in X:
        m = L["mv"][v]; e = esame(X[v], confronto=spy, contanti=c, sharpe_versioni=L["sh"], n_versioni=3)
        par = dict(sedute=SEDUTE[v], filtro="pressione 3 punti" if v == "V3" else "nessuno", peso=0.10, massimo=5)
        ops = V[v][1]; anni = {a: float((1 + z).prod() - 1) for a, z in X[v].groupby(X[v].index.year)}
        R_.append(dict(ora_utc=pd.Timestamp.now(tz="UTC").isoformat(timespec="seconds"), prova=212, versione=v, parametri=json.dumps(par),
                       impronta=hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], scala="giorno", seme=212,
                       eventi=numero[v], operazioni=len(ops), annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"],
                       sharpe_oltre_contanti=e["misure"]["sharpe"], spy_annuo=L["ms"]["annuo_composto"], spy_discesa=L["ms"]["discesa_max"],
                       spy_sharpe=L["ms"]["sharpe"], medio_operazione=float(np.mean([o[3] for o in ops])), t_robusto=e["in_vigore"]["t_robusto"],
                       anni=json.dumps({str(a): round(z, 4) for a, z in anni.items()})))
    f = QUI / "varianti.csv"
    pd.DataFrame(R_).to_csv(f, mode="a", header=not f.exists(), index=False)
    anni_spy = {a: float((1 + z).prod() - 1) for a, z in spy.groupby(spy.index.year)}
    ris = dict(numero=numero, c1=L["c1"], c2=L["c2"], c3=L["c3"], p2=L["p2"], p3=L["p3"], sh=L["sh"], shd=L["shd"],
               p2_esame_senza_sconto=L["e"]["confronto_spy"]["probabilita_di_battere_lo_spy"], p_sconto_contro_zero=L["e"]["esame"]["sconto"]["probabilita"],
               motivi_esame_intero=L["e"]["esame"]["motivi"], mv=L["mv"], spy=L["ms"], rimescolato=conta, giri=GIRI,
               rimescolato_annuo_v1=dict(media=float(np.mean(annui)), q05=float(np.quantile(annui, .05)), q95=float(np.quantile(annui, .95)),
                                         sopra_v1=float(np.mean(np.array(annui) >= L["mv"]["V1"]["annuo_composto"]))),
               annuo_v1_senza_costi=misure(lordo)["annuo_composto"], anni_spy=anni_spy,
               anni={v: {a: float((1 + z).prod() - 1) for a, z in X[v].groupby(X[v].index.year)} for v in X},
               per_evento={v: z[["fondo", "meno_pcef", "meno_spy"]].agg(["mean", "median"]).to_dict() | {"vinte_pcef": float((z.meno_pcef > 0).mean()), "n": len(z)} for v, z in
                           [("V1", ev[ev.versione == "V1"]), ("V2", ev[ev.versione == "V2"]), ("V3", ev[(ev.versione == "V1") & ev.premuto])]},
               strani=strani)
    (QUI / "risultati" / "lettura.json").write_text(json.dumps(ris, indent=1, default=float))
    print(numero, "c1", L["c1"], "c2", round(L["p2"], 3), "c3", round(L["p3"], 3), "rimescolato", conta)
    for v in X:
        print(v, {k: round(L["mv"][v][k], 4) for k in ("annuo_composto", "discesa_max", "sharpe", "volatilita")}, "operazioni", len(V[v][1]))
    print("SPY", {k: round(L["ms"][k], 4) for k in ("annuo_composto", "discesa_max", "sharpe", "volatilita")}, "strani", len(strani))


if __name__ == "__main__":
    (QUI / "risultati").mkdir(exist_ok=True)
    main()
