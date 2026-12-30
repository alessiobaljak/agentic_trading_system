"""Prova 237, calcolo. Uso: python3 -m stock.ricerca.prova_237.prova controlli | conta | calcola
Lettura delle regole in AMBIGUITA.md (scritta prima dei rendimenti)."""
import csv, datetime, hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, sharpe
from stock.ricerca.rettifiche import correggi, sospetti, ELENCO
from stock.ricerca.vault import controlla_serie
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_237.universo import scegli, leggi, QUI

BASE, SCARTO, SEC, TAF, TAF_MAX, ASTA = 10000.0, .0002, 20.60e-6, .000166, 8.30, .0043
VERSIONI = {"V1": dict(entra=20, esce=10, modo="stop"), "V2": dict(entra=20, esce=10, modo="chiusura"), "V3": dict(entra=55, esce=20, modo="stop")}
RIS = QUI / "risultati"


class Dati:
    def __init__(self, extra=()):
        self.elenco, S = scegli()
        for s in extra:
            if s not in S:
                for y in range(2023, 2015, -1):
                    r, a = leggi(y)
                    if s in r: S[s] = {"simboli": {s}, "raw": r[s], "all": a[s]}; break
        spy = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
        spy = spy[:"2024-12-31"]
        self.cal = spy["2016-01-01":].index
        self.T0 = int(self.cal.searchsorted(pd.Timestamp("2017-01-01")))
        self.spy = spy.pct_change().reindex(self.cal).iloc[self.T0:]
        self.nomi = sorted(S); self.S = S
        def tavola(tipo, col): return pd.DataFrame({n: S[n][tipo][col] for n in self.nomi}).reindex(self.cal)
        O, H, L, C = (tavola("all", c) for c in "ohlc")
        C2, O2, H2, L2 = correggi(C, O, altri=(H, L))
        self.fuori_calendario = {n: int((~S[n]["all"].index.isin(self.cal)).sum()) for n in self.nomi}
        self.rapporto = (tavola("raw", "c") / C).ffill().to_numpy()          # prezzo grezzo / corretto, per contare le azioni vere
        self.O, self.H, self.L, self.C = (x.to_numpy(float) for x in (O2, H2, L2, C2))
        anni = self.cal.year.to_numpy()
        self.elig = np.zeros(self.C.shape, bool)
        for a, g in self.elenco.groupby("anno"):
            for s in g.societa: self.elig[anni == a, self.nomi.index(s)] = True
        self.ultimo = np.array([np.flatnonzero(~np.isnan(self.C[:, i]))[-1] for i in range(len(self.nomi))])
        self.c = contanti_giornalieri(self.cal[self.T0:])

    def segnali(self, v):
        """matrici entra/esce (giorno in cui si ESEGUE) e prezzo, sui giorni di borsa di ogni titolo."""
        n, m, modo = v["entra"], v["esce"], v["modo"]
        entra, esce = np.zeros(self.C.shape, bool), np.zeros(self.C.shape, bool); pe, pu = np.full(self.C.shape, np.nan), np.full(self.C.shape, np.nan)
        for i in range(self.C.shape[1]):
            k = np.flatnonzero(~np.isnan(self.C[:, i])); o, h, l, c = (pd.Series(x[k, i]) for x in (self.O, self.H, self.L, self.C))
            if modo == "stop":
                su, giu = h.rolling(n).max().shift(1), l.rolling(m).min().shift(1)
                entra[k, i] = (h > su).to_numpy(); esce[k, i] = (l < giu).to_numpy()
                pe[k, i] = np.maximum(o, su).to_numpy(); pu[k, i] = np.minimum(o, giu).to_numpy()
            else:
                entra[k, i] = (c > c.rolling(n).max().shift(1)).shift(1, fill_value=False).to_numpy(bool)
                esce[k, i] = (c < c.rolling(m).min().shift(1)).shift(1, fill_value=False).to_numpy(bool)
                pe[k, i] = pu[k, i] = o.to_numpy()
        return entra, esce, pe, pu


