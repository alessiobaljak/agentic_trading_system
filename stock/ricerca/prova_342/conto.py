"""Prova 342: il conto da 10.000 $, le tre versioni, l'esame, le letture di sola informazione e il segnale rimescolato. Letture: AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_342.conto controlli | conto"""
import contextlib, datetime as dt, glob, io, json, math, sys, warnings
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C18
from stock.ricerca.prova_342.comune import QUI, DATI, D, calendario, barre, legame, prova_di_borsa
from stock.ricerca.prova_342.filtro import FONDO
from stock.ricerca.rettifiche import correggi
from stock.ricerca.vault import controlla_serie

warnings.filterwarnings("ignore", category=DeprecationWarning)
CONTO, SEME, GIRI, POSTI, TENUTA = 10_000.0, 342, 100, 25, 126
PRESTITO, DEBITO = 0.03, 0.0675
VERSIONI = {"V1": dict(peso=0.04, finanza=False, spy=False), "V2": dict(peso=0.04, finanza=True, spy=False), "V3": dict(peso=0.02, finanza=False, spy=True)}


def spese(valore, grezzo, vendita, scarto=0.0):
    az = valore / grezzo
    s = valore * scarto + az * (0.0043 + 0.000003)
    if vendita:
        s += valore * 20.60e-6 + min(0.000166 * az, 8.30)
    return s


