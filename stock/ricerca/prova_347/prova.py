"""Prova 347: le tre versioni, le righe accanto, l'esame e il segnale rimescolato. Registro in `varianti.csv` (solo aggiunte).
Uso: python3 -m stock.ricerca.prova_347.prova"""
import csv, datetime as dt, json, math, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_347 import conto as C
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_347")
REG = QUI / "varianti.csv"
SEME = 347
CAMPI = ["ora", "versione", "stato", "casi", "posizioni", "annuo", "annuo_spy", "discesa", "discesa_spy", "sharpe", "sharpe_spy", "spese_dollari", "finale"]
warnings.filterwarnings("ignore")


def registra(**r):
    nuovo = not REG.exists()
    with open(REG, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow(dict(r, ora=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")))


def annuo(x):
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    e = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy())])
    return float((e / np.maximum.accumulate(e) - 1).min())


def mesi(x):
    g = x.groupby([x.index.year, x.index.month])
    v = [(1 + s).prod() - 1 for _, s in g if len(s) >= 10]
    return float(np.mean([a > 0 for a in v]) * 100)


def notizie(M):
    d = pd.read_parquet(C.D.DATI / "p184" / "depositi.parquet", columns=["cik", "form", "items", "utc"])
    ciks = set(M.giorni.madre) | set(M.giorni.figlia)
    presenti = set(d.cik) & ciks
    d = d[d.cik.isin(ciks) & d.form.isin(["8-K", "8-K/A"]) & d["items"].fillna("").str.contains(r"(?:^|,)\s*(?:1\.01|2\.01|2\.02)")]
    ny = pd.to_datetime(d.utc).dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    per = {c: np.sort(g.to_numpy()) for c, g in ny.groupby(d.cik)}

    def nuova(c, t):
        a = per.get(c)
        if a is None:
            return False
        da, fino = np.datetime64(t - pd.Timedelta(days=7)), np.datetime64(t + pd.Timedelta(hours=16))
        k = np.searchsorted(a, da)
        return bool(k < len(a) and a[k] <= fino)
    return (lambda r: not (nuova(r.madre, r.data) or nuova(r.figlia, r.data))), sorted(ciks - presenti)


def riga(M, x, d, casi):
    spy = M.spy_r.reindex(x.index)
    c = pd.Series(M.cont[1:], index=x.index)
    anni = {int(a): (float((1 + g).prod() - 1), float((1 + g).prod() - (1 + c[g.index]).prod()), float((1 + spy[g.index]).prod() - 1)) for a, g in x.groupby(x.index.year)}
    return dict(casi=len(casi), posizioni=d["aperte"], annuo=annuo(x), annuo_spy=annuo(spy), discesa=discesa(x), discesa_spy=discesa(spy),
                sharpe=E.sharpe(x), sharpe_spy=E.sharpe(spy), spese_dollari=d["spese"] + d["debito"] + d["prestito"], finale=d["finale"],
                mesi=mesi(x), mesi_spy=mesi(spy), anni=anni,
                venduto=float(np.mean(d["venduto"])) if d["venduto"] else 0.0,
                altro={k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items() if k not in ("venduto", "pnl")})


def passa_criterio(r):
    return bool(r["annuo"] > r["annuo_spy"] and r["discesa"] >= r["discesa_spy"])


def esegui(M, nome, casi, **kw):
    registra(versione=nome, stato="avviata")
    x, d = M.gira(casi, **kw)
    r = riga(M, x, d, casi)
    registra(versione=nome, stato="calcolata", **{k: (round(r[k], 4) if isinstance(r[k], float) else r[k]) for k in CAMPI if k in r})
    return x, d, r


def rimescola(M, casi, giri=100):
    rng = np.random.default_rng(SEME)
    per = {k: list(g.itertuples()) for k, g in M.giorni.groupby(["madre", "figlia"])}
    esiti = []
    for giro in range(giri):
        nuovi, presi = [], {}
        for c in casi:
            k = (c["madre"], c["figlia"])
            for j in rng.permutation(len(per[k])):
                r = per[k][j]
                a, b = r.i, r.i + c["durata"] + 1
                if any(a < y and x < b for x, y in presi.get(k, [])):
                    continue
                n = M.apri(r, c["s"], durata=max(1, c["durata"]))
                if isinstance(n, str):
                    continue
                n["z"] = c["z"]
                presi.setdefault(k, []).append((a, b))
                nuovi.append(n)
                break
        x, d = M.gira(nuovi)
        spy = M.spy_r.reindex(x.index)
        esiti.append(dict(giro=giro, casi=len(nuovi), annuo=annuo(x), discesa=discesa(x), passa=bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy))))
    return pd.DataFrame(esiti)


