"""Prova 252: conto da 10.000 $ tutto in SPY; ogni evento aperto toglie il 10% allo SPY e lo mette nell'azione (massimo 5). Due versioni, lettura, esame, rimescolato.
Uso: python3 -m stock.ricerca.prova_252.prova  ->  risultati.json, operazioni.csv, anni.csv, rimescolato.csv, varianti.csv (in aggiunta)"""
import csv, hashlib, json, math, time
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, prob_non_fortuna, sharpe
from stock.ricerca.prova_252.eventi import barre, nomi, NON_ORDINARIE

Q = Path(__file__).parent; DATI = Q.parent / "dati"; D = DATI / "p252"; (D / "aste").mkdir(parents=True, exist_ok=True)
CONTO, QUOTA, MASSIMO, SEME, GIRI = 10000.0, 0.10, 5, 252, 100
FEE_AZIONE, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
INIZIO, FINE = pd.Timestamp("2016-01-04"), pd.Timestamp("2024-12-31")


# ------------------------------------------------------------ dati
def spy():
    d = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))
    d = d[d.index >= INIZIO]
    return pd.DataFrame(dict(o=d.Open * d["Adj Close"] / d.Close, c=d["Adj Close"], grezzo=d.Close))


def tavola():
    t = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo", "col", "data", "o_a", "c_a", "c_r", "dollari"])
    t = t[(t.dollari > 0) & (t.data <= FINE)].sort_values(["col", "data"]).reset_index(drop=True)
    g = t.groupby("col", sort=False)
    t["adv20"] = g.dollari.transform(lambda x: x.rolling(20, min_periods=20).mean())
    t["salto"] = t.c_a / g.c_a.shift(126) - 1
    return t


