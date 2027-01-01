"""Prova 319: il conto da 10.000 $, le tre versioni, l'esame, le varianti di sola informazione e il segnale rimescolato. Letture: AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_319.conto  ->  risultati.json, serie.csv, posizioni_V*.csv, rimescolato.csv, varianti.csv (in sola aggiunta)"""
import datetime as dt, json, math, warnings
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C18
from stock.ricerca.prova_319.eventi import universo, serie, QUI, DATI, D
from stock.ricerca.vault import controlla_serie

warnings.filterwarnings("ignore", category=DeprecationWarning)
CONTO, SEME, GIRI, POSTI, PESO = 10_000.0, 319, 200, 25, 0.04
PRESTITO, DEBITO = 0.03, 0.0675
VERSIONI = {"V1": dict(tenuta=126, dieci=False), "V2": dict(tenuta=252, dieci=False), "V3": dict(tenuta=126, dieci=True)}
FASCE = [5e6, 20e6, 100e6]


def spese(valore, grezzo, vendita, scarto=0.0005):
    az = valore / grezzo
    s = valore * scarto + az * (0.0043 + 0.000003)
    if vendita: s += valore * 20.60e-6 + min(0.000166 * az, 8.30)
    return s


def carica():
    G = universo(); T, K = G["T"], G["K"]
    ca, cr = (T[k].to_numpy(float) for k in ("c_a", "c_r"))
    G["ultima"] = len(K) - 1 - np.argmax((~np.isnan(ca))[::-1], axis=0)
    G["C"] = T["c_a"].ffill().to_numpy(float); G["R"] = T["c_r"].ffill().to_numpy(float)
    x = pd.read_csv(DATI / "alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz")
    x["g"] = pd.to_datetime(x.ora.astype(str).str[:10]); x = x.set_index("g").Close.reindex(K[K >= "2016-01-01"])
    y = pd.read_csv(DATI / "yahoo_IWM.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
    assert x.notna().all() and y.Close[K >= "2016"].notna().all(), "IWM con buchi"
    G["iwm"] = x.reindex(K).to_numpy(); G["iwm_r"] = y.Close.to_numpy()
    G["t0"] = int(K.searchsorted(pd.Timestamp("2016-01-01")))
    G["cassa"] = contanti_giornalieri(K).to_numpy()
    G["giorni"] = np.concatenate([[0], np.diff(K.values).astype("timedelta64[D]").astype(int)])
    mese = pd.Series(np.arange(len(K)), index=K).groupby([K.year, K.month]).first(); G["mese"] = set(mese.tolist())
    sett = pd.Series(np.arange(len(K)), index=K).groupby([K.isocalendar().year.to_numpy(), K.isocalendar().week.to_numpy()]).last(); G["venerdi"] = set(sett.tolist())
    return G


def minimi(G, barre, col_di):
    """(t, j) -> (minimo grezzo, chiusura grezza) dalle barre scaricate; col_di: simbolo -> colonne."""
    K = G["K"]; out = {}
    t = K.get_indexer(pd.to_datetime(barre.data))
    for s, tt, l, c in zip(barre.simbolo, t, barre.l, barre.c):
        if tt >= 0:
            for j in col_di.get(s, []): out[(int(tt), j)] = (l, c)
    return out


def attiva201(G, M, t, j, mancati=None):
    """Vero se il titolo ha perso il 10% in quella seduta o in quella prima. Senza il minimo vale la chiusura."""
    for d in (t, t - 1):
        prima = G["R"][d - 1, j]
        q = M.get((d, j)); p = M.get((d - 1, j))
        if q and p and abs(q[1] / G["R"][d, j] - 1) < 0.02:
            if q[0] <= 0.9 * p[1]: return True
        else:
            if mancati is not None: mancati[0] += 1
            if G["C"][d, j] <= 0.9 * G["C"][d - 1, j] and G["R"][d, j] <= 0.95 * prima: return True
    return False


def simula(G, ev, tenuta, M, aste, prestito=PRESTITO, compensa=False):
    K, C, R, iwm, iwr = G["K"], G["C"], G["R"], G["iwm"], G["iwm_r"]
    t0, T_ = G["t0"], len(K)
    coda = {}
    for t, cik, j in zip(ev.t, ev.cik, ev.j): coda.setdefault(int(t), []).append((int(cik), int(j), int(t)))
    cassa, pos, ui = CONTO, {}, 0.0                          # ui = unità di IWM (prezzo corretto)
    eq = np.full(T_, np.nan); prec = CONTO; lunghi = corti = 0.0; attesa = []
    st = dict(eventi=len(ev), aperte=0, gia_dentro=0, senza_posto=0, quota_intera=0, oltre_200=0, rimandate=0, saltate_201=0, uscite_prima=0, chiusure_forzate=0,
              aste=0, senza_asta=0, mese_saltate_201=0, mese_azzerate=0, spese=0.0, prestito=0.0, debito=0.0, interessi=0.0, corto=[], lungo=[], n_pos=[], espo=[], espo_apertura=0.0)
    chiuse, salti, mancati = [], [], [0]

    def prezzo(t, j):
        """(prezzo grezzo, prezzo corretto) d'asta; se manca, la chiusura."""
        a = aste.get((G["nome"][G["cols"][j]], t)) if aste is not None else None
        if a and abs(a / R[t, j] - 1) < 0.05: st["aste"] += 1; return a, a * C[t, j] / R[t, j]
        st["senza_asta"] += 1; return R[t, j], C[t, j]

    def iwm_p(t):
        a = aste.get(("IWM", t)) if aste is not None else None
        if a and abs(a / iwr[t] - 1) < 0.02: return a, a * iwm[t] / iwr[t]
        return iwr[t], iwm[t]

    def muovi_iwm(t, quote):
        """Compra (quote > 0) o vende quote intere di IWM."""
        nonlocal cassa, ui
        if not quote: return
        pr, pa = iwm_p(t); val = abs(quote) * pr
        unita = quote * pr / pa
        if quote < 0 and -unita > ui: unita = -ui; val = ui * pa
        s = spese(val, pr, quote < 0, 0.0002)
        ui += unita; cassa -= math.copysign(val, quote) + s; st["spese"] += s

    def chiudi(cik, t, motivo, asta=True):
        nonlocal cassa
        tot_corto = sum(p["u"] * C[t, p["j"]] for p in pos.values())
        p = pos.pop(cik); j = p["j"]
        pr, pa = prezzo(t, j) if asta else (R[t, j], C[t, j])
        val = p["u"] * pa; s = spese(val, pr, False); cassa -= val + s; st["spese"] += s; p["incassato"] -= val + s
        quota = p["u"] * C[t, j] / tot_corto if tot_corto > 0 else 0.0
        muovi_iwm(t, -round(quota * ui * iwm[t] / iwr[t]) if pos else -(ui * iwm[t] / iwr[t]))
        chiuse.append((str(K[p["t"]].date()), str(K[t].date()), G["cols"][j], cik, p["n"], round(p["v0"], 2), round(p["incassato"], 2), motivo))

    for t in range(t0, T_):
        if t > t0:
            gg = G["giorni"][t]
            frutto = G["cassa"][t] * max(0.0, prec - lunghi)
            pr_ = prestito * gg / 360 * corti
            deb = DEBITO * gg / 360 * max(0.0, lunghi - prec - (corti if compensa else 0.0))
            cassa += frutto - pr_ - deb
            st["interessi"] += frutto; st["prestito"] += pr_; st["debito"] += deb
        toccato = False
        for cik, p in pos.items():
            base = C[t - 1, p["j"]]; q = C[t, p["j"]] / base - 1
            if q > 1.0 or q < -0.7: salti.append((str(K[t].date()), G["cols"][p["j"]], round(float(q), 2), round(float(R[t, p["j"]] / R[t - 1, p["j"]] - 1), 2)))
        for cik in list(pos):                                  # uscite
            p = pos[cik]
            if t >= p["t"] + tenuta: chiudi(cik, t, "scadenza"); toccato = True
            elif t >= G["ultima"][p["j"]] and t < T_ - 1: st["uscite_prima"] += 1; chiudi(cik, t, "fine serie", asta=False); toccato = True
            elif t == T_ - 1: chiudi(cik, t, "fine periodo"); toccato = True
        if t in G["mese"]:                                     # il primo del mese ogni corto torna al 4%
            tot = cassa + ui * iwm[t] - sum(p["u"] * C[t, p["j"]] for p in pos.values())
            for cik in list(pos):
                p = pos[cik]; j = p["j"]
                n = math.floor(PESO * tot / R[t, j]); ora = p["u"] * C[t, j] / R[t, j]; d = n - round(ora)
                if d == 0: continue
                if d > 0 and attiva201(G, M, t, j): st["mese_saltate_201"] += 1; continue
                if n == 0: st["mese_azzerate"] += 1; chiudi(cik, t, "quota sotto un'azione"); toccato = True; continue
                val = abs(d) * R[t, j]; s = spese(val, R[t, j], d > 0)
                cassa += math.copysign(val, d) - s; st["spese"] += s; p["incassato"] += math.copysign(val, d) - s
                p["u"] += d * R[t, j] / C[t, j]
        oggi = attesa + coda.get(t, []); attesa = []
        for cik, j, primo in oggi:                             # ingressi in asta di chiusura
            if cik in pos: st["gia_dentro"] += 1; continue
            if G["ultima"][j] <= t: continue
            if attiva201(G, M, t, j, mancati):
                if t < primo + 3 and t + 1 < T_: attesa.append((cik, j, primo)); st["rimandate"] += 1
                else: st["saltate_201"] += 1
                continue
            if t == T_ - 1: continue
            if len(pos) >= POSTI: st["senza_posto"] += 1; continue
            pr, pa = prezzo(t, j)
            corto_ora = sum(p["u"] * C[t, p["j"]] for p in pos.values())
            tot = cassa + ui * iwm[t] - corto_ora
            n = math.floor(PESO * tot / pr)
            if n < 1: st["quota_intera"] += 1; continue
            val = n * pr
            if corto_ora + ui * iwm[t] + 2 * val > 2 * tot: st["oltre_200"] += 1; continue
            s = spese(val, pr, True); cassa += val - s; st["spese"] += s
            pos[cik] = dict(j=j, u=val / pa, t=t, n=n, v0=val, incassato=val - s); st["aperte"] += 1
            muovi_iwm(t, round(val / iwm_p(t)[0])); toccato = True
            st["espo_apertura"] = max(st["espo_apertura"], (sum(p["u"] * C[t, p["j"]] for p in pos.values()) + ui * iwm[t]) / tot)
        corti = sum(p["u"] * C[t, p["j"]] for p in pos.values())
        if t in G["venerdi"] or t in G["mese"]:
            muovi_iwm(t, round((corti - ui * iwm[t]) / iwr[t]) if pos else -(ui * iwm[t] / iwr[t]))
        lunghi = ui * iwm[t]; tot = cassa + lunghi - corti
        req = 0.30 * lunghi
        for p in pos.values():
            val = p["u"] * C[t, p["j"]]; q = R[t, p["j"]]; az = val / q
            req += max(2.5 * az, val) if q < 5 else max(5 * az, 0.30 * val)
        if pos and tot < req:
            st["chiusure_forzate"] += 1
            for cik in list(pos): chiudi(cik, t, "margine", asta=False)
            tot = cassa + ui * iwm[t]; lunghi = ui * iwm[t]; corti = 0.0
        eq[t] = tot; prec = tot
        assert tot > 0, (K[t], "conto sotto zero")
        st["corto"].append(corti / tot); st["lungo"].append(lunghi / tot); st["n_pos"].append(len(pos)); st["espo"].append((lunghi + corti) / tot)
    s = pd.Series(eq[t0:], index=K[t0:]); r = s / s.shift(1) - 1; r.iloc[0] = s.iloc[0] / CONTO - 1
    st["minimi_mancanti_ingresso"] = mancati[0]
    return r, st, chiuse, salti


def cifre(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + r.to_numpy())])
    return dict(annuo=float(eq[-1] ** (252 / len(r)) - 1), discesa=float((eq / np.maximum.accumulate(eq) - 1).min()), sharpe=E.sharpe(r), finale=float(eq[-1] * CONTO))


