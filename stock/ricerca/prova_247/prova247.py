"""Prova 247: le due versioni, l'esame, il controllo col segnale rimescolato (100 giri). Scrive risultati/ e varianti.csv. Uso: python3 -m stock.ricerca.prova_247.prova247"""
import csv, hashlib, json, math, random, sys
from datetime import datetime, timezone
import numpy as np, pandas as pd
from stock.ricerca.prova_247.dati247 import CAL, N, SPY, D, QUI, accordi
from stock.ricerca.prova_247 import conto247 as C
from stock.ricerca.prova_001.esame import esame, sharpe, prob_non_fortuna, GIORNI
from stock.ricerca.giudizio import giudizio
from stock.ricerca.contanti import contanti_giornalieri

RIS = QUI / "risultati"


def candidati_veri(U, aste):
    out = []
    for n, u in enumerate(sorted(U, key=lambda u: u["acc"])):
        if u["scarto"] < 0.02: continue
        g = str(CAL[u["entra"]].date()); v = dict(u, ordine=(u["entra"], u["acc"]), rapp=u["rapporto"], uscita="open" if u["stato"] == "rotto" else "conv")
        for k, s, S in (("oa", u["sim"], "A"), ("ob", u["simc"], "B")):
            p = aste.get(f"{s}|{g}"); v[k] = p or float(u[S]["o"][u["entra"]]); v[k + "_barra"] = p is None
        if u["stato"] == "rotto":
            gx = str(CAL[u["fine"]].date()); v["xa"], v["xb"] = aste.get(f"{u['sim']}|{gx}"), aste.get(f"{u['simc']}|{gx}")
        out.append(v)
    return out


def filtro_v2(U, cand):
    out = []
    for v in cand:
        sg = int(CAL.searchsorted(pd.Timestamp(v["acc"][:8])))
        dur = [(CAL[u["fine"]] - pd.Timestamp(u["acc"][:8])).days for u in U if u["stato"] == "chiuso" and u["fine"] < sg]
        if not dur: continue
        annuo = v["scarto"] * 365 / float(np.median(dur))
        if annuo >= 0.08: out.append(v)
    return out


def numeri(x, spy):
    eq = (1 + x).cumprod(); es = (1 + spy).cumprod()
    f = lambda e: float((e / np.maximum.accumulate(np.maximum(e, 1.0)) - 1).min())
    anni = len(x) / GIORNI
    return dict(totale=float(eq.iloc[-1] - 1), annuo=float(eq.iloc[-1] ** (1 / anni) - 1), discesa=f(eq.values), totale_spy=float(es.iloc[-1] - 1), annuo_spy=float(es.iloc[-1] ** (1 / anni) - 1), discesa_spy=f(es.values))


def passa1(m): return m["totale"] > m["totale_spy"] and m["discesa"] >= m["discesa_spy"] - 1e-12


def casuali(fatti, seme, P, mappa):
    """Stesse date e durate delle operazioni di V1, coppie a caso dello stesso settore e grandezza."""
    rng = random.Random(seme); S, X, settore = P["S"], P["X"], P["settore"]; usati = mappa["esclusi"]; out = []
    for n, p in enumerate(fatti):
        u = p["u"]; e = u["entra"]; prima = e - 1; fine = p["uscita_g"]
        scelti = []
        for med, sett in ((u["medA"], mappa["sett"].get((u["sim"], u["acc"]), "")), (u["medB"], mappa["sett_c"].get((u["simc"], u["acc"]), ""))):
            chiave = (e, sett, round(med))
            if chiave not in mappa["cache"]:
                ok = np.isfinite(X[:, 0, prima]) & (X[:, 0, prima] >= 5) & np.isfinite(X[:, 2, e]) & np.isfinite(X[:, 3, fine if fine < N else N - 1])
                with np.errstate(all="ignore"):
                    mm = mappa["mediane"](e)
                ok &= (mm >= med / 2) & (mm <= med * 2) & (mm >= 1e6)
                for cifre in (2, 1, 0):
                    q = ok & (np.char.startswith(settore[:, prima], sett[:cifre]) if cifre and sett else (settore[:, prima] != ""))
                    if q.sum() >= 3: break
                mappa["cache"][chiave] = (np.flatnonzero(q), cifre)
            lista = [i for i in mappa["cache"][chiave][0] if S[i] not in usati and i not in scelti]
            if not lista: scelti.append(None); continue
            scelti.append(rng.choice(lista))
        if None in scelti: mappa["saltati"][0] += 1; continue
        leg = []
        for i in scelti:
            k = X[i, 0, prima] / X[i, 3, prima]                                        # porta la serie corretta al prezzo vero della sera prima
            leg.append(dict(o=X[i, 2].astype("float64") * k, c=X[i, 3].astype("float64") * k, fr=np.ones(N), dv=np.zeros(N)))
        A, B = leg; pa, pb = float(A["c"][prima]), float(B["c"][prima]); dollari = u["rapp"] * u["pb"] / u["pa"]
        out.append(dict(A=A, B=B, sim=S[scelti[0]], simc=S[scelti[1]], rapp=dollari * pa / pb, contanti=0.0, entra=e, fine=fine, stato="casuale", ordine=(e, n),
                        uscita="open" if u["stato"] == "rotto" else "close", pa=pa, oa=float(A["o"][e]), ob=float(B["o"][e]) if np.isfinite(B["o"][e]) else None))
    return out