def simula(D, entra, esce, pe, pu, elig, asta=False, quota=1 / 30, escludi=(), bersaglio=None):
    """bersaglio (per il rimescolato): matrice dentro/fuori a fine giorno; si compra e si vende alla chiusura."""
    T, N = D.C.shape; cassa = BASE; pos = {}; valore = BASE; ultimo_c = np.full(N, np.nan)
    for t in range(D.T0): ultimo_c = np.where(np.isnan(D.C[t]), ultimo_c, D.C[t])
    eq, dentro, op, stretti, investito = [], np.zeros((T, N), bool), [], 0, []
    tasso = D.c.to_numpy(); vietati = {D.nomi.index(s) for s in escludi}

    def vendi(t, i, p):
        nonlocal cassa
        sh, costo, t_in = pos.pop(i); lordo = sh * p; azioni = lordo / (p * D.rapporto[t, i])
        netto = lordo * (1 - SCARTO) - lordo * SEC - min(TAF_MAX, TAF * azioni) - (ASTA * azioni if asta else 0)
        cassa += netto; op.append((D.nomi[i], t_in, t, netto - costo, netto / costo - 1, False))

    for t in range(D.T0, T):
        cassa += cassa * tasso[t - D.T0]
        barra = ~np.isnan(D.C[t]); uscite = set()
        for i in list(pos):
            if not barra[i]: continue
            fuori = esce[t, i] if bersaglio is None else not bersaglio[t, i]
            if fuori: vendi(t, i, pu[t, i] if bersaglio is None else D.C[t, i]); uscite.add(i)
        voglio = (entra[t] & elig[t]) if bersaglio is None else bersaglio[t]
        for i in np.flatnonzero(voglio & barra):
            if i in pos or i in uscite or i in vietati: continue
            q = valore * quota; v = min(q, cassa / (1 + SCARTO))
            if v < q * .999: stretti += 1
            if v < 1: continue
            p = pe[t, i] if bersaglio is None else D.C[t, i]
            azioni = v / (p * D.rapporto[t, i]); costo = v * (1 + SCARTO) + (ASTA * azioni if asta else 0)
            cassa -= costo; pos[i] = (v / p, costo, t)
        for i in list(pos):
            if t == D.ultimo[i] and t < T - 1: vendi(t, i, D.C[t, i])
        ultimo_c = np.where(barra, D.C[t], ultimo_c)
        azionario = sum(sh * ultimo_c[i] for i, (sh, _, _) in pos.items())
        valore = cassa + azionario; eq.append(valore); investito.append(azionario / valore)
        for i in pos: dentro[t, i] = True
    for i, (sh, costo, t_in) in pos.items(): op.append((D.nomi[i], t_in, T - 1, sh * ultimo_c[i] - costo, sh * ultimo_c[i] / costo - 1, True))
    e = pd.Series(eq, index=D.cal[D.T0:]); x = e / e.shift(1, fill_value=BASE) - 1
    o = pd.DataFrame(op, columns=["titolo", "t_in", "t_out", "guadagno", "rendimento", "aperta"])
    return {"x": x, "op": o, "dentro": dentro, "stretti": stretti, "investito": float(np.mean(investito))}


def composto_discesa(x):
    e = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy())])
    return float(e[-1] - 1), float((e / np.maximum.accumulate(e) - 1).min())


def batte(x, spy):
    g, d = composto_discesa(x); gs, ds = composto_discesa(spy)
    return bool(g > gs and d >= ds)


def gira(D, nome, **kw):
    v = VERSIONI[nome]
    return simula(D, *D.segnali(v), kw.pop("elig", D.elig), asta=v["modo"] == "chiusura", **kw)


