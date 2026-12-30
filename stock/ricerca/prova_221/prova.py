"""Prova 221: il conto da 10.000 $, le tre versioni, i 100 giri con il segnale rimescolato e la lettura (REGOLE.md, AMBIGUITA.md). Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_221.prova"""
import csv, hashlib, json, warnings
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_221.eventi import carica, eventi
from stock.ricerca.prova_221.pannello import spy as leggi_spy

QUI = Path(__file__).resolve().parent; RIS = QUI / "risultati_bis"
BASE = 10000.0
SEC, FINRA, FINRA_MAX = 20.60e-6, 0.000166, 8.30
S100, SALTRE, SSPY = 0.0002, 0.0005, 0.0002
PRESTITO = 0.03
VERSIONI = {"A": dict(N=40, coperta=True), "B": dict(N=10, coperta=True), "C": dict(N=40, coperta=False)}


def tasse(valore, azioni):
    """SEC sul controvalore venduto, FINRA sulle azioni vendute con il massimo per ordine."""
    return float((valore * SEC + np.minimum(azioni * FINRA, FINRA_MAX)).sum())


class Dati:
    def __init__(self, cal, u, M, s):
        self.cal, self.s = cal, s
        self.C, self.O, self.CR = (M[k].to_numpy("float64") for k in ("C", "O", "CR"))
        self.Cf = pd.DataFrame(self.C).ffill().to_numpy(); self.CRf = pd.DataFrame(self.CR).ffill().to_numpy()
        T, J = self.C.shape
        self.ultima = np.array([np.flatnonzero(np.isfinite(self.C[:, j]))[-1] for j in range(J)])
        self.spread = np.full((T, J), SALTRE); top = u[u.posto <= 100]; self.spread[top.i.to_numpy(), top.j.to_numpy()] = S100
        so, sc, sor, scr = (s[k].to_numpy("float64") for k in ("O", "C", "OR", "CR"))
        self.so, self.sc, self.sor, self.scr = so, sc, sor, scr
        adj = np.r_[1.0, sc[1:] / sc[:-1]]
        self.div = np.r_[0.0, scr[:-1] * adj[1:] - scr[1:]]            # dividendo per quota dello SPY (rendimento totale meno prezzo)
        self.giorni = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]


