"""Prova 327: il conto da 10.000 $, le due versioni, l'esame, le varianti di sola informazione e il segnale rimescolato. Letture: AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_327.conto  ->  risultati.json, serie.csv, posizioni_V*.csv, rimescolato.csv, varianti.csv (in sola aggiunta)"""
import datetime as dt, json, math, warnings
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C18
from stock.ricerca.prova_319.conto import spese, cifre, criterio
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_327.comune import QUI, DATI, D, carica, universo

warnings.filterwarnings("ignore", category=DeprecationWarning)
CONTO, SEME, GIRI, POSTI = 10_000.0, 327, 200, 20
PRESTITO, DEBITO = 0.03, 0.0675
VERSIONI = {"V1": dict(peso=0.05, spy=0.0), "V2": dict(peso=0.025, spy=1.0)}
FESTE_2025 = pd.to_datetime(["2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18"])


def esteso(K):
    """Il calendario delle sedute allungato al 2025, solo per contare le sedute fino alle assemblee di inizio 2025 (nessun prezzo)."""
    return K.append(pd.bdate_range("2025-01-01", "2025-05-30").difference(FESTE_2025))


def piano(G):
    """Per ogni caso con una data buona: seduta d'entrata e d'uscita. Nessun rendimento."""
    K = G["K"]; X = esteso(K)
    e = pd.read_csv(QUI / "estratti.csv", parse_dates=["data", "assemblea"]); e = e[e.esito == "buona"].copy()
    seconda = X.searchsorted(e.data, side="right") + 1
    mi = X.searchsorted(e.assemblea)
    e["t_in"] = np.maximum(seconda, mi - 40); e["t_out"] = mi - 1
    e = e[(e.t_in < e.t_out) & (e.t_in < len(K) - 1)].copy()
    e["j"] = e.j.astype(int)
    e["top100"] = [int((universo(G, int(v))[0].med > m).sum()) < 100 for v, m in zip(e.v, e.med)]
    return e.sort_values(["t_in", "r12"]).reset_index(drop=True)