def aste(richieste):
    """richieste: {giorno: insieme di simboli}. Prezzi ufficiali d'asta (grezzi) di Alpaca, tenuti in dati/p252/aste."""
    fuori = {}
    for g, S in sorted(richieste.items()):
        f = D / "aste" / f"{g:%Y-%m-%d}.json"
        ho = json.loads(f.read_text()) if f.exists() else {}
        manca = sorted(set(S) - set(ho))
        while manca:
            blocco, manca = manca[:80], manca[80:]
            R, tok = {}, None
            while True:
                par = dict(symbols=",".join(blocco), start=f"{g:%Y-%m-%d}", end=f"{g:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip", **({"page_token": tok} if tok else {}))
                time.sleep(1.05)
                r = requests.get("https://data.alpaca.markets/v2/stocks/auctions", params=par, timeout=60)
                if r.status_code == 429:
                    time.sleep(5); continue
                if r.status_code == 400 and len(blocco) > 1:
                    manca += blocco[len(blocco) // 2:]; blocco = blocco[:len(blocco) // 2]; tok = None; continue
                if r.status_code == 400:
                    break
                r.raise_for_status(); j = r.json()
                for s, L in (j.get("auctions") or {}).items():
                    for x in L:
                        if x["d"] != f"{g:%Y-%m-%d}":
                            continue
                        for chiave, lista in (("ap", x.get("o") or []), ("ch", [y for y in (x.get("c") or []) if y["t"][:10] == x["d"]])):
                            lista = [y for y in lista if y.get("p", 0) > 0]
                            if lista:
                                R.setdefault(s, {})[chiave] = max(lista, key=lambda z: z.get("s", 0))["p"]
                tok = j.get("next_page_token")
                if not tok:
                    break
            for s in blocco:
                ho[s] = R.get(s, {})
        f.write_text(json.dumps(ho))
        fuori[g] = ho
    return fuori


# ------------------------------------------------------------ piano delle operazioni
def date_evento(e, cal):
    """Entrata: seconda seduta la cui apertura viene dopo l'accettazione. Rende (i entrata, i uscita V1, i uscita V2) o il motivo dello scarto."""
    dopo = np.flatnonzero((cal + pd.Timedelta(hours=9, minutes=30)) > pd.Timestamp(e.accettato))
    if len(dopo) < 2:
        return "entrata dopo il 2024"
    i = int(dopo[1])
    r = pd.Timestamp(e.rimborso)
    if r < cal[i]:
        return "rimborso prima dell'entrata"
    j = int(np.searchsorted(cal, r))                                   # la seduta del rimborso o la prima dopo
    u1 = min(j, i + 39, len(cal) - 1)
    u2 = min(i + 19, len(cal) - 1)
    return i, u1, u2


def operazione(serie, A, cal, i, u, sim, soglia100):
    """serie: barre del titolo (indice = giorno; o_a, c_a, c_r, adv20). Rende la tavola dei prezzi corretti e il conto dei ripieghi, o None se non c'è la barra d'entrata."""
    ge = cal[i]
    if ge not in serie.index:
        return None
    s = serie.reindex(cal[i:u + 1])
    ultimo = s.c_a.last_valid_index()
    s = s.ffill()
    s.loc[s.index > ultimo, "o_a"] = s.c_a                              # titolo che non scambia più: vale l'ultima chiusura
    O, C = s.o_a.to_numpy(float).copy(), s.c_a.to_numpy(float)
    o = dict(sim=sim, i=i, u=u, O=O, C=C.copy(), ripieghi=[], spread_in=0.0, spread_out=0.0, strano=0)
    stretto = 0.0002 if serie.loc[ge].get("adv20", 0) >= soglia100.get(ge, np.inf) else 0.0005
    b = serie.loc[ge]; k = b.c_a / b.c_r
    p = A.get(ge, {}).get(sim, {}).get("ap")
    if p and abs(p / (b.o_a / k) - 1) <= 0.05:
        o["pin"] = p * k
    else:
        o["pin"] = b.o_a; o["spread_in"] = stretto; o["ripieghi"].append("entrata senza asta" if not p else "asta d'entrata lontana dalla barra")
    o["grezzo_in"] = o["pin"] / k
    gu = ultimo if cal[u] not in serie.index else cal[u]
    b = serie.loc[gu]; k = b.c_a / b.c_r
    p = A.get(gu, {}).get(sim, {}).get("ch")
    if p and abs(p / b.c_r - 1) <= 0.05:
        o["pout"] = p * k
    else:
        o["pout"] = b.c_a; o["spread_out"] = stretto; o["ripieghi"].append("uscita senza asta" if not p else "asta d'uscita lontana dalla barra")
    o["grezzo_out"] = o["pout"] / k
    o["C"][-1] = o["pout"]
    if cal[u] not in serie.index:
        o["ripieghi"].append("titolo fermo all'uscita")
    return o


def simula(ops, S, cal):
    """ops in ordine di arrivo. Rende (valore alla chiusura di ogni giorno, righe delle operazioni fatte, scartate per posti pieni)."""
    o_spy, c_spy, g_spy = S.o.to_numpy(), S.c.to_numpy(), S.grezzo.to_numpy()

    def costo_vendita(importo, grezzo):
        n = importo / grezzo
        return importo * SEC + min(n * FINRA, FINRA_MAX) + n * FEE_AZIONE

    spy_q = (CONTO - CONTO / g_spy[0] * FEE_AZIONE) / c_spy[0]
    entrate = {}
    for o in ops:
        entrate.setdefault(o["i"], []).append(o)
    aperte, V, fatte, pieni = [], [], [], []
    for t in range(len(cal)):
        for o in entrate.get(t, []):
            if len(aperte) >= MASSIMO:
                pieni.append(o); continue
            fattore = o_spy[t] / c_spy[t]                                # apertura di SPY non corretta = chiusura grezza x apertura/chiusura
            valore = spy_q * o_spy[t] + sum(p["q"] * p["o"]["O"][t - p["o"]["i"]] if t > p["o"]["i"] else p["q"] * p["o"]["pin"] for p in aperte)
            importo = QUOTA * valore
            spy_q -= importo / o_spy[t]
            netto = importo - costo_vendita(importo, g_spy[t] * fattore)
            px = o["pin"] * (1 + o["spread_in"])
            grezzo = o["grezzo_in"] * (1 + o["spread_in"])
            n = netto / (1 + FEE_AZIONE / grezzo) / grezzo
            aperte.append(dict(o=o, q=n * grezzo / px, speso=importo, spy_in=o_spy[t]))
        for p in list(aperte):
            o = p["o"]
            if o["u"] == t:
                px = o["pout"] * (1 - o["spread_out"]); importo = p["q"] * px
                netto = importo - costo_vendita(importo, o["grezzo_out"])
                spy_q += netto / (1 + FEE_AZIONE / g_spy[t]) / c_spy[t]
                aperte.remove(p)
                r_az, r_spy = netto / p["speso"] - 1, c_spy[t] / p["spy_in"] - 1
                fatte.append(dict(sim=o["sim"], entrata=str(cal[o["i"]].date()), uscita=str(cal[t].date()), sedute=t - o["i"] + 1, importo=round(p["speso"], 2), netto_azione=r_az, netto_spy=r_spy,
                                  differenza_dollari=p["speso"] * (r_az - r_spy), ripieghi="; ".join(o["ripieghi"])))
        V.append(spy_q * c_spy[t] + sum(p["q"] * p["o"]["C"][t - p["o"]["i"]] for p in aperte))
    return pd.Series(V, index=cal), fatte, pieni


def misure_conto(V, spy_c):
    r = V.pct_change().dropna(); b = spy_c.pct_change().dropna()
    anni = len(r) / 252
    def una(v, x):
        return dict(finale=round(float(v.iloc[-1] / v.iloc[0] * CONTO), 2), annuo_composto=float((v.iloc[-1] / v.iloc[0]) ** (1 / anni) - 1), discesa=float((v / v.cummax() - 1).min()), sharpe=sharpe(x), giorni=len(x))
    return r, b, una(V, r), una(spy_c, b)


def batte(m, ms):
    return bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa"] >= ms["discesa"] - 1e-9)


def registra(versione, parametri, giorni, operazioni, misure, esito, note):
    f = Q / "varianti.csv"; nuovo = not f.exists()
    par = json.dumps(parametri, sort_keys=True)
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow("ora_utc,prova,variante,parametri,impronta,scala,commit,seme,giorni,operazioni,misure,esito,note".split(","))
        w.writerow([datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), 252, versione, par, hashlib.sha256(par.encode()).hexdigest()[:12], "giornaliera", "non letto (incarico)", SEME,
                    giorni, operazioni, json.dumps(misure), esito, note])


