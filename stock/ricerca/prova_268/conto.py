"""Prova 268: il conto (V1, V2, V3), segnale rimescolato, mesi finti, lettura ed esame. Niente dopo il 31/12/2024, seme 268.
Uso: python3 -m stock.ricerca.prova_268.conto  ->  varianti.csv (in sola aggiunta), esiti.json, operazioni.csv, anni.csv, dati/p268/serie.parquet"""
import json, math, pickle, datetime as dt
import numpy as np, pandas as pd
from stock.ricerca.prova_268 import abbina as a
from stock.ricerca.prova_268.segnale import pressioni, scegli
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie

COMM, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
PARAMETRI = {"V1": "entrata lunedì dopo il secondo venerdì; uscita terzo venerdì", "V2": "entrata mercoledì prima del terzo venerdì; uscita terzo venerdì",
             "V3": "rovesciata; dal terzo venerdì alla quinta seduta dopo"}


class Dati:
    def __init__(self):
        S = pickle.load(open(a.P / "segnali.pkl", "rb")); self.__dict__.update(S)
        self.g = self.K[1:]; controlla_serie(pd.DatetimeIndex(self.K))
        self.col = list(self.C.columns); self.j = {c: i for i, c in enumerate(self.col)}
        self.tr = self.C.ffill().to_numpy(float); self.cr = self.Cr.ffill().to_numpy(float); self.ha = self.Cr.notna().to_numpy()
        x = pd.read_parquet(a.P / "aste.parquet"); x = x.pivot(index="data", columns="col", values="ch").reindex(index=self.K, columns=self.col)
        self.asta = x.where((x / self.Cr - 1).abs() <= 0.10).to_numpy(float)
        self.spyr = self.spy["Adj Close"].pct_change().to_numpy(); self.spyp = self.spy["Close"].to_numpy(float)
        self.pos = {g: i for i, g in enumerate(self.K)}
        self.cal = np.r_[0, np.diff(self.K.values).astype("timedelta64[D]").astype(int)]

    def prezzo(self, c, i, giorno_segnale, scarto):
        """(prezzo, scarto da applicare, è d'asta): asta di chiusura; se manca, chiusura della barra con lo scarto della scheda."""
        k = self.j[c]; p = self.asta[i, k]
        if p > 0: return p, scarto or 0.0, True
        s = 0.0002 if self.sim[c] in self.cento.get(giorno_segnale, ()) else 0.0005
        return self.cr[i, k], scarto or s, False


def spese_scambio(q, valore, vendita):
    return q * COMM + ((valore * SEC + min(q * FINRA, FINRA_MAX)) if vendita else 0.0)


def piano(D, versione, scelte=None):
    """[(indice entrata, indice uscita, lunghi, corti, giorno del segnale)] sui cambi veri."""
    R = []
    for n, e in enumerate(x for x in D.eventi if x["vero"]):
        compre, vendite = (e["compre"], e["vendite"]) if scelte is None else scelte[n]
        if versione == "V1": R.append((D.pos[e["lun"]], D.pos[e["v3"]], compre, vendite, e["v2"]))
        if versione == "V2": R.append((D.pos[e["mer"]], D.pos[e["v3"]], compre, vendite, e["v2"]))
        if versione == "V3": R.append((D.pos[e["v3"]], D.pos[e["v3p"]], vendite, compre, e["v2"]))
    return R


