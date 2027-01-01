"""Prova 318: il conto da 10.000 $, le tre versioni, l'esame e il segnale rimescolato. Letture e costi: AMBIGUITA.md.
  richieste   scrive dati/p318/aste_richieste.csv (giorni di entrata e uscita), senza rendimenti
  (senza passo)  -> risultati.json, serie.csv, posizioni_V*.csv, rimescolato.csv, varianti.csv (in sola aggiunta)"""
import datetime as dt, json, math, sys
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C18
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_318.scarica import D, QUI, RIC
from stock.ricerca.prova_318.eventi import prezzi, nomi_alpaca, FONDO

CONTO, SEME, GIRI, PESO, POSTI = 10_000.0, 318, 200, 0.04, 25
PRESTITO, DEBITO = 0.03, 0.0675
VERSIONI = {"V1": dict(tenuta=126, salita=False), "V2": dict(tenuta=63, salita=False), "V3": dict(tenuta=126, salita=True)}
FASCE = [2e6, 10e6, 50e6, 250e6, np.inf]


def spese(valore, grezzo, vendita, scarto=0.0):
    az = valore / grezzo
    s = valore * scarto + az * (0.0043 + 0.000003)
    if vendita: s += valore * 20.60e-6 + min(0.000166 * az, 8.30)
    return s