def conto(D, i_ev, j_ev, N, coperta, costi=True):
    """Un conto da 10.000 $. i_ev, j_ev: seduta d'entrata e serie di ogni evento. Rende la serie giornaliera e i contorni."""
    T = len(D.cal); k = 1.0 if costi else 0.0
    per_giorno = [[] for _ in range(T)]
    for i, j in zip(i_ev, j_ev): per_giorno[i].append(j)
    cassa, ns, sl = BASE, 0, 0.0                                       # ns: quote SPY vendute; sl: valore SPY comprato (versione C)
    J = np.empty(0, int); V = np.empty(0); F = np.empty(0, int); mark = np.empty(0)   # serie, valore, seduta d'uscita, ultimo prezzo corretto visto
    E = np.full(T, BASE); c = dict(margine=0, spariti=0, senza_barra_uscita=0, costi=0.0, prestito=0.0, scambi=0.0, lordo=[], cassa_propria=[], aperte=[], max_aperte=0)

    def scambia(delta, t, prezzo_grezzo):
        """delta: dollari comprati (+) o venduti (-) per serie J. Rende il costo."""
        vend = np.maximum(-delta, 0)
        costo = float((np.abs(delta) * D.spread[t, J]).sum()) + tasse(vend[vend > 0], vend[vend > 0] / prezzo_grezzo[vend > 0])
        c["scambi"] += float(np.abs(delta).sum()); c["costi"] += k * costo
        return k * costo

    def copri(nuovo, t, prezzo):
        """Porta lo scoperto SPY a `nuovo` quote intere al prezzo grezzo `prezzo`."""
        nonlocal cassa, ns
        d = nuovo - ns
        if d == 0: return
        v = abs(d) * prezzo; costo = v * SSPY + (tasse(np.array([v]), np.array([d])) if d > 0 else 0.0)
        cassa += d * prezzo - k * costo; ns = nuovo; c["costi"] += k * costo; c["scambi"] += v

    for t in range(1, T):
        # 1. la notte
        if len(J):
            o = D.O[t, J]; ha = np.isfinite(o)
            V[ha] *= o[ha] / mark[ha]; mark[ha] = o[ha]
        if ns:
            prestito = PRESTITO * ns * D.scr[t - 1] * D.giorni[t] / 360
            cassa -= ns * D.div[t] + k * prestito; c["prestito"] += k * prestito
        if sl: sl *= D.so[t] / D.sc[t - 1]
        # 2. apertura: titoli spariti, entrate, pesi
        if len(J):
            via = D.ultima[J] < t
            if via.any():
                c["spariti"] += int(via.sum())
                d = np.where(via, -V, 0.0); cassa += -d.sum() - scambia(d, t, D.CRf[t - 1, J])
                J, V, F, mark = J[~via], V[~via], F[~via], mark[~via]
        nuovi = np.array(per_giorno[t], int)
        if len(nuovi):
            J = np.r_[J, nuovi]; V = np.r_[V, np.zeros(len(nuovi))]; F = np.r_[F, np.full(len(nuovi), t + N - 1)]; mark = np.r_[mark, D.O[t, nuovi]]
        Et = cassa + V.sum() + sl - ns * D.sor[t]
        if len(J):
            ha = np.isfinite(D.O[t, J]); peso = min(0.05, 1 / len(J))
            d = np.where(ha, peso * Et - V, 0.0); cassa -= d.sum() + scambia(d, t, D.CRf[t, J]); V = V + d
        if coperta:
            copri(int(round(V.sum() / D.sor[t])), t, D.sor[t])
        else:
            voluto = max(cassa + V.sum() + sl - V.sum(), 0.0); d = voluto - sl
            costo = k * (abs(d) * SSPY + (tasse(np.array([-d]), np.array([-d / D.sor[t]])) if d < 0 else 0.0))
            cassa -= d + costo; sl = voluto; c["costi"] += costo; c["scambi"] += abs(d)
        c["max_aperte"] = max(c["max_aperte"], len(J))
        # 3. la seduta
        if len(J):
            cl = D.C[t, J]; ha = np.isfinite(cl)
            V[ha] *= cl[ha] / mark[ha]; mark[ha] = cl[ha]
        if sl: sl *= D.sc[t] / D.so[t]
        # 4. uscite alla chiusura
        if len(J):
            esce = (F <= t) & np.isfinite(D.C[t, J])
            c["senza_barra_uscita"] += int(((F == t) & ~np.isfinite(D.C[t, J])).sum())
            if esce.any():
                d = np.where(esce, -V, 0.0); cassa += -d.sum() - scambia(d, t, D.CRf[t, J])
                J, V, F, mark = J[~esce], V[~esce], F[~esce], mark[~esce]
                if coperta:
                    copri(int(round(V.sum() / D.scr[t])), t, D.scr[t])
                else:
                    voluto = max(cassa + sl, 0.0); d = voluto - sl; costo = k * abs(d) * SSPY
                    cassa -= d + costo; sl = voluto; c["costi"] += costo; c["scambi"] += abs(d)
        corto = ns * D.scr[t]; E[t] = cassa + V.sum() + sl - corto
        richiesto = 0.25 * (V.sum() + sl) + (max(0.30 * corto, 5.0 * ns) if ns else 0.0)
        c["margine"] += int(richiesto > E[t] or E[t] <= 0)
        c["lordo"].append((V.sum() + sl) / E[t]); c["cassa_propria"].append((E[t] - V.sum() - sl) / E[t]); c["aperte"].append(len(J))
    x = pd.Series(E, D.cal).pct_change().fillna(0.0)
    for n in ("lordo", "cassa_propria", "aperte"): c[n] = float(np.mean(c[n]))
    c["finale"] = float(E[-1]); c["costi_annui"] = c["costi"] / E.mean() / (T / 252); c["prestito_annuo"] = c["prestito"] / E.mean() / (T / 252)
    return x, c