def conta(D, P, prestito=0.03, scarto=None, compensato=False):
    """Il conto: 10.000 $, SPY al 100% e sopra le posizioni. Rende (serie dei rendimenti, contatori, operazioni)."""
    entra = {p[0]: p for p in P}; aperte = []; fine = None
    spese = dict(commissioni_e_tasse=0.0, scarto=0.0, interessi=0.0, prestito=0.0); n = dict(operazioni=0, corti_non_apribili=0, corti_sotto_100=0, senza_barra=0, uscite_senza_barra=0, senza_asta=0, scambi=0, chiusure_forzate=0)
    ops = []; spy = 10000.0; cassa = -spese_scambio(10000 / D.spyp[0], 10000, False); spese["commissioni_e_tasse"] -= cassa; E_prec = spy + cassa; lunghi = corti = 0.0; R = []
    for i in range(1, len(D.K)):
        gg = D.cal[i]
        debito = max(0.0, -cassa) if compensato else max(0.0, spy + lunghi - E_prec)
        intr = debito * 0.0675 / 360 * gg if aperte else 0.0; pr = corti * prestito / 360 * gg
        cassa -= intr + pr; spese["interessi"] += intr; spese["prestito"] += pr
        spy *= 1 + D.spyr[i]
        valore = lambda x, i: x["q"] * D.cr[x["e"], x["k"]] * D.tr[i, x["k"]] / D.tr[x["e"], x["k"]]
        lunghi = sum(valore(x, i) for x in aperte if x["lato"] > 0); corti = sum(valore(x, i) for x in aperte if x["lato"] < 0)
        eq = cassa + spy + lunghi - corti
        forzata = False
        if aperte and i != fine:
            minimo = 0.30 * spy + 0.25 * lunghi + sum(max(2.5 * x["q"], valore(x, i)) if D.cr[i, x["k"]] < 5 else max(5 * x["q"], 0.30 * valore(x, i)) for x in aperte if x["lato"] < 0)
            if eq < minimo: forzata = True; n["chiusure_forzate"] += 1
        uscite = aperte and (i == fine or forzata)
        if uscite:
            for x in aperte:
                c = x["c"]; lato = x["lato"]
                if D.ha[i, x["k"]]: px, s, asta = D.prezzo(c, i, x["g"], scarto)
                else: px, s, asta = D.cr[i, x["k"]], scarto or 0.0005, False; n["uscite_senza_barra"] += 1
                v = valore(x, i) * px / D.cr[i, x["k"]]; netto = v * (1 - lato * s)
                f = spese_scambio(x["q"], netto, lato > 0); cassa += lato * netto - f
                spese["scarto"] += v * s; spese["commissioni_e_tasse"] += f; n["senza_asta"] += not asta; n["scambi"] += 1
                ops.append(dict(evento=f"{D.K[x['g_i']]:%Y-%m}", titolo=D.sim[c], serie=c, lato=lato, entrata=str(D.K[x["e"]].date()), uscita=str(D.K[i].date()), prezzo_entrata=x["p"], prezzo_uscita=px,
                                rendimento=v / (x["q"] * x["p"]) - 1))
            aperte = []; lunghi = corti = 0.0
            eq = cassa + spy
            d = eq - spy; q = abs(d) / D.spyp[i]
            f = spese_scambio(q, abs(d), d < 0); spese["commissioni_e_tasse"] += f; spy += d; cassa -= d + f
            eq = cassa + spy
        if i in entra:
            _, fine, L, C, g = entra[i]
            for lato, lista in ((1, L), (-1, C)):
                for c in lista:
                    k = D.j[c]
                    if not D.ha[i, k]: n["senza_barra"] += 1; continue
                    q = 0.05 * E_prec / D.cr[i - 1, k]
                    if lato < 0:
                        q = math.floor(q)
                        if q < 1: n["corti_non_apribili"] += 1; continue
                        n["corti_sotto_100"] += q < 100
                    px, s, asta = D.prezzo(c, i, g, scarto); pe = px * (1 + lato * s); v = q * pe
                    f = spese_scambio(q, v, lato < 0); cassa -= lato * v + f
                    spese["scarto"] += q * px * s; spese["commissioni_e_tasse"] += f; n["senza_asta"] += not asta; n["scambi"] += 1; n["operazioni"] += 1
                    aperte.append(dict(c=c, k=k, lato=lato, q=q, e=i, p=px, g=g, g_i=D.pos[g]))
            lunghi = sum(valore(x, i) for x in aperte if x["lato"] > 0); corti = sum(valore(x, i) for x in aperte if x["lato"] < 0)
            eq = cassa + spy + lunghi - corti
        assert eq > 0, "conto sotto zero"
        R.append(eq / E_prec - 1); E_prec = eq
    n["spese"] = {k: round(v, 1) for k, v in spese.items()}; n["valore_finale"] = round(E_prec, 1)
    return pd.Series(R, index=D.g), n, ops


def numeri(x, c):
    m = E.misure(x)
    return dict(annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=E.sharpe(x - c))


def criterio(v, s):
    return bool(v["annuo"] > s["annuo"] and v["discesa"] >= s["discesa"] - 1e-5)


def anni(x, c, s):
    g = x.index.year
    return pd.DataFrame(dict(conto=(1 + x).groupby(g).prod() - 1, spy=(1 + s).groupby(g).prod() - 1, contanti=(1 + c).groupby(g).prod() - 1,
                             oltre_somma=(x - c).groupby(g).sum(), oltre_composto=(1 + x).groupby(g).prod() - (1 + c).groupby(g).prod()))


