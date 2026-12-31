"""Prova 309: il conto da 10.000 $, le tre versioni, l'esame e il segnale rimescolato. Letture e costi: AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_309.conto  ->  risultati.json, serie.csv, posizioni.csv, rimescolato.csv, varianti.csv (in sola aggiunta)"""
import datetime as dt, json, math, warnings
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C18
from stock.ricerca.prova_309.dati import DATI, QUI, prepara, eventi, serie_di
from stock.ricerca.vault import controlla_serie

warnings.filterwarnings("ignore", category=DeprecationWarning)
CONTO, SEME, GIRI, TENUTA, POSTI = 10_000.0, 309, 100, 126, 20
PRESTITO, DEBITO = 0.03, 0.0675
VERSIONI = {"V1": dict(peso=0.045, spy=0.0, sola=False), "V2": dict(peso=0.02, spy=1.0, sola=False), "V3": dict(peso=0.045, spy=0.0, sola=True)}


def spese(valore, grezzo, vendita, scarto):
    az = valore / grezzo
    s = valore * scarto + az * (0.0043 + 0.000003)
    if vendita: s += valore * 20.60e-6 + min(0.000166 * az, 8.30)
    return s


def carica():
    G = prepara(); T, K = G["T"], G["K"]
    ca, oa, cr = (T[k].to_numpy(float) for k in ("c_a", "o_a", "c_r"))
    barra = ~np.isnan(ca)
    G["ultima"] = len(K) - 1 - np.argmax(barra[::-1], axis=0)
    G["C"] = T["c_a"].ffill().to_numpy(float); G["O"] = oa
    G["R"] = T["c_r"].ffill().to_numpy(float); G["RO"] = cr * oa / ca
    for nome, f, a in (("IWM", "yahoo_IWM.csv", "AdjClose"), ("SPY", "SPY.csv", "Adj Close")):
        d = pd.read_csv(DATI / f, parse_dates=["Date"]).set_index("Date").reindex(K)
        assert d[[a, "Close", "Open"]].notna().all().all(), nome + " con buchi"
        G[nome] = dict(c=d[a].to_numpy(), o=(d.Open * d[a] / d.Close).to_numpy(), rc=d.Close.to_numpy(), ro=d.Open.to_numpy())
    G["t0"] = int(K.searchsorted(pd.Timestamp("2016-01-01")))
    G["cassa"] = contanti_giornalieri(K).to_numpy()
    G["giorni"] = np.concatenate([[0], np.diff(K.values).astype("timedelta64[D]").astype(int)])
    primo = pd.Series(np.arange(len(K)), index=K).groupby([K.year, K.month]).first()
    G["mese"] = set(primo.tolist())
    return G