def mercato(G):
    K = G["K"]
    y = pd.read_csv(DATI / "yahoo_IWM.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
    m = K >= "2016-01-01"
    assert y.Close[m].notna().all() and s.Close[m].notna().all(), "IWM o SPY con buchi"
    G["iwm"], G["iwm_r"] = y.AdjClose.to_numpy(), y.Close.to_numpy()
    sotto = (y.Low <= 0.9 * y.Close.shift(1)).to_numpy()
    G["ssr"] = sotto | np.concatenate([[False], sotto[:-1]])
    G["spy"], G["spy_r"] = s["Adj Close"].to_numpy(), s.Close.to_numpy()
    c = G["T"]["c_a"].to_numpy(float)
    G["ultima"] = len(K) - 1 - np.argmax((~np.isnan(c))[::-1], axis=0)
    G["Cf"] = G["T"]["c_a"].ffill().to_numpy(float); G["Rf"] = G["T"]["c_r"].ffill().to_numpy(float)
    G["t0"] = int(K.searchsorted(pd.Timestamp("2016-01-01")))
    G["cassa"] = contanti_giornalieri(K).to_numpy()
    G["gg"] = np.concatenate([[0], np.diff(K.values).astype("timedelta64[D]").astype(int)])
    mese = pd.Series(np.arange(len(K)), index=K).groupby([K.year, K.month]).first(); G["mese"] = set(mese.tolist())


def simula(G, ev, peso, spy, aste, prestito=PRESTITO, compensa=False, scarto_asta=True):
    K, C, R = G["K"], G["Cf"], G["Rf"]
    iwm, iwr, sp, spr = G["iwm"], G["iwm_r"], G["spy"], G["spy_r"]
    t0, T_ = G["t0"], len(K)
    coda = {}
    for x in ev.itertuples(): coda.setdefault(int(x.t_in), []).append((int(x.cik), int(x.j), int(x.t_out), bool(x.top100)))
    cassa, pos, ui, us = CONTO, {}, 0.0, 0.0
    eq = np.full(T_, np.nan); prec = CONTO; lunghi = corti = 0.0
    st = dict(casi=len(ev), aperte=0, gia_dentro=0, senza_posto=0, quota_intera=0, tetto_saltate=0, tetto_ridotte=0, regola_201=0, senza_prezzo=0, fine_serie=0,
              chiusure_forzate=0, aste=0, senza_asta=0, spese=0.0, prestito=0.0, debito=0.0, interessi=0.0, lungo=[], corto=[], n_pos=[], espo=[], espo_apertura=0.0)
    chiuse, salti = [], []

    def d_asta(t, j):
        """(prezzo grezzo, prezzo corretto) d'asta; se manca, la chiusura."""
        a = aste.get((G["nome"][G["cols"][j]], t)) if aste is not None else None
        if a and abs(a / R[t, j] - 1) < 0.05: st["aste"] += 1; return a, a * C[t, j] / R[t, j], True
        st["senza_asta"] += 1; return R[t, j], C[t, j], False

    def i_asta(t):
        a = aste.get(("IWM", t)) if aste is not None else None
        if a and abs(a / iwr[t] - 1) < 0.02: return a, a * iwm[t] / iwr[t]
        return iwr[t], iwm[t]

    def paga(val, pr, vendita, scarto, asta=False):
        s = spese(val, pr, vendita, 0.0 if (asta and not scarto_asta) else scarto); st["spese"] += s
        return s

    def muovi_iwm(t, quote, asta=False):
        """quote > 0 ricompra, quote < 0 vende allo scoperto. ui = unità vendute (prezzo corretto)."""
        nonlocal cassa, ui
        if not quote: return
        pr, pa = i_asta(t) if asta else (iwr[t], iwm[t])
        unita = quote * pr / pa
        if quote > 0 and unita > ui: unita = ui
        val = abs(unita) * pa
        ui -= unita
        cassa -= math.copysign(val, quote) + paga(val, pr, quote < 0, 0.0002, asta)

    def muovi_titolo(t, p, d, pr, pa, asta):
        """d azioni grezze: positivo compra, negativo vende."""
        nonlocal cassa
        val = abs(d) * pr; u = d * pr / pa
        s = paga(val, pr, d < 0, 0.0002 if p["top"] else 0.0005, asta)
        cassa -= math.copysign(val, d) + s; p["u"] += u
        if d > 0: p["speso"] += val + s
        else: p["reso"] += val - s

    def chiudi(cik, t, motivo, asta):
        p = pos[cik]; j = p["j"]
        pr, pa, vera = d_asta(t, j) if asta else (R[t, j], C[t, j], False)
        tot_pos = sum(q["u"] * C[t, q["j"]] for q in pos.values())
        parte = p["u"] * C[t, j] / tot_pos if tot_pos > 0 else 0.0
        muovi_titolo(t, p, -p["u"] * pa / pr, pr, pa, vera)
        pos.pop(cik)
        quote_ora = ui * iwm[t] / iwr[t]
        muovi_iwm(t, round(parte * quote_ora) if pos else quote_ora, asta)
        chiuse.append((str(K[p["t"]].date()), str(K[t].date()), G["cols"][j], cik, round(p["speso"], 2), round(p["reso"], 2), motivo))

    for t in range(t0, T_):
        if t > t0:
            gg = G["gg"][t]
            frutto = G["cassa"][t] * max(0.0, prec - lunghi)
            pr_ = prestito * gg / 360 * corti
            deb = DEBITO * gg / 360 * max(0.0, lunghi - prec - (corti if compensa else 0.0))
            cassa += frutto - pr_ - deb
            st["interessi"] += frutto; st["prestito"] += pr_; st["debito"] += deb
        for cik, p in pos.items():
            q = C[t, p["j"]] / C[t - 1, p["j"]] - 1
            if q > 1.0 or q < -0.7: salti.append((str(K[t].date()), G["cols"][p["j"]], round(float(q), 2), round(float(R[t, p["j"]] / R[t - 1, p["j"]] - 1), 2)))
        for cik in list(pos):
            p = pos[cik]
            if t >= p["fine"]: chiudi(cik, t, "vigilia assemblea", True)
            elif t >= G["ultima"][p["j"]] and t < T_ - 1: st["fine_serie"] += 1; chiudi(cik, t, "fine serie", False)
            elif t == T_ - 1: chiudi(cik, t, "fine periodo", False)
        tot = cassa + us * sp[t] + sum(p["u"] * C[t, p["j"]] for p in pos.values()) - ui * iwm[t]
        if t in G["mese"] or t == t0:
            if spy:                                           # SPY al 100%, a frazioni
                d = spy * tot / spr[t] - us * sp[t] / spr[t]
                val = abs(d) * spr[t]
                cassa -= math.copysign(val, d) + paga(val, spr[t], d < 0, 0.0002); us += d * spr[t] / sp[t]
            for cik, p in pos.items():
                j = p["j"]
                d = math.floor(peso * tot / R[t, j]) - round(p["u"] * C[t, j] / R[t, j])
                if d: muovi_titolo(t, p, d, R[t, j], C[t, j], False)
            if pos:
                lungo_titoli = sum(p["u"] * C[t, p["j"]] for p in pos.values())
                d = round(ui * iwm[t] / iwr[t] - lungo_titoli / iwr[t])          # > 0 ricompra
                if not (d < 0 and G["ssr"][t]): muovi_iwm(t, d)
        for cik, j, fine, top in coda.get(t, []):
            if cik in pos: st["gia_dentro"] += 1; continue
            if t == T_ - 1: continue
            if np.isnan(G["R"][t, j]) or G["ultima"][j] <= t: st["senza_prezzo"] += 1; continue
            if G["ssr"][t]: st["regola_201"] += 1; continue
            if len(pos) >= POSTI: st["senza_posto"] += 1; continue
            lungo_ora = us * sp[t] + sum(p["u"] * C[t, p["j"]] for p in pos.values())
            tot = cassa + lungo_ora - ui * iwm[t]
            posto = (2 * tot - lungo_ora - ui * iwm[t]) / 2
            pr, pa, vera = d_asta(t, j)
            val = min(peso * tot, posto)
            n = math.floor(val / pr) if val > 0 else 0
            if n < 1:
                st["tetto_saltate" if posto < pr else "quota_intera"] += 1; continue
            if posto < peso * tot: st["tetto_ridotte"] += 1
            p = dict(j=j, u=0.0, t=t, fine=fine, top=top, speso=0.0, reso=0.0); pos[cik] = p
            muovi_titolo(t, p, n, pr, pa, vera); st["aperte"] += 1
            muovi_iwm(t, -round(n * pr / i_asta(t)[0]), True)
            lu = us * sp[t] + sum(q["u"] * C[t, q["j"]] for q in pos.values())
            st["espo_apertura"] = max(st["espo_apertura"], (lu + ui * iwm[t]) / (cassa + lu - ui * iwm[t]))
        titoli = sum(p["u"] * C[t, p["j"]] for p in pos.values())
        lunghi = titoli + us * sp[t]; corti = ui * iwm[t]; tot = cassa + lunghi - corti
        req = 0.25 * titoli + 0.30 * us * sp[t] + (max(5 * corti / iwr[t], 0.30 * corti) if corti > 1e-9 else 0.0)
        if pos and tot < req:
            st["chiusure_forzate"] += 1
            for cik in list(pos): chiudi(cik, t, "margine", False)
            titoli = 0.0; lunghi = us * sp[t]; corti = ui * iwm[t]; tot = cassa + lunghi - corti
        eq[t] = tot; prec = tot
        assert tot > 0, (K[t], "conto sotto zero")
        st["lungo"].append(lunghi / tot); st["corto"].append(corti / tot); st["n_pos"].append(len(pos)); st["espo"].append((lunghi + corti) / tot)
    s = pd.Series(eq[t0:], index=K[t0:]); r = s / s.shift(1) - 1; r.iloc[0] = s.iloc[0] / CONTO - 1
    return r, st, chiuse, salti


def registra(versione, stato, **x):
    f = QUI / "varianti.csv"
    if not f.exists(): f.write_text("ora_utc,versione,stato,seme,dettagli\n")
    with f.open("a") as h:
        h.write(f"{dt.datetime.now(dt.timezone.utc):%F %T},{versione},{stato},{SEME},\"{json.dumps(x).replace(chr(34), chr(39))}\"\n")


def sposta(ev, K, rng):
    """Entrata e uscita spostate insieme in avanti di 60-300 giorni di calendario."""
    d = rng.integers(60, 301, len(ev))
    nuovo = K.searchsorted(K[ev.t_in.to_numpy()] + pd.to_timedelta(d, "D"))
    x = ev.assign(t_out=nuovo + (ev.t_out - ev.t_in), t_in=nuovo)
    return x[x.t_in < len(K) - 1].sort_values(["t_in", "r12"])


def main():
    for n in VERSIONI: registra(n, "avviata")
    try:
        G = carica(); mercato(G); K = G["K"]
        ev = piano(G)
        a = pd.read_parquet(D / "aste.parquet"); a["t"] = K.get_indexer(pd.to_datetime(a.data))
        aste = {(s, int(t)): p for s, t, p in zip(a.simbolo, a.t, a.asta) if t >= 0}
        ris = {n: simula(G, ev, v["peso"], v["spy"], aste) for n, v in VERSIONI.items()}
    except Exception as e:
        registra("tutte", "errore", errore=repr(e)[:300]); raise
    serie = {n: x[0] for n, x in ris.items()}
    idx = serie["V1"].index; cont = contanti_giornalieri(idx)
    spy = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"].pct_change().reindex(idx)
    assert spy.notna().all()
    for n in VERSIONI: controlla_serie(serie[n])
    pd.DataFrame({**serie, "SPY": spy, "contanti": cont}).to_csv(QUI / "serie.csv", index_label="data")
    sh = [E.sharpe(serie[n] - cont) for n in VERSIONI]; shd = [E.sharpe(serie[n] - spy) for n in VERSIONI]
    base = cifre(spy)
    Q = dict(periodo=[str(idx[0].date()), str(idx[-1].date())], sedute=len(idx), spy=base, casi=len(ev), primo_ingresso=str(K[int(ev.t_in.min())].date()), versioni={})
    anni_cash = (1 + cont).groupby(idx.year).prod() - 1; anni_spy = (1 + spy).groupby(idx.year).prod() - 1
    for n, v in VERSIONI.items():
        r, st, chiuse, salti = ris[n]; a_ = cifre(r)
        e = E.esame(r, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=2); gi = giudizio(e)
        d = E.esame(r - spy, sharpe_versioni=shd, n_versioni=2)
        iv, m, ms = e["in_vigore"], e["misure"], e["confronto_spy"]["misure"]
        neff = min(iv["giorni_efficaci"], len(r)); md = d["misure"]; nd = min(d["in_vigore"]["giorni_efficaci"], len(r))
        dentro = [q for q in sh if abs(q * math.sqrt(len(r) / 252)) <= 3]; dd_ = [q for q in shd if abs(q * math.sqrt(len(r) / 252)) <= 3]
        composto = (1 + r).groupby(idx.year).prod() - 1
        P = pd.DataFrame(chiuse, columns=["ingresso", "uscita", "serie", "cik", "speso", "reso", "motivo"]); P.to_csv(QUI / f"posizioni_{n}.csv", index=False)
        lungo, corto, npos, espo = (st.pop(k) for k in ("lungo", "corto", "n_pos", "espo"))
        r17 = r[r.index >= "2017-01-01"]; s17 = spy.reindex(r17.index)
        sh17 = [E.sharpe((serie[k] - cont)[r17.index]) for k in VERSIONI]
        e17 = E.esame(r17, confronto=s17, contanti=cont, sharpe_versioni=sh17, n_versioni=2)
        Q["versioni"][n] = dict(
            cifre=a_, criterio=criterio(a_, base), giudizio=gi["scritta"], anni_in_perdita=gi["anni_in_perdita"],
            p_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=d["esame"]["sconto"]["probabilita"], p_esame=e["esame"]["sconto"]["probabilita"],
            t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], t_giorni_veri=m["sharpe"] * math.sqrt(neff / 252),
            p_sopra_spy_giorni_veri=E.prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=ms["sharpe"]),
            p_esame_giorni_veri=C18.sharpe_corretto(m["sharpe"], neff, m["asimmetria"], m["curtosi"], dentro if len(dentro) >= 2 else sh, 2),
            p_differenza_giorni_veri=C18.sharpe_corretto(md["sharpe"], nd, md["asimmetria"], md["curtosi"], dd_ if len(dd_) >= 2 else shd, 2),
            sharpe_oltre=m["sharpe"], sharpe_spy_oltre=ms["sharpe"],
            anni={int(y): dict(conto=float(composto[y]), oltre_composto=float(composto[y] - anni_cash[y]), oltre_somma=float(e["per_anno"][y]), spy=float(anni_spy[y]),
                               aperte=int(P.ingresso.str.startswith(str(y)).sum())) for y in composto.index},
            anni_in_perdita_composto=[int(y) for y in composto.index if composto[y] - anni_cash[y] <= 0],
            dal_2017=dict(cifre(r17), spy=cifre(s17), criterio=criterio(cifre(r17), cifre(s17)), giudizio=giudizio(e17)["scritta"],
                          p_sopra_spy=e17["confronto_spy"]["probabilita_di_battere_lo_spy"], t=e17["in_vigore"]["t_robusto"]),
            operazioni=st["aperte"], conti=st, lungo_medio=float(np.mean(lungo)), corto_medio=float(np.mean(corto)), corto_massimo=float(np.max(corto)),
            posizioni_medie=float(np.mean(npos)), posizioni_massime=int(np.max(npos)), esposizione_massima=float(np.max(espo)),
            spese_totali=st["spese"] + st["prestito"] + st["debito"], guadagno_medio_titolo=float((P.reso / P.speso - 1).mean()), salti=salti)
        for nome, kw in (("prestito_zero", dict(prestito=0.0)), ("prestito_15", dict(prestito=0.15)), ("debito_compensato", dict(compensa=True)),
                         ("aste_senza_scarto", dict(scarto_asta=False)), ("chiusure_giornaliere", dict(chiusure=True))):
            ch = kw.pop("chiusure", False)
            y, s2, _, _ = simula(G, ev, v["peso"], v["spy"], None if ch else aste, **kw)
            c2 = cifre(y); g2 = giudizio(E.esame(y, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=2))
            Q["versioni"][n][nome] = dict(c2, criterio=criterio(c2, base), giudizio=g2["scritta"], operazioni=s2["aperte"])
            registra(n + " " + nome, "finita (solo informazione)", annuo=round(c2["annuo"], 5), discesa=round(c2["discesa"], 5), criterio=criterio(c2, base))
        z = Q["versioni"][n]
        registra(n, "finita", operazioni=z["operazioni"], annuo=round(a_["annuo"], 5), discesa=round(a_["discesa"], 5), sharpe=round(a_["sharpe"], 3), spese=round(z["spese_totali"], 2),
                 annuo_spy=round(base["annuo"], 5), discesa_spy=round(base["discesa"], 5), criterio=z["criterio"], p_sopra_spy=round(z["p_sopra_spy"], 4),
                 p_differenza=round(z["p_differenza"], 4), t=round(z["t"], 2), giudizio=z["giudizio"])
    (QUI / "risultati.json").write_text(json.dumps(Q, indent=1, default=float))
    registra("V1 rimescolata", "avviata", giri=GIRI)
    rng = np.random.default_rng(SEME); righe = []
    for i in range(GIRI):
        x = sposta(ev, K, rng)
        r, s3, _, _ = simula(G, x, 0.05, 0.0, None)
        c3 = cifre(r); righe.append(dict(giro=i, operazioni=s3["aperte"], annuo=c3["annuo"], discesa=c3["discesa"], passa=criterio(c3, base)))
    S = pd.DataFrame(righe); S.to_csv(QUI / "rimescolato.csv", index=False)
    v1 = Q["versioni"]["V1"]["chiusure_giornaliere"]["annuo"]
    Q["rimescolato"] = dict(giri=GIRI, passa=int(S.passa.sum()), operazioni_medie=float(S.operazioni.mean()), annuo_mediano=float(S.annuo.median()), annuo_05=float(S.annuo.quantile(.05)),
                            annuo_95=float(S.annuo.quantile(.95)), sotto_v1=int((S.annuo < v1).sum()), discesa_mediana=float(S.discesa.median()))
    registra("V1 rimescolata", "finita", **{k: round(q, 5) for k, q in Q["rimescolato"].items()})
    (QUI / "risultati.json").write_text(json.dumps(Q, indent=1, default=float))
    print("periodo", Q["periodo"], "casi", len(ev), "SPY %.4f %.3f %.2f" % (base["annuo"], base["discesa"], base["sharpe"]))
    for n, z in Q["versioni"].items():
        a_ = z["cifre"]
        print(n, "op %d annuo %.4f dd %.3f sh %.2f crit %s pS %.3f pD %.3f t %.2f pE %.3f spese %.0f" % (z["operazioni"], a_["annuo"], a_["discesa"], a_["sharpe"], z["criterio"], z["p_sopra_spy"], z["p_differenza"], z["t"], z["p_esame"], z["spese_totali"]))
        print("  ", z["giudizio"], "| composto", z["anni_in_perdita_composto"], "| neff", z["giorni_efficaci"], "salti", len(z["salti"]))
    print("rimescolato", Q["rimescolato"])


if __name__ == "__main__":
    main()
