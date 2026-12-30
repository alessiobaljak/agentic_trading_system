"""Prova 220: le tre versioni scritte, l'esame e la lettura. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_220.prova"""
import contextlib, hashlib, io, json
from datetime import datetime, timezone
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.legame import legame
from stock.ricerca.prova_001.esame import esame, sharpe
from stock.ricerca.prova_220 import conto as C
from stock.ricerca.prova_220.eventi import D, QUI, calendario, seduta_di_entrata, societa, MIN_PREZZO, MIN_SCAMBI, SEDUTE
from stock.ricerca.rettifiche import ELENCO, correggi

SEME, GIRI = 220, 100
VERSIONI = {"V1": dict(tutti=False, H=10), "V2": dict(tutti=False, H=20), "V3": dict(tutti=True, H=10)}


def carica(chiavi):
    spy = calendario(); cal = spy.index
    B = pd.read_parquet(D / "barre.parquet"); B = {k: g.set_index("data") for k, g in B.groupby("chiave")}
    B["SPY@"] = spy.rename(columns={"Close_raw": "raw", "Volume_raw": "vraw"})
    A = pd.read_parquet(D / "aste.parquet"); A = {k: g.set_index("data").ch for k, g in A.groupby("chiave")}
    sbagliate = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo); S, info = {}, {"giorni_asta_lontana": 0, "serie_corrette": [], "mediane": {}}
    for ch in ["SPY@"] + sorted(chiavi):
        x = B[ch].reindex(cal); barra = x.raw.notna().to_numpy(); s = ch.split("@")[0]
        O, Cc = x[["Open"]].rename(columns={"Open": s}), x[["Close"]].rename(columns={"Close": s})
        if s in sbagliate:
            prima = Cc.copy()
            with contextlib.redirect_stdout(io.StringIO()): Cc, O = correggi(Cc, O)
            if not Cc.equals(prima): info["serie_corrette"].append(ch)
        v = Cc[s].ffill(); raw = x.raw.ffill(); a = A.get(ch, pd.Series(dtype=float)).reindex(cal); k = a / x.raw
        lontana = k.notna() & ((k - 1).abs() > 0.15); info["giorni_asta_lontana"] += int(lontana.sum()); k = k.where(~lontana)
        S[ch] = C.Serie(v.to_numpy(float), (Cc[s] * k).to_numpy(float), raw.to_numpy(float), barra)
        info["mediane"][ch] = ((x.raw * x.vraw).rolling(SEDUTE, min_periods=SEDUTE).median().shift(1).to_numpy(), x.raw.shift(1).to_numpy())
        if ch != "SPY@": info.setdefault("scarti", []).append(k.dropna().sub(1).abs().to_numpy())
    return cal, S.pop("SPY@"), S, info


def lista(e, tutti):
    x = e if tutti else e[e.riacquisto == 0]
    return [dict(e=int(r.e), k=r.chiave, cik=int(r.cik), ordine=(r.accettato, r.acc), acc=r.acc) for r in x.itertuples()]


def evento_meno_spy(eventi, S, spy, n):
    out = {}
    for H in (5, 10, 20):
        v = [C.prezzo(S[z["k"]], min(z["e"] + H, S[z["k"]].ultima)) / C.prezzo(S[z["k"]], z["e"]) - C.prezzo(spy, min(z["e"] + H, S[z["k"]].ultima)) / C.prezzo(spy, z["e"]) for z in eventi if z["e"] + H < n]
        out[H] = (float(np.mean(v)), float(np.median(v)), len(v))
    return out


def beta(oper, S, spy):
    m = np.diff(spy.v) / spy.v[:-1]; R = {}; out = []
    for o in oper:
        s = S[o["k"]]
        if o["k"] not in R: R[o["k"]] = np.where(s.barra[1:] & s.barra[:-1], np.diff(s.v) / s.v[:-1], np.nan)
        a = max(0, o["e"] - 251); y, x = R[o["k"]][a:o["e"] - 1], m[a:o["e"] - 1]; ok = np.isfinite(y)
        if ok.sum() >= 60: out.append(np.cov(y[ok], x[ok])[0, 1] / np.var(x[ok], ddof=1))
    return float(np.mean(out)), len(out)


