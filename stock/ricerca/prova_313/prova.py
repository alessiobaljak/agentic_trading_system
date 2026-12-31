"""Prova 313: conto, esame, segnale rimescolato. Uso: python3 -m stock.ricerca.prova_313.prova [--controllo]
--controllo guarda solo i prezzi d'asta (nessun rendimento)."""
import json, math, sys, time, warnings
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_313.dati import prezzi

QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; D = DATI / "p313"
BASE, QUOTA, N, SEME = 10000.0, 0.04, 25, 313
FINE_V = {"V1": 1, "V2": 2, "V3": 3}                        # indice in (entrata, 5a, 10a, ultima)
warnings.filterwarnings("ignore", category=FutureWarning); warnings.filterwarnings("ignore", category=RuntimeWarning)


def carica():
    """Per ogni mese di scambio: prezzi di tutti i titoli dell'universo del mese prima (matrici sedute x titoli)."""
    A = pd.read_parquet(D / "segnale.parquet", columns=["mese", "cik", "col", "simbolo", "med", "netto", "segnale"])
    T, _ = prezzi(); K = T["c_a"].index
    cols = sorted(set(A.col)); j = {c: i for i, c in enumerate(cols)}
    ca, oa, cr = (T[k][cols].to_numpy(float) for k in ("c_a", "o_a", "c_r")); del T
    cf = pd.DataFrame(ca).ffill().to_numpy(); crf = pd.DataFrame(cr).ffill().to_numpy()
    s = pd.Series(np.arange(len(K)), index=K)
    G = {str(m): (int(x.iloc[0]), int(x.iloc[4]), int(x.iloc[9]), int(x.iloc[-1])) for m, x in s.groupby(K.to_period("M"))}
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    difficili = set(tit.index[tit.facile_prestito.astype(str) == "False"])
    mesi = sorted(A.mese.unique()); M = []; conta = dict(aperture=0, asta_ap_manca=0, asta_ch_manca=0, uscite=0)
    for prima, dopo in zip(mesi[:-1], mesi[1:]):
        if dopo < "2016-03": continue
        u = A[A.mese == prima]; jj = u.col.map(j).to_numpy(); e = G[dopo][0]; fine = G[dopo][3]
        base = u.simbolo.str.split("~").str[0].to_numpy()

        def asta(t, quale):
            d = pd.concat([pd.read_parquet(D / c / f"{K[t].date()}.parquet") for c in ("aste", "resto")]).groupby("sim")[quale].first()
            return d.reindex(base).to_numpy(float)

        giro = ca[e:fine + 1][:, jj]; percorso = cf[e:fine + 1][:, jj]; grezzo = crf[e:fine + 1][:, jj]
        o_gr = oa[e, jj] * cr[e, jj] / ca[e, jj]
        ap = asta(e, "ap"); buona = np.isfinite(ap) & (np.abs(ap / o_gr - 1) <= 0.25); pr = np.where(buona, ap, o_gr)
        pa = pr * ca[e, jj] / cr[e, jj]
        ok = np.isfinite(pa) & (pa > 0)
        conta["aperture"] += int(ok.sum()); conta["asta_ap_manca"] += int((ok & ~buona).sum())
        uscite = {}
        for k in (1, 2, 3):
            x = G[dopo][k]; ch = asta(x, "ch"); h = x - e
            buona = np.isfinite(ch) & (np.abs(ch / cr[x, jj] - 1) <= 0.25)
            uscite[k] = np.where(buona, ch * ca[x, jj] / cr[x, jj], percorso[h])
            vivi = np.isfinite(ca[x, jj]) & ok
            conta["uscite"] += int(vivi.sum()); conta["asta_ch_manca"] += int((vivi & ~buona).sum())
        M.append(dict(mese=dopo, G=G[dopo], pa=pa, pr=pr, pc=cr[G[prima][3], jj], ok=ok, percorso=percorso, grezzo=grezzo, uscite=uscite,
                      med=u.med.to_numpy(), segnale=u.segnale.to_numpy(), netto=u.netto.to_numpy(float), col=u.col.to_numpy(),
                      difficile=np.isin(base, list(difficili))))
    return K, M, conta


