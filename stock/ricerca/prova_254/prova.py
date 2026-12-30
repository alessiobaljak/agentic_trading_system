"""Prova 254: le tre versioni, la lettura scritta prima e i 100 rimescolati. Richiede liste.py (eventi.csv, dati/p254/pannello.pkl).
Uso: python3 -m stock.ricerca.prova_254.prova  ->  varianti.csv, finestre.csv, rimescolati.csv, lettura.json"""
import csv, hashlib, json, math, time
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_254 import liste as l
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.scarica_opzioni import chiedi

Q, P = l.Q, l.P
COMM, SEC, TAF, TAF_MAX, PRESTITO, DEBITO, QUOTA, CASSA, SEME = 0.0043, 20.60e-6, 0.000166, 8.30, 0.03, 0.0675, 0.40, 10000.0, 254


def aste(o, ev):
    """Prezzi d'asta grezzi nei giorni di entrata e uscita: entranti, uscenti, gruppo del caso, SPY."""
    f = P / "aste.parquet"
    if f.exists(): return pd.read_parquet(f)
    giorni = {}
    for e in ev.itertuples():
        k = set(e.entranti.split()) | set(e.uscenti.split()) | (set(e.pool_caso.split()) if e.tipo == "msci" else set())
        for g in (e.entrata, e.ribilanciamento): giorni.setdefault(g, set()).update(k)
    R = []
    for g, K in sorted(giorni.items()):
        mappa = {o["simbolo"][k]: k for k in sorted(K)}; mappa["SPY"] = "SPY"; rimasti = sorted(mappa)
        for asof in (None, g):                                                     # prima il simbolo di oggi, poi quello di quel giorno
            if not rimasti: break
            tok, visti = None, set()
            while True:
                par = dict(symbols=",".join(rimasti), start=g, end=f"{g}T23:59:00Z", limit=10000, feed="sip")
                if asof: par["asof"] = asof
                if tok: par["page_token"] = tok
                j = chiedi("v2/stocks/auctions", par); time.sleep(1.1)
                for s, L in (j.get("auctions") or {}).items():
                    for r in L:
                        if r["d"] != g: continue
                        R.append(dict(g=g, k=mappa[s], giro=0 if asof is None else 1, ap=scegli(r.get("o"))[0], ch=scegli([x for x in (r.get("c") or []) if x["t"][:10] == g])[0])); visti.add(s)
                tok = j.get("next_page_token")
                if not tok: break
            rimasti = [s for s in rimasti if s not in visti]
    d = pd.DataFrame(R); d.to_parquet(f); return d


class Mercato:
    def __init__(self, o, A):
        T = o["T"]; self.cal = o["cal"]; self.col = {k: j for j, k in enumerate(T["c_a"].columns)}
        self.C = T["c_a"].ffill().to_numpy(); self.CR = T["c_r"].ffill().to_numpy(); self.O = T["o_a"].to_numpy(); self.viva = T["c_a"].notna().to_numpy()
        with np.errstate(invalid="ignore"): self.F = (T["c_a"] / T["c_r"]).ffill().to_numpy()
        d = T["dollari"].rolling(63, min_periods=1).mean().shift(1); self.cento = d.rank(axis=1, ascending=False).to_numpy() <= 100
        y = l.spy_yahoo(); f = y.Adj / y.Close; self.so = (y.Open * f).reindex(self.cal).to_numpy(); self.sc = y.Adj.reindex(self.cal).to_numpy(); self.sraw = y.Close.reindex(self.cal).to_numpy(); self.sf = f.reindex(self.cal).to_numpy()
        self.sprec = float(y.Adj.loc[:"2015-12-31"].iloc[-1]); self.sprec_raw = float(y.Close.loc[:"2015-12-31"].iloc[-1])
        self.A = {(r.g, r.k): (r.ap, r.ch) for r in A.sort_values("giro", ascending=False).itertuples()}; self.barre = {}

    def prezzo(self, i, k, lato):
        """(prezzo corretto, prezzo grezzo, scarto) all'apertura ('ap') o alla chiusura ('ch') del giorno i."""
        g = str(self.cal[i].date())
        if k == "SPY":
            f = self.sf[i]; barra = (self.so[i] / f) if lato == "ap" else self.sraw[i]; scarto = 0.0002
        else:
            j = self.col[k]; f = self.F[i, j]; barra = self.O[i, j] / f if lato == "ap" else self.CR[i, j]; scarto = 0.0002 if self.cento[i, j] else 0.0005
        a = self.A.get((g, k), (None, None))[0 if lato == "ap" else 1]
        if a is not None and a > 0 and abs(a / barra - 1) < 0.10: return a * f, a, 0.0
        self.barre[(g, k, lato)] = True
        return barra * f, barra, scarto