def composto(x): return float((1 + x).prod() ** (es.GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + x.to_numpy())]; return float((eq / np.maximum.accumulate(eq) - 1).min())


def criterio1(x, spy): return composto(x) > composto(spy) and discesa(x) >= discesa(spy)


def registra(righe):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(righe[0]))
        if nuovo: w.writeheader()
        w.writerows(righe)


def riga(variante, parametri, **extra):
    p = json.dumps(parametri, sort_keys=True)
    commit = ""                                                        # «niente git» nell'incarico della 221 bis
    base = dict(ora_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), prova="221 bis", variante=variante, parametri=p, impronta=hashlib.sha256(p.encode()).hexdigest()[:12],
                scala="giornaliera", commit=commit, seme="", operazioni="", giorni="", rendimento="", rendimento_spy="", discesa="", discesa_spy="", sharpe_oltre_contanti="", esito="", note="")
    return {**base, **extra}


def main():
    RIS.mkdir(exist_ok=True)
    cal, u, M = carica(); s = leggi_spy(); D = Dati(cal, u, M, s)
    ev, conta = eventi(cal, u, M)
    if ev.entrata.dt.year.value_counts().min() < 100 or len(ev) < 1500: raise SystemExit("FERMA: sotto il minimo di eventi di REGOLE_BIS.md")
    print("eventi", len(ev), ev.entrata.dt.year.value_counts().sort_index().to_dict())
    spy = s.C.pct_change().fillna(0.0); vault.controlla_serie(spy); cont = contanti_giornalieri(cal)
    X, K = {}, {}
    try:
        for v, p in VERSIONI.items():
            X[v], K[v] = conto(D, ev.i.to_numpy(), ev.j.to_numpy(), **p)
    except Exception as ex:
        registra([riga(v, p, esito="errore", note=repr(ex)[:200])]); raise
    pd.DataFrame({**X, "SPY": spy, "contanti": cont}).to_csv(RIS / "serie.csv.gz")
    oltre = {v: es.sharpe(X[v] - cont) for v in X}
    diff = {v: X[v] - spy for v in X}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        esami = {v: es.esame(X[v], confronto=spy, contanti=cont, sharpe_versioni=list(oltre.values()), n_versioni=3) for v in X}
        ed = {v: es.esame(diff[v], sharpe_versioni=[es.sharpe(d) for d in diff.values()], n_versioni=3) for v in X}
    T = {}
    for v in X:
        e = esami[v]; iv = e["in_vigore"]; an = lambda x: (1 + x).groupby(x.index.year).prod() - 1
        T[v] = dict(annuo=composto(X[v]), spy_annuo=composto(spy), discesa=discesa(X[v]), spy_discesa=discesa(spy), sharpe=es.sharpe(X[v]), sharpe_oltre_contanti=oltre[v],
                    spy_sharpe_oltre_contanti=es.sharpe(spy - cont), t_robusto=iv["t_robusto"], p_fortuna=iv["probabilita"], p_sconto=e["esame"]["sconto"]["probabilita"],
                    p_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=ed[v]["esame"]["sconto"]["probabilita"],
                    anni_in_perdita_oltre_contanti=e["esame"]["anni_non_positivi"], criterio1=bool(criterio1(X[v], spy)), giudizio=giudizio(e)["scritta"],
                    per_anno={int(a): round(float(z), 4) for a, z in an(X[v]).items()}, per_anno_oltre={int(a): round(float(z), 4) for a, z in e["per_anno_composto"].items()},
                    per_anno_spy={int(a): round(float(z), 4) for a, z in an(spy).items()},
                    anni_in_perdita_composti=[int(a) for a, z in (an(X[v]) - an(cont)).items() if not z > 0],
                    per_anno_composto_meno_interessi={int(a): round(float(z), 4) for a, z in (an(X[v]) - an(cont)).items()}, **{a: (round(b, 4) if isinstance(b, float) else b) for a, b in K[v].items()})
    # segnale rimescolato
    amm = u.dropna(subset=["cik"]); amm = amm[np.isfinite(D.O[amm.i.to_numpy(), amm.j.to_numpy()])]
    per_i = {i: g.to_numpy() for i, g in amm.groupby("i").j}
    giri = []
    for seme in range(100):
        rng = np.random.default_rng(seme); jj = np.array([rng.choice(per_i[i]) for i in ev.i.to_numpy()])
        x, _ = conto(D, ev.i.to_numpy(), jj, **VERSIONI["A"])
        giri.append(dict(seme=seme, annuo=composto(x), discesa=discesa(x), sharpe=es.sharpe(x), passa=bool(criterio1(x, spy))))
    g = pd.DataFrame(giri); g.to_csv(RIS / "rimescolati.csv", index=False)
    # voce 2.02: rendimento medio per evento meno SPY, N = 40
    fine = np.minimum(ev.i.to_numpy() + 39, len(cal) - 1)
    ecc = D.Cf[fine, ev.j.to_numpy()] / D.O[ev.i.to_numpy(), ev.j.to_numpy()] - D.sc[fine] / D.so[ev.i.to_numpy()]
    q = pd.DataFrame({"v202": ev.v202.to_numpy(), "anno": ev.entrata.dt.year.to_numpy(), "eccesso": ecc})
    gruppi = {("con 2.02" if a else "senza 2.02"): dict(n=len(z), media=float(z.eccesso.mean()), mediana=float(z.eccesso.median()), quota_sopra=float((z.eccesso > 0).mean())) for a, z in q.groupby("v202")}
    q.groupby(["anno", "v202"]).eccesso.agg(["size", "mean"]).to_csv(RIS / "eventi_per_anno_e_voce.csv")
    a = T["A"]
    lettura = dict(c1=a["criterio1"], c2=bool(a["p_sopra_spy"] >= 0.8 and a["p_differenza"] >= 0.8), c3=bool(g.passa.sum() <= 5), c3_passano=int(g.passa.sum()),
                   c4=bool(giudizio(esami["A"])["passa"]), esame=giudizio(esami["A"])["scritta"])
    lettura["passa"] = all(lettura[n] for n in ("c1", "c2", "c3", "c4"))
    mescolati = dict(annuo_mediano=float(g.annuo.median()), annuo_min=float(g.annuo.min()), annuo_max=float(g.annuo.max()), sopra_A=int((g.annuo >= a["annuo"]).sum()), discesa_mediana=float(g.discesa.median()))
    (RIS / "misure.json").write_text(json.dumps(dict(versioni=T, lettura=lettura, rimescolati=mescolati, voce202=gruppi, conteggi=conta), indent=1, default=float))
    registra([riga(v, VERSIONI[v], operazioni=len(ev), giorni=len(X[v]), rendimento=round(t["annuo"], 5), rendimento_spy=round(t["spy_annuo"], 5), discesa=round(t["discesa"], 5), discesa_spy=round(t["spy_discesa"], 5),
                   sharpe_oltre_contanti=round(t["sharpe_oltre_contanti"], 4), esito=("passa" if lettura["passa"] else "non passa") if v == "A" else "informazione", note=t["giudizio"]) for v, t in T.items()]
             + [riga("A rimescolata", dict(VERSIONI["A"], giri=100), seme="0-99", operazioni=len(ev), rendimento=round(mescolati["annuo_mediano"], 5), discesa=round(mescolati["discesa_mediana"], 5), esito="controllo",
                     note=f"criterio 1 passa in {lettura['c3_passano']} giri su 100")])
    for v, t in T.items():
        print(f"{v}: annuo {t['annuo']:.4f} spy {t['spy_annuo']:.4f} disc {t['discesa']:.3f}/{t['spy_discesa']:.3f} shOC {t['sharpe_oltre_contanti']:.2f}/{t['spy_sharpe_oltre_contanti']:.2f} p>spy {t['p_sopra_spy']:.3f} pdiff {t['p_differenza']:.3f} t {t['t_robusto']:.2f} p {t['p_sconto']:.3f} neg {t['anni_in_perdita_oltre_contanti']}")
    print("lettura", lettura); print("rimescolati", {k: round(v, 4) for k, v in mescolati.items()}); print("2.02", gruppi)


if __name__ == "__main__":
    main()