def esame_di(x, spy, c, sharpe_v, sharpe_diff):
    r = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sharpe_v, n_versioni=3); g = giudizio(r); iv = r["in_vigore"]
    d = E.esame(x - spy, sharpe_versioni=sharpe_diff, n_versioni=3); m = r["misure"]; veri = min(iv["giorni_efficaci"], len(x))
    return dict(esame=g["scritta"], passa=g["passa"], anni_in_perdita_somma=g["anni_in_perdita"], t_robusto=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=len(x),
                prob_con_sconto=r["esame"]["sconto"]["probabilita"], prob_sharpe_sopra_spy=r["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza=d["esame"]["sconto"]["probabilita"],
                t_giorni_veri=m["sharpe"] * math.sqrt(veri / 252),
                prob_spy_giorni_veri=E.prob_non_fortuna(m["sharpe"], veri, m["asimmetria"], m["curtosi"], soglia_annua=r["confronto_spy"]["misure"]["sharpe"]),
                prob_differenza_giorni_veri=d["esame"]["sconto"]["probabilita"])


def registra(variante, parametri, D, n_op, misure, esito, note):
    pd.DataFrame([[dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), 268, variante, parametri, "1 giorno", len(D.g), n_op, misure, esito, note]]).to_csv(a.Q / "varianti.csv", mode="a", header=False, index=False)


def coppia(D, e, entrata):
    """Guadagno lunghi meno corti di un evento, al prezzo di entrata e uscita: (senza spese, al netto di scarto e commissioni)."""
    i, u = D.pos[e[entrata]], D.pos[e["v3"]]; out = []
    for lista, lato in ((e["compre"], 1), (e["vendite"], -1)):
        r, rn = [], []
        for c in lista:
            k = D.j[c]
            if not D.ha[i, k]: continue
            pe, se, _ = D.prezzo(c, i, e["v2"], None)
            px, sx, _ = D.prezzo(c, u, e["v2"], None) if D.ha[u, k] else (D.cr[u, k], 0.0005, False)
            y = D.cr[i, k] * D.tr[u, k] / D.tr[i, k] * px / D.cr[u, k] / pe - 1
            r.append(y); rn.append(y - lato * (se + sx + 2 * COMM / pe))
        out.append((np.mean(r), np.mean(rn)))
    return out[0][0] - out[1][0], out[0][1] - out[1][1]


def media_t(v):
    v = np.asarray(v, float); return dict(n=len(v), media=float(v.mean()), t=float(v.mean() / v.std(ddof=1) * math.sqrt(len(v))))


