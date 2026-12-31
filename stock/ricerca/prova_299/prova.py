"""Prova 299: le tre versioni, gli esami, le soglie 7 e 10 (informazione), il segnale rimescolato. Uso: python3 -m stock.ricerca.prova_299.prova"""
import json, math, time, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.vault import controlla_serie
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, sharpe
from stock.ricerca.prova_299 import casi as Z
from stock.ricerca.prova_299 import motore as Mo

QUI = Z.QUI
VERSIONI = {"V1": (1, 20), "V2": (5, 20), "V3": (5, 60)}
VAR = QUI / "varianti.csv"
CACHE = Z.D / "sec_acquisto.json"


def registra(versione, n, h, soglia, stato, dettaglio=""):
    nuovo = not VAR.exists()
    with VAR.open("a") as f:
        if nuovo: f.write("ora_utc,versione,n,h,soglia,stato,dettaglio\n")
        f.write(f'{dt.datetime.utcnow():%Y-%m-%d %H:%M:%S},{versione},{n},{h},{soglia},{stato},"{dettaglio}"\n')


class Acquisti:
    """L'accordo di acquisto: fusione registrata da Alpaca, oppure modulo di offerta o fusione alla SEC nei 365 giorni prima."""
    def __init__(self, M):
        self.M, self.C = M, Z.cambi()
        f = pd.read_csv(Z.D / "fusioni.csv", low_memory=False)
        self.f = {}
        for r in f.itertuples():
            g = pd.Timestamp(r.effective_date)
            if not isinstance(r.acquiree_symbol, str) or g > Z.FINE: continue
            for s in Z.nomi_serie(self.C, r.acquiree_symbol, g): self.f.setdefault(s, []).append(g)
        self.L = None
        self.sec = json.loads(CACHE.read_text()) if CACHE.exists() else {}
        self.fatti = {}

    def moduli(self, cik):
        if str(cik) not in self.sec:
            h = {"User-Agent": "ricerca-azioni contatto@example.com"}

            def prendi(nome):
                for t in range(4):
                    time.sleep(2.0)
                    r = requests.get("https://data.sec.gov/submissions/" + nome, headers=h, timeout=60)
                    if r.status_code == 200: return r.json()
                    if r.status_code == 404: return None
                    time.sleep(15 * (t + 1))
                raise RuntimeError("SEC non risponde")

            j = prendi(f"CIK{cik:010d}.json"); out = []
            if j:
                blocchi = [j["filings"]["recent"]] + [prendi(x["name"]) for x in j["filings"]["files"] if x["filingTo"] >= "2015-01-01" and x["filingFrom"] <= "2024-12-31"]
                for b in blocchi:
                    out += [d for d, m in zip(b["filingDate"], b["form"]) if m in Mo.MODULI_ACQUISTO and d <= "2024-12-31"]
            self.sec[str(cik)] = sorted(out); CACHE.write_text(json.dumps(self.sec))
        return self.sec[str(cik)]

    def __call__(self, col, ultima_i):
        if col in self.fatti: return self.fatti[col]
        g = self.M.K[ultima_i]; s = self.M.simbolo[col]
        ok = any(g - pd.Timedelta(30, "D") <= x <= g + pd.Timedelta(250, "D") for x in self.f.get(s, []))
        if not ok:
            cik = attacca_serie(pd.DataFrame({"data": [g], "col": [col]})).cik.iloc[0]
            if pd.notna(cik):
                ok = any(str((g - pd.Timedelta(365, "D")).date()) <= d <= str(g.date()) for d in self.moduli(int(cik)))
        self.fatti[col] = bool(ok); return bool(ok)


def segnali_soglia(M, soglia):
    """La stessa catena di casi.py con un'altra soglia (solo per l'informazione a 7 e 10 $)."""
    b = M.b
    mp = b.groupby("col", sort=False).c_r.transform(lambda s: s.shift(1).rolling(120, min_periods=120).min())
    ev = b[(b.c_r < soglia) & (mp >= soglia)].copy()
    F = Z.frazionamenti(); F = F[F.k > 1]; per = {s: x for s, x in F.groupby("simbolo")}
    via = []
    for r in ev.itertuples():
        x = per.get(r.simbolo); q = False
        if x is not None:
            y = x[(x.g > r.prec) & (x.g <= r.data)]; q = len(y) > 0 and r.c_r * y.k.prod() >= soglia
        via.append(q)
    ev = ev[~np.array(via)]
    ev = Z.classifica(ev.reset_index(drop=True)); ev = ev[ev.motivo == ""]
    ev = ev.sort_values(["data", "dv", "col"], ascending=[True, False, True]).drop_duplicates(["data", "c_r", "c_prec"])
    ultimo, tieni = {}, []
    for r in ev.sort_values(["col", "data"]).itertuples():
        i = M.pos[r.data]; tieni.append((r.Index, r.col not in ultimo or i - ultimo[r.col] > 250)); ultimo[r.col] = i
    ev = ev.loc[[k for k, ok in tieni if ok]]
    return ev[ev.dv >= 2e6][["col", "data", "dv"]]


def numeri(r, spy, cont):
    eq = (1 + r).cumprod(); es = (1 + spy).cumprod()
    return dict(annuo=float(eq.iloc[-1] ** (252 / len(r)) - 1), totale=float(eq.iloc[-1] - 1), discesa=float((eq / np.maximum(eq.cummax(), 1) - 1).min()),
                sharpe=sharpe(r), sharpe_oltre=sharpe(r - cont), spy_annuo=float(es.iloc[-1] ** (252 / len(r)) - 1), spy_totale=float(es.iloc[-1] - 1),
                spy_discesa=float((es / np.maximum(es.cummax(), 1) - 1).min()), spy_sharpe=sharpe(spy), spy_sharpe_oltre=sharpe(spy - cont))