def carica():
    K = calendario(); B = barre()
    G = {"K": K}
    P = {k: B.pivot(index="data", columns="col", values=k).reindex(K) for k in ("o_a", "c_a", "c_r", "med")}
    nome = B.groupby("col").simbolo.first().reindex(P["c_a"].columns)
    del B
    # correzioni degli scorpori sbagliati: correggi() vuole i simboli come colonne, quindi a giri con simboli tutti diversi
    rango = nome.groupby(nome).cumcount()
    for r in sorted(rango.unique()):
        cols = rango.index[rango == r]
        C = P["c_a"][cols].set_axis(nome[cols], axis=1); O = P["o_a"][cols].set_axis(nome[cols], axis=1)
        with contextlib.redirect_stdout(io.StringIO()):
            C2, O2 = correggi(C, O)
        P["c_a"][cols] = C2.to_numpy(); P["o_a"][cols] = O2.to_numpy()
    G["cols"] = list(P["c_a"].columns); G["jc"] = {c: j for j, c in enumerate(G["cols"])}; G["nome"] = nome.tolist()
    c = P["c_a"].to_numpy(float)
    G["ha"] = ~np.isnan(c)
    G["ultima"] = len(K) - 1 - np.argmax(G["ha"][::-1], axis=0)
    G["C"] = P["c_a"].ffill().to_numpy(float); G["R"] = P["c_r"].ffill().to_numpy(float)
    G["O"] = P["o_a"].to_numpy(float)
    G["MED"] = P["med"].ffill(limit=5).to_numpy(float)
    x = pd.read_csv(DATI / "alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz")
    x.index = pd.to_datetime(x.ora.astype(str).str[:10]); x = x.reindex(K)
    y = pd.read_csv(DATI / "yahoo_IWM.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
    assert x.Close.notna().all() and y.Close.notna().all(), "IWM con buchi"
    G["iwm"], G["iwm_o"], G["iwr"] = x.Close.to_numpy(), x.Open.to_numpy(), y.Close.to_numpy()
    G["iwm_yahoo"] = y.AdjClose if "AdjClose" in y else y["Adj Close"]
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    G["spy"] = s["Adj Close"].pct_change().reindex(K)
    s = s.reindex(K)
    G["sp"], G["spr"], G["spo"] = s["Adj Close"].to_numpy(), s.Close.to_numpy(), (s.Open * s["Adj Close"] / s.Close).to_numpy()
    G["cassa"] = contanti_giornalieri(K).to_numpy()
    G["giorni"] = np.concatenate([[0], np.diff(K.values).astype("timedelta64[D]").astype(int)])
    G["mese"] = set(pd.Series(np.arange(len(K)), index=K).groupby([K.year, K.month]).first().tolist())
    return G


def leggi_prezzi(G):
    """aste[(simbolo, t)] = (apertura, chiusura) grezze; minimi[(simbolo, t)] = (minimo/chiusura, chiusura grezza)."""
    K = G["K"]
    out = []
    for cartella, valori in (("auctions", lambda d: zip(d.ap, d.ch)), ("bars", lambda d: zip(d.l / d.c, d.c))):
        d = pd.concat([pd.read_parquet(f) for f in glob.glob(str(D / cartella / "*.parquet"))])
        t = K.get_indexer(pd.to_datetime(d.g))
        out.append({(s, int(i)): v for s, i, v in zip(d.sim, t, valori(d)) if i >= 0})
    return out


def sotto201(G, M, t, j, conta=None):
    """Nella seduta t il titolo ha toccato -10% sulla chiusura di prima. Senza il minimo (o con prezzi che non tornano) vale la chiusura."""
    if t < 1:
        return False
    m = M.get((G["nome"][j], t))
    prima, oggi = G["C"][t - 1, j], G["C"][t, j]
    if not (prima > 0 and oggi > 0):
        return False
    if m and abs(m[1] / G["R"][t, j] - 1) < 0.02:
        return oggi * m[0] <= 0.9 * prima
    if conta is not None:
        conta[0] += 1
    return oggi <= 0.9 * prima


def simula(G, ev, peso, spy, M, aste, prestito=PRESTITO, compensa=False, spariti=1.0):
    """ev: righe (t, cik, j) già in ordine di ora di accettazione. aste None = barre giornaliere."""
    K, C, R, O = G["K"], G["C"], G["R"], G["O"]
    iwm, iwr, iwo, sp, spr, spo = G["iwm"], G["iwr"], G["iwm_o"], G["sp"], G["spr"], G["spo"]
    T_ = len(K)
    coda = {}
    for t, cik, j in zip(ev.t, ev.cik, ev.j):
        coda.setdefault(int(t), []).append((int(cik), int(j)))
    cassa, pos, ui, us = CONTO, {}, 0.0, 0.0                 # ui, us = unità di IWM e di SPY a prezzo corretto
    eq = np.full(T_, np.nan); prec = CONTO; lunghi = corti = 0.0
    st = dict(casi=len(ev), aperte=0, gia_dentro=0, senza_posto=0, quota_intera=0, ridotte_200=0, saltate_200=0, senza_prezzo=0, saltate_201=0, sparite=0,
              chiusure_forzate=0, aste=0, senza_asta=0, mese_saltate_201=0, mese_azzerate=0, spese=0.0, prestito=0.0, debito=0.0, interessi=0.0,
              corto=[], lungo=[], n_pos=[], espo=[], espo_apertura=0.0)
    chiuse, salti, senza_minimo = [], [], [0]

    def prezzo(t, j, apre):
        """(grezzo, corretto) del titolo: asta ufficiale, altrimenti la barra."""
        rif = O[t, j] if apre else C[t, j]
        rif_r = rif * R[t, j] / C[t, j]
        if aste is not None:
            a = aste.get((G["nome"][j], t))
            p = None if a is None else a[0 if apre else 1]
            if p and p > 0 and abs(p / rif_r - 1) < 0.05:
                st["aste"] += 1
                return p, p * C[t, j] / R[t, j]
            st["senza_asta"] += 1
        return rif_r, rif

    def iwm_p(t, apre):
        rif = iwo[t] if apre else iwm[t]
        rif_r = rif * iwr[t] / iwm[t]
        if aste is not None:
            a = aste.get(("IWM", t))
            p = None if a is None else a[0 if apre else 1]
            if p and p > 0 and abs(p / rif_r - 1) < 0.02:
                return p, p * iwm[t] / iwr[t]
        return rif_r, rif

    def muovi(che, t, quote, apre=False, scarto=0.0):
        """Compra (quote > 0) o vende quote intere di IWM o SPY."""
        nonlocal cassa, ui, us
        if che == "iwm":
            pr, pa = iwm_p(t, apre); ho = ui
        else:
            pr, pa = (spo[t] * spr[t] / sp[t] if apre else spr[t]), (spo[t] if apre else sp[t]); ho = us
        if quote is None:
            unita = -ho
        else:
            unita = quote * pr / pa
        unita = max(unita, -ho)
        if abs(unita) < 1e-9:
            return
        val = abs(unita) * pa
        s = spese(val, pr, unita < 0, scarto)
        cassa -= math.copysign(val, unita) + s; st["spese"] += s
        if che == "iwm":
            ui += unita
        else:
            us += unita

    def chiudi(cik, t, motivo, asta=True):
        nonlocal cassa
        tot_corto = sum(p["u"] * C[t, p["j"]] for p in pos.values())
        p = pos.pop(cik); j = p["j"]
        pr, pa = prezzo(t, j, False) if asta else (R[t, j], C[t, j])
        if motivo == "sparito":
            pr, pa = pr * spariti, pa * spariti
        val = p["u"] * pa; s = spese(val, pr, False); cassa -= val + s; st["spese"] += s; p["incassato"] -= val + s
        quota = p["u"] * C[t, j] / tot_corto if tot_corto > 0 else 0.0
        muovi("iwm", t, -round(quota * ui * iwm[t] / iwr[t]) if pos else None)
        chiuse.append((str(K[p["t"]].date()), str(K[t].date()), G["cols"][j], cik, p["n"], round(p["v0"], 2), round(p["incassato"], 2), motivo))

    for t in range(T_):
        if t > 0:
            gg = G["giorni"][t]
            frutto = G["cassa"][t] * max(0.0, prec - lunghi)
            pr_ = prestito * gg / 360 * corti
            deb = DEBITO * gg / 360 * max(0.0, lunghi - prec - (corti if compensa else 0.0))
            cassa += frutto - pr_ - deb
            st["interessi"] += frutto; st["prestito"] += pr_; st["debito"] += deb
        elif spy:
            muovi("spy", 0, math.floor(CONTO / (spo[0] * spr[0] / sp[0])), apre=True)
        # salti grandi dei titoli tenuti
        for cik, p in pos.items():
            j = p["j"]; q = C[t, j] / C[t - 1, j] - 1
            if q > 1.0 or q < -0.7:
                salti.append((str(K[t].date()), G["cols"][j], round(float(q), 2), round(float(R[t, j] / R[t - 1, j] - 1), 2)))
        # ingressi in asta d'apertura: quote e limiti contati sulla chiusura di prima
        if t >= 1 and t < T_:
            per_limite = corti + lunghi
            for cik, j in coda.get(t, []):
                if cik in pos:
                    st["gia_dentro"] += 1; continue
                if not G["ha"][t, j] or not O[t, j] > 0:
                    st["senza_prezzo"] += 1; continue
                if sotto201(G, M, t - 1, j, senza_minimo):
                    st["saltate_201"] += 1; continue
                if len(pos) >= POSTI:
                    st["senza_posto"] += 1; continue
                rif = R[t - 1, j] * (C[t - 1, j] / R[t - 1, j]) / (C[t, j] / R[t, j])          # chiusura di ieri nelle quote di oggi
                n = math.floor(peso * prec / rif)
                if n < 1:
                    st["quota_intera"] += 1; continue
                stanza = math.floor(max(0.0, 2 * prec - per_limite) / (2 * rif) + 1e-9)
                if stanza < 1:
                    st["saltate_200"] += 1; continue
                if stanza < n:
                    n = stanza; st["ridotte_200"] += 1
                pr, pa = prezzo(t, j, True)
                val = n * pr
                s = spese(val, pr, True); cassa += val - s; st["spese"] += s
                pos[cik] = dict(j=j, u=val / pa, t=t, n=n, v0=val, incassato=val - s); st["aperte"] += 1
                muovi("iwm", t, round(val / iwm_p(t, True)[0]), apre=True)
                per_limite += 2 * val
                st["espo_apertura"] = max(st["espo_apertura"], per_limite / prec)
        # uscite in chiusura
        for cik in list(pos):
            p = pos[cik]
            if t >= p["t"] + TENUTA - 1:
                chiudi(cik, t, "scadenza")
            elif t >= G["ultima"][p["j"]] and G["ultima"][p["j"]] < T_ - 1:
                st["sparite"] += 1; chiudi(cik, t, "sparito", asta=False)
            elif t == T_ - 1:
                chiudi(cik, t, "fine periodo")
        # il primo del mese tutte le gambe tornano al peso scritto
        if t in G["mese"] and t > 0:
            tot = cassa + ui * iwm[t] + us * sp[t] - sum(p["u"] * C[t, p["j"]] for p in pos.values())
            for cik in list(pos):
                p = pos[cik]; j = p["j"]
                n = math.floor(peso * tot / R[t, j]); ora = p["u"] * C[t, j] / R[t, j]; d = n - round(ora)
                if n == 0:
                    st["mese_azzerate"] += 1; chiudi(cik, t, "quota sotto un'azione"); continue
                if d == 0 or not G["ha"][t, j]:
                    continue
                if d > 0 and (sotto201(G, M, t, j) or sotto201(G, M, t - 1, j)):
                    st["mese_saltate_201"] += 1; continue
                if d < 0:
                    d = max(d, -ora)
                val = abs(d) * R[t, j]; s = spese(val, R[t, j], d > 0, 0.0005)
                cassa += math.copysign(val, d) - s; st["spese"] += s; p["incassato"] += math.copysign(val, d) - s
                p["u"] += d * R[t, j] / C[t, j]
            corti = sum(p["u"] * C[t, p["j"]] for p in pos.values())
            muovi("iwm", t, round((corti - ui * iwm[t]) / iwr[t]) if pos else None, scarto=0.0002)
            if spy:
                tot = cassa + ui * iwm[t] + us * sp[t] - corti
                muovi("spy", t, round((tot - us * sp[t]) / spr[t]), scarto=0.0002)
        # margine
        corti = sum(p["u"] * C[t, p["j"]] for p in pos.values())
        lunghi = ui * iwm[t] + us * sp[t]; tot = cassa + lunghi - corti
        req = 0.30 * lunghi
        for p in pos.values():
            val = p["u"] * C[t, p["j"]]; q = R[t, p["j"]]; az = val / q
            req += max(2.5 * az, val) if q < 5 else max(5 * az, 0.30 * val)
        if pos and tot < req:
            st["chiusure_forzate"] += 1
            for cik in list(pos):
                chiudi(cik, t, "margine", asta=False)
            tot = cassa + ui * iwm[t] + us * sp[t]; lunghi = ui * iwm[t] + us * sp[t]; corti = 0.0
        eq[t] = tot; prec = tot
        assert tot > 0, (K[t], "conto sotto zero")
        st["corto"].append(corti / tot); st["lungo"].append(lunghi / tot); st["n_pos"].append(len(pos)); st["espo"].append((lunghi + corti) / tot)
    s = pd.Series(eq, index=K); r = s / s.shift(1) - 1; r.iloc[0] = s.iloc[0] / CONTO - 1
    st["senza_minimo_ingresso"] = senza_minimo[0]
    return r, st, chiuse, salti


def cifre(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + r.to_numpy())])
    return dict(annuo=float(eq[-1] ** (252 / len(r)) - 1), discesa=float((eq / np.maximum.accumulate(eq) - 1).min()), sharpe=E.sharpe(r), finale=float(eq[-1] * CONTO))