def controlli():
    D = Dati(extra=("AMD",)); noti = set(map(tuple, pd.read_csv(ELENCO, keep_default_na=False)[["simbolo", "giorno"]].to_numpy()))
    R = []
    for n in D.nomi:
        a, r = D.S[n]["all"], D.S[n]["raw"]; j = pd.concat([a.c, r.c], axis=1, keys="ar", join="inner")
        for x in sospetti(j.a, j.r): R.append((n, "correzione sospetta", x[0], f"{x[1:]} in elenco={any((s, x[0]) in noti for s in D.S[n]['simboli'])}"))
        for g, val in a.c.pct_change()[lambda z: z.abs() > .3].items(): R.append((n, "salto oltre 30%", str(g.date()), round(float(val), 3)))
        bad = a[(a.h < a[["o", "c", "l"]].max(axis=1) - 1e-6) | (a.l > a[["o", "c", "h"]].min(axis=1) + 1e-6)]
        for g in bad.index: R.append((n, "massimo/minimo incoerente", str(g.date()), ""))
        lungo = a[(a.h > 1.3 * a[["o", "c"]].max(axis=1)) | (a.l < .7 * a[["o", "c"]].min(axis=1))]
        for g in lungo.index: R.append((n, "ombra oltre 30%", str(g.date()), str(a.loc[g, ["o", "h", "l", "c"]].round(2).tolist())))
        dentro = D.cal[(D.cal >= a.index[0]) & (D.cal <= a.index[-1])]; buchi = dentro.difference(a.index)
        if len(buchi): R.append((n, "giorni mancanti", str(buchi[0].date()), f"{len(buchi)} fino a {buchi[-1].date()}"))
        if a.index[-1] < D.cal[-1]: R.append((n, "serie finita", str(a.index[-1].date()), ""))
        for s in D.S[n]["simboli"]:
            for s2, g in noti:
                if s2 == s: R.append((n, "giorno nell'elenco rettifiche", g, s))
    RIS.mkdir(exist_ok=True); r = pd.DataFrame(R, columns=["titolo", "tipo", "giorno", "valore"]); r.to_csv(RIS / "controlli.csv", index=False)
    print(r.tipo.value_counts().to_dict()); print("fuori calendario:", sum(D.fuori_calendario.values()), "| SPY giorni 2017-24:", len(D.spy), "buchi:", int(D.spy.isna().sum()))


def conta():
    D = Dati(); e = D.elenco
    print("società", len(D.nomi), "| titolo-anno", len(e), "| giorni di borsa", len(D.cal) - D.T0)
    for n in VERSIONI:
        s = gira(D, n); o = s["op"]
        print(n, "operazioni", len(o), "(aperte a fine prova", int(o.aperta.sum()), ") entrate senza quota piena", s["stretti"], "per anno", D.cal[o.t_in].year.value_counts().sort_index().to_dict())