def main():
    M = C.Mondo()
    senza_notizie, mancanti = notizie(M)
    filtri = {"A": None, "B": senza_notizie, "C": lambda r: r.w >= 0.5}
    casi, salti, serie, diari, R = {}, {}, {}, {}, {}
    for v, f in filtri.items():
        casi[v], salti[v] = M.casi(f)
        serie[v], diari[v], R[v] = esegui(M, v, casi[v])
    c = pd.Series(M.cont[1:], index=M.K[1:])
    spy = M.spy_r.iloc[1:]
    sh = [E.sharpe(serie[v] - c) for v in "ABC"]
    sd = [E.sharpe(serie[v] - spy) for v in "ABC"]
    esami = {}
    for v in "ABC":
        x = serie[v]
        e = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
        ed = E.esame(x - spy, sharpe_versioni=sd, n_versioni=3)
        iv = e["in_vigore"]
        m = e["misure"]
        n_veri = min(iv["giorni_efficaci"], m["giorni"])
        esami[v] = dict(giudizio=giudizio(e), t=iv["t_robusto"], prob_esame=e["esame"]["sconto"]["probabilita"], giorni=m["giorni"], giorni_efficaci=iv["giorni_efficaci"],
                        sharpe_oltre=m["sharpe"], sharpe_spy_oltre=e["confronto_spy"]["misure"]["sharpe"], prob_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                        prob_sopra_spy_giorni_veri=E.prob_non_fortuna(m["sharpe"], n_veri, m["asimmetria"], m["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"]),
                        t_giorni_veri=m["sharpe"] * math.sqrt(n_veri / 252), prob_differenza=ed["esame"]["sconto"]["probabilita"], sharpe_differenza=E.sharpe(x - spy),
                        anni_composti_in_perdita=[a for a, q in R[v]["anni"].items() if q[1] <= 0])
    accanto = {}
    facili = pd.read_csv(C.D.DATI / "titoli_alpaca.csv", keep_default_na=False)
    facili = {s: str(f) == "True" for s, f in zip(facili.simbolo, facili.facile_prestito)}
    venduto = lambda k: M.x[k["cf"] if k["s"] > 0 else k["cm"]]["sim"]
    for v in "ABC":
        accanto[v] = {}
        for nome, kw, cs in [("prestito 0%", dict(prestito=0.0), casi[v]), ("prestito 15%", dict(prestito=0.15), casi[v]),
                             ("scarto 0,05% per lato", dict(scarto=0.0005), casi[v]), ("debito compensato", dict(compensa=True), casi[v]),
                             ("solo facili oggi", {}, [k for k in casi[v] if facili.get(venduto(k), False)]),
                             ("senza i segnati non facili", {}, [k for k in casi[v] if facili.get(venduto(k), True)])]:
            x, d, r = esegui(M, f"{v} accanto: {nome}", cs, **kw)
            e = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
            r["criterio"], r["esame"] = passa_criterio(r), giudizio(e)["scritta"]
            accanto[v][nome] = r
    g = rimescola(M, casi["A"])
    g.to_csv(QUI / "rimescolato.csv", index=False)
    registra(versione="A segnale rimescolato (100 giri)", stato=f"calcolata, criterio passa {int(g.passa.sum())} volte", casi=int(g.casi.median()), annuo=round(float(g.annuo.median()), 4), discesa=round(float(g.discesa.median()), 4))
    tab = []
    for v in "ABC":
        for k in casi[v]:
            tab.append(dict(versione=v, data=k["data"].date(), madre=M.x[k["cm"]]["sim"], figlia=M.x[k["cf"]]["sim"], w=round(k["w"], 3), e5=round(k["e5"], 4), z=round(k["z"], 2),
                            entra=M.K[k["t"] + 1].date(), esce=M.K[k["esce"]].date(), recuperato=k["recuperato"], all_ultima_chiusura=k["al_close"]))
        pd.DataFrame([dict(data=p["data"].date(), madre=M.x[p["c"]["cm"]]["sim"], figlia=M.x[p["c"]["cf"]]["sim"], verso=p["c"]["s"], resa_su_gamba=round(p["r"], 4), recuperato=p["c"]["recuperato"]) for p in diari[v]["pnl"]]).to_csv(QUI / f"operazioni_{v}.csv", index=False)
        serie[v].to_csv(QUI / f"giornaliero_{v}.csv", header=["rendimento"])
    pd.DataFrame(tab).to_csv(QUI / "casi.csv", index=False)
    out = dict(versioni=R, esami=esami, accanto=accanto, salti=salti, controllo_dati=M.controllo, senza_8k_nel_file=len(mancanti),
               criterio={v: passa_criterio(R[v]) for v in "ABC"}, rimescolato=dict(passa=int(g.passa.sum()), annuo_mediano=float(g.annuo.median()), annuo_massimo=float(g.annuo.max()), casi_mediani=int(g.casi.median())),
               fuori_finanziarie_o_fondi=len(M.fuori))
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    for v in "ABC":
        r, e = R[v], esami[v]
        print(v, f"casi {r['casi']} pos {r['posizioni']} annuo {r['annuo']:.2%} spy {r['annuo_spy']:.2%} dd {r['discesa']:.1%}/{r['discesa_spy']:.1%} sh {r['sharpe']:.2f}/{r['sharpe_spy']:.2f} mesi {r['mesi']:.0f}/{r['mesi_spy']:.0f}")
        print(v, f"p1 {e['prob_sopra_spy']:.3f} p2 {e['prob_differenza']:.3f} t {e['t']:.2f} p {e['prob_esame']:.3f}", e["giudizio"]["scritta"])
    print("rimescolato passa", int(g.passa.sum()), "salti", salti["A"], "controllo", M.controllo)


if __name__ == "__main__":
    main()
