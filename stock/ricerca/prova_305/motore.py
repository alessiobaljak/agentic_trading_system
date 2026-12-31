"""Prova 305: conto, tre versioni, SPY, esame, segnale rimescolato, registro. Uso (dopo controllo ed eventi):  python3 -m stock.ricerca.prova_305.motore
Ogni versione calcolata va in varianti.csv (solo in aggiunta), anche se poi qualcosa si ferma. Spese e interessi come in AMBIGUITA.md."""
import csv, json, math, subprocess, sys, traceback
from datetime import datetime, timezone
import numpy as np, pandas as pd
from stock.ricerca.prova_305 import comune as K, eventi as EV
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001 import esame as ES
from stock.ricerca.giudizio import giudizio

CONTO, QUOTA, POSTI = 10_000.0, 0.10, 10
SEC, FINRA, FINRA_MAX, ASTA, ASTA_AZIONE = 20.60e-6, 0.000166, 8.30, 0.0005, 0.0043
VERSIONI, SCARTO, GIRI, SEME = ("V1", "V2", "V3"), 0.003, 100, 305


def tasse(q, prezzo):
    return q * prezzo * SEC + min(q * FINRA, FINRA_MAX)


def uscita(r, versione, q, scarto):
    """(ricavo netto, spese, prezzo lordo, motivo del ripiego) di q azioni. In asta: 0,05% più 0,0043 $ per azione; in seduta: lo scarto."""
    rip = None
    if versione == "V2":
        px, asta = (r.p_v2, False) if r.p_v2 == r.p_v2 else (r.p_ultimo, False)
        rip = None if r.p_v2 == r.p_v2 else "V2 senza barra: ultimo prezzo"
    elif versione == "V1":
        px, asta = (r.asta_chiusura, True) if r.asta_chiusura == r.asta_chiusura else (r.p_ultimo, False)
        rip = None if asta else "senza asta di chiusura"
    else:
        if r.apertura_dopo == r.apertura_dopo:
            px, asta = r.apertura_dopo * r.fattore, True
        else:
            px, asta, rip = r.p_ultimo, False, "senza asta d'apertura: ultimo prezzo noto"
    lordo = q * px
    costo = lordo * (ASTA if asta else scarto) + (q * ASTA_AZIONE if asta else 0.0) + tasse(q, px)
    return lordo - costo, costo, px, rip