def criterio(a, b):
    return bool(a["annuo"] > b["annuo"] and a["discesa"] >= b["discesa"])


def registra(versione, stato, **x):
    f = QUI / "varianti.csv"
    if not f.exists(): f.write_text("ora_utc,versione,stato,seme,dettagli\n")
    with f.open("a") as h:
        h.write(f"{dt.datetime.now(dt.timezone.utc):%F %T},{versione},{stato},{SEME},\"{json.dumps(x).replace(chr(34), chr(39))}\"\n")


def main():
    for n in VERSIONI: registra(n, "avviata")
    try:
        G = carica(); K = G["K"]
        ev = pd.read_csv(QUI / "eventi.csv", parse_dates=["data"])
        assert (ev.col.to_numpy() == G["cols"][ev.j]).all() and (K[ev.t] == ev.data).all()
        col_di = {}
        for j, c in enumerate(G["cols"]): col_di.setdefault(G["nome"][c], []).append(j)
        M = minimi(G, pd.read_parquet(D / "barre_eventi.parquet"), col_di)
        a = pd.read_parquet(D / "aste.parquet"); a["t"] = K.get_indexer(pd.to_datetime(a.data))
        aste = {(s, int(t)): p for s, t, p in zip(a.simbolo, a.t, a.asta) if t >= 0}
        scegli_ev = lambda v: ev[ev.dieci] if v["dieci"] else ev
        ris = {n: simula(G, scegli_ev(v), v["tenuta"], M, aste) for n, v in VERSIONI.items()}
    except Exception as e:
        registra("tutte", "errore", errore=repr(e)[:300]); raise
    serie_ = {n: x[0] for n, x in ris.items()}
    idx = serie_["V1"].index; cont = contanti_giornalieri(idx)
    x = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]; spy = x.pct_change().reindex(idx)
    assert spy.notna().all()
    for n in VERSIONI: controlla_serie(serie_[n])
    pd.DataFrame({**serie_, "SPY": spy, "contanti": cont}).to_csv(QUI / "serie.csv", index_label="data")
    sh = [E.sharpe(serie_[n] - cont) for n in VERSIONI]; shd = [E.sharpe(serie_[n] - spy) for n in VERSIONI]
    base = cifre(spy)
    Q = dict(periodo=[str(idx[0].date()), str(idx[-1].date())], sedute=len(idx), spy=base, versioni={}, eventi=len(ev), eventi_dieci=int(ev.dieci.sum()))
    anni_cash = (1 + cont).groupby(idx.year).prod() - 1; anni_spy = (1 + spy).groupby(idx.year).prod() - 1
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    facile = ev.simbolo.map(lambda s: str(tit.facile_prestito.get(s, False)) == "True")
    Q["eventi_non_facili_oggi"] = int((~facile).sum())
    for n, v in VERSIONI.items():
        r, st, chiuse, salti = ris[n]; a_ = cifre(r)
        e = E.esame(r, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3); gi = giudizio(e)
        d = E.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        iv, m, ms = e["in_vigore"], e["misure"], e["confronto_spy"]["misure"]
        neff = min(iv["giorni_efficaci"], len(r))
        dentro = [q for q in sh if abs(q * math.sqrt(len(r) / 252)) <= 3]; dd_ = [q for q in shd if abs(q * math.sqrt(len(r) / 252)) <= 3]
        md = d["misure"]; nd = min(d["in_vigore"]["giorni_efficaci"], len(r))
        composto = (1 + r).groupby(idx.year).prod() - 1
        P = pd.DataFrame(chiuse, columns=["ingresso", "uscita", "serie", "cik", "quote", "venduto", "guadagno_corto", "motivo"]); P.to_csv(QUI / f"posizioni_{n}.csv", index=False)
        corto, lungo, npos, espo = (st.pop(k) for k in ("corto", "lungo", "n_pos", "espo"))
        Q["versioni"][n] = dict(
            cifre=a_, criterio=criterio(a_, base), giudizio=gi["scritta"], anni_in_perdita=gi["anni_in_perdita"],
            p_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=d["esame"]["sconto"]["probabilita"], p_esame=e["esame"]["sconto"]["probabilita"],
            t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], t_giorni_veri=m["sharpe"] * math.sqrt(neff / 252),
            p_sopra_spy_giorni_veri=E.prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=ms["sharpe"]),
            p_esame_giorni_veri=C18.sharpe_corretto(m["sharpe"], neff, m["asimmetria"], m["curtosi"], dentro if len(dentro) >= 2 else sh, 3),
            p_differenza_giorni_veri=C18.sharpe_corretto(md["sharpe"], nd, md["asimmetria"], md["curtosi"], dd_ if len(dd_) >= 2 else shd, 3),
            sharpe_oltre=m["sharpe"], sharpe_spy_oltre=ms["sharpe"],
            anni={int(y): dict(conto=float(composto[y]), oltre_composto=float(composto[y] - anni_cash[y]), oltre_somma=float(e["per_anno"][y]), spy=float(anni_spy[y]),
                               aperte=int(P.ingresso.str.startswith(str(y)).sum())) for y in composto.index},
            anni_in_perdita_composto=[int(y) for y in composto.index if composto[y] - anni_cash[y] <= 0],
            operazioni=st["aperte"], conti=st, corto_medio=float(np.mean(corto)), corto_massimo=float(np.max(corto)), lungo_medio=float(np.mean(lungo)),
            posizioni_medie=float(np.mean(npos)), posizioni_massime=int(np.max(npos)), esposizione_massima=float(np.max(espo)),
            spese_totali=st["spese"] + st["prestito"] + st["debito"], guadagno_medio_corto=float((P.guadagno_corto / P.venduto).mean()), salti=salti)
        for nome, kw, sub in (("prestito_zero", dict(prestito=0.0), None), ("prestito_15", dict(prestito=0.15), None), ("debito_compensato", dict(compensa=True), None),
                              ("senza_non_facili", {}, facile), ("chiusure_giornaliere", dict(), "chiusure")):
            evv = scegli_ev(v)
            if isinstance(sub, pd.Series): evv = evv[sub.reindex(evv.index)]
            y, s2, _, _ = simula(G, evv, v["tenuta"], M, None if isinstance(sub, str) else aste, **kw)
            c2 = cifre(y); g2 = giudizio(E.esame(y, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3))
            Q["versioni"][n][nome] = dict(c2, criterio=criterio(c2, base), giudizio=g2["scritta"], operazioni=s2["aperte"])
            registra(n + " " + nome, "finita (solo informazione)", annuo=round(c2["annuo"], 5), discesa=round(c2["discesa"], 5), criterio=criterio(c2, base))
        z = Q["versioni"][n]
        registra(n, "finita", operazioni=z["operazioni"], annuo=round(a_["annuo"], 5), discesa=round(a_["discesa"], 5), sharpe=round(a_["sharpe"], 3), spese=round(z["spese_totali"], 2),
                 annuo_spy=round(base["annuo"], 5), discesa_spy=round(base["discesa"], 5), criterio=z["criterio"], p_sopra_spy=round(z["p_sopra_spy"], 4),
                 p_differenza=round(z["p_differenza"], 4), t=round(z["t"], 2), giudizio=z["giudizio"])
    (QUI / "risultati.json").write_text(json.dumps(Q, indent=1, default=float))
    # segnale rimescolato, solo V1: stesse date, titoli a caso della stessa fascia di scambi; chiusure giornaliere
    registra("V1 rimescolata", "avviata", giri=GIRI)
    fin = pd.read_parquet(D / "barre_finestre.parquet")
    MR = minimi(G, fin.drop_duplicates(["simbolo", "data"]), col_di)
    L = G["L"]; scelte = []
    for t, cik, med in zip(ev.t, ev.cik, ev.med):
        g = K[t - 1]; q = L[(L.da <= g) & (L.a >= g) & (L.cik != cik) & ~L.cik.isin(G["veicoli"])]
        j = q.j.to_numpy(int); keep = G["ok"][t - 1, j] & (np.searchsorted(FASCE, G["med"][t - 1, j], side="right") == np.searchsorted(FASCE, med, side="right"))
        q = q[keep].drop_duplicates("cik")
        scelte.append(list(zip(q.cik.astype(int), q.j.astype(int))))
    rng = np.random.default_rng(SEME); righe = []
    for i in range(GIRI):
        finti, usate = [], set()
        for t, vasca in zip(ev.t, scelte):
            while True:
                c, j = vasca[rng.integers(len(vasca))]
                if c not in usate: break
            usate.add(c); finti.append((t, c, j))
        r, s3, _, _ = simula(G, pd.DataFrame(finti, columns=["t", "cik", "j"]), 126, MR, None)
        c3 = cifre(r); righe.append(dict(giro=i, operazioni=s3["aperte"], annuo=c3["annuo"], discesa=c3["discesa"], passa=criterio(c3, base)))
    S = pd.DataFrame(righe); S.to_csv(QUI / "rimescolato.csv", index=False)
    v1 = Q["versioni"]["V1"]["chiusure_giornaliere"]["annuo"]
    Q["rimescolato"] = dict(giri=GIRI, passa=int(S.passa.sum()), operazioni_medie=float(S.operazioni.mean()), annuo_mediano=float(S.annuo.median()), annuo_05=float(S.annuo.quantile(.05)),
                            annuo_95=float(S.annuo.quantile(.95)), sotto_v1=int((S.annuo < v1).sum()), discesa_mediana=float(S.discesa.median()))
    registra("V1 rimescolata", "finita", **{k: round(q, 5) for k, q in Q["rimescolato"].items()})
    (QUI / "risultati.json").write_text(json.dumps(Q, indent=1, default=float))
    print("periodo", Q["periodo"], "SPY %.4f %.3f %.2f" % (base["annuo"], base["discesa"], base["sharpe"]))
    for n, z in Q["versioni"].items():
        a_ = z["cifre"]
        print(n, "op %d annuo %.4f dd %.3f sh %.2f crit %s pS %.3f pD %.3f t %.2f pE %.3f spese %.0f" % (z["operazioni"], a_["annuo"], a_["discesa"], a_["sharpe"], z["criterio"], z["p_sopra_spy"], z["p_differenza"], z["t"], z["p_esame"], z["spese_totali"]))
        print("  ", z["giudizio"], "| composto", z["anni_in_perdita_composto"], "| neff", z["giorni_efficaci"], "salti", len(z["salti"]))
    print("rimescolato", Q["rimescolato"])


if __name__ == "__main__":
    main()