def carica():
    T, nome, med = prezzi(); K = T["c_a"].index; cols = list(T["c_a"].columns); J = {c: i for i, c in enumerate(cols)}
    ca = T["c_a"].to_numpy(float); barra = ~np.isnan(ca)
    G = dict(K=K, cols=cols, J=J, nome=nome, C=T["c_a"].ffill().to_numpy(float), R=T["c_r"].ffill().to_numpy(float), barra=barra,
             ultima=len(K) - 1 - np.argmax(barra[::-1], axis=0), med=med.to_numpy(float))
    i = pd.read_csv(next((RIC / "dati").glob("alpaca_IWM_1Day_2015-01-01_2024-12-31_all.csv.gz")), usecols=["ora", "Close"])
    i.index = pd.to_datetime(i.ora.str[:10]); ic = i.Close.reindex(K)
    y = pd.read_csv(RIC / "dati" / "yahoo_IWM.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
    assert ic.notna().all() and y.Close.notna().all(), "IWM con buchi"
    G["iwm"], G["iwm_r"] = ic.to_numpy(), y.Close.to_numpy()
    scarto = (ic / ic.iloc[0]) / (y.AdjClose / y.AdjClose.iloc[0]) - 1
    G["iwm_controllo"] = dict(alpaca_finale=float(ic.iloc[-1] / ic.iloc[0]), yahoo_finale=float(y.AdjClose.iloc[-1] / y.AdjClose.iloc[0]), scarto_massimo=float(scarto.abs().max()))
    G["t0"] = 0
    G["cassa"] = contanti_giornalieri(K).to_numpy()
    G["giorni"] = np.concatenate([[0], np.diff(K.values).astype("timedelta64[D]").astype(int)])
    iso = K.isocalendar(); sett = (iso.year * 100 + iso.week).to_numpy()
    G["venerdi"] = np.append(sett[1:] != sett[:-1], True)
    return G


def eventi(G):
    e = pd.read_csv(QUI / "eventi.csv", keep_default_na=False); e = e[e.scarto == ""].copy()
    e["t"] = G["K"].get_indexer(pd.to_datetime(e.ingresso)); e["j"] = e.col.map(G["J"]); assert (e.t >= 0).all()
    return e


def accordi(G, e):
    """Per ogni evento la seduta d'uscita per accordo di vendita (prima seduta che comincia dopo il deposito); -1 se non c'e'."""
    a = pd.read_csv(QUI / "accordi.csv") if (QUI / "accordi.csv").exists() else pd.DataFrame(columns=["cik", "deposito", "ora_ny"])
    K = G["K"]; m = {}
    for r in a.itertuples():
        ny = pd.Timestamp(r.ora_ny); giorno = ny.normalize() + pd.Timedelta(int(ny.hour * 60 + ny.minute >= 570), "D")
        m[(r.cik, r.deposito)] = int(K.searchsorted(giorno))
    e["acc"] = [m.get((c, d), -1) for c, d in zip(e.cik, e.deposito)]
    return e


def prepara_eventi(G, conta=None):
    e = accordi(G, eventi(G))
    prima = (e.acc >= 0) & (e.acc <= e.t)
    if conta is not None: conta["accordo_prima_dell_entrata"] = int(prima.sum())
    e = e[~prima].copy()
    # V3: salita dalla chiusura precedente l'ora del deposito alla chiusura d'entrata, meno IWM
    su = []
    for r in e.itertuples():
        ny = pd.Timestamp(r.ora_ny); K = G["K"]
        k = int(K.searchsorted(ny.normalize()))                          # prima seduta >= giorno del deposito
        if k < len(K) and K[k] == ny.normalize() and ny.hour >= 16: b = k
        else: b = k - 1
        if b < 0 or not G["C"][b, r.j] > 0: su.append(False); continue
        su.append(bool((G["C"][r.t, r.j] / G["C"][b, r.j] - 1) - (G["iwm"][r.t] / G["iwm"][b] - 1) > 0))
    e["salita"] = su
    return e


def prezzi_asta(G, conta):
    """(t, j) -> rapporto fra asta di chiusura e chiusura grezza della barra; 1 dove manca o e' lontana oltre il 10%."""
    f = D / "aste.parquet"; m = {}
    if not f.exists(): return m
    a = pd.read_parquet(f); per = {(s, d): p for s, d, p in zip(a.simbolo, a.data, a.asta)}
    q = pd.read_csv(D / "aste_richieste.csv", parse_dates=["data"])
    manca = lontane = 0
    for r in q.itertuples():
        t = G["K"].get_loc(r.data); j = int(r.j); p = per.get((r.simbolo, r.data))
        if p is None: manca += 1; continue
        x = p / G["R"][t, j]
        if abs(x - 1) > 0.10: lontane += 1; continue
        m[(t, j)] = x
    conta.update(aste_chieste=len(q), aste_mancanti=manca, aste_lontane=lontane, aste_scarto_medio=float(np.mean([abs(v - 1) for v in m.values()])))
    return m


def richieste(G):
    e = prepara_eventi(G); R = set()
    for r in e.itertuples():
        u = int(G["ultima"][r.j])
        R.add((r.t, r.j))
        for tenuta in (63, 126):
            x = r.t + tenuta
            if r.acc >= 0: x = min(x, r.acc)
            if x <= u and x < len(G["K"]) and G["barra"][x, r.j]: R.add((x, r.j))
    q = pd.DataFrame([(G["nome"][G["cols"][j]], str(G["K"][t].date()), j) for t, j in sorted(R)], columns=["simbolo", "data", "j"])
    q.to_csv(D / "aste_richieste.csv", index=False); print("aste richieste", len(q))


def simula(G, ev, tenuta, asta, prestito=PRESTITO, compensa=False, scarto_aste=False, conta=False):
    K, C, R, iwm, iwm_r = G["K"], G["C"], G["R"], G["iwm"], G["iwm_r"]
    T_ = len(K); scA, scI = (0.0005, 0.0002) if scarto_aste else (0.0, 0.0)
    per_giorno = {}
    for t, cik, j, acc in zip(ev.t, ev.cik, ev.j, ev.acc): per_giorno.setdefault(t, []).append((cik, int(j), acc))
    cassa, pos, ui = CONTO, {}, 0.0
    eq = np.full(T_, np.nan); prec = CONTO; lunghi = corti = 0.0
    st = dict(eventi=0, aperte=0, gia_dentro=0, senza_posto=0, quota_intera=0, oltre_200=0, uscite_accordo=0, uscite_fine_serie=0, chiusure_forzate=0,
              spese=0.0, prestito=0.0, debito=0.0, interessi=0.0, corto=[], n_pos=[], espo_max=0.0, posizioni=[], salti=[])

    def iwm_muovi(val, t, scarto):
        """val > 0 compra, val < 0 vende."""
        nonlocal cassa, ui
        val = max(val, -ui * iwm[t])
        if val == 0: return
        s = spese(abs(val), iwm_r[t], val < 0, scarto); cassa -= val + s; ui += val / iwm[t]; st["spese"] += s

    def chiudi(cik, t, motivo):
        nonlocal cassa
        p = pos.pop(cik); j = p["j"]
        fuori = motivo in ("fine serie", "margine")
        f = 1.0 if fuori else asta.get((t, j), 1.0)
        val = p["u"] * C[t, j] * f
        s = spese(val, R[t, j] * f, False, 0.0005 if fuori else scA); cassa -= val + s; st["spese"] += s
        iwm_muovi(-val, t, 0.0002 if motivo == "margine" else scI)
        if conta:
            st["posizioni"].append((str(K[p["t"]].date()), str(K[t].date()), G["cols"][j], cik, p["n"], round(p["v0"], 2), round(float(p["v0"] - val), 2), motivo))

    for t in range(T_):
        if t:
            gg = G["giorni"][t]
            frutto = G["cassa"][t] * max(0.0, prec - lunghi)
            pr = prestito * gg / 360 * corti
            deb = DEBITO * gg / 360 * max(0.0, lunghi - prec - (corti if compensa else 0.0))
            cassa += frutto - pr - deb
            st["interessi"] += frutto; st["prestito"] += pr; st["debito"] += deb
        if conta:                                             # salti enormi nelle posizioni: controllo dei dati
            for cik, p in pos.items():
                j = p["j"]; q = C[t, j] / C[t - 1, j] - 1
                if q > 1.0 or q < -0.7:
                    st["salti"].append((str(K[t].date()), G["cols"][j], round(float(q), 2), round(float(R[t, j] / R[t - 1, j] - 1), 2)))
        # uscite in chiusura
        for cik in list(pos):
            p = pos[cik]; j = p["j"]
            if p["acc"] >= 0 and t >= p["acc"] and t <= G["ultima"][j] and G["barra"][t, j]: st["uscite_accordo"] += 1; chiudi(cik, t, "accordo")
            elif t >= p["t"] + tenuta and (G["barra"][t, j] or t >= G["ultima"][j]): chiudi(cik, t, "scadenza")
            elif t >= G["ultima"][j] and t < T_ - 1: st["uscite_fine_serie"] += 1; chiudi(cik, t, "fine serie")
            elif t == T_ - 1: chiudi(cik, t, "fine periodo")
        # ingressi in chiusura, prima i piu' scambiati
        vcorti = sum(p["u"] * C[t, p["j"]] for p in pos.values())
        for cik, j, acc in sorted(per_giorno.get(t, []), key=lambda x: -G["med"][t - 1, x[1]]):
            st["eventi"] += 1
            if t == T_ - 1: continue
            if cik in pos: st["gia_dentro"] += 1; continue
            if len(pos) >= POSTI: st["senza_posto"] += 1; continue
            f = asta.get((t, j), 1.0); grezzo = R[t, j] * f
            n = math.floor(PESO * prec / grezzo)
            if n < 1: st["quota_intera"] += 1; continue
            val = n * grezzo
            if vcorti + val + ui * iwm[t] + val > 2 * prec: st["oltre_200"] += 1; continue
            s = spese(val, grezzo, True, scA); cassa += val - s; st["spese"] += s
            iwm_muovi(val, t, scI); vcorti += val
            pos[cik] = dict(j=j, u=val / (C[t, j] * f), t=t, n=n, v0=val, acc=acc); st["aperte"] += 1
        vcorti = sum(p["u"] * C[t, p["j"]] for p in pos.values())
        if G["venerdi"][t] or t == T_ - 1: iwm_muovi(vcorti - ui * iwm[t], t, scI)
        lunghi, corti = ui * iwm[t], vcorti
        tot = cassa + lunghi - corti
        req = 0.30 * lunghi
        for p in pos.values():
            val = p["u"] * C[t, p["j"]]; az = val / R[t, p["j"]]
            req += max(2.5 * az, val) if R[t, p["j"]] < 5 else max(5 * az, 0.30 * val)
        if tot < req and (pos or ui):
            st["chiusure_forzate"] += 1
            for cik in list(pos): chiudi(cik, t, "margine")
            iwm_muovi(-ui * iwm[t], t, 0.0002)
            tot = cassa; lunghi = corti = 0.0
        eq[t] = tot; prec = tot
        assert tot > 0, (K[t], "conto sotto zero")
        st["corto"].append(corti / tot); st["n_pos"].append(len(pos)); st["espo_max"] = max(st["espo_max"], float((lunghi + corti) / tot))
    s = pd.Series(eq, index=K); r = s / s.shift(1) - 1; r.iloc[0] = s.iloc[0] / CONTO - 1
    return r, st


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
    conta = {}
    try:
        G = carica(); K = G["K"]; ev = prepara_eventi(G, conta); asta = prezzi_asta(G, conta)
        scelti = {n: (ev[ev.salita] if v["salita"] else ev) for n, v in VERSIONI.items()}
        serie, st = {}, {}
        for n, v in VERSIONI.items():
            serie[n], st[n] = simula(G, scelti[n], v["tenuta"], asta, conta=True)
    except Exception as e:
        registra("tutte", "errore", errore=repr(e)[:300]); raise
    idx = serie["V1"].index; cont = contanti_giornalieri(idx)
    x = pd.read_csv(RIC / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]; spy = x.pct_change().reindex(idx)
    assert spy.notna().all()
    for n in VERSIONI: controlla_serie(serie[n])
    pd.DataFrame({**serie, "SPY": spy, "contanti": cont}).to_csv(QUI / "serie.csv", index_label="data")
    sh = [E.sharpe(serie[n] - cont) for n in VERSIONI]; shd = [E.sharpe(serie[n] - spy) for n in VERSIONI]
    base = cifre(spy)
    _, facile = nomi_alpaca()
    Q = dict(periodo=[str(idx[0].date()), str(idx[-1].date())], sedute=len(idx), spy=base, versioni={}, eventi=len(ev), eventi_saliti=int(ev.salita.sum()),
             conta=conta, iwm=G["iwm_controllo"])
    anni_cash = (1 + cont).groupby(idx.year).prod() - 1; anni_spy = (1 + spy).groupby(idx.year).prod() - 1
    for n, v in VERSIONI.items():
        r = serie[n]; a = cifre(r)
        e = E.esame(r, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3); gi = giudizio(e)
        d = E.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        iv, m, ms = e["in_vigore"], e["misure"], e["confronto_spy"]["misure"]
        neff = min(iv["giorni_efficaci"], len(r))
        dentro = [q for q in sh if abs(q * math.sqrt(len(r) / 252)) <= 3]; dd_ = [q for q in shd if abs(q * math.sqrt(len(r) / 252)) <= 3]
        md = d["misure"]; nd = min(d["in_vigore"]["giorni_efficaci"], len(r))
        composto = ((1 + r).groupby(idx.year).prod() - 1)
        s = dict(st[n]); pos = s.pop("posizioni"); salti = s.pop("salti")
        P = pd.DataFrame(pos, columns=["ingresso", "uscita", "serie", "cik", "quote", "venduto", "guadagno_corto", "motivo"])
        P.to_csv(QUI / f"posizioni_{n}.csv", index=False)
        anni = len(r) / 252
        Q["versioni"][n] = dict(
            cifre=a, criterio=criterio(a, base), giudizio=gi["scritta"], anni_in_perdita=gi["anni_in_perdita"],
            p_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=d["esame"]["sconto"]["probabilita"], p_esame=e["esame"]["sconto"]["probabilita"],
            t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], t_giorni_veri=m["sharpe"] * math.sqrt(neff / 252),
            p_sopra_spy_giorni_veri=E.prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=ms["sharpe"]),
            p_esame_giorni_veri=C18.sharpe_corretto(m["sharpe"], neff, m["asimmetria"], m["curtosi"], dentro if len(dentro) >= 2 else sh, 3),
            p_differenza_giorni_veri=C18.sharpe_corretto(md["sharpe"], nd, md["asimmetria"], md["curtosi"], dd_ if len(dd_) >= 2 else shd, 3),
            sharpe_oltre=m["sharpe"], sharpe_spy_oltre=ms["sharpe"],
            anni={int(y): dict(conto=float(composto[y]), oltre_composto=float(composto[y] - anni_cash[y]), oltre_somma=float(e["per_anno"][y]), spy=float(anni_spy[y]),
                               aperte=int((pd.to_datetime(P.ingresso).dt.year == y).sum())) for y in composto.index},
            anni_in_perdita_composto=[int(y) for y in composto.index if composto[y] - anni_cash[y] <= 0],
            operazioni=s["aperte"], conti={k: q for k, q in s.items() if k not in ("corto", "n_pos")}, corto_medio=float(np.mean(s["corto"])), posizioni_medie=float(np.mean(s["n_pos"])),
            spese_totali=s["spese"] + s["prestito"] + s["debito"], spese_anno_sul_capitale=float((s["spese"] + s["prestito"] + s["debito"]) / anni / CONTO),
            venduto_su_voluto=float((P.venduto / (PESO * CONTO)).mean()), salti=salti,
            per_motivo={k: dict(n=int(len(g)), resa_media=float((g.guadagno_corto / g.venduto).mean())) for k, g in P.groupby("motivo")})
        difficili = scelti[n][[facile.get(s_, False) is True or str(facile.get(s_, False)) == "True" for s_ in scelti[n].simbolo]]
        for nome, ev_, kw in (("prestito_zero", scelti[n], dict(prestito=0.0)), ("prestito_15", scelti[n], dict(prestito=0.15)), ("solo_facili_oggi", difficili, {}),
                              ("debito_compensato", scelti[n], dict(compensa=True)), ("scarto_anche_in_asta", scelti[n], dict(scarto_aste=True))):
            y, sy = simula(G, ev_, v["tenuta"], asta, **kw); c = cifre(y)
            ey = E.esame(y, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
            c.update(criterio=criterio(c, base), giudizio=giudizio(ey)["scritta"], operazioni=sy["aperte"]); Q["versioni"][n][nome] = c
            registra(n + " " + nome, "finita (solo informazione)", annuo=round(c["annuo"], 5), discesa=round(c["discesa"], 5), operazioni=sy["aperte"], criterio=c["criterio"])
        z = Q["versioni"][n]
        registra(n, "finita", operazioni=z["operazioni"], annuo=round(a["annuo"], 5), discesa=round(a["discesa"], 5), sharpe=round(a["sharpe"], 3), spese=round(z["spese_totali"], 2),
                 annuo_spy=round(base["annuo"], 5), discesa_spy=round(base["discesa"], 5), criterio=z["criterio"], p_sopra_spy=round(z["p_sopra_spy"], 4),
                 p_differenza=round(z["p_differenza"], 4), t=round(z["t"], 2), giudizio=z["giudizio"])
    # segnale rimescolato, solo V1
    registra("V1 rimescolata", "avviata", giri=GIRI)
    vasche = maschera(G)
    ev1 = scelti["V1"]; fascia = [int(np.searchsorted(FASCE, G["med"][t - 1, j], side="right")) for t, j in zip(ev1.t, ev1.j)]
    rng = np.random.default_rng(SEME); righe = []; anni_caso = []; vuote = 0
    for i in range(GIRI):
        usate, finti = {}, []
        for t, cik, fa in zip(ev1.t, ev1.cik, fascia):
            vasca = vasche(int(t), fa)
            libere = usate.setdefault(t, set())
            j = None
            for _ in range(20):
                c, k = vasca[rng.integers(len(vasca))] if vasca else (None, None)
                if k is not None and k != cik and k not in libere: j = c; libere.add(k); break
            if j is None: vuote += 1; continue
            finti.append((t, k, j, -1))
        r, _ = simula(G, pd.DataFrame(finti, columns=["t", "cik", "j", "acc"]), 126, {})
        a = cifre(r); righe.append(dict(giro=i, eventi=len(finti), annuo=a["annuo"], discesa=a["discesa"], passa=criterio(a, base)))
        anni_caso.append((1 + r).groupby(idx.year).prod() - 1)
    S = pd.DataFrame(righe); S.to_csv(QUI / "rimescolato.csv", index=False)
    v1 = Q["versioni"]["V1"]["cifre"]["annuo"]; caso = pd.concat(anni_caso, axis=1).mean(axis=1)
    Q["rimescolato"] = dict(giri=GIRI, passa=int(S.passa.sum()), eventi_medi=float(S.eventi.mean()), annuo_mediano=float(S.annuo.median()), annuo_05=float(S.annuo.quantile(.05)),
                            annuo_95=float(S.annuo.quantile(.95)), sotto_v1=int((S.annuo < v1).sum()), discesa_mediana=float(S.discesa.median()), non_riempite=vuote)
    Q["v1_meno_caso"] = {int(y): float(Q["versioni"]["V1"]["anni"][int(y)]["conto"] - caso[y]) for y in caso.index}
    registra("V1 rimescolata", "finita", **{k: round(q, 5) for k, q in Q["rimescolato"].items()})
    (QUI / "risultati.json").write_text(json.dumps(Q, indent=1, default=float))
    print("periodo", Q["periodo"], "SPY %.4f %.3f %.2f" % (base["annuo"], base["discesa"], base["sharpe"]), conta, Q["iwm"])
    for n, z in Q["versioni"].items():
        a = z["cifre"]
        print(n, "op %d annuo %.4f dd %.3f sh %.2f crit %s pS %.3f pD %.3f t %.2f pE %.3f spese %.0f" % (z["operazioni"], a["annuo"], a["discesa"], a["sharpe"], z["criterio"], z["p_sopra_spy"], z["p_differenza"], z["t"], z["p_esame"], z["spese_totali"]))
        print("  ", z["giudizio"], "| composto", z["anni_in_perdita_composto"], "| neff", z["giorni_efficaci"], "salti", len(z["salti"]))
    print("rimescolato", Q["rimescolato"])


def maschera(G):
    """(t, fascia) -> lista di (colonna, cik) ammessi quel giorno: universo, senza fondi, senza calo del 10% oggi o ieri (sulle chiusure)."""
    L = pd.read_parquet(RIC / "dati" / "legame_tutte.parquet"); nA, _ = nomi_alpaca()
    soc = [json.loads(x) for x in (D / "societa.jsonl").read_text().splitlines()]
    fuori = {s["cik"] for s in soc if s["sic"] in ("6770", "6722", "6726", "6792", "6189")} | {1068125, 1068126, 1068127, 1068128}
    L = L[L.col.isin(G["J"]) & ~L.cik.isin(fuori)]
    L = L[[not FONDO.search(nA.get(s, "")) for s in L.simbolo]]
    j, cik, da, a = L.col.map(G["J"]).to_numpy(), L.cik.to_numpy(), L.da.to_numpy(), L.a.to_numpy()
    C, R, med = G["C"], G["R"], G["med"]; memo = {}

    def vasca(t, fa):
        if t not in memo:
            v = t - 1; g = np.datetime64(G["K"][v])
            m = (da <= g) & (a >= g); jj, cc = j[m], cik[m]
            with np.errstate(invalid="ignore"):
                ok = (R[v, jj] >= 5) & (med[v, jj] >= 2e6) & G["barra"][t, jj] & ~(C[t, jj] <= 0.9 * C[v, jj]) & ~(C[v, jj] <= 0.9 * C[v - 1, jj])
            jj, cc = jj[ok], cc[ok]
            f = np.searchsorted(FASCE, med[v, jj], side="right")
            ordine = np.argsort(-med[v, jj]); visti, out = set(), {}
            for q in ordine:
                if cc[q] in visti: continue
                visti.add(cc[q]); out.setdefault(int(f[q]), []).append((int(jj[q]), int(cc[q])))
            memo[t] = out
        return memo[t].get(fa, [])
    return vasca


if __name__ == "__main__":
    if sys.argv[1:] == ["richieste"]: richieste(carica())
    else: main()