def costo(valore, grezzo, scarto, vendita):
    n = abs(valore) / grezzo; c = n * COMM + abs(valore) * scarto
    if vendita: c += abs(valore) * SEC + min(n * TAF, TAF_MAX)
    return c


def simula(M, finestre, prestito=PRESTITO, compensato=False):
    """finestre = lista di (entrata, uscita, entranti, uscenti)."""
    cal = M.cal; ent = {cal.get_loc(pd.Timestamp(a)): (cal.get_loc(pd.Timestamp(b)), L, S) for a, b, L, S in finestre}
    cassa = 0.0; spy = CASSA / M.sprec; cassa -= costo(CASSA, M.sprec_raw, 0.0, False); pos = {}; fine = None; prima = CASSA; ultimo = cal[0] - pd.Timedelta(days=4)
    debito = corto = ricavo = 0.0; out = np.empty(len(cal)); info = dict(corte_previste=0, corte_non_aperte=0, margine=0, senza_barra=0)

    def scambia_spy(valore, i, lato):                                               # valore > 0 compra
        nonlocal spy, cassa
        p, g, s = M.prezzo(i, "SPY", lato); spy += valore / p; cassa -= valore + costo(valore, g, s, valore < 0)

    for i in range(len(cal)):
        giorni = (cal[i] - ultimo).days; ultimo = cal[i]
        cassa -= debito * DEBITO * giorni / 360 + corto * prestito * giorni / 365
        if i in ent:
            fine, L, S = ent[i]
            E0 = cassa + spy * M.prezzo(i, "SPY", "ap")[0]; vivi = lambda X: [k for k in X if M.viva[i, M.col[k]] and M.O[i, M.col[k]] > 0]
            L2, S2 = vivi(L), vivi(S); info["senza_barra"] += len(L) - len(L2) + len(S) - len(S2)
            scambia_spy(-QUOTA * E0, i, "ap")
            for k in L2:
                p, g, s = M.prezzo(i, k, "ap"); v = QUOTA * E0 / len(L2); pos[k] = pos.get(k, 0) + v / p; cassa -= v + costo(v, g, s, False)
            ricavo = 0.0; info["corte_previste"] += len(S2)
            for k in S2:
                p, g, s = M.prezzo(i, k, "ap"); n = math.floor(QUOTA * prima / len(S2) / M.CR[i - 1, M.col[k]])
                if n < 1: info["corte_non_aperte"] += 1; continue
                v = n * g; pos[k] = pos.get(k, 0) - v / p; cassa += v - costo(v, g, s, True); ricavo += v
        if fine == i:
            for k, q in list(pos.items()):
                p, g, s = M.prezzo(i, k, "ch") if M.viva[i, M.col[k]] else (M.C[i, M.col[k]], M.CR[i, M.col[k]], 0.0005)
                v = q * p; cassa += v - costo(v, g, s, q > 0)
            pos = {}; scambia_spy(cassa, i, "ch"); fine = None; ricavo = 0.0
            scambia_spy(cassa, i, "ch") if abs(cassa) > 0.01 else None               # spese dell'acquisto
        lunghi = sum(q * M.C[i, M.col[k]] for k, q in pos.items() if q > 0); corti = {k: -q * M.C[i, M.col[k]] for k, q in pos.items() if q < 0}
        vs = spy * M.sc[i]; val = cassa + vs + lunghi - sum(corti.values()); out[i] = val / prima - 1; prima = val
        corto = sum(corti.values()); debito = max(0.0, vs + lunghi - val - (ricavo if compensato else 0.0)) if pos else 0.0
        richiesto = (0.30 * vs + 0.25 * lunghi if pos else 0.0)
        for k, v in corti.items():
            g = M.CR[i, M.col[k]]; n = v / g; richiesto += max(2.5 * n, v) if g < 5 else max(5 * n, 0.30 * v)
        if pos and val < richiesto: info["margine"] += 1
    return pd.Series(out, index=cal), info


def discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy())]); return float((eq / np.maximum.accumulate(eq) - 1).min())


def composto(x): return float(np.prod(1 + x.to_numpy()) ** (252 / len(x)) - 1)


TOLL_DISCESA = 1e-6          # arrotondamento: meno di un centesimo su 10.000 $ (vedi AMBIGUITA 30, corretto dopo il primo giro)


def criterio1(x, spy): return bool(composto(x) > composto(spy) and discesa(x) >= discesa(spy) - TOLL_DISCESA)