def conto(E, versione, scarto, sedute, tasso):
    """E: eventi con g, sym, t_entrata, p_entrata, dollari_barra, p_v2, t_v2, p_ultimo, asta_chiusura, apertura_dopo, fattore, chiusura_giorno."""
    per = {g: x.sort_values(["t_entrata", "sym"]) for g, x in E.groupby("g")}
    cassa, valore, notte, serie, conta, ops = CONTO, CONTO, [], [], dict(eventi=len(E), entrate=0, piene=0, ridotte_volume=0, ridotte_contanti=0, sopra_1000=0, non_intere=0, ripieghi={}, spese=0.0), []
    for g in sedute:
        valore_prima, di_notte = valore, sum(x[1] for x in notte)
        for r, _, q in notte:                                        # V3: si esce all'apertura, prima delle entrate del giorno
            netto, costo, px, rip = uscita(r, versione, q, scarto)
            cassa += netto; conta["spese"] += costo; ops.append((r.g, r.sym, q, r.p_entrata, px, netto))
            if rip: conta["ripieghi"][rip] = conta["ripieghi"].get(rip, 0) + 1
        notte, aperte, impegnato = [], [], 0.0
        for r in per.get(g, pd.DataFrame()).itertuples():
            for a in [a for a in aperte if a[0] <= r.t_entrata]:     # V2: i posti si liberano in giornata
                netto, costo, px, rip = uscita(a[1], versione, a[2], scarto); cassa += netto; conta["spese"] += costo; aperte.remove(a)
                ops.append((a[1].g, a[1].sym, a[2], a[1].p_entrata, px, netto))
                if rip: conta["ripieghi"][rip] = conta["ripieghi"].get(rip, 0) + 1
            if len(aperte) >= POSTI:
                conta["piene"] += 1; continue
            voluto = QUOTA * valore_prima
            tetto, disponibile = 0.01 * r.dollari_barra * 10, cassa / (1 + scarto)
            importo = min(voluto, tetto, disponibile)
            if importo <= 0: continue
            conta["ridotte_volume"] += tetto < min(voluto, disponibile); conta["ridotte_contanti"] += disponibile < min(voluto, tetto)
            q = importo / r.p_entrata
            cassa -= importo * (1 + scarto); conta["spese"] += importo * scarto; impegnato += importo; conta["entrate"] += 1
            conta["sopra_1000"] += r.p_entrata > 1000; conta["non_intere"] += importo < r.p_entrata
            if versione == "V1": fine = pd.Timestamp.max
            elif versione == "V2": fine = r.t_v2 if r.t_v2 == r.t_v2 else pd.Timestamp.max
            else: fine = pd.Timestamp.max
            aperte.append((fine, r, q))
        if versione == "V3":
            notte = [(r, q * r.chiusura_giorno, q) for _, r, q in aperte]
        else:
            for _, r, q in aperte:
                netto, costo, px, rip = uscita(r, versione, q, scarto); cassa += netto; conta["spese"] += costo
                ops.append((r.g, r.sym, q, r.p_entrata, px, netto))
                if rip: conta["ripieghi"][rip] = conta["ripieghi"].get(rip, 0) + 1
        cassa += max(0.0, valore_prima - impegnato - di_notte) * float(tasso.get(g, 0.0))
        valore = cassa + sum(x[1] for x in notte)
        serie.append(valore / valore_prima - 1)
    return pd.Series(serie, index=sedute), {k: (int(v) if isinstance(v, (np.integer, int)) else v) for k, v in conta.items()}, ops


def discesa(x):
    e = np.cumprod(1 + x.to_numpy()); return float((e / np.maximum(np.maximum.accumulate(e), 1.0) - 1).min())


def riassunto(x, spy):
    tot, ts = float((1 + x).prod() - 1), float((1 + spy).prod() - 1)
    d = dict(totale=tot, spy_totale=ts, annuo=(1 + tot) ** (252 / len(x)) - 1, spy_annuo=(1 + ts) ** (252 / len(x)) - 1, discesa=discesa(x), spy_discesa=discesa(spy),
             sharpe=ES.sharpe(x), spy_sharpe=ES.sharpe(spy), per_anno={int(a): [float((1 + v).prod() - 1), float((1 + spy[v.index]).prod() - 1)] for a, v in x.groupby(x.index.year)})
    d["criterio"] = bool(d["totale"] > d["spy_totale"] and d["discesa"] >= d["spy_discesa"])
    return d


def giorni_veri(e, n):
    """t e probabilità con i giorni efficaci mai sopra i giorni veri."""
    m, k = e["misure"], min(e["in_vigore"]["giorni_efficaci"], n)
    args = (m["sharpe"], k, m["asimmetria"], m["curtosi"])
    return m["sharpe"] * math.sqrt(k / 252), ES.prob_non_fortuna(*args), args


