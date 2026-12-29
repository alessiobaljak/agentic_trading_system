"""Prova 216: frazioni pagate in contanti a prezzo fisso. Regole in REGOLE.md, letture in AMBIGUITA.md.
Uso, dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_216.prova  (prima: casi, prezzi, universo)"""
from __future__ import annotations
import csv, hashlib, json, math
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from stock.ricerca import contanti, vault
from stock.ricerca.prova_001 import esame as es

QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p216"
RIS = QUI / "risultati"
SEME, GIRI = 216, 100
PER_AZIONE, SENZA_ASTA, TASSA_SEC, FINRA, FINRA_MAX = 0.0043, 0.001, 20.60e-6, 0.000166, 8.30
ATTESA = 10
# soglia che cambia dopo il segnale: (simbolo) -> (deposito del cambio, UTC; nuovo minimo)
CAMBIA = {"PKD": ("2019-10-21T12:32:00Z", 5)}


def spy():
    out = {}
    for a in ("raw", "all"):
        d = pd.read_csv(QUI.parent / "dati" / f"alpaca_SPY_1Day_2016-01-01_2024-12-31_{a}.csv.gz")
        out[a] = pd.Series(d.Close.to_numpy(float), index=pd.DatetimeIndex(pd.to_datetime(d.ora.str[:10])))
    vault.controlla_serie(out["all"], prova=216)
    return out["raw"], out["all"]


def spesa(n, prezzo, asta, vendita):
    c = PER_AZIONE * n if asta else SENZA_ASTA * n * prezzo
    if vendita: c += TASSA_SEC * n * prezzo + min(FINRA * n, FINRA_MAX)
    return c


def prima_seduta(cal, utc):
    """Prima seduta la cui chiusura (16:00 di New York) viene almeno un'ora dopo l'accettazione."""
    t = pd.Timestamp(utc).tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=1)
    return int(cal.searchsorted((t - pd.Timedelta(hours=16)).ceil("D")))


def dati():
    casi = pd.read_csv(QUI / "casi.csv"); casi = casi[casi.incluso == "si"].copy()
    B = pd.read_csv(D / "barre.csv.gz", parse_dates=["g"])
    aste = pd.read_csv(D / "aste.csv", parse_dates=["g"]); aste = set(zip(aste.sim, aste.g))
    div = pd.read_csv(D / "dividendi.csv", parse_dates=["ex"])
    return casi, B, aste, div