def criterio(a, b):
    return bool(a["annuo"] > b["annuo"] and a["discesa"] >= b["discesa"])


def registra(versione, stato, **x):
    f = QUI / "varianti.csv"
    if not f.exists():
        f.write_text("ora_utc,versione,stato,seme,dettagli\n")
    with f.open("a") as h:
        h.write(f"{dt.datetime.now(dt.timezone.utc):%F %T},{versione},{stato},{SEME},\"{json.dumps(x).replace(chr(34), chr(39))}\"\n")


def eventi(G):
    E_ = pd.read_csv(QUI / "casi.csv", parse_dates=["accettato"]).sort_values(["accettato", "adsh"]).reset_index(drop=True)
    E_["j"] = E_.col.map(G["jc"])
    assert E_.j.notna().all() and (G["K"][E_.t].astype(str) == E_.entrata.astype(str)).all()
    return E_


def scegli_ev(E_, v, facili=True):
    m = (E_.ok_cons | (E_.ok_fin & v["finanza"]))
    if facili:
        m &= ~E_.non_facile
    return E_[m]


def controlli(G):
    """Solo dati: nessun rendimento della strategia."""
    K = G["K"]; ev = eventi(G); aste, M = leggi_prezzi(G)
    a = pd.Series(G["iwm"], index=K).pct_change(); b = G["iwm_yahoo"].pct_change()
    d = ((1 + a).groupby(K.year).prod() - (1 + b).groupby(K.year).prod()).round(4)
    print("IWM Alpaca meno Yahoo per anno", d.to_dict(), "giorni oltre 0,3%", int(((a - b).abs() > 0.003).sum()))
    n = tot = m_ok = 0; lontane = []
    for x in ev.itertuples():
        j = int(x.j); s = G["nome"][j]; u = min(x.t + TENUTA - 1, G["ultima"][j])
        for t, k in ((x.t, 0), (u, 1)):
            if not G["ha"][t, j] or not G["O"][t, j] > 0:
                continue
            tot += 1
            rif = (G["O"][t, j] if k == 0 else G["C"][t, j]) * G["R"][t, j] / G["C"][t, j]
            p = aste.get((s, t), (None, None))[k]
            if p and p > 0 and abs(p / rif - 1) < 0.05:
                n += 1
            elif p and p > 0:
                lontane.append((s, str(K[t].date()), round(float(p / rif - 1), 2)))
        m = M.get((s, x.t - 1))
        m_ok += bool(m and abs(m[1] / G["R"][x.t - 1, j] - 1) < 0.02)
    print("aste usabili", n, "su", tot, "lontane oltre 5%:", len(lontane), lontane[:5])
    print("barre del giorno prima che tornano", m_ok, "su", len(ev))