def gira(K, M, cont, v="V1", prestito=0.03, scarto=0.0, facili=False, segnale="segnale", compensa=False, mescola=None, spese_zero=False):
    k = FINE_V[v]; primo = M[0]["G"][0]; T = len(K)
    salto = np.r_[0, np.diff(K.values).astype("timedelta64[D]").astype(int)]
    perM = {m["G"][0]: m for m in M}
    eq = BASE; r = np.zeros(T); st = dict(aperte=0, spese=0.0, forzate=0, saltati_quota=0, venduto=[], comprato=[], zero=0, lordo_l=[], lordo_c=[], op=[])
    t = primo
    while t < T:
        m = perM.get(t)
        if m is None:
            eq_prima = eq; eq += cont[t] * eq; r[t] = eq / eq_prima - 1; t += 1; continue
        e = m["G"][0]; x = m["G"][k]; H = x - e
        sg = m[segnale] if mescola is None else mescola.permutation(m[segnale])
        ordine_l = np.lexsort((-m["med"], -sg)); ordine_c = np.lexsort((-m["med"], sg))
        quota = QUOTA * eq
        lunghi = ordine_l[m["ok"][ordine_l]][:N]
        cand = ordine_c[m["ok"][ordine_c]]
        if facili: cand = cand[~m["difficile"][cand]]
        sta = m["pc"][cand] <= quota
        corti = cand[sta][:N]
        if len(corti): st["saltati_quota"] += int((~sta[:int(np.flatnonzero(cand == corti[-1])[0]) + 1]).sum())
        idx = np.r_[lunghi, corti]; lato = np.r_[np.ones(len(lunghi)), -np.ones(len(corti))]
        n = np.floor(quota / m["pc"][idx]); st["zero"] += int((n < 1).sum())
        idx, lato, n = idx[n >= 1], lato[n >= 1], n[n >= 1]
        V0 = n * m["pr"][idx]
        V = V0 * m["percorso"][:H + 1, idx] / m["pa"][idx]
        V[H] = V0 * m["uscite"][k][idx] / m["pa"][idx]
        grezzo = m["grezzo"][:H + 1, idx]
        aperto = np.ones(len(idx), bool); lg, ct = lato > 0, lato < 0

        def costi(valore, az, vende):
            if spese_zero: return 0.0
            c = (0.0043 + 0.000003) * az + scarto * valore
            c = c + np.where(vende, 20.6e-6 * valore + np.minimum(0.000166 * az, 8.30), 0.0)
            return float(c.sum())

        st["aperte"] += len(idx); st["venduto"].append(V0[ct].sum() / eq); st["comprato"].append(V0[lg].sum() / eq)
        prec = V0.copy()
        for h in range(H + 1):
            d = e + h; prima = eq
            L = prec[aperto & lg].sum() if h else 0.0; S = prec[aperto & ct].sum() if h else 0.0
            fin = prestito * S * salto[d] / 365 + 0.0675 * max(L - prima - (S if compensa else 0.0), 0.0) * salto[d] / 360
            inc = cont[d] * max(prima - L, 0.0)
            pnl = float((lato * (V[h] - prec) * aperto).sum())
            eq += pnl - (0.0 if spese_zero else fin) + inc; st["spese"] += 0.0 if spese_zero else fin
            if h == 0:
                c = costi(V0, n, ct); eq -= c; st["spese"] += c
            if h == H:
                c = costi(V[H][aperto], n[aperto], lg[aperto]); eq -= c; st["spese"] += c
            prec = V[h].copy()
            if h < H:                                              # margine alla chiusura
                while aperto.any():
                    az = V[h] / grezzo[h]
                    serve = 0.25 * V[h][aperto & lg].sum() + np.where(grezzo[h] >= 5, np.maximum(5 * az, 0.30 * V[h]), np.maximum(2.5 * az, V[h]))[aperto & ct].sum()
                    if eq >= serve: break
                    i = int(np.argmax(np.where(aperto, V[h], -1))); c = costi(V[h][[i]], n[[i]], lg[[i]]); eq -= c; st["spese"] += c
                    aperto[i] = False; st["forzate"] += 1
            if eq <= 0: raise RuntimeError("conto a zero")
            r[d] = eq / prima - 1
        rend = V[H] / V0 - 1
        st["lordo_l"].append((m["mese"], float(rend[lg].mean()))); st["lordo_c"].append((m["mese"], float(rend[ct].mean())))
        if mescola is None:
            st["op"] += [(m["mese"], m["col"][i], int(s), float(nn), float(v0), float(z)) for i, s, nn, v0, z in zip(idx, lato, n, V0, rend)]
        t = x + 1
    return pd.Series(r[primo:], index=K[primo:]), st