def giorni_liberi(z, cal, mediane, S, lontani):
    """Sedute dello stesso anno, lontane almeno 20 dagli eventi della società, con gli stessi filtri di prezzo e volume."""
    anno = cal[z["e"]].year; med, prima = mediane[z["k"]]; ok = (cal.year == anno) & S[z["k"]].barra & (np.nan_to_num(med) >= MIN_SCAMBI) & (np.nan_to_num(prima) >= MIN_PREZZO)
    i = np.arange(len(cal))
    for j in lontani: ok &= np.abs(i - j) >= 20
    return np.flatnonzero(ok)


def main():
    e = pd.read_csv(QUI / "eventi.csv", keep_default_na=False); e = e[e.stato == "ok"].copy()
    cal, spy, S, info = carica(set(e.chiave)); vault.controlla_serie(cal, prova=220)
    m = C.solo_spy(spy); cont = contanti_giornalieri(cal); M = pd.Series(m, index=cal)
    scarti = np.concatenate(info["scarti"])
    print(f"sedute {len(cal)} | eventi {len(e)} | asta mancante/lontana: {info['giorni_asta_lontana']} lontane oltre 15%; scarto asta-barra mediano {np.median(scarti):.4%}, oltre 0,5%: {(scarti > .005).mean():.2%}; serie con correggi: {len(info['serie_corrette'])}")
    R, X, Q, O = {}, {}, {}, {}
    for v, p in VERSIONI.items():
        r, q, o = C.simula(lista(e, p["tutti"]), S, spy, p["H"]); X[v], Q[v], O[v] = pd.Series(r, index=cal), q, o
    sh = [sharpe(X[v] - cont) for v in VERSIONI]; diff_sh = [sharpe(X[v] - M) for v in VERSIONI]
    fuori = ~cal.year.isin([2020, 2021])
    for v, p in VERSIONI.items():
        x = X[v]; es = esame(x, confronto=M, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        d = esame(x - M, sharpe_versioni=diff_sh, n_versioni=3)
        g = giudizio(es); r = x.to_numpy()
        extra = C.simula(lista(e, p["tutti"]), S, spy, p["H"], extra=0.0005)[0]
        ev = lista(e, p["tutti"])
        anni = {int(a): (C.totale(r[cal.year == a]), C.totale(m[cal.year == a]), float((x - cont)[cal.year == a].mean() * 252), sum(cal[o["e"]].year == a for o in O[v]), sum(cal[z["e"]].year == a for z in ev)) for a in sorted(set(cal.year))}
        R[v] = dict(totale=C.totale(r), annuo=(1 + C.totale(r)) ** (252 / len(r)) - 1, discesa=C.discesa(r), sharpe=sharpe(x - cont), eventi_universo=len(ev), presi=len(O[v]),
                    spy_totale=C.totale(m), spy_annuo=(1 + C.totale(m)) ** (252 / len(m)) - 1, spy_discesa=C.discesa(m), spy_sharpe=sharpe(M - cont), criterio=bool(C.criterio(r, m)),
                    p_sharpe=es["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=d["esame"]["sconto"]["probabilita"], p_esame=es["esame"]["sconto"]["probabilita"], p_senza_sconto=es["in_vigore"]["probabilita"],
                    t=es["in_vigore"]["t_robusto"], anni_in_perdita=g["anni_in_perdita"], esame=g["scritta"], anni=anni, quota_media=float(Q[v].mean()), beta=beta(O[v], S, spy),
                    evento_meno_spy=evento_meno_spy(ev, S, spy, len(cal)), evento_meno_spy_presi=evento_meno_spy(O[v], S, spy, len(cal)),
                    senza_2020_21=dict(totale=C.totale(r[fuori]), spy=C.totale(m[fuori]), annuo=(1 + C.totale(r[fuori])) ** (252 / fuori.sum()) - 1, spy_annuo=(1 + C.totale(m[fuori])) ** (252 / fuori.sum()) - 1, discesa=C.discesa(r[fuori]), spy_discesa=C.discesa(m[fuori])),
                    costo_in_piu=dict(totale=C.totale(extra), discesa=C.discesa(extra), annuo=(1 + C.totale(extra)) ** (252 / len(extra)) - 1))
    # segnale rimescolato (V1)
    c = pd.read_csv(D / "classificati.csv", dtype={"ciks": str}, keep_default_na=False); c = c[c.esito == "valido"].merge(pd.read_csv(D / "ore.csv"), on="acc")
    c["accettato"] = pd.to_datetime(c.accettato, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None); c = c[c.accettato <= vault.FINE_SVILUPPO + pd.Timedelta(days=1)]
    date = {}
    for z in c.itertuples():
        for k in z.ciks.split(): date.setdefault(int(k), []).append(seduta_di_entrata(z.accettato, cal))
    v1 = lista(e, False); med = info["mediane"]; liberi = [giorni_liberi(z, cal, med, S, date.get(z["cik"], []) + [z["e"]]) for z in v1]
    rng = np.random.default_rng(SEME); giri = []
    for _ in range(GIRI):
        finti = [dict(z, e=int(rng.choice(g)), ordine=rng.random()) for z, g in zip(v1, liberi) if len(g)]
        r = C.simula(finti, S, spy, 10)[0]; giri.append((C.totale(r), C.discesa(r), bool(C.criterio(r, m))))
    mesc = dict(passano=sum(g[2] for g in giri), rendono_piu_di_spy=sum(g[0] > C.totale(m) for g in giri), mediana_totale=float(np.median([g[0] for g in giri])), massimo_totale=float(max(g[0] for g in giri)),
                sopra_V1=sum(g[0] >= R["V1"]["totale"] for g in giri), eventi_senza_giorni=sum(not len(g) for g in liberi))
    L = {"1 piu' dello SPY con discesa non peggiore": R["V1"]["criterio"], "2 probabilita' di battere lo SPY (due numeri >= 0,80)": R["V1"]["p_sharpe"] >= .8 and R["V1"]["p_differenza"] >= .8,
         "3 rimescolato al massimo 5 su 100": mesc["passano"] <= 5, "4 esame intero": R["V1"]["esame"] == "esame intero: passa"}
    ris = QUI / "risultati"; ris.mkdir(exist_ok=True)
    (ris / "misure.json").write_text(json.dumps(dict(versioni=R, rimescolato=mesc, lettura=L, serie_corrette=info["serie_corrette"]), indent=1, default=float))
    pd.DataFrame(X).assign(SPY=M, contanti=cont).to_csv(ris / "serie.csv", index_label="data")
    for v in VERSIONI:
        pd.DataFrame([dict(acc=o["acc"], chiave=o["k"], cik=o["cik"], entrata=cal[o["e"]].date(), uscita=cal[o["uscita"]].date() if o["uscita"] is not None else "") for o in O[v]]).to_csv(ris / f"operazioni_{v}.csv", index=False)
    codice = hashlib.sha256(b"".join((QUI / f).read_bytes() for f in ("classifica.py", "eventi.py", "aste220.py", "conto.py", "prova.py"))).hexdigest()[:12]
    righe = [dict(ora_utc=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), prova=220, variante=v, parametri=json.dumps(p), impronta=hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()[:12],
                  scala="giornaliera", codice=codice, seme=SEME, operazioni=R[v]["presi"], giorni=len(cal), annuo=round(R[v]["annuo"], 4), discesa=round(R[v]["discesa"], 4), sharpe_oltre_contanti=round(R[v]["sharpe"], 3),
                  spy_annuo=round(R[v]["spy_annuo"], 4), p_sharpe=round(R[v]["p_sharpe"], 3), p_differenza=round(R[v]["p_differenza"], 3), t=round(R[v]["t"], 2), esito=R[v]["esame"], nota="") for v, p in VERSIONI.items()]
    f = QUI / "varianti.csv"; pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    for v in VERSIONI:
        z = R[v]; print(f"{v} presi {z['presi']}/{z['eventi_universo']} | annuo {z['annuo']:.2%} vs SPY {z['spy_annuo']:.2%} | tot {z['totale']:.1%} vs {z['spy_totale']:.1%} | discesa {z['discesa']:.1%} vs {z['spy_discesa']:.1%} | Sh {z['sharpe']:.2f} vs {z['spy_sharpe']:.2f} | P {z['p_sharpe']:.2f}/{z['p_differenza']:.2f} P esame {z['p_esame']:.2f} t {z['t']:.2f} | {z['esame']}")
    print("rimescolato", mesc); print("lettura", L)


if __name__ == "__main__": main()