def main(G):
    K = G["K"]
    for n in VERSIONI:
        registra(n, "avviata")
    try:
        ev = eventi(G); aste, M = leggi_prezzi(G)
        ris = {n: simula(G, scegli_ev(ev, v), v["peso"], v["spy"], M, aste) for n, v in VERSIONI.items()}
    except Exception as e:
        registra("tutte", "errore", errore=repr(e)[:300]); raise
    serie_ = {n: x[0] for n, x in ris.items()}
    cont = contanti_giornalieri(K); spy = G["spy"]
    assert spy.notna().all()
    for n in VERSIONI:
        controlla_serie(serie_[n])
    pd.DataFrame({**serie_, "SPY": spy, "contanti": cont}).to_csv(QUI / "serie.csv", index_label="data")
    sh = [E.sharpe(serie_[n] - cont) for n in VERSIONI]; shd = [E.sharpe(serie_[n] - spy) for n in VERSIONI]
    base = cifre(spy)
    Q = dict(periodo=[str(K[0].date()), str(K[-1].date())], sedute=len(K), spy=base, versioni={}, seme=SEME)
    anni_cash = (1 + cont).groupby(K.year).prod() - 1; anni_spy = (1 + spy).groupby(K.year).prod() - 1
    for n, v in VERSIONI.items():
        r, st, chiuse, salti = ris[n]; a_ = cifre(r)
        e = E.esame(r, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3); gi = giudizio(e)
        d = E.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        iv, m, ms = e["in_vigore"], e["misure"], e["confronto_spy"]["misure"]
        neff = min(iv["giorni_efficaci"], len(r))
        dentro = [q for q in sh if abs(q * math.sqrt(len(r) / 252)) <= 3]; dd_ = [q for q in shd if abs(q * math.sqrt(len(r) / 252)) <= 3]
        md = d["misure"]; nd = min(d["in_vigore"]["giorni_efficaci"], len(r))
        composto = (1 + r).groupby(K.year).prod() - 1
        P = pd.DataFrame(chiuse, columns=["ingresso", "uscita", "serie", "cik", "quote", "venduto", "guadagno_corto", "motivo"])
        P.to_csv(QUI / f"posizioni_{n}.csv", index=False)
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
            posizioni_medie=float(np.mean(npos)), posizioni_massime=int(np.max(npos)), esposizione_media=float(np.mean(espo)), esposizione_massima=float(np.max(espo)),
            spese_totali=st["spese"] + st["prestito"] + st["debito"],
            guadagno_medio_corto=float((P.guadagno_corto / P.venduto).mean()), guadagno_mediano_corto=float((P.guadagno_corto / P.venduto).median()), salti=salti)
        for etichetta, kw, facili, as_ in (("prestito_zero", dict(prestito=0.0), True, aste), ("prestito_15", dict(prestito=0.15), True, aste),
                                           ("debito_compensato", dict(compensa=True), True, aste), ("con_non_facili", {}, False, aste),
                                           ("spariti_meno30", dict(spariti=0.7), True, aste), ("spariti_piu30", dict(spariti=1.3), True, aste),
                                           ("senza_aste", {}, True, None)):
            y, s2, _, _ = simula(G, scegli_ev(ev, v, facili), v["peso"], v["spy"], M, as_, **kw)
            c2 = cifre(y); g2 = giudizio(E.esame(y, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3))
            Q["versioni"][n][etichetta] = dict(c2, criterio=criterio(c2, base), giudizio=g2["scritta"], operazioni=s2["aperte"])
            registra(n + " " + etichetta, "finita (solo informazione)", annuo=round(c2["annuo"], 5), discesa=round(c2["discesa"], 5), criterio=criterio(c2, base))
        z = Q["versioni"][n]
        registra(n, "finita", operazioni=z["operazioni"], annuo=round(a_["annuo"], 5), discesa=round(a_["discesa"], 5), sharpe=round(a_["sharpe"], 3), spese=round(z["spese_totali"], 2),
                 annuo_spy=round(base["annuo"], 5), discesa_spy=round(base["discesa"], 5), criterio=z["criterio"], p_sopra_spy=round(z["p_sopra_spy"], 4),
                 p_differenza=round(z["p_differenza"], 4), t=round(z["t"], 2), giudizio=z["giudizio"])
    (QUI / "risultati.json").write_text(json.dumps(Q, indent=1, default=float))
    rimescolato(G, ev, M, Q, base)
    (QUI / "risultati.json").write_text(json.dumps(Q, indent=1, default=float))
    stampa(Q)