def misure(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy())])
    return float(eq[-1] ** (252 / len(x)) - 1), float((eq / np.maximum.accumulate(eq) - 1).min())


def criterio(x, spy):
    a, d = misure(x); sa, sd = misure(spy)
    return bool(a > sa and d >= sd)


def riga(x, st, spy, cont):
    a, d = misure(x)
    anni = sorted(set(x.index.year))
    comp = {int(y): float((1 + x[x.index.year == y]).prod() - (1 + cont[x.index.year == y]).prod()) for y in anni}
    return dict(annuo=a, discesa=d, sharpe=E.sharpe(x - cont), sharpe_grezzo=E.sharpe(x), finale=float(BASE * (1 + x).prod()), criterio=criterio(x, spy),
                operazioni=st["aperte"], spese=round(st["spese"], 0), venduto=float(np.mean(st["venduto"])), comprato=float(np.mean(st["comprato"])),
                forzate=st["forzate"], saltati_quota=st["saltati_quota"], quota_zero=st["zero"],
                anni_conto={int(y): float((1 + x[x.index.year == y]).prod() - 1) for y in anni}, anni_oltre_composto=comp,
                anni_somma={int(y): float((x - cont)[x.index.year == y].mean() * 252) for y in anni},
                lordo_comprati_per_mese=float(np.mean([z for _, z in st["lordo_l"]])), lordo_venduti_per_mese=float(np.mean([z for _, z in st["lordo_c"]])))


def registra(nome, tipo, stato, dati):
    f = QUI / "varianti.csv"
    d = pd.DataFrame([dict(ora_utc=time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), versione=nome, tipo=tipo, stato=stato, dettaglio=json.dumps(dati, default=float))])
    d.to_csv(f, mode="a", header=not f.exists(), index=False)


def breve(o):
    return {k: o[k] for k in ("annuo", "discesa", "sharpe", "criterio", "operazioni", "spese", "finale")}


