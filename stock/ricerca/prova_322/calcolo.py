"""Prova 322: il calcolo. Uso: python3 -m stock.ricerca.prova_322.calcolo aste | conti | rimescolato
aste: raccoglie i titoli toccati e scarica le aste. conti: le tre versioni, l'esame, le informazioni. rimescolato: 200 giri (seme 322)."""
import csv, datetime, json, math, sys, traceback, warnings
from multiprocessing import get_context
import numpy as np, pandas as pd
from scipy import sparse
from stock.ricerca.prova_322 import motore as M, scarica_aste as A
from stock.ricerca.prova_001 import esame as X
from stock.ricerca.giudizio import giudizio

QUI = M.QUI; GIRI, SEME = 200, 322
VERSIONI = ("V1", "V2", "V3")


def segnali(m):
    return {"V1": m.segnali(m.fine_sett, 5, m.W), "V2": m.segnali(m.fine_sett, 5, m.W2), "V3": m.segnali(m.fine_mese, 21, m.W)}


def spy(m):
    d = pd.read_csv(M.D.D / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    r = d.pct_change().reindex(m.K)
    assert r.notna().all()
    return r


def registra_riga(versione, campi):
    ora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    with open(QUI / "varianti.csv", "a", newline="") as f:
        csv.writer(f, lineterminator="\n").writerow([ora, versione] + campi)


def aste():
    m = M.Mercato(); S = segnali(m)
    for giro in range(6):
        P, _, _ = m.aste(); tocchi = set()
        for v in VERSIONI:
            M.simula(m, S[v], P, registra=tocchi)
            M.simula(m, S[v], P, registra=tocchi, solo_facili=True)
            M.simula(m, S[v], P, registra=tocchi, prestito=0.0)
            M.simula(m, S[v], P, registra=tocchi, prestito=0.15)
            M.simula(m, S[v], P, registra=tocchi, prestito=0.0, spese=False, interessi=False)
        n = A.scarica(m, tocchi, f"giro{giro}_{datetime.datetime.now():%H%M%S}")
        print("giro", giro, "coppie giorno-titolo", len(tocchi), "scaricate ora", n, flush=True)
        if n == 0: break
    _, vera, chiesta = m.aste()
    i = np.array([t for t, _ in tocchi]); j = np.array([x for _, x in tocchi])
    d = dict(coppie=len(tocchi), chieste=int(chiesta[i, j].sum()), asta_usata=int(vera[i, j].sum()), barra=int((~vera[i, j]).sum()))
    (QUI / "aste.json").write_text(json.dumps(d)); print(d)


def numeri(r):
    x = X.misure(r)
    return x["annuo_composto"], x["discesa_max"]


def per_anno(r, s, c):
    R = {}
    for a, z in r.groupby(r.index.year):
        conto, sp, cc = float((1 + z).prod() - 1), float((1 + s[z.index]).prod() - 1), float((1 + c[z.index]).prod() - 1)
        R[int(a)] = dict(conto=conto, spy=sp, contanti=cc, oltre_somma=float((z - c[z.index]).sum()), oltre_composto=conto - cc)
    return R


def riassunto(r, conta, s, c):
    annuo, disc = numeri(r); a_spy, d_spy = numeri(s)
    n = len(conta["lunga"])
    return dict(operazioni=conta["operazioni"], annuo=annuo, discesa=disc, sharpe=X.sharpe(r - c), sharpe_grezzo=X.sharpe(r), annuo_spy=a_spy, discesa_spy=d_spy, sharpe_spy=X.sharpe(s - c),
                spese=conta["comm"] + conta["sec"] + conta["finra"] + conta["prestito"] + conta["debito"], comm=conta["comm"], tasse=conta["sec"] + conta["finra"], prestito=conta["prestito"],
                debito=conta["debito"], interessi=conta["interessi"], finale=float(10_000 * (1 + r).prod()), finale_spy=float(10_000 * (1 + s).prod()), criterio=bool(annuo > a_spy and disc >= d_spy),
                lunga=float(np.mean(conta["lunga"])), corta=float(np.mean(conta["corta"])), corta_min=float(np.min(conta["corta"][4:])), nomi_lunghi=float(np.mean(conta["nomi_lunghi"])),
                nomi_corti=float(np.mean(conta["nomi_corti"])), esecuzioni=n, lordo_max=conta["lordo_max"], giorni_sopra_200=conta["giorni_sopra_200"], chiusure_margine=conta["chiusure_margine"],
                sec201=conta["sec201"], saltati_prezzo=conta["saltati_prezzo"], senza_prezzo=conta["senza_prezzo"], uscite_senza_prezzo=conta["uscite_senza_prezzo"],
                anni=per_anno(r, s, c), fino2019=dict(conto=numeri(r[:"2019"])[0], spy=numeri(s[:"2019"])[0], discesa=numeri(r[:"2019"])[1], discesa_spy=numeri(s[:"2019"])[1]))


def esame_tutto(r, s, c, sharpe_v, sharpe_d):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a = X.esame(r, confronto=s, contanti=c)
    e = X.esame(r, confronto=s, contanti=c, sharpe_versioni=sharpe_v, n_versioni=3)
    d = X.esame(r - s, sharpe_versioni=sharpe_d, n_versioni=3)
    g = giudizio(e)
    iv = e["in_vigore"]; neff = min(iv["giorni_efficaci"], len(r)); mis = e["misure"]
    sp = a["confronto_spy"]
    composto = [y for y, z in per_anno(r, s, c).items() if not z["oltre_composto"] > 0]
    return dict(t=iv["t_robusto"], t_cap=mis["sharpe"] * math.sqrt(neff / 252), giorni=len(r), giorni_efficaci=iv["giorni_efficaci"], t65=e["controllo_65_ritardi"]["t_robusto"],
                p_serie=e["esame"]["sconto"]["probabilita"], p_serie_senza=e["esame"]["sconto"]["probabilita_senza"], p_spy=sp["probabilita_di_battere_lo_spy"],
                p_spy_cap=X.prob_non_fortuna(mis["sharpe"], neff, mis["asimmetria"], mis["curtosi"], soglia_annua=sp["misure"]["sharpe"]),
                p_differenza=d["esame"]["sconto"]["probabilita"], anni_in_perdita=g["anni_in_perdita"], anni_in_perdita_composto=composto, scritta=g["scritta"], passa_esame=g["passa"])


def conti():
    m = M.Mercato(); S = segnali(m); P, vera, _ = m.aste()
    s = spy(m); c = pd.Series(m.contanti, index=m.K)
    print("rettifiche applicate", m.corrette, "quota nodi senza settore", round(float(np.mean(m.senza_sic)), 3))
    ris, serie, out = {}, {}, {}
    for v in VERSIONI:
        try:
            serie[v], conta = M.simula(m, S[v], P)
        except Exception as e:
            registra_riga(v, ["", "", "", "", "", "", "", "errore: " + str(e)[:200]]); raise
        ris[v] = riassunto(serie[v], conta, s, c)
    sharpe_v = [ris[v]["sharpe"] for v in VERSIONI]
    sharpe_d = [X.sharpe(serie[v] - s) for v in VERSIONI]
    for v in VERSIONI:
        z = ris[v]; z["esame"] = esame_tutto(serie[v], s, c, sharpe_v, sharpe_d)
        e = z["esame"]
        testo = f"{e['scritta']}; criterio {'passa' if z['criterio'] else 'no'}; p SPY {e['p_spy']:.2f}; p differenza {e['p_differenza']:.2f}"
        registra_riga(v, [z["operazioni"], round(z["annuo"], 4), round(z["discesa"], 4), round(z["sharpe"], 3), round(z["spese"], 1), round(z["annuo_spy"], 4), round(z["discesa_spy"], 4), testo])
    info = {"prestito_zero": dict(prestito=0.0), "prestito_cinque_volte": dict(prestito=0.15), "senza_non_facili": dict(solo_facili=True),
            "lordo_senza_spese": dict(prestito=0.0, spese=False, interessi=False)}
    for nome, kw in info.items():
        for v in VERSIONI:
            r, conta = M.simula(m, S[v], P, **kw)
            z = riassunto(r, conta, s, c)
            z["passa_criterio"] = z["criterio"]
            out.setdefault(nome, {})[v] = z; serie[f"{v}_{nome}"] = r
    for nome, kw in list(info.items())[:3]:
        sv = [out[nome][v]["sharpe"] for v in VERSIONI]; sd = [X.sharpe(serie[f"{v}_{nome}"] - s) for v in VERSIONI]
        for v in VERSIONI:
            z = out[nome][v]; z["esame"] = esame_tutto(serie[f"{v}_{nome}"], s, c, sv, sd); e = z["esame"]
            registra_riga(f"{v} informazione {nome}", [z["operazioni"], round(z["annuo"], 4), round(z["discesa"], 4), round(z["sharpe"], 3), round(z["spese"], 1), round(z["annuo_spy"], 4),
                                                        round(z["discesa_spy"], 4), f"{e['scritta']}; solo informazione"])
    r, conta = M.simula(m, S["V1"], m.RO)                          # V1 agli stessi prezzi del rimescolato (apertura delle barre)
    out["V1_barre"] = riassunto(r, conta, s, c); serie["V1_barre"] = r
    pd.DataFrame(serie).assign(spy=s, contanti=c).to_csv(QUI / "serie.csv.gz", float_format="%.8f")
    (QUI / "risultati.json").write_text(json.dumps(dict(versioni=ris, informazioni=out), indent=1))
    for v in VERSIONI:
        z = ris[v]; e = z["esame"]
        print(v, f"op {z['operazioni']} annuo {z['annuo']:.4f} disc {z['discesa']:.3f} sh {z['sharpe']:.2f} spese {z['spese']:.0f} | SPY {z['annuo_spy']:.4f} {z['discesa_spy']:.3f} | t {e['t']:.2f} p {e['p_serie']:.2f} pSPY {e['p_spy']:.2f} pdiff {e['p_differenza']:.2f}")
        print("   ", e["scritta"])


_G = {}


def giro(k):
    m = _G["m"]; rng = np.random.default_rng([SEME, k]); W = {}
    for mese, w in m.W.items():
        con = np.flatnonzero(np.diff(w.indptr)); dest = np.arange(w.shape[0]); dest[con] = rng.permutation(con)
        x = w.tocoo(); i = dest[x.row]; cik = m.cik[mese]
        ok = (i != x.col) & ~((cik[i] >= 0) & (cik[i] == cik[x.col]))
        W[mese] = sparse.csr_matrix((x.data[ok], (i[ok], x.col[ok])), shape=w.shape)
    r, _ = M.simula(m, m.segnali(m.fine_sett, 5, W), m.RO)
    annuo, disc = numeri(r)
    return dict(giro=k, annuo=annuo, discesa=disc, sharpe=X.sharpe(r - _G["c"]))


def rimescolato():
    m = M.Mercato(); _G["m"] = m; _G["c"] = pd.Series(m.contanti, index=m.K); s = spy(m); a_spy, d_spy = numeri(s)
    with get_context("fork").Pool(3) as p:
        d = pd.DataFrame(p.map(giro, range(GIRI)))
    d["criterio"] = (d.annuo > a_spy) & (d.discesa >= d_spy)
    d.to_csv(QUI / "rimescolato.csv", index=False)
    v1 = json.loads((QUI / "risultati.json").read_text())["informazioni"]["V1_barre"]
    print("giri", len(d), "che passano il criterio", int(d.criterio.sum()), "(al massimo", GIRI * 5 // 100, ")")
    print("annuo rimescolato: mediana", round(d.annuo.median(), 4), "max", round(d.annuo.max(), 4), "| V1 stessi prezzi", round(v1["annuo"], 4), "superata da", int((d.annuo >= v1["annuo"]).sum()))


if __name__ == "__main__":
    {"aste": aste, "conti": conti, "rimescolato": rimescolato}[sys.argv[1]]()