def registra(vid, parametri, m, n_op, esito, note):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    par = json.dumps(parametri, sort_keys=True)
    with f.open("a", newline="") as o:
        w = csv.writer(o)
        if nuovo: w.writerow("ora_utc prova variante parametri impronta scala commit seme operazioni totale annuo discesa sharpe_oltre_interessi totale_spy discesa_spy esito note".split())
        w.writerow([datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), 247, vid, par, hashlib.sha256(par.encode()).hexdigest()[:12], "giornaliera", "non letto (vietato leggere la storia di git)", "1-100" if "rimescolato" in vid else "-",
                    n_op, f"{m['totale']:.4f}", f"{m['annuo']:.4f}", f"{m['discesa']:.4f}", f"{m.get('sharpe', float('nan')):.3f}", f"{m['totale_spy']:.4f}", f"{m['discesa_spy']:.4f}", esito, note])


def main():
    RIS.mkdir(exist_ok=True); U, scartati = accordi(); aste = json.loads((D / "aste.json").read_text())
    pd.DataFrame(scartati, columns=["presa", "compra", "segnale", "motivo"]).to_csv(RIS / "scartati.csv", index=False)
    pd.DataFrame([{k: u[k] for k in ("sim", "simc", "acc", "rapporto", "contanti", "scarto", "stato", "pa", "pb", "medA")} | {"entrata": str(CAL[u["entra"]].date()), "fine": str(CAL[u["fine"]].date())} for u in U]).to_csv(RIS / "universo.csv", index=False)
    v1 = candidati_veri(U, aste); v2 = filtro_v2(U, v1)
    spy = pd.Series(SPY["Adj Close"].to_numpy(float), index=CAL).pct_change().iloc[C.INIZIO:]
    cont = contanti_giornalieri(spy.index); ris = {}
    for nome, cand in (("V1", v1), ("V2", v2)):
        x, fatti, conti = C.simula(cand); ris[nome] = dict(x=x, fatti=fatti, conti=conti, cand=cand)
    sh = [sharpe(ris[k]["x"] - cont) for k in ("V1", "V2")]; dif = {k: ris[k]["x"] - spy for k in ("V1", "V2")}; shd = [sharpe(dif[k]) for k in ("V1", "V2")]
    tutto = {}
    for nome in ("V1", "V2"):
        r = ris[nome]; x = r["x"]; e = esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=2); ed = esame(dif[nome], sharpe_versioni=shd, n_versioni=2)
        m = numeri(x, spy); m["sharpe"] = e["misure"]["sharpe"]
        n_eff = min(e["in_vigore"]["giorni_efficaci"], len(x)); s = e["misure"]["sharpe"]
        capp = dict(giorni=len(x), giorni_efficaci=e["in_vigore"]["giorni_efficaci"], t=s * math.sqrt(n_eff / GIORNI), p_batte=prob_non_fortuna(s, n_eff, e["misure"]["asimmetria"], e["misure"]["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"]),
                    p_sconto=e["esame"]["sconto"]["probabilita"], p_diff_sconto=ed["esame"]["sconto"]["probabilita"])
        comp = {int(a): float((1 + x[x.index.year == a]).prod() - (1 + cont[cont.index.year == a]).prod()) for a in range(2016, 2025)}
        anni = {int(a): (float((1 + x[x.index.year == a]).prod() - 1), float((1 + spy[spy.index.year == a]).prod() - 1)) for a in range(2016, 2025)}
        tutto[nome] = dict(numeri=m, esame=e, giudizio=giudizio(e), differenza=ed, cappato=capp, anni_composti_oltre_interessi=comp, anni=anni, conti=r["conti"], operazioni=len(r["fatti"]), candidati=len(r["cand"]))
        T = pd.DataFrame([dict(presa=p["u"]["sim"], compra=p["u"]["simc"], segnale=p["u"]["acc"], entrata=str(CAL[p["entrata_g"]].date()), uscita=str(CAL[p["uscita_g"]].date()), stato=p["u"]["stato"], scarto=round(p["u"]["scarto"], 4),
                               rapporto=p["u"]["rapp"], dollari=round(p["dollari"], 2), corto=round(p["corto"], 2), guadagno=round(p["pl"], 2), rendimento_sulla_presa=round(p["pl"] / p["dollari"], 4), aste_mancanti=p["u"]["oa_barra"] or p["u"]["ob_barra"]) for p in r["fatti"]])
        T.sort_values("entrata").to_csv(RIS / f"operazioni_{nome}.csv", index=False); x.to_csv(RIS / f"giorni_{nome}.csv", header=["rendimento"])
        registra(nome, dict(scarto_minimo=0.02, annuo_minimo=0.08 if nome == "V2" else None, quota=0.10, posti=5, spy=1.0, prestito=0.03, debito=0.0675), m, len(r["fatti"]), tutto[nome]["giudizio"]["scritta"], "versione scritta nelle regole")
        for et, kw, nota in (("prestito_zero", dict(prestito=0.0), "solo informazione (README)"), ("debito_compensato", dict(compensato=True), "solo informazione (README)")):
            xi = C.simula(r["cand"], **kw)[0]; mi = numeri(xi, spy); mi["sharpe"] = sharpe(xi - cont); tutto[nome][et] = mi
            registra(f"{nome}_{et}", kw, mi, len(r["fatti"]), "informazione", nota)
    # segnale rimescolato
    z = np.load(D / "pool.npz"); P = dict(S=list(z["S"]), X=z["X"], settore=z["settore"])
    S_, E_ = json.loads((D / "settori.json").read_text()), {}
    cache_med = {}
    def mediane(e):
        if e not in cache_med:
            w = P["X"][:, 1, max(0, e - 61):e - 1]
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore"); cache_med[e] = np.nanmedian(w, axis=1)
        return cache_med[e]
    mappa = dict(esclusi={u["sim"] for u in U} | {u["simc"] for u in U}, sett={}, sett_c={}, cache={}, mediane=mediane, saltati=[0])
    for u in U:
        mappa["sett"][(u["sim"], u["acc"])] = S_.get(f"{u['sim']}|{u['acc']}", ""); mappa["sett_c"][(u["simc"], u["acc"])] = S_.get(f"{u['simc']}|{u['acc']}", "")
    giri = []
    for seme in range(1, 101):
        fatti = sorted(ris["V1"]["fatti"], key=lambda p: (p["entrata_g"], p["u"]["acc"]))
        cand = casuali(fatti, seme, P, mappa); x, f, _ = C.simula(cand); m = numeri(x, spy); giri.append(dict(seme=seme, operazioni=len(f), passa=passa1(m), **m))
    g = pd.DataFrame(giri); g.to_csv(RIS / "rimescolato.csv", index=False)
    media = {k: float(g[k].mean()) for k in ("totale", "annuo", "discesa", "totale_spy", "discesa_spy")}
    registra("V1_rimescolato_100_giri", dict(giri=100, semi="1-100"), media, int(g.operazioni.mean()), f"{int(g.passa.sum())} giri su 100 passano il punto 1", "controllo scritto nelle regole (medie dei giri)")
    tutto["rimescolato"] = dict(passano=int(g.passa.sum()), mediana_totale=float(g.totale.median()), quantile95=float(g.totale.quantile(.95)), operazioni_medie=float(g.operazioni.mean()), saltati_totali=mappa["saltati"][0],
                                sopra_v1=int((g.totale >= tutto["V1"]["numeri"]["totale"]).sum()))
    (RIS / "tutto.json").write_text(json.dumps(tutto, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    for n in ("V1", "V2"):
        t = tutto[n]; m = t["numeri"]
        print(n, f"op {t['operazioni']}/{t['candidati']} tot {m['totale']:.3f} spy {m['totale_spy']:.3f} disc {m['discesa']:.3f} spy {m['discesa_spy']:.3f} sh {m['sharpe']:.3f}")
        print(n, "capp", {k: round(v, 3) for k, v in t["cappato"].items()}, t["giudizio"]["scritta"])
        print(n, "p batte", round(t["esame"]["confronto_spy"]["probabilita_di_battere_lo_spy"], 3), "diff sharpe", round(t["differenza"]["misure"]["sharpe"], 3), {k: t["conti"][k] for k in ("posti_pieni", "non_apribili", "senza_prezzo", "margine", "max_aperti")})
    print("rimescolato", tutto["rimescolato"])


if __name__ == "__main__": main()