def calcola():
    D = Dati(extra=("AMD",)); spy, c = D.spy, D.c; controlla_serie(spy)
    R = {n: gira(D, n) for n in VERSIONI}
    S = [sharpe(R[n]["x"] - c) for n in VERSIONI]; Dv = [sharpe(R[n]["x"] - spy) for n in VERSIONI]
    out = {"spy": {"composto": composto_discesa(spy)[0], "discesa": composto_discesa(spy)[1], "sharpe_oltre": sharpe(spy - c), "annuo": float((1 + composto_discesa(spy)[0]) ** (252 / len(spy)) - 1)}, "versioni": {}, "S": S, "D": Dv}
    anni = {}
    for n in VERSIONI:
        x, o = R[n]["x"], R[n]["op"]; controlla_serie(x)
        a = esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=3)
        b = esame(x - spy, sharpe_versioni=Dv, n_versioni=3)
        g, d = composto_discesa(x); chiuse = o[~o.aperta]
        anni[n] = pd.DataFrame({"conto": (1 + x).groupby(x.index.year).prod() - 1, "contanti": (1 + c).groupby(c.index.year).prod() - 1,
                                "somma_oltre": pd.Series(a["per_anno"]), "spy": (1 + spy).groupby(spy.index.year).prod() - 1})
        anni[n]["composto_oltre"] = anni[n].conto - anni[n].contanti
        iv = a["in_vigore"]
        out["versioni"][n] = {"composto": g, "finale": BASE * (1 + g), "annuo": float((1 + g) ** (252 / len(x)) - 1), "discesa": d, "sharpe_oltre": sharpe(x - c),
            "operazioni": len(o), "chiuse": len(chiuse), "vinte": float((chiuse.rendimento > 0).mean()), "media_operazione": float(chiuse.rendimento.mean()), "investito": R[n]["investito"],
            "entrate_senza_quota": R[n]["stretti"], "criterio1": batte(x, spy),
            "p_a": a["confronto_spy"]["probabilita_di_battere_lo_spy"], "sharpe_piu_alto": a["confronto_spy"]["sharpe_piu_alto"], "p_b": b["esame"]["sconto"]["probabilita"],
            "t_robusto": iv["t_robusto"], "p_sconto": a["esame"]["sconto"]["probabilita"], "giudizio": giudizio(a),
            "anni_in_perdita_composti": [int(y) for y, v in anni[n].composto_oltre.items() if not v > 0]}
        o = o.assign(entrata=D.cal[o.t_in], uscita=D.cal[o.t_out]).drop(columns=["t_in", "t_out"]); o.to_csv(RIS / f"operazioni_{n}.csv", index=False, float_format="%.5f")
    pd.DataFrame({**{n: R[n]["x"] for n in VERSIONI}, "SPY": spy, "contanti": c}).to_csv(RIS / "serie.csv", float_format="%.8f")
    pd.concat(anni, names=["versione", "anno"]).to_csv(RIS / "anni.csv", float_format="%.5f")

    # 3. segnale rimescolato (V1): dentro/fuori di ogni titolo spostato in cerchio fra i suoi giorni (in elenco, o tenuto da V1)
    v1 = R["V1"]; rng = np.random.default_rng(237); passa, G = 0, []
    domini = [np.flatnonzero((D.elig[:, i] | v1["dentro"][:, i]) & ~np.isnan(D.C[:, i]) & (np.arange(len(D.cal)) >= D.T0)) for i in range(len(D.nomi))]
    vuoto = np.zeros(D.C.shape); seg = (D.C * 0 > 1)
    for giro in range(100):
        B = np.zeros(D.C.shape, bool)
        for i, k in enumerate(domini):
            if len(k) > 1: B[k, i] = np.roll(v1["dentro"][k, i], int(rng.integers(1, len(k))))
        s = simula(D, seg, seg, vuoto, vuoto, D.elig, bersaglio=B); ok = batte(s["x"], spy); passa += ok
        G.append((giro, *composto_discesa(s["x"]), sharpe(s["x"] - c), ok, s["investito"]))
    g = pd.DataFrame(G, columns=["giro", "composto", "discesa", "sharpe_oltre", "passa1", "investito"]); g.to_csv(RIS / "rimescolato.csv", index=False, float_format="%.5f")
    s = simula(D, seg, seg, vuoto, vuoto, D.elig, bersaglio=v1["dentro"])          # informazione: V1 vero con l'esecuzione alla chiusura del rimescolato
    out["rimescolato"] = {"passano": int(passa), "composto_mediano": float(g.composto.median()), "discesa_mediana": float(g.discesa.median()), "quanti_sopra_V1": int((g.composto >= out["versioni"]["V1"]["composto"]).sum()),
                          "investito_medio": float(g.investito.mean()), "V1_alla_chiusura_composto": composto_discesa(s["x"])[0]}
    # dipendenza da un titolo
    per_titolo = v1["op"].groupby("titolo").guadagno.sum().sort_values(ascending=False); top = per_titolo.index[0]
    s = gira(D, "V1", escludi=(top,))
    out["senza_migliore"] = {"titolo": top, "guadagno_dollari": float(per_titolo.iloc[0]), "totale_operazioni_dollari": float(per_titolo.sum()), "composto": composto_discesa(s["x"])[0], "discesa": composto_discesa(s["x"])[1], "criterio1": batte(s["x"], spy)}
    # AMD da sola, solo informazione
    el = np.zeros(D.C.shape, bool); el[:, D.nomi.index("AMD")] = True
    s = gira(D, "V1", elig=el, quota=1.0)
    out["AMD_sola"] = {"composto": composto_discesa(s["x"])[0], "discesa": composto_discesa(s["x"])[1], "operazioni": len(s["op"])}
    m = out["versioni"]["V1"]
    out["lettura"] = {"1": m["criterio1"], "2a": bool(m["p_a"] >= .8 and m["sharpe_piu_alto"]), "2b": bool(m["p_b"] >= .8), "3": passa <= 5, "4": m["giudizio"]["passa"]}
    out["passa"] = all(out["lettura"].values())
    (RIS / "esito.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    impronta = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if nuovo: w.writerow("ora_utc prova variante parametri impronta_codice seme operazioni giorni composto discesa sharpe_oltre_contanti p_a p_b t_robusto esito note".split())
        for n in VERSIONI:
            m = out["versioni"][n]
            w.writerow([datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), 237, n, json.dumps(VERSIONI[n]), impronta, 237, m["operazioni"], len(spy), round(m["composto"], 4), round(m["discesa"], 4),
                        round(m["sharpe_oltre"], 3), round(m["p_a"], 3), round(m["p_b"], 3), round(m["t_robusto"], 2), ("passa" if out["passa"] else "non passa") if n == "V1" else "solo riportata", m["giudizio"]["scritta"]])
    print(json.dumps(out["lettura"]), "passa:", out["passa"])


if __name__ == "__main__":
    {"controlli": controlli, "conta": conta, "calcola": calcola}[sys.argv[1]]()