def criterio(m):
    return bool(m["totale"] > m["spy_totale"] and m["discesa"] >= m["spy_discesa"])


def anni(r, spy, cont):
    t = pd.DataFrame(dict(r=r, spy=spy, c=cont))
    g = lambda x: (1 + x).groupby(x.index.year).prod() - 1
    return pd.DataFrame(dict(strategia=g(t.r), spy=g(t.spy), contanti=g(t.c), oltre_composto=g(t.r) - g(t.c), oltre_somma=(t.r - t.c).groupby(t.index.year).sum()))


def main():
    M = Mo.Mercato(); A = Acquisti(M)
    seg = pd.read_csv(Z.D / "segnali.csv", parse_dates=["data"])[["col", "data", "dv"]]
    K = M.K[121:]; spy = M.spy.iloc[121:]; cont = pd.Series(M.cont[121:], index=K)
    esiti = dict(inizio=str(M.K[120].date()), giorni=len(K), segnali=len(seg), rettifiche=M.rettificate, ragg_annullati=M.ragg_annullati)
    serie = {}
    for v, (n, h) in VERSIONI.items():
        registra(v, n, h, 5, "avviata")
        try:
            r, c, T = Mo.simula(M, seg, n, h, A, dettaglio=True)
            r2, c2, _ = Mo.simula(M, seg, n, h, A, scarto=0.0005)
        except Exception as e:
            registra(v, n, h, 5, "errore", repr(e)[:200]); raise
        controlla_serie(r, 299)
        serie[v] = r
        pd.DataFrame(T).to_csv(Z.D / f"operazioni_{v}.csv", index=False)
        m = numeri(r, spy, cont); m2 = numeri(r2, spy, cont)
        esiti[v] = dict(n=n, h=h, conta=c, numeri=m, criterio=criterio(m), scarto=dict(numeri=m2, criterio=criterio(m2), finale=c2["capitale_finale"]),
                        anni=anni(r, spy, cont).round(5).to_dict("index"))
        registra(v, n, h, 5, "calcolata", f"annuo {m['annuo']:.4f} discesa {m['discesa']:.4f} operazioni {c['operazioni']}")
    pd.DataFrame(dict(serie, spy=spy, contanti=cont)).to_csv(QUI / "serie_giornaliere.csv")
    sh = [sharpe(serie[v] - cont) for v in VERSIONI]; shd = [sharpe(serie[v] - spy) for v in VERSIONI]
    for v, r in serie.items():
        e = esame(r, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        d = esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        iv = e["in_vigore"]; g = giudizio(e)
        t_cap = e["misure"]["sharpe"] * math.sqrt(min(iv["giorni_efficaci"], len(r)) / 252)
        from stock.ricerca.prova_001.esame import prob_non_fortuna
        pb_cap = prob_non_fortuna(e["misure"]["sharpe"], min(iv["giorni_efficaci"], len(r)), e["misure"]["asimmetria"], e["misure"]["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"])
        esiti[v]["esame"] = dict(t=iv["t_robusto"], t_tetto=t_cap, giorni_efficaci=iv["giorni_efficaci"], prob_sconto=e["esame"]["sconto"]["probabilita"],
                                 prob_battere_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_battere_spy_tetto=pb_cap,
                                 prob_differenza=d["esame"]["sconto"]["probabilita"], anni_non_positivi=e["esame"]["anni_non_positivi"], giudizio=g,
                                 controllo65=dict(t=e["controllo_65_ritardi"]["t_robusto"], prob=e["controllo_65_ritardi"]["probabilita"]))
    # informazione: soglie 7 e 10 $ con le regole della V2 (non sono versioni)
    for soglia in (7, 10):
        registra("V2-informazione", 5, 20, soglia, "avviata")
        s = segnali_soglia(M, soglia)
        r, c, _ = Mo.simula(M, s, 5, 20, A)
        m = numeri(r, spy, cont); a = anni(r, spy, cont)
        esiti[f"soglia{soglia}"] = dict(segnali=len(s), conta=c, numeri=m, criterio=criterio(m), anni_persi=[int(x) for x in a.index[a.oltre_somma <= 0]])
        registra("V2-informazione", 5, 20, soglia, "calcolata", f"annuo {m['annuo']:.4f} discesa {m['discesa']:.4f}")
    (QUI / "esiti.json").write_text(json.dumps(esiti, indent=1, default=float))
    for v in VERSIONI:
        x = esiti[v]; m = x["numeri"]
        print(v, f"annuo {m['annuo']:.4f} spy {m['spy_annuo']:.4f} discesa {m['discesa']:.4f}/{m['spy_discesa']:.4f} sharpe {m['sharpe']:.2f}/{m['spy_sharpe']:.2f} op {x['conta']['operazioni']} criterio {x['criterio']}")
        e = x["esame"]; print("  ", e["giudizio"]["scritta"], f"| battere spy {e['prob_battere_spy']:.3f} diff {e['prob_differenza']:.3f} t {e['t']:.2f} eff {e['giorni_efficaci']}")
    for s in (7, 10):
        m = esiti[f"soglia{s}"]["numeri"]; print("soglia", s, f"annuo {m['annuo']:.4f} discesa {m['discesa']:.4f} segnali {esiti[f'soglia{s}']['segnali']}")


if __name__ == "__main__":
    main()