def main():
    K, M, conta = carica()
    print("aste", conta, "mesi", len(M), M[0]["mese"], M[-1]["mese"])
    if "--controllo" in sys.argv: return
    cont_s = contanti_giornalieri(K); cont = cont_s.to_numpy(float)
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    spy_tutto = vault.taglia(y).pct_change().reindex(K)
    X, fuori = {}, {"aste": conta, "versioni": {}, "informazioni": {}}
    for v in ("V1", "V2", "V3"):
        try:
            x, st = gira(K, M, cont, v)
        except Exception as err:
            registra(v, "versione", "errore", repr(err)); raise
        vault.controlla_serie(x); spy = spy_tutto.loc[x.index]; c = cont_s.loc[x.index]
        X[v] = x; fuori["versioni"][v] = riga(x, st, spy, c)
        registra(v, "versione", "calcolata", breve(fuori["versioni"][v]))
        pd.DataFrame(st["op"], columns=["mese", "col", "lato", "azioni", "valore", "rendimento"]).to_csv(D / f"operazioni_{v}.csv", index=False)
    x0 = X["V1"]; spy = spy_tutto.loc[x0.index]; c = cont_s.loc[x0.index]
    a, d = misure(spy)
    fuori["spy"] = dict(annuo=a, discesa=d, sharpe=E.sharpe(spy - c), giorni=len(spy), anni={int(z): float((1 + spy[spy.index.year == z]).prod() - 1) for z in sorted(set(spy.index.year))})
    pd.DataFrame(X).assign(spy=spy, contanti=c).to_csv(QUI / "serie.csv")
    sv = [E.sharpe(z - c) for z in X.values()]; sd = [E.sharpe(z - spy) for z in X.values()]
    for v, x in X.items():
        z = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sv, n_versioni=3)
        dz = E.esame(x - spy, contanti=c * 0, sharpe_versioni=sd, n_versioni=3)
        n = min(z["in_vigore"]["giorni_efficaci"], len(x)); m = z["misure"]
        nd = min(dz["in_vigore"]["giorni_efficaci"], len(x))
        fuori["versioni"][v]["esame"] = dict(
            giudizio=giudizio(z), t=z["in_vigore"]["t_robusto"], giorni_efficaci=z["in_vigore"]["giorni_efficaci"], giorni=len(x),
            t_tetto=m["sharpe"] * math.sqrt(n / 252), prob_scontata=z["esame"]["sconto"]["probabilita"],
            prob_batte_spy=z["confronto_spy"]["probabilita_di_battere_lo_spy"],
            prob_batte_spy_tetto=E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=z["confronto_spy"]["misure"]["sharpe"]),
            prob_differenza=dz["esame"]["sconto"]["probabilita"], giorni_efficaci_differenza=dz["in_vigore"]["giorni_efficaci"], giorni_eff_diff_tetto=nd)
        registra(v, "esame", "calcolato", fuori["versioni"][v]["esame"])
    info = {"scarto 0,05% per lato": dict(scarto=0.0005), "prestito zero": dict(prestito=0.0), "prestito 15%": dict(prestito=0.15),
            "senza i non facili da prestare": dict(facili=True), "NETTO al posto del SEGNALE": dict(segnale="netto"),
            "debito compensato dal ricavato": dict(compensa=True), "senza spese (lordo)": dict(spese_zero=True)}
    for nome, par in info.items():
        for v in ("V1", "V2", "V3"):
            x, st = gira(K, M, cont, v, **par)
            fuori["informazioni"][f"{v} {nome}"] = o = riga(x, st, spy, c)
            registra(f"{v} {nome}", "informazione", "calcolata", breve(o))
    rng = np.random.default_rng(SEME); R = []
    for giro in range(100):
        x, st = gira(K, M, cont, "V1", mescola=rng)
        a, d = misure(x); R.append(dict(giro=giro, annuo=a, discesa=d, sharpe=E.sharpe(x - c), passa=criterio(x, spy)))
    R = pd.DataFrame(R); R.to_csv(QUI / "rimescolato.csv", index=False)
    fuori["rimescolato"] = dict(passa=int(R.passa.sum()), annuo_mediano=float(R.annuo.median()), annuo_95=float(R.annuo.quantile(.95)), sharpe_mediano=float(R.sharpe.median()),
                                quota_sotto_V1=float((R.annuo < fuori["versioni"]["V1"]["annuo"]).mean()))
    registra("V1 rimescolato 100 giri", "controllo", "calcolato", fuori["rimescolato"])
    (QUI / "risultati.json").write_text(json.dumps(fuori, indent=1, ensure_ascii=False, default=float))
    print("fatto")


if __name__ == "__main__":
    main()