def operazioni(casi, B, cal, premio, cap, parker_def14a=False):
    ops = []
    for r in casi.itertuples():
        raw = B[(B.sim == r.simbolo) & (B.adj == "raw")].set_index("g").c
        acc, soglia = r.accettazione_utc, int(r.soglia)
        if parker_def14a and r.simbolo == "PKD":
            acc, soglia = "2019-11-25T21:30:00Z", 5
        E = int(cal.searchsorted(pd.Timestamp(r.efficacia)))
        for i in range(prima_seduta(cal, acc), E - 1):               # fino a 2 sedute prima dell'efficacia
            g = cal[i]
            if g not in raw.index: continue
            c = float(raw.loc[g])
            if r.prezzo / c - 1 < premio - 1e-12: continue
            q = min(soglia - 1, int(cap // c))
            if q < 1: continue
            taglio = None
            if r.simbolo in CAMBIA and not parker_def14a:
                quando, minimo = CAMBIA[r.simbolo]
                j = prima_seduta(cal, quando) + 1                    # chiusura della seduta dopo l'annuncio
                if i < j <= E - 1 and q > minimo - 1: taglio = (j, q - (minimo - 1))
            ops.append(dict(sim=r.simbolo, nome=r.nome, i=i, E=E, q=q, c=c, P=float(r.prezzo), premio=r.prezzo / c - 1, taglio=taglio, raw=raw))
            break
    return ops


def conto(ops, cal, sraw, sall, aste, div, C, spesa_evento=0.0):
    """Rendimento giornaliero del conto fisso C: guadagno in dollari / C, il resto in SPY."""
    n = len(cal); rs = (sall / sall.shift(1) - 1).to_numpy()
    impegnato = np.zeros(n); pnl = np.zeros(n); righe = []
    for o in ops:
        i, E, q, sim = o["i"], o["E"], o["q"], o["sim"]
        prezzo = o["raw"].reindex(cal).ffill().to_numpy()
        fine = min(E + ATTESA, n - 1)
        val = np.zeros(n); costi = np.zeros(n); extra = np.zeros(n); flusso = np.zeros(n)
        def spy_costo(k, v, vendita): return spesa(v / sraw.iloc[k], sraw.iloc[k], True, vendita)
        def stk(k, q_, vendita): return spesa(q_, prezzo[k], (sim, cal[k]) in aste, vendita)
        costi[i] += stk(i, q, False) + spy_costo(i, q * o["c"], True)
        qk = q; venduto = 0.0
        for k in range(i, fine):
            if o["taglio"] and k == o["taglio"][0]:
                m = o["taglio"][1]; incasso = m * prezzo[k]
                costi[k] += stk(k, m, True) + spy_costo(k, incasso, False)
                flusso[k] += incasso; venduto += incasso; qk -= m
            if k < E:
                val[k] = qk * prezzo[k]
            else:
                val[k] = qk * o["P"]
        if E < n:
            costi[E] += spesa_evento
        for x in div[div.sim == sim].itertuples():
            k = int(cal.searchsorted(x.ex))
            if i < k <= min(E, n - 1):
                qd = q - (o["taglio"][1] if o["taglio"] and k > o["taglio"][0] else 0)
                extra[k] += qd * x.importo
        if E + ATTESA <= n - 1:
            costi[fine] += spy_costo(fine, qk * o["P"], False)
            val[fine] = 0.0; flusso[fine] += qk * o["P"]
        # guadagno del giorno: variazione di valore + soldi usciti dalla posizione - soldi entrati
        entrata = np.zeros(n); entrata[i] = q * o["c"]
        dv = val - np.concatenate([[0.0], val[:-1]]) + flusso - entrata
        p = dv + extra - costi
        pnl += p; impegnato += val
        finale = qk * o["P"] + venduto
        spy_g = q * o["c"] * (sall.iloc[fine] / sall.iloc[i] - 1)
        netto = finale - q * o["c"] + extra.sum() - costi.sum()
        righe.append(dict(simbolo=sim, entrata=str(cal[i].date()), chiusura=o["c"], azioni=q, speso=round(q * o["c"], 2), premio=round(o["premio"], 4),
                          efficacia=str(cal[min(E, n - 1)].date()), sedute=fine - i, incassato=round(finale, 2), dividendi=round(float(extra.sum()), 2),
                          spese=round(float(costi.sum()), 2), guadagno=round(float(netto), 2), spy_stessi_giorni=round(float(spy_g), 2),
                          oltre_spy=round(float(netto - spy_g), 2)))
    prima = np.concatenate([[0.0], impegnato[:-1]])
    r = (pnl + (C - prima) * np.nan_to_num(rs)) / C
    return pd.Series(r[1:], index=cal[1:]), pd.DataFrame(righe)


def punto1(x, s):
    def m(v):
        eq = np.cumprod(1 + v); eq = np.concatenate([[1.0], eq])
        return float(eq[-1] - 1), float((eq / np.maximum.accumulate(eq) - 1).min())
    r, d = m(x.to_numpy()); rs, ds = m(s.to_numpy())
    return dict(rendimento=r, discesa=d, rendimento_spy=rs, discesa_spy=ds, passa=bool(r > rs and -d <= -ds + 1e-12))


def rimescolato(ops, B, cal, sraw, sall, aste, C, s):
    """Ogni evento su un titolo a caso di pari fascia di prezzo e scambio; stessi giorni e somma, uscita al mercato."""
    pool = []
    for o in ops:
        U = pd.read_parquet(D / f"universo_{o['sim']}.parquet")
        raw = U.pivot(index="g", columns="sim", values="c"); adj = U.pivot(index="g", columns="sim", values="ca"); vol = U.pivot(index="g", columns="sim", values="v")
        giorni = cal[(cal >= raw.index.min()) & (cal <= raw.index.max())]
        raw, adj, vol = raw.reindex(giorni), adj.reindex(giorni), vol.reindex(giorni)
        d, prima = cal[o["i"]], cal[o["i"] - 1]
        dol = (raw * vol).loc[:prima].tail(20)
        medio = dol.mean().where(dol.count() >= 15)
        mio = B[(B.sim == o["sim"]) & (B.adj == "raw")].set_index("g").loc[:prima].tail(20)
        mio_p, mio_d = float(mio.c.iloc[-1]), float((mio.c * mio.v).mean())
        ok = raw.loc[prima].between(0.5 * mio_p, 2 * mio_p) & medio.between(0.5 * mio_d, 2 * mio_d) & raw.loc[d].notna()
        nomi = sorted(x for x in ok[ok].index if x != o["sim"] and x != "SPY")
        a = adj[nomi].reindex(cal).ffill(); c = raw[nomi].loc[d]
        pool.append((o, nomi, a, c, mio_p, mio_d))
    rng = np.random.default_rng(SEME); n = len(cal); rs = np.nan_to_num((sall / sall.shift(1) - 1).to_numpy())
    esiti = []
    for giro in range(GIRI):
        impegnato = np.zeros(n); pnl = np.zeros(n)
        for o, nomi, a, c, _, _ in pool:
            sim = nomi[rng.integers(len(nomi))]
            i, E, fine = o["i"], o["E"], min(o["E"] + ATTESA, n - 1)
            c0 = float(c[sim]); somma = o["q"] * o["c"]; q = somma / c0
            via = a[sim].to_numpy(); val = np.zeros(n); costi = np.zeros(n); flusso = np.zeros(n)
            resta = 1.0; cassa = 0.0
            def mercato(k): return somma * via[k] / via[i]
            def spy_c(k, v, vend): return spesa(v / sraw.iloc[k], sraw.iloc[k], True, vend)
            costi[i] += spesa(q, c0, True, False) + spy_c(i, somma, True)
            for k in range(i, fine):
                if o["taglio"] and k == o["taglio"][0]:
                    f = o["taglio"][1] / o["q"]; inc = f * mercato(k); flusso[k] += inc; resta -= f
                    costi[k] += spesa(f * q, inc / (f * q), True, True) + spy_c(k, inc, False)
                if k < E: val[k] = resta * mercato(k)
                elif k == E:
                    cassa = resta * mercato(E); val[k] = cassa
                    costi[k] += spesa(resta * q, cassa / (resta * q), True, True)
                else: val[k] = cassa
            val[fine] = 0.0; flusso[fine] += cassa; costi[fine] += spy_c(fine, cassa, False)
            ent = np.zeros(n); ent[i] = somma
            pnl += val - np.concatenate([[0.0], val[:-1]]) + flusso - ent - costi; impegnato += val
        r = (pnl + (C - np.concatenate([[0.0], impegnato[:-1]])) * rs) / C
        esiti.append(punto1(pd.Series(r[1:], index=cal[1:]), s))
    fasce = [dict(simbolo=o["sim"], prezzo_prima=p, scambio_medio=round(d), titoli_nella_fascia=len(nomi)) for o, nomi, _, _, p, d in pool]
    return esiti, fasce


def registra(nome, parametri, x, ops_n, m, esito, note):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    p = json.dumps(parametri, sort_keys=True)
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow("ora_utc,prova,variante,parametri,impronta,scala,commit,seme,operazioni,giorni,rendimento,rendimento_spy,discesa,discesa_spy,sharpe_oltre_contanti,esito,note".split(","))
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 216, nome, p, hashlib.sha256(p.encode()).hexdigest()[:12], "giornaliera", "non letto", SEME, ops_n, len(x),
                    round(m["rendimento"], 6), round(m["rendimento_spy"], 6), round(m["discesa"], 6), round(m["discesa_spy"], 6), m.get("sharpe"), esito, note])