# ------------------------------------------------------------ prova
def main():
    S = spy(); cal = S.index
    E = pd.read_csv(Q / "eventi.csv", keep_default_na=False)
    E = E[E.valido].sort_values("accettato").reset_index(drop=True)
    T = tavola()
    soglia100 = T.groupby("data").adv20.apply(lambda x: x.nlargest(100).min()).to_dict()
    colonne = {c: g.set_index("data") for c, g in T[T.col.isin(set(E.col))].groupby("col")}
    piano, scartati = [], []
    for e in E.itertuples():
        d = date_evento(e, cal)
        if isinstance(d, str):
            scartati.append((e.simbolo, e.accettato, d)); continue
        if e.serie == "alpaca":
            s = barre(e.simbolo).set_index("data").sort_index(); s["adv20"] = s.dollari.rolling(20).mean(); s["salto"] = s.c_a / s.c_a.shift(126) - 1
        else:
            s = colonne[e.col]
        piano.append((e, d, s))
    richieste = {}
    for e, (i, u1, u2), s in piano:
        for u in (u1, u2):
            ge, gu = cal[i], cal[u]
            if gu not in s.index:
                gu = s.index[s.index <= gu][-1]
            richieste.setdefault(ge, set()).add(e.simbolo); richieste.setdefault(gu, set()).add(e.simbolo)
    A = aste(richieste)

    R, serie, giornaliere = {}, {}, {}
    for nome, quale in (("V1", 1), ("V2", 2)):
        ops = []
        for e, d, s in piano:
            o = operazione(s, A, cal, d[0], d[quale], e.simbolo, soglia100)
            if o is None:
                scartati.append((e.simbolo, e.accettato, "senza barra il giorno d'entrata")) if quale == 1 else None
                continue
            ops.append(o)
        V, fatte, pieni = simula(ops, S, cal)
        r, b, m, ms = misure_conto(V, S.c)
        giornaliere[nome] = (V, r, b); serie[nome] = r
        F = pd.DataFrame(fatte)
        R[nome] = dict(conto=m, spy=ms, operazioni=len(F), scartate_posti_pieni=[x["sim"] for x in pieni], criterio_1=batte(m, ms),
                       ripieghi=F.ripieghi[F.ripieghi != ""].value_counts().to_dict(),
                       media_netta_azione=float(F.netto_azione.mean()), mediana_netta_azione=float(F.netto_azione.median()), media_meno_spy=float((F.netto_azione - F.netto_spy).mean()),
                       mediana_meno_spy=float((F.netto_azione - F.netto_spy).median()), quota_meglio_di_spy=float((F.netto_azione > F.netto_spy).mean()), sedute_medie=float(F.sedute.mean()))
        F.assign(versione=nome).to_csv(Q / f"operazioni_{nome}.csv", index=False)

    contanti = contanti_giornalieri(serie["V1"].index)
    sh = [sharpe(serie[n] - contanti) for n in ("V1", "V2")]
    diff = {n: serie[n] - giornaliere[n][2] for n in ("V1", "V2")}
    shd = [sharpe(diff[n]) for n in ("V1", "V2")]
    anni = []
    for n in ("V1", "V2"):
        x, b = serie[n], giornaliere[n][2]
        es = esame(x, confronto=b, contanti=contanti, sharpe_versioni=sh, n_versioni=2)
        ed = esame(diff[n], sharpe_versioni=shd, n_versioni=2)
        m, iv = es["misure"], es["in_vigore"]
        n_cap = min(iv["giorni_efficaci"], len(x))
        cs = es["confronto_spy"]
        p_a = cs["probabilita_di_battere_lo_spy"]
        p_a_cap = prob_non_fortuna(m["sharpe"], n_cap, m["asimmetria"], m["curtosi"], soglia_annua=cs["misure"]["sharpe"])
        p_b = ed["esame"]["sconto"]["probabilita"]
        t_cap = m["sharpe"] * math.sqrt(n_cap / 252)
        g = giudizio(es)
        composto = {}
        for a, gruppo in x.groupby(x.index.year):
            tot, spy_a, cash = (1 + gruppo).prod() - 1, (1 + b[gruppo.index]).prod() - 1, (1 + contanti[gruppo.index]).prod() - 1
            composto[int(a)] = tot - cash
            anni.append(dict(versione=n, anno=int(a), conto=tot, spy=spy_a, contanti=cash, differenza_spy=tot - spy_a, oltre_interessi_composto=tot - cash, oltre_interessi_somma=es["per_anno"][int(a)]))
        R[n].update(esame=g["scritta"], anni_in_perdita_esame=g["anni_in_perdita"], anni_in_perdita_composto=[a for a, v in composto.items() if v <= 0],
                    sharpe_oltre_interessi=m["sharpe"], sharpe_spy_oltre_interessi=cs["misure"]["sharpe"], t_robusto=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=len(x),
                    probabilita_esame=es["esame"]["sconto"]["probabilita"], probabilita_battere_spy=p_a, probabilita_differenza_scontata=p_b,
                    t_robusto_tetto=t_cap, probabilita_battere_spy_tetto=p_a_cap,
                    coperta=dict(annuo_somma=ed["misure"]["annuo_somma"], sharpe=ed["misure"]["sharpe"], t_robusto=ed["in_vigore"]["t_robusto"], t_robusto_tetto=ed["misure"]["sharpe"] * math.sqrt(min(ed["in_vigore"]["giorni_efficaci"], len(x)) / 252)))
    pd.DataFrame(anni).to_csv(Q / "anni.csv", index=False)

    # senza i 5 eventi migliori e anno per anno (solo informazione)
    F = pd.read_csv(Q / "operazioni_V1.csv")
    migliori = set(F.nlargest(5, "differenza_dollari").index)
    ops1 = [o for o in (operazione(s, A, cal, d[0], d[1], e.simbolo, soglia100) for e, d, s in piano) if o]
    fuori = set(zip(F.loc[list(migliori)].sim, F.loc[list(migliori)].entrata))
    V5, _, _ = simula([o for o in ops1 if (o["sim"], str(cal[o["i"]].date())) not in fuori], S, cal)
    _, _, m5, _ = misure_conto(V5, S.c)
    R["V1"]["senza_i_5_migliori"] = dict(m5, criterio_1=batte(m5, R["V1"]["spy"]), eventi=sorted(f"{a} {b}" for a, b in fuori))
    R["V1"]["differenza_dollari_per_anno"] = {int(k): round(float(v), 1) for k, v in F.groupby(F.entrata.str[:4]).differenza_dollari.sum().items()}
    R["V1"]["operazioni_per_anno"] = {int(k): int(v) for k, v in F.entrata.str[:4].value_counts().sort_index().items()}
    R["scartati_dopo_eventi"] = [list(map(str, x)) for x in scartati]

    # ------------------------------------------------ segnale rimescolato, 100 giri
    N = nomi(); vietati = {s for s, n in N.items() if NON_ORDINARIE.search(n)}
    rng = np.random.default_rng(SEME)
    scelte, universi = [], []
    for e, (i, u1, u2), s in piano:
        giorno = pd.Timestamp(e.accettato).normalize()
        prima = cal[cal < giorno][-1]
        x = T[(T.data == prima) & (T.c_r >= 5) & (T.adv20 >= 2e6) & T.salto.notna() & ~T.simbolo.isin(vietati)]
        x = x[x.col.isin(set(T[T.data == cal[i]].col)) & (x.simbolo != e.simbolo)].sort_values("col")
        quinto = pd.qcut(x.salto.rank(method="first"), 5, labels=False)
        st = s[s.index <= prima].c_a
        if len(st) > 60:
            salto = st.iloc[-1] / st.iloc[-min(127, len(st))] - 1
            bordi = x.salto.quantile([0.2, 0.4, 0.6, 0.8]).to_numpy(); k = int(np.searchsorted(bordi, salto))
            bacino = x[quinto == k]
        else:
            k, bacino = -1, x
        universi.append(dict(sim=e.simbolo, giorno=str(prima.date()), quinto=k + 1, universo=len(x), bacino=len(bacino)))
        scelte.append(list(rng.choice(bacino.col.to_numpy(), size=GIRI)))
    tutti = sorted({c for riga in scelte for c in riga})
    col = {c: g.set_index("data") for c, g in T[T.col.isin(set(tutti))].groupby("col")}
    richieste = {}
    for (e, (i, u1, u2), s), riga in zip(piano, scelte):
        for c in riga:
            h = col[c]; gu = cal[u1] if cal[u1] in h.index else h.index[h.index <= cal[u1]][-1]
            richieste.setdefault(cal[i], set()).add(h.simbolo.iloc[0]); richieste.setdefault(gu, set()).add(h.simbolo.iloc[0])
    A2 = aste(richieste)
    giri, ripieghi = [], 0
    for k in range(GIRI):
        ops = [operazione(col[riga[k]], A2, cal, d[0], d[1], col[riga[k]].simbolo.iloc[0], soglia100) for (e, d, s), riga in zip(piano, scelte)]
        ops = [o for o in ops if o]; ripieghi += sum(bool(o["ripieghi"]) for o in ops)
        V, fatte, _ = simula(ops, S, cal)
        _, _, m, ms = misure_conto(V, S.c)
        media = float(np.mean([f["netto_azione"] - f["netto_spy"] for f in fatte]))
        giri.append(dict(giro=k + 1, finale=m["finale"], annuo_composto=m["annuo_composto"], discesa=m["discesa"], criterio_1=batte(m, ms), media_meno_spy=media, operazioni=len(fatte)))
    G = pd.DataFrame(giri); G.to_csv(Q / "rimescolato.csv", index=False)
    pd.DataFrame(universi).to_csv(Q / "universi_rimescolato.csv", index=False)
    R["rimescolato"] = dict(giri=GIRI, passano_il_criterio_1=int(G.criterio_1.sum()), battono_il_guadagno_di_V1=int((G.annuo_composto > R["V1"]["conto"]["annuo_composto"]).sum()),
                            annuo_mediano=float(G.annuo_composto.median()), media_meno_spy_mediana=float(G.media_meno_spy.median()), battono_media_evento=int((G.media_meno_spy > R["V1"]["media_meno_spy"]).sum()),
                            quota_operazioni_con_ripiego=ripieghi / float(G.operazioni.sum()))

    v = R["V1"]
    R["lettura"] = {"1 rende più dello SPY con discesa non peggiore": v["criterio_1"],
                    "2 due probabilita' almeno 0,80": bool(v["probabilita_battere_spy"] >= 0.80 and v["probabilita_differenza_scontata"] >= 0.80),
                    "3 rimescolato al massimo 5 giri": bool(R["rimescolato"]["passano_il_criterio_1"] <= 5),
                    "4 esame intero": v["esame"] == "esame intero: passa"}
    (Q / "risultati.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float))
    for n, quando in (("V1", "rimborso, al massimo 40 sedute"), ("V2", "20 sedute")):
        x = R[n]
        passa = all(R["lettura"].values()) if n == "V1" else None
        registra(n, dict(uscita=quando, entrata="apertura seconda seduta", quota=QUOTA, massimo=MASSIMO, soglia_conversione=1.15, conto=CONTO), x["giorni"], x["operazioni"],
                 dict(annuo=round(x["conto"]["annuo_composto"], 5), discesa=round(x["conto"]["discesa"], 5), sharpe=round(x["conto"]["sharpe"], 4), spy_annuo=round(x["spy"]["annuo_composto"], 5), spy_discesa=round(x["spy"]["discesa"], 5)),
                 ("passa" if passa else "non passa") if n == "V1" else "informazione (versione non fissata)", x["esame"])
    for n in ("V1", "V2"):
        x = R[n]
        print(n, "op", x["operazioni"], "annuo %.4f/%.4f" % (x["conto"]["annuo_composto"], x["spy"]["annuo_composto"]), "discesa %.4f/%.4f" % (x["conto"]["discesa"], x["spy"]["discesa"]), x["esame"])
    print("lettura", R["lettura"])
    print("rimescolato", R["rimescolato"])


if __name__ == "__main__":
    main()