def main():
    D = Dati(); spy = pd.Series(D.spyr[1:], index=D.g); c = contanti_giornalieri(D.g); SP = numeri(spy, c)
    serie, conti, tutte_ops = {}, {}, []
    for v in ("V1", "V2", "V3"):
        try: x, n, ops = conta(D, piano(D, v))
        except Exception as ex:
            registra(v, PARAMETRI[v], D, 0, "", "errore", repr(ex)[:200]); raise
        serie[v], conti[v] = x, n; tutte_ops += [dict(versione=v, **o) for o in ops]
    sh = [E.sharpe(serie[v] - c) for v in serie]; shd = [E.sharpe(serie[v] - spy) for v in serie]
    esiti = {"spy": SP, "versioni": {}}
    for v, x in serie.items():
        m = numeri(x, c); es = esame_di(x, spy, c, sh, shd); an = anni(x, c, spy)
        neg = [int(y) for y in an.index if not (an.oltre_somma[y] > 0 and an.oltre_composto[y] > 0)]
        es["anni_in_perdita_composto"] = [int(y) for y in an.index if not an.oltre_composto[y] > 0]
        es["anni_sotto_spy"] = [int(y) for y in an.index if an.conto[y] < an.spy[y]]
        esiti["versioni"][v] = dict(**m, criterio_spy=criterio(m, SP), **es, **conti[v])
        registra(v, PARAMETRI[v], D, conti[v]["operazioni"], f"annuo {m['annuo']:.4f}; discesa {m['discesa']:.4f}; sharpe {m['sharpe']:.3f}; spy annuo {SP['annuo']:.4f} discesa {SP['discesa']:.4f}",
                 "eseguita", es["esame"] + (f"; anni in perdita (somma o composto): {neg}" if neg else ""))
        an.assign(versione=v).to_csv(a.Q / "anni.csv", mode="w" if v == "V1" else "a", header=v == "V1")
    # accanto, solo per informazione (non sono versioni)
    for nome, par in (("prestito zero", dict(prestito=0.0)), ("scarto 0,05%", dict(scarto=0.0005)), ("debito compensato dal ricavato", dict(compensato=True))):
        x, n, _ = conta(D, piano(D, "V1"), **par); m = numeri(x, c); esiti["V1 " + nome] = dict(**m, criterio_spy=criterio(m, SP), spese=n["spese"]); serie["V1 " + nome] = x
        registra("V1-info", "V1, " + nome, D, n["operazioni"], f"annuo {m['annuo']:.4f}; discesa {m['discesa']:.4f}; sharpe {m['sharpe']:.3f}", "informazione", "fuori dalla lettura")
    pd.DataFrame(tutte_ops).to_csv(a.Q / "operazioni.csv", index=False)
    pd.DataFrame(serie).assign(spy=spy, contanti=c).to_parquet(a.P / "serie.parquet")
    # segnale rimescolato
    rng = np.random.default_rng(268); veri = [e for e in D.eventi if e["vero"]]; R = []
    for giro in range(100):
        scelte = [scegli(pressioni(e, [rng.permutation(f["r"]) for f in e["fondi"]])) for e in veri]
        x, _, _ = conta(D, piano(D, "V1", scelte)); m = numeri(x, c); R.append(dict(giro=giro, **m, passa=criterio(m, SP)))
    R = pd.DataFrame(R); R.to_csv(a.Q / "rimescolati.csv", index=False)
    v1 = esiti["versioni"]["V1"]
    esiti["rimescolati"] = dict(passano=int(R.passa.sum()), annuo_mediano=float(R.annuo.median()), annuo_massimo=float(R.annuo.max()), sopra_V1=int((R.annuo >= v1["annuo"]).sum()))
    registra("V1-controllo", "segnale rimescolato, 100 giri, seme 268", D, 0, f"passano {int(R.passa.sum())} su 100; annuo mediano {R.annuo.median():.4f}", "controllo", "")
    # mesi finti
    cop = pd.DataFrame([dict(evento=e["nome"], vero=e["vero"], lordo=g[0], netto=g[1]) for e in D.eventi for g in [coppia(D, e, "lun")]]); cop.to_csv(a.Q / "mesi_finti.csv", index=False)
    esiti["mesi"] = {f"{k}_{q}": media_t(cop[cop.vero == (k == "veri")][q]) for k in ("veri", "finti") for q in ("lordo", "netto")}
    registra("V1-controllo", "mesi finti", D, 0, f"veri {esiti['mesi']['veri_lordo']['media']:.4f}; finti {esiti['mesi']['finti_lordo']['media']:.4f}", "controllo", "")
    cond = {"1 criterio SPY": v1["criterio_spy"], "2 due probabilità 0,80": bool(v1["prob_sharpe_sopra_spy"] >= .8 and v1["prob_differenza"] >= .8), "3 rimescolato al massimo 5 su 100": esiti["rimescolati"]["passano"] <= 5,
            "4 mesi veri sopra i finti": esiti["mesi"]["veri_lordo"]["media"] > esiti["mesi"]["finti_lordo"]["media"], "5 esame intero": v1["passa"]}
    esiti["lettura"] = cond; esiti["lettura_passa"] = all(cond.values())
    json.dump(esiti, open(a.Q / "esiti.json", "w"), indent=1, ensure_ascii=False, default=float)
    for v, m in esiti["versioni"].items():
        print(v, "annuo %.2f%% discesa %.1f%% sharpe %.2f op %d" % (100 * m["annuo"], 100 * m["discesa"], m["sharpe"], m["operazioni"]), "| P %.2f/%.2f sconto %.2f t %.2f" % (m["prob_sharpe_sopra_spy"], m["prob_differenza"], m["prob_con_sconto"], m["t_robusto"]))
    print("SPY annuo %.2f%% discesa %.1f%% sharpe %.2f" % (100 * SP["annuo"], 100 * SP["discesa"], SP["sharpe"]))
    print("lettura", cond); print(v1["esame"]); print("rimescolati", esiti["rimescolati"]); print("mesi", {k: (round(x["media"], 4), round(x["t"], 2), x["n"]) for k, x in esiti["mesi"].items()})


if __name__ == "__main__": main()