def registra(versione, scarto, d, conta, nota):
    f = K.QUI / "varianti.csv"
    nuovo = not f.exists()
    commit = subprocess.run(["git", "-C", str(K.QUI), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow("quando versione scarto_per_lato seme commit operazioni annuo spy_annuo discesa spy_discesa sharpe spese nota".split())
        w.writerow([f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M}", versione, scarto, SEME, commit, conta.get("entrate"), *(round(d[k], 4) if k in d else "" for k in ("annuo", "spy_annuo", "discesa", "spy_discesa", "sharpe")),
                    round(conta.get("spese", 0), 2), nota])


def carica():
    """Eventi con asta di chiusura, apertura dopo, fattore della notte (dividendi e frazionamenti) e chiusura del giorno."""
    E = pd.read_parquet(K.C / "eventi.parquet")
    A = pd.concat([pd.read_parquet(f).assign(g=pd.Timestamp(f.stem)) for f in sorted((K.C / "aste").glob("*.parquet"))], ignore_index=True)
    A["evento"] = A.evento.astype(bool)
    A[["chiusura", "apertura_dopo"]] = A[["chiusura", "apertura_dopo"]].astype(float); A["giorno_dopo"] = pd.to_datetime(A.giorno_dopo)
    servono = set(E.col).union(*(set(pd.read_parquet(f, columns=["col"]).col) for f in sorted((K.C / "caso").glob("*.parquet"))))
    p = K.serie(set(E.g) | set(A.giorno_dopo.dropna()), lambda x: x.col.isin(servono))[["col", "data", "k", "c_r"]]
    E = E.merge(A[A.evento][["g", "sym", "chiusura", "apertura_dopo", "giorno_dopo"]].rename(columns={"chiusura": "asta_chiusura"}), on=["g", "sym"], how="left")
    E = E.merge(p.rename(columns={"data": "g", "k": "k0", "c_r": "chiusura_giorno"}), on=["col", "g"], how="left")
    E = E.merge(p[["col", "data", "k"]].rename(columns={"data": "giorno_dopo", "k": "k1"}), on=["col", "giorno_dopo"], how="left")
    E["fattore"] = (E.k1 / E.k0).fillna(1.0)
    return E, A, p


def rimescolati(E, A, p):
    """Per ogni evento la lista dei titoli a caso possibili (stessa seduta, stesso minuto d'entrata o entro 15 minuti)."""
    P = []
    k = p.set_index(["col", "data"])
    for g, x in E.groupby("g"):
        b = pd.read_parquet(K.C / "caso" / f"{g:%Y-%m-%d}.parquet")
        per = {s: y.sort_values("t") for s, y in b.groupby("sym")}
        a = A[(~A.evento) & (A.g == g)].set_index("sym")
        for r in x.sort_values(["t_entrata", "sym"]).itertuples():
            L = []
            for s in sorted(per):
                y = per[s]; dopo = y[(y.t >= r.t_entrata) & (y.t < r.t_entrata + pd.Timedelta(minutes=15))]
                if dopo.empty or (y.col.iloc[0], g) not in k.index: continue
                e = dopo.iloc[0]; col = y.col.iloc[0]
                ch, ap, gd = (a.at[s, "chiusura"], a.at[s, "apertura_dopo"], a.at[s, "giorno_dopo"]) if s in a.index else (np.nan, np.nan, pd.NaT)
                L.append(dict(g=g, sym=s, t_entrata=e.t, p_entrata=float(e.c), dollari_barra=float(e.v) * float(e.vw), t_v2=pd.NaT, p_v2=np.nan, p_ultimo=float(y.c.iloc[-1]),
                              asta_chiusura=ch, apertura_dopo=ap, fattore=1.0, chiusura_giorno=float(k.at[(col, g), "c_r"])))
            if L: P.append(L)
    return P


def main():
    f = K.QUI / "controllo.json"
    if not (f.exists() and json.loads(f.read_text())["passa"]):
        raise SystemExit("il controllo dei dati non è passato (o non è finito): nessun rendimento")
    EV.verifica()
    if not json.loads((K.QUI / "conta_eventi.json").read_text())["misurabile"]:
        raise SystemExit("meno di 300 eventi, o meno di 15 in un anno: la prova è non misurabile")
    sedute, spy = K.sedute(), K.spy()
    controlla_serie(spy)
    tasso = contanti_giornalieri(sedute)
    E, A, p = carica()
    R, X, out = {}, {}, {"scelta_pause": K.scelta(), "eventi": len(E)}
    for v in VERSIONI:
        for sc in (SCARTO, 0.001, 0.01):
            try:
                x, conta, ops = conto(E, v, sc, sedute, tasso)
                d = riassunto(x, spy); registra(v, sc, d, conta, "criterio " + ("sì" if d["criterio"] else "no") + ("" if sc == SCARTO else " (solo informazione)"))
            except Exception:
                registra(v, sc, {}, {}, "errore: " + traceback.format_exc().strip().splitlines()[-1]); raise
            R[f"{v}_{sc}"] = dict(d, conta=conta)
            if sc == SCARTO:
                X[v] = x
                pd.DataFrame(ops, columns="g sym quote entrata uscita netto".split()).to_csv(K.C / f"operazioni_{v}.csv", index=False)
    Sh = [ES.sharpe(X[v] - tasso) for v in VERSIONI]
    Sd = [ES.sharpe(X[v] - spy) for v in VERSIONI]
    for v in VERSIONI:
        e = ES.esame(X[v], confronto=spy, contanti=tasso, sharpe_versioni=Sh, n_versioni=3)
        diff = ES.esame(X[v] - spy, sharpe_versioni=Sd, n_versioni=3)
        g = giudizio(e)
        t_v, p_v, args = giorni_veri(e, len(sedute))
        t_d, _, a_d = giorni_veri(diff, len(sedute))
        dentro = [s for s in Sh if abs(s * math.sqrt(len(sedute) / 252)) <= 3]
        from stock.ricerca.prova_018 import conto as C
        out[v] = dict(p_batte=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=diff["esame"]["sconto"]["probabilita"], t=e["in_vigore"]["t_robusto"],
                      p_esame=e["esame"]["sconto"]["probabilita"], anni_in_perdita=g["anni_in_perdita"], esame=g["scritta"], oltre_contanti_per_anno=e["per_anno_composto"],
                      giorni_veri=dict(t=t_v, p_batte=ES.prob_non_fortuna(*args, soglia_annua=e["confronto_spy"]["misure"]["sharpe"]),
                                       p_esame=C.sharpe_corretto(args[0], args[1], args[2], args[3], dentro if len(dentro) >= 2 else Sh, 3),
                                       p_differenza=C.sharpe_corretto(a_d[0], a_d[1], a_d[2], a_d[3], [s for s in Sd if abs(s * math.sqrt(len(sedute) / 252)) <= 3] if sum(abs(s * math.sqrt(len(sedute) / 252)) <= 3 for s in Sd) >= 2 else Sd, 3)))
    # segnale rimescolato: stesso giorno e minuto, titolo a caso
    P = rimescolati(E, A, p)
    rng, passati, totali = np.random.default_rng(SEME), 0, []
    for _ in range(GIRI):
        Y = pd.DataFrame([L[rng.integers(len(L))] for L in P])
        x, _, _ = conto(Y, "V1", SCARTO, sedute, tasso)
        d = riassunto(x, spy); passati += d["criterio"]; totali.append(d["totale"])
    out["rimescolato"] = dict(giri=GIRI, criterio_passato=int(passati), eventi_con_un_titolo=len(P), totale_mediano=float(np.median(totali)), totale_massimo=float(max(totali)))
    registra("V1 rimescolata (100 giri)", SCARTO, {}, {}, f"criterio passato {passati} su {GIRI}")
    v1, m = R[f"V1_{SCARTO}"], out["V1"]
    out["lettura"] = {"1_batte_spy": v1["criterio"], "2_probabilita": bool(m["p_batte"] >= 0.8 and m["p_differenza"] >= 0.8), "3_rimescolato": bool(passati <= 5), "4_esame": m["esame"]}
    persi = [int(a) for a in out["V1"]["anni_in_perdita"] if 2020 <= int(a) <= 2024]
    out["primo_passo"] = dict(anni_2020_2024_in_perdita_V1=persi, bocciata=bool(persi), oltre_contanti_composto_V1={int(a): v for a, v in out["V1"]["oltre_contanti_per_anno"].items()})
    print("primo passo", out["primo_passo"])
    out["risultati"] = R
    (K.QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out["lettura"], ensure_ascii=False), out["rimescolato"]["criterio_passato"])
    for v in VERSIONI:
        d = R[f"{v}_{SCARTO}"]
        print(v, d["conta"]["entrate"], " ".join(f"{k}={d[k]:.3f}" for k in ("annuo", "spy_annuo", "discesa", "spy_discesa", "sharpe")), " ".join(f"{k}={out[v][k]:.2f}" for k in ("p_batte", "p_differenza", "p_esame", "t")), out[v]["anni_in_perdita"])


if __name__ == "__main__":
    main()