def simula(G, ev, v, prestito=PRESTITO, compensa=False, conta=False):
    K, C, O, R, RO, iwm, spy = G["K"], G["C"], G["O"], G["R"], G["RO"], G["IWM"], G["SPY"]
    t0, T_ = G["t0"], len(K)
    peso, quota_spy = v["peso"], v["spy"]
    per_giorno = {}
    for t, cik, j in zip(ev.t, ev.cik, ev.j): per_giorno.setdefault(t, []).append((cik, j))
    cassa, pos, uspy = CONTO, {}, 0.0
    eq = np.full(T_, np.nan); prec = CONTO; lunghi = corti = 0.0
    st = dict(eventi=0, aperte=0, gia_dentro=0, senza_posto=0, quota_intera=0, oltre_200=0, senza_apertura=0, uscite_prima=0, chiusure_forzate=0,
              spese=0.0, prestito=0.0, debito=0.0, interessi=0.0, corto=[], n_pos=[], espo_max=0.0, posizioni=[], salti=[])

    def chiudi(cik, t, motivo):
        nonlocal cassa
        p = pos.pop(cik); j = p["j"]
        val = p["u"] * C[t, j]; vi = p["i"] * iwm["c"][t]
        s = spese(val, R[t, j], False, p["scarto"]) + spese(vi, iwm["rc"][t], True, 0.0002)
        cassa += vi - val - s; st["spese"] += s
        if conta:
            st["posizioni"].append((str(K[p["t"]].date()), str(K[t].date()), G["cols"][j], cik, p["n"], round(p["v0"], 2), round(float(p["v0"] - val), 2),
                                    round(float(vi - p["v0"]), 2), motivo))

    for t in range(t0, T_):
        if t > t0:
            gg = G["giorni"][t]
            frutto = G["cassa"][t] * max(0.0, prec - lunghi)
            pr = prestito * gg / 360 * corti
            deb = DEBITO * gg / 360 * max(0.0, lunghi - prec - (corti if compensa else 0.0))
            cassa += frutto - pr - deb
            st["interessi"] += frutto; st["prestito"] += pr; st["debito"] += deb
        if t == t0 and quota_spy:
            val = quota_spy * prec; s = spese(val, spy["ro"][t], False, 0.0002)
            uspy = val / spy["o"][t]; cassa -= val + s; st["spese"] += s; lunghi = val
        # ingressi all'apertura, prima i più scambiati
        lista = sorted(per_giorno.get(t, []), key=lambda x: -G["med"][t - 1, x[1]])
        lordo = lunghi + corti
        for cik, j in lista:
            st["eventi"] += 1
            if cik in pos: st["gia_dentro"] += 1; continue
            if len(pos) >= POSTI: st["senza_posto"] += 1; continue
            if not (O[t, j] > 0 and RO[t, j] > 0): st["senza_apertura"] += 1; continue
            n = math.floor(peso * prec / RO[t, j])
            if n < 1: st["quota_intera"] += 1; continue
            val = n * RO[t, j]
            if lordo + 2 * val > 2 * prec: st["oltre_200"] += 1; continue
            scarto = 0.0002 if G["rango"][t - 1, j] <= 100 else 0.0005
            s = spese(val, RO[t, j], True, scarto) + spese(val, iwm["ro"][t], False, 0.0002)
            cassa += val - val - s; st["spese"] += s; lordo += 2 * val
            pos[cik] = dict(j=j, u=val / O[t, j], i=val / iwm["o"][t], t=t, n=n, v0=val, scarto=scarto); st["aperte"] += 1
        if conta:                                             # salti enormi nelle posizioni: controllo dei dati
            for cik, p in pos.items():
                j = p["j"]
                base = O[t, j] if p["t"] == t else C[t - 1, j]
                q = C[t, j] / base - 1
                if q > 1.0 or q < -0.7:
                    st["salti"].append((str(K[t].date()), G["cols"][j], round(float(q), 2), round(float(R[t, j] / (RO[t, j] if p["t"] == t else R[t - 1, j]) - 1), 2)))
        for cik in list(pos):
            p = pos[cik]
            if t == p["t"] + TENUTA: chiudi(cik, t, "scadenza")
            elif t == G["ultima"][p["j"]] and t < T_ - 1: st["uscite_prima"] += 1; chiudi(cik, t, "fine serie")
            elif t == T_ - 1: chiudi(cik, t, "fine periodo")
        vspy = uspy * spy["c"][t]
        lunghi = vspy + sum(p["i"] for p in pos.values()) * iwm["c"][t]
        corti = sum(p["u"] * C[t, p["j"]] for p in pos.values())
        tot = cassa + lunghi - corti
        req = 0.30 * lunghi
        for p in pos.values():
            val = p["u"] * C[t, p["j"]]; prezzo = R[t, p["j"]]; az = val / prezzo
            req += max(2.5 * az, val) if prezzo < 5 else max(5 * az, 0.30 * val)
        if tot < req and (pos or uspy):
            st["chiusure_forzate"] += 1
            for cik in list(pos): chiudi(cik, t, "margine")
            if uspy:
                s = spese(vspy, spy["rc"][t], True, 0.0002); cassa += vspy - s; st["spese"] += s; uspy = 0.0
            tot = cassa; lunghi = corti = 0.0
        if quota_spy and t > t0 and t in G["mese"]:
            voluto = quota_spy * tot; d = voluto - uspy * spy["c"][t]
            if abs(d) > 1e-9:
                s = spese(abs(d), spy["rc"][t], d < 0, 0.0002); cassa -= d + s; tot -= s; lunghi += d; uspy = voluto / spy["c"][t]; st["spese"] += s
        if t == T_ - 1 and uspy:
            val = uspy * spy["c"][t]; s = spese(val, spy["rc"][t], True, 0.0002); cassa += val - s; tot -= s; st["spese"] += s; uspy = 0.0
        eq[t] = tot; prec = tot
        assert tot > 0, (K[t], "conto sotto zero")
        st["corto"].append(corti / tot); st["n_pos"].append(len(pos)); st["espo_max"] = max(st["espo_max"], float((lunghi + corti) / tot))
    s = pd.Series(eq[t0:], index=K[t0:]); r = s / s.shift(1) - 1; r.iloc[0] = s.iloc[0] / CONTO - 1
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
    try:
        G = carica(); K = G["K"]; ev = eventi(G)
        serie, st = {}, {}
        for n, v in VERSIONI.items():
            serie[n], st[n] = simula(G, ev[ev.sola] if v["sola"] else ev, v, conta=True)
    except Exception as e:
        registra("tutte", "errore", errore=repr(e)[:300]); raise
    idx = serie["V1"].index; cont = contanti_giornalieri(idx)
    x = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]; spy = x.pct_change().reindex(idx)
    for n in VERSIONI: controlla_serie(serie[n])
    pd.DataFrame({**serie, "SPY": spy, "contanti": cont}).to_csv(QUI / "serie.csv", index_label="data")
    sh = [E.sharpe(serie[n] - cont) for n in VERSIONI]; shd = [E.sharpe(serie[n] - spy) for n in VERSIONI]
    base = cifre(spy)
    Q = dict(periodo=[str(idx[0].date()), str(idx[-1].date())], sedute=len(idx), spy=base, versioni={}, eventi=len(ev), eventi_soli=int(ev.sola.sum()))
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
        P = pd.DataFrame(pos, columns=["ingresso", "uscita", "serie", "cik", "quote", "venduto", "guadagno_corto", "guadagno_iwm", "motivo"])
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
            anni={int(y): dict(conto=float(composto[y]), oltre_composto=float(composto[y] - anni_cash[y]), oltre_somma=float(e["per_anno"][y]), spy=float(anni_spy[y])) for y in composto.index},
            anni_in_perdita_composto=[int(y) for y in composto.index if composto[y] - anni_cash[y] <= 0],
            operazioni=s["aperte"], conti={k: q for k, q in s.items() if k not in ("corto", "n_pos")}, corto_medio=float(np.mean(s["corto"])), posizioni_medie=float(np.mean(s["n_pos"])),
            spese_totali=s["spese"] + s["prestito"] + s["debito"], spese_anno_sul_capitale=float((s["spese"] + s["prestito"] + s["debito"]) / anni / CONTO),
            venduto_su_voluto=float((P.venduto / (VERSIONI[n]["peso"] * CONTO)).mean()), salti=salti)
        for nome, kw in (("prestito_zero", dict(prestito=0.0)), ("debito_compensato", dict(compensa=True))):
            y, _ = simula(G, ev[ev.sola] if v["sola"] else ev, v, **kw); Q["versioni"][n][nome] = cifre(y)
            registra(n + " " + nome, "finita (solo informazione)", annuo=round(Q["versioni"][n][nome]["annuo"], 5), discesa=round(Q["versioni"][n][nome]["discesa"], 5))
        z = Q["versioni"][n]
        registra(n, "finita", operazioni=z["operazioni"], annuo=round(a["annuo"], 5), discesa=round(a["discesa"], 5), sharpe=round(a["sharpe"], 3), spese=round(z["spese_totali"], 2),
                 annuo_spy=round(base["annuo"], 5), discesa_spy=round(base["discesa"], 5), criterio=z["criterio"], p_sopra_spy=round(z["p_sopra_spy"], 4),
                 p_differenza=round(z["p_differenza"], 4), t=round(z["t"], 2), giudizio=z["giudizio"])
    # segnale rimescolato, solo V1
    registra("V1 rimescolata", "avviata", giri=GIRI)
    d = G["depositi"]; sett = G["settore"]; vasche, scelte = {}, []
    for t, cik in zip(ev.t, ev.cik):
        if t not in vasche:
            recenti = set(d.cik[(d.t <= t) & (d.t > t - 252)])
            m = {}
            for c, j in sorted(serie_di(G, t).items()):
                if c not in recenti and c in sett: m.setdefault(sett[c], []).append((c, j))
            vasche[t] = m
        scelte.append(vasche[t].get(sett.get(cik, ""), []))
    rng = np.random.default_rng(SEME); righe = []
    for i in range(GIRI):
        usate, finti = {}, []
        for t, vasca in zip(ev.t, scelte):
            libere = [q for q in vasca if q[0] not in usate.setdefault(t, set())]
            if not libere: continue
            c, j = libere[rng.integers(len(libere))]; usate[t].add(c); finti.append((t, c, j))
        r, _ = simula(G, pd.DataFrame(finti, columns=["t", "cik", "j"]), VERSIONI["V1"])
        a = cifre(r); righe.append(dict(giro=i, eventi=len(finti), annuo=a["annuo"], discesa=a["discesa"], passa=criterio(a, base)))
    S = pd.DataFrame(righe); S.to_csv(QUI / "rimescolato.csv", index=False)
    v1 = Q["versioni"]["V1"]["cifre"]["annuo"]
    Q["rimescolato"] = dict(giri=GIRI, passa=int(S.passa.sum()), eventi_medi=float(S.eventi.mean()), annuo_mediano=float(S.annuo.median()), annuo_05=float(S.annuo.quantile(.05)),
                            annuo_95=float(S.annuo.quantile(.95)), sotto_v1=int((S.annuo < v1).sum()), discesa_mediana=float(S.discesa.median()))
    registra("V1 rimescolata", "finita", **{k: round(q, 5) for k, q in Q["rimescolato"].items()})
    (QUI / "risultati.json").write_text(json.dumps(Q, indent=1, default=float))
    print("periodo", Q["periodo"], "SPY %.4f %.3f %.2f" % (base["annuo"], base["discesa"], base["sharpe"]))
    for n, z in Q["versioni"].items():
        a = z["cifre"]
        print(n, "op %d annuo %.4f dd %.3f sh %.2f crit %s pS %.3f pD %.3f t %.2f pE %.3f spese %.0f" % (z["operazioni"], a["annuo"], a["discesa"], a["sharpe"], z["criterio"], z["p_sopra_spy"], z["p_differenza"], z["t"], z["p_esame"], z["spese_totali"]))
        print("  ", z["giudizio"], "| composto", z["anni_in_perdita_composto"], "| neff", z["giorni_efficaci"], "salti", len(z["salti"]))
    print("rimescolato", Q["rimescolato"])


if __name__ == "__main__":
    main()