def registra(v, par, giorni, operazioni, mis, esito, note):
    f = Q / "varianti.csv"; nuovo = not f.exists()
    codice = hashlib.sha1(b"".join((Q / n).read_bytes() for n in ("liste.py", "prova.py"))).hexdigest()[:10]
    with f.open("a", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        if nuovo: w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "impronta_regole", "impronta_codice", "seme", "giorni", "operazioni", "misure", "esito", "note"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), "254", v, json.dumps(par), hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "1 giorno",
                    hashlib.sha1((Q / "REGOLE.md").read_bytes()).hexdigest()[:10], codice, SEME, giorni, operazioni, json.dumps(mis), esito, note])


def finestre(ev, tipi, corti):
    return [(e.entrata, e.ribilanciamento, e.entranti.split(), e.uscenti.split() if corti else []) for e in ev.itertuples() if e.tipo in tipi]


def main():
    o = pd.read_pickle(P / "pannello.pkl"); ev = pd.read_csv(Q / "eventi.csv"); M = Mercato(o, aste(o, ev))
    y = l.spy_yahoo(); spy = y.Adj.pct_change().reindex(M.cal); con = contanti_giornalieri(M.cal)
    V = {"V1": (("msci",), False), "V2": (("msci",), True), "V3": (("msci", "sp"), False)}
    X, I, W = {}, {}, {}
    for v, (tipi, corti) in V.items():
        W[v] = finestre(ev, tipi, corti); M.barre = {}; X[v], I[v] = simula(M, W[v]); I[v]["prezzi_da_barra"] = len(M.barre)
    ecc = {v: E.sharpe(X[v] - con) for v in V}; dif = {v: E.sharpe(X[v] - spy) for v in V}
    R = {}
    for v in V:
        x = X[v]; e = E.esame(x, spy, contanti=con, sharpe_versioni=list(ecc.values()), n_versioni=3); g = giudizio(e)
        d = E.esame(x - spy, sharpe_versioni=list(dif.values()), n_versioni=3)
        iv = e["in_vigore"]; m = e["misure"]; n = min(iv["giorni_efficaci"], len(x)); ms = e["confronto_spy"]["misure"]
        anni = {int(a): float(np.prod(1 + s) - np.prod(1 + con[s.index])) for a, s in x.groupby(x.index.year)}
        primo = pd.Timestamp(W[v][0][0]); xx, ss = x[primo:], spy[primo:]
        R[v] = dict(annuo=composto(x), spy=composto(spy), discesa=discesa(x), discesa_spy=discesa(spy), sharpe=E.sharpe(x), sharpe_oltre=m["sharpe"], sharpe_spy_oltre=ms["sharpe"],
                    criterio1=criterio1(x, spy), p_battere=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=d["esame"]["sconto"]["probabilita"],
                    p_battere_giorni_veri=E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=ms["sharpe"]),
                    t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=len(x), t_giorni_veri=m["sharpe"] * math.sqrt(n / 252), p_sconto=e["esame"]["sconto"]["probabilita"],
                    esame=g["scritta"], anni_perdita_somma=g["anni_in_perdita"], anni_perdita_composto=[a for a, z in anni.items() if not z > 0],
                    anni_contro_spy={int(a): round(float(np.prod(1 + s) - np.prod(1 + spy[s.index])), 4) for a, s in x.groupby(x.index.year)},
                    dal_primo_evento=dict(annuo=composto(xx), spy=composto(ss), discesa=discesa(xx), discesa_spy=discesa(ss)), valore_finale=float(CASSA * np.prod(1 + x)), valore_finale_spy=float(CASSA * np.prod(1 + spy)), info=I[v])
    # accanto, solo informazione (V2): prestito zero e debito compensato dal ricavato
    for nome, kw in (("V2_prestito_zero", dict(prestito=0.0)), ("V2_debito_compensato", dict(compensato=True))):
        x, _ = simula(M, W["V2"], **kw); R[nome] = dict(annuo=composto(x), discesa=discesa(x), sharpe=E.sharpe(x), criterio1=criterio1(x, spy))
    # 3: azioni a caso
    rng = np.random.default_rng(SEME); ms_ = ev[ev.tipo == "msci"]; caso = []; y1 = composto(X["V1"])
    for giro in range(100):
        F = []
        for e in ms_.itertuples():
            pool = sorted(e.pool_caso.split()); n = min(len(e.entranti.split()), len(pool)); F.append((e.entrata, e.ribilanciamento, list(rng.choice(pool, n, replace=False)), []))
        x, _ = simula(M, F); caso.append(dict(giro=giro, annuo=composto(x), discesa=discesa(x), criterio1=criterio1(x, spy), rende_piu_di_v1=composto(x) >= y1))
    c = pd.DataFrame(caso); c.to_csv(Q / "rimescolati.csv", index=False)
    pool_n = [(len(e.entranti.split()), len(e.pool_caso.split())) for e in ms_.itertuples()]
    R["caso"] = dict(passano_criterio1=int(c.criterio1.sum()), annuo_mediano=float(c.annuo.median()), annuo_min=float(c.annuo.min()), annuo_max=float(c.annuo.max()), rendono_quanto_v1=int(c.rende_piu_di_v1.sum()),
                     eventi_con_gruppo_piccolo=int(sum(p <= n for n, p in pool_n)), entranti_e_gruppo=pool_n)
    # finestra per finestra: conto contro SPY dalla chiusura prima dell'entrata alla chiusura dell'uscita
    T = []
    for tipo in ("msci", "sp"):
        for e in ev[ev.tipo == tipo].itertuples():
            a, b = pd.Timestamp(e.entrata), pd.Timestamp(e.ribilanciamento); r = dict(tipo=tipo, ribilanciamento=e.ribilanciamento, entrata=e.entrata, entranti=len(e.entranti.split()), uscenti=len(e.uscenti.split()))
            rs = float(np.prod(1 + spy[a:b]) - 1); r["spy"] = rs
            for v in (("V1", "V2", "V3") if tipo == "msci" else ("V3",)): r[v + "_meno_spy"] = float(np.prod(1 + X[v][a:b]) - 1) - rs
            T.append(r)
    T = pd.DataFrame(T).sort_values("ribilanciamento"); T.to_csv(Q / "finestre.csv", index=False)
    t = T[T.tipo == "msci"].V1_meno_spy; nov = T[(T.tipo == "msci") & (T.ribilanciamento.str.startswith("2020-11"))].V1_meno_spy.sum()
    R["eventi_V1"] = dict(n=len(t), positivi=int((t > 0).sum()), somma=float(t.sum()), media=float(t.mean()), mediana=float(t.median()), t_eventi=float(t.mean() / t.std() * math.sqrt(len(t))), novembre_2020=float(nov), somma_senza_novembre_2020=float(t.sum() - nov))
    passa = R["V1"]["criterio1"] and R["V1"]["p_battere"] >= .8 and R["V1"]["p_differenza"] >= .8 and R["caso"]["passano_criterio1"] <= 5 and R["V1"]["esame"] == "esame intero: passa"
    R["lettura_V1_passa"] = bool(passa)
    for v, (tipi, corti) in V.items():
        r = R[v]; mis = {k: (round(z, 5) if isinstance(z, float) else z) for k, z in r.items() if k not in ("anni_contro_spy", "dal_primo_evento", "info")}
        par = dict(quota=QUOTA, eventi=list(tipi), corte_uscenti=corti, prestito=PRESTITO, debito=DEBITO, commissione=COMM, conto=CASSA, lista_msci=125, universo_msci=600, lista_sp=100, universo_sp=500)
        registra(v, par, r["giorni"], int(sum(len(a) + len(b) for _, _, a, b in W[v])), mis, "promettente" if (v == "V1" and passa) else "non passa" if v == "V1" else "accanto",
                 "capitalizzazioni non corrette (AMBIGUITA 29); " + ("fissata" if v == "V1" else "informazione, non decide"))
    (Q / "lettura.json").write_text(json.dumps(R, indent=1, default=str), encoding="utf-8")
    for v in V:
        r = R[v]; print(v, f"annuo {r['annuo']:.4f} spy {r['spy']:.4f} dd {r['discesa']:.4f}/{r['discesa_spy']:.4f} sh {r['sharpe']:.3f} shX {r['sharpe_oltre']:.3f}/{r['sharpe_spy_oltre']:.3f} c1 {r['criterio1']} pb {r['p_battere']:.3f}({r['p_battere_giorni_veri']:.3f}) pd {r['p_differenza']:.3f} t {r['t']:.2f}({r['t_giorni_veri']:.2f}) neff {r['giorni_efficaci']}/{r['giorni']} ps {r['p_sconto']:.3f}")
        print("  ", r["esame"], "| composto:", r["anni_perdita_composto"], r["info"], f"finale {r['valore_finale']:.0f}/{r['valore_finale_spy']:.0f}")
    for k in ("V2_prestito_zero", "V2_debito_compensato", "caso", "eventi_V1"): print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in R[k].items() if a != "entranti_e_gruppo"})


if __name__ == "__main__": main()