def main():
    RIS.mkdir(exist_ok=True)
    casi, B, aste, div = dati()
    sraw, sall = spy(); cal = sall.index
    s = (sall / sall.shift(1) - 1).iloc[1:]
    cont = contanti.contanti_giornalieri(cal[1:])
    versioni = {"V1": (0.03, 10_000, 0.0, False), "V2": (0.08, 10_000, 0.0, False), "V1_spesa_38": (0.03, 10_000, 38.0, False),
                "V1_conto_100mila": (0.03, 100_000, 0.0, False), "V1_parker_solo_DEF14A": (0.03, 10_000, 0.0, True)}
    R = {}
    for nome, (prem, C, sp, pk) in versioni.items():
        ops = operazioni(casi, B, cal, prem, 0.10 * C, pk)
        x, tab = conto(ops, cal, sraw, sall, aste, div, C, sp)
        vault.controlla_serie(x, prova=216)
        tab.to_csv(RIS / f"casi_{nome}.csv", index=False)
        R[nome] = dict(x=x, ops=ops, tab=tab, C=C, m=punto1(x, s), prem=prem, sp=sp)
        R[nome]["m"]["sharpe"] = round(es.sharpe(x - cont), 4)
    sh = [es.sharpe(R[v]["x"] - cont) for v in ("V1", "V2")]
    sh_d = [es.sharpe(R[v]["x"] - s) for v in ("V1", "V2")]
    out = {}
    for nome, v in R.items():
        e = es.esame(v["x"], confronto=s, contanti=cont, sharpe_versioni=sh, n_versioni=2)
        d = es.esame(v["x"] - s, sharpe_versioni=sh_d, n_versioni=2)
        out[nome] = dict(punto1=v["m"], casi=len(v["ops"]), prob_sharpe_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                         prob_differenza_scontata=d["esame"]["sconto"]["probabilita"], prob_differenza_senza_sconto=d["esame"]["sconto"]["probabilita_senza"],
                         differenza=dict(sharpe=d["misure"]["sharpe"], annuo_somma=d["misure"]["annuo_somma"], t_robusto=d["in_vigore"]["t_robusto"], per_anno=d["per_anno"]),
                         esame=e, casi_per_anno=v["tab"].entrata.str[:4].value_counts().sort_index().to_dict() if len(v["tab"]) else {},
                         guadagno_totale=float(v["tab"].guadagno.sum()), oltre_spy_totale=float(v["tab"].oltre_spy.sum()))
    esiti, fasce = rimescolato(R["V1"]["ops"], B, cal, sraw, sall, aste, 10_000, s)
    pd.DataFrame(esiti).to_csv(RIS / "rimescolato.csv", index=False)
    passati = sum(z["passa"] for z in esiti)
    rr = np.array([z["rendimento"] for z in esiti])
    out["rimescolato"] = dict(giri=GIRI, punto1_passa=int(passati), rendimento_mediano=float(np.median(rr)), rendimento_massimo=float(rr.max()),
                              rendimento_sopra_V1=int((rr >= R["V1"]["m"]["rendimento"]).sum()), fasce=fasce)
    v1 = out["V1"]
    cond = dict(punto1=v1["punto1"]["passa"], prob_a=v1["prob_sharpe_sopra_spy"] >= 0.80, prob_b=v1["prob_differenza_scontata"] >= 0.80, rimescolato=passati <= 5)
    out["lettura"] = dict(condizioni=cond, passa=all(cond.values()), meno_di_10_casi=v1["casi"] < 10)
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    pd.DataFrame({k: v["x"] for k, v in R.items()} | {"SPY": s}).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    for nome, v in R.items():
        ufficiale = nome in ("V1", "V2")
        esito = ("passa la lettura" if out["lettura"]["passa"] else "non passa") if nome == "V1" else ("accanto" if nome == "V2" else "informazione")
        registra(nome, dict(premio=v["prem"], conto=v["C"], spesa_evento=v["sp"]), v["x"], len(v["ops"]), v["m"], esito, "versione delle regole" if ufficiale else "solo informazione")
    registra("V1_rimescolato_100", dict(premio=0.03, conto=10_000, giri=GIRI), R["V1"]["x"], len(R["V1"]["ops"]), R["V1"]["m"], f"punto 1 passa in {passati} giri su {GIRI}", "controllo della lettura")
    for nome in R:
        o = out[nome]; m = o["punto1"]
        print(f"{nome:22s} casi {o['casi']} rend {m['rendimento']:.4f} spy {m['rendimento_spy']:.4f} disc {m['discesa']:.4f}/{m['discesa_spy']:.4f} pA {o['prob_sharpe_sopra_spy']:.3f} pB {o['prob_differenza_scontata']:.3f} $ {o['guadagno_totale']:.0f} oltre SPY {o['oltre_spy_totale']:.0f}")
    print("rimescolato", {k: v for k, v in out["rimescolato"].items() if k != "fasce"})
    print("fasce", [(f["simbolo"], f["titoli_nella_fascia"]) for f in fasce])
    print("lettura", out["lettura"])


if __name__ == "__main__":
    main()