def rimescolato(G, ev, M, Q, base):
    """Solo V1: stessi giorni, un titolo a caso dell'universo nello stesso quinto per scambi; prezzi di barra."""
    registra("V1 rimescolata", "avviata", giri=GIRI)
    K = G["K"]; L = legame()
    L = L[L.col.isin(G["jc"])].assign(j=lambda x: x.col.map(G["jc"]))
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    via = np.array([bool(FONDO.search(tit.nome.get(s, ""))) or (tit.stato.get(s) == "active" and str(tit.facile_prestito.get(s)) != "True") for s in G["nome"]])
    prova = np.array([[prova_di_borsa(c, K[0]) or c.split("~")[0] == "IBO" for c in G["cols"]]])[0]
    E_ = scegli_ev(ev, VERSIONI["V1"])
    vasche = []
    for x in E_.itertuples():
        d = x.t - 1
        q = L[(L.da <= K[d]) & (L.a >= K[d])]
        j = q.j.to_numpy(int)
        ok = G["ha"][d, j] & (G["R"][d, j] >= 5) & (G["MED"][d, j] >= 5e6) & ~via[j] & ~prova[j]
        q = q[ok].drop_duplicates("col")
        j, cik = q.j.to_numpy(int), q.cik.to_numpy(int)
        med = G["MED"][d, j]; tagli = np.quantile(med, [0.2, 0.4, 0.6, 0.8])
        quinto = np.searchsorted(tagli, x.med, side="right")
        k = (np.searchsorted(tagli, med, side="right") == quinto) & (cik != x.cik)
        vasche.append((cik[k], j[k]))
    rng = np.random.default_rng(SEME); righe = []
    for i in range(GIRI):
        finti, usate = [], set()
        for t, (cik, j) in zip(E_.t, vasche):
            while True:
                k = rng.integers(len(cik))
                if (t, cik[k]) not in usate:
                    break
            usate.add((t, cik[k])); finti.append((t, cik[k], j[k]))
        r, s3, _, _ = simula(G, pd.DataFrame(finti, columns=["t", "cik", "j"]), VERSIONI["V1"]["peso"], False, M, None)
        c3 = cifre(r); righe.append(dict(giro=i, operazioni=s3["aperte"], annuo=c3["annuo"], discesa=c3["discesa"], passa=criterio(c3, base)))
    S = pd.DataFrame(righe); S.to_csv(QUI / "rimescolato.csv", index=False)
    v1 = Q["versioni"]["V1"]["senza_aste"]["annuo"]
    Q["rimescolato"] = dict(giri=GIRI, passa=int(S.passa.sum()), operazioni_medie=float(S.operazioni.mean()), annuo_mediano=float(S.annuo.median()),
                            annuo_05=float(S.annuo.quantile(.05)), annuo_95=float(S.annuo.quantile(.95)), sotto_v1=int((S.annuo < v1).sum()),
                            discesa_mediana=float(S.discesa.median()), vasca_media=float(np.mean([len(c) for c, _ in vasche])))
    registra("V1 rimescolata", "finita", **{k: round(q, 5) for k, q in Q["rimescolato"].items()})


def stampa(Q):
    b = Q["spy"]
    print("periodo", Q["periodo"], "SPY %.4f %.3f %.2f" % (b["annuo"], b["discesa"], b["sharpe"]))
    for n, z in Q["versioni"].items():
        a = z["cifre"]
        print(n, "op %d annuo %.4f dd %.3f sh %.2f crit %s pS %.3f pD %.3f t %.2f pE %.3f spese %.0f" % (z["operazioni"], a["annuo"], a["discesa"], a["sharpe"], z["criterio"], z["p_sopra_spy"], z["p_differenza"], z["t"], z["p_esame"], z["spese_totali"]))
        print("  ", z["giudizio"], "| composto", z["anni_in_perdita_composto"], "| neff", z["giorni_efficaci"], "salti", len(z["salti"]))
    print("rimescolato", Q["rimescolato"])


if __name__ == "__main__":
    G = carica()
    controlli(G) if sys.argv[1] == "controlli" else main(G)
