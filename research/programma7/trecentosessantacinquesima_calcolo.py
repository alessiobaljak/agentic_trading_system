"""Prova 365: il conto delle tre versioni, l'esame e i controlli scritti prima. Solo 2021-2024.

    python3 -m research.programma7.trecentosessantacinquesima_calcolo
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.programma7 import trecentosessantacinquesima as t
from research.src import lettori as le
from research.src import vault
from research.src.prove import registra

USCITA = vault.RADICE / "research" / "programma7" / "risultati_trecentosessantacinquesima"
INIZIO, FINE, CHIUSURA = 18628, 20088, 20087        # 1 gennaio 2021, 31 dicembre 2024, ultima uscita il 30 dicembre
LUNEDI = list(range(t.PRIMO, CHIUSURA, 7))
VERSIONI = {"A": (7, 60), "B": (7, 60), "C": (28, 90)}
SEME, ESTRAZIONI = 365, 200


class Dati:
    def __init__(self):
        self.p, self.giorni = t.pannello()
        p = self.p
        self.t0 = int(self.giorni[0])
        self.nomi = p["simboli"]
        self.btc = self.nomi.index("BTCUSDT")
        self.O, self.H, self.L, self.C = (p[k] for k in ("open", "high", "low", "close"))
        self.vivo = np.isfinite(self.C) & (p["quote_volume"] > 0)
        T, N = self.C.shape
        self.ultimo = np.array([np.flatnonzero(self.vivo[:, j])[-1] if self.vivo[:, j].any() else -1 for j in range(N)])
        self.lc = pd.DataFrame(np.where(self.vivo, self.C, np.nan)).ffill().to_numpy()
        self.stimato = p["funding_stimato"] & self.vivo
        self.F = np.zeros((T, N))                  # funding in prezzo per unita, regolamento per regolamento
        self.ore, self.fatti, self.scarto_funding = {}, set(), 0
        self.filtri = json.loads((vault.RADICE / "research" / "src" / "minimi_binance.json").read_text())["filtri"]
        self.volbtc, self.abb = t.volumi(p, self.giorni)

    def prepara(self, j: int) -> None:
        if j in self.fatti:
            return
        self.fatti.add(j)
        nome = self.nomi[j]
        o = le.ore(nome)
        self.ore[j] = o["open"]
        try:
            f = le.funding(nome)
        except le.DatoMancante:
            return
        ts = f["ts"].to_numpy()
        g = (ts // 60_000 - 1) // 1440 - self.t0
        ora = np.rint(ts / 3_600_000).astype(int)
        prezzo = o["open"].reindex(ora).to_numpy()
        tassi = np.zeros(len(self.C))
        for k in range(len(f)):
            if 0 <= g[k] < len(self.C) and self.vivo[g[k], j]:
                px = prezzo[k] if np.isfinite(prezzo[k]) else self.lc[g[k], j]
                self.F[g[k], j] += f["tasso"].iat[k] * px
                tassi[g[k]] += f["tasso"].iat[k]
        self.scarto_funding += int((np.abs(tassi - self.p["funding"][:, j])[self.vivo[:, j]] > 1e-9).sum())

    def filtro(self, j: int) -> tuple:
        base = t.nome_base(self.nomi[j])
        f = self.filtri.get(base, {})
        minimo = 50.0 if base == "BTCUSDT" else float(f.get("valore_minimo", 5.0))
        return float(f.get("passo", 0.0)), minimo

    def scarto(self, j: int) -> float:
        return 0.0001 if self.nomi[j] in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002


def in_giu(q: float, passo: float) -> float:
    return np.sign(q) * np.floor(abs(q) / passo + 1e-9) * passo if passo else q


def scelte(d: Dati, versione: str) -> dict:
    """{lunedi: (segnali, comprate, vendute)}."""
    breve, prima = VERSIONI[versione]
    out = {}
    for m in LUNEDI:
        j = t.piccole(d.p, d.giorni, m)
        s = t.segnale(d.p, d.volbtc, d.giorni, m, j, breve, prima)
        f = m - d.t0
        vol = {x: round(float(np.median(d.p["quote_volume"][f - 30:f, x])), 12) for x in s}
        k = len(s) // 5 if len(s) >= 25 else 0
        k = k if k >= 5 else 0
        su = sorted(s, key=lambda x: (-s[x], -vol[x], d.nomi[x]))[:k]
        giu = sorted(s, key=lambda x: (s[x], -vol[x], d.nomi[x]))[:k]
        out[m] = (s, su, [] if versione == "B" else giu)
    return out


def simula(d: Dati, piani: dict, copertura: str | None = None, ritardo: bool = False, dettagli: bool = False) -> dict:
    """piani: {lunedi: (comprate, vendute)}. copertura: None, «segue» le comprate, «sola» (50% del conto venduto in Bitcoin)."""
    b = d.btc
    cash, q, op, attesa = 1000.0, {}, {}, set()
    vb_cash, vb_prima = 0.0, 0.0                    # cassa del Bitcoin, per spartirlo fra le operazioni
    chiuse, giorni, cont = [], [], dict(sotto_minimo=0, senza_scambi=0, stimati=0, sparite=0, rinviate=0, residuo_btc=0.0)
    prec, nozionale, spese_usdt, stato = 1000.0, 0.0, 0.0, []
    for g in range(INIZIO - d.t0, FINE - d.t0 + 1):
        giorno = g + d.t0
        spese_g = fund_g = 0.0
        prezzi = {}

        def px(j):
            if j not in prezzi:
                p0 = d.O[g, j] if d.vivo[g, j] else d.lc[g - 1, j]
                entra = esce = bool(d.vivo[g, j])
                if ritardo and entra:
                    o = d.ore[j]
                    ora = giorno * 24 + 1
                    entra = ora in o.index and np.isfinite(o.get(ora, np.nan))
                    dopo = o.loc[ora:giorno * 24 + 23].dropna()
                    p0 = dopo.iloc[0] if len(dopo) else d.C[g, j]
                prezzi[j] = (float(p0), entra, esce)
            return prezzi[j]

        def pesi():
            return {j: abs(q[j]) * d.lc[g, j] for j in q if j != b and q[j] > 0}

        def spartisci(prezzo_btc, riserva=None):
            nonlocal vb_prima
            if copertura != "segue":
                return
            val = vb_cash + q.get(b, 0.0) * prezzo_btc
            inc, vb_prima = val - vb_prima, val
            w = pesi() or riserva or {}
            tot = sum(w.values())
            for j, x in w.items():
                rec = op.get(j) or next((r for r in reversed(chiuse) if r["j"] == j), None)
                chiave = "cassa" if j in op else "pnl"
                rec[chiave] += inc * x / tot

        def chiudi_op(j, motivo):
            r = op.pop(j)
            r.update(pnl=r.pop("cassa"), uscita=giorno, motivo=motivo)
            chiuse.append(r)

        def scambia(j, nuovo, prezzo, motivo="ribilancio"):
            nonlocal cash, spese_g, nozionale, spese_usdt, vb_cash
            vecchio = q.get(j, 0.0)
            delta = nuovo - vecchio
            if abs(delta) < 1e-9:
                return
            costo = abs(delta) * prezzo * (0.0005 + d.scarto(j))
            flusso = -delta * prezzo - costo
            cash += flusso
            spese_g += costo
            spese_usdt += costo
            nozionale += abs(delta) * prezzo
            if abs(nuovo) < 1e-9:
                q.pop(j, None)
            else:
                q[j] = nuovo
            if j == b and copertura:
                vb_cash += flusso
                return
            if j not in op:
                op[j] = dict(j=j, moneta=d.nomi[j], lato=int(np.sign(nuovo)), entrata=giorno, cassa=0.0, base=abs(delta) * prezzo)
            op[j]["cassa"] += flusso
            if abs(nuovo) < 1e-9:
                chiudi_op(j, motivo)

        decide, fine = giorno in piani, giorno == CHIUSURA
        if decide or fine or attesa:
            if b in q:
                spartisci(px(b)[0])
            conto = cash + sum(v * px(j)[0] for j, v in q.items())
            if conto <= 0:
                raise RuntimeError(f"conto a zero il giorno {giorno}")
            if decide or fine:
                su, giu = ([], []) if fine else piani[giorno]
                voluto = {} if copertura == "sola" else {j: 0.5 / len(su) for j in su} | {j: -0.5 / len(giu) for j in giu}
                attesa = set()
            else:
                voluto = {}
            lavoro = sorted(set(q) | set(voluto), key=lambda j: (abs(voluto.get(j, 0.0)) * conto > abs(q.get(j, 0.0)) * px(j)[0], d.nomi[j])) if (decide or fine) else sorted(attesa)
            for j in lavoro:
                if j == b:
                    continue
                prezzo, entra, esce = px(j)
                peso, ora_q = voluto.get(j, 0.0), q.get(j, 0.0)
                passo, minimo = d.filtro(j)
                if peso == 0.0:
                    if esce:
                        scambia(j, 0.0, prezzo, "fine" if fine else "ribilancio")
                        attesa.discard(j)
                    elif ora_q:
                        attesa.add(j)
                        cont["rinviate"] += 1
                    continue
                gira = ora_q and np.sign(ora_q) != np.sign(peso)
                if gira and esce:
                    scambia(j, 0.0, prezzo, "cambio di lato")
                    ora_q = 0.0
                if gira and not esce:
                    attesa.add(j)
                    cont["rinviate"] += 1
                if not (entra if not ora_q else esce):
                    cont["senza_scambi"] += 1
                    continue
                nuovo = in_giu(peso * conto / prezzo, passo)
                if abs(nuovo - ora_q) < 1e-9:
                    continue
                if abs(nuovo - ora_q) * prezzo < minimo or nuovo == 0:
                    cont["sotto_minimo"] += 1
                    continue
                scambia(j, nuovo, prezzo)
            if copertura and (decide or fine):
                prezzo = px(b)[0]
                lunghe = sum(v * px(j)[0] for j, v in q.items() if j != b and v > 0)
                valore = 0.0 if fine else lunghe if copertura == "segue" else (0.5 * conto if su else 0.0)
                nuovo = -in_giu(valore / prezzo, 0.001)
                ora_q = q.get(b, 0.0)
                if abs(nuovo - ora_q) > 1e-9:
                    if nuovo != 0 and abs(nuovo - ora_q) * prezzo < 50:
                        cont["sotto_minimo"] += 1
                    else:
                        riserva = {r["j"]: abs(r["base"]) for r in chiuse if r["uscita"] == giorno and r["lato"] > 0}
                        scambia(b, nuovo, prezzo)
                        spartisci(prezzo, riserva)
                if valore:
                    cont["residuo_btc"] += (valore + q.get(b, 0.0) * prezzo) / conto
            if decide and not fine:
                val = {j: v * px(j)[0] / conto for j, v in q.items()}
                stato.append((giorno, sum(v > 0 for j, v in val.items() if j != b), sum(v < 0 for j, v in val.items() if j != b),
                              sum(v for v in val.values() if v > 0), -sum(v for v in val.values() if v < 0),
                              max((abs(v) for j, v in val.items() if j != b), default=0.0)))
        for j, v in list(q.items()):               # funding del giorno
            if d.vivo[g, j]:
                f = v * d.F[g, j]
                if d.stimato[g, j]:
                    f += abs(v) * d.C[g, j] * 0.0015
                    cont["stimati"] += 1
                cash -= f
                fund_g += f
                if j == b and copertura:
                    vb_cash -= f
                else:
                    op[j]["cassa"] -= f
        if b in q:
            spartisci(d.lc[g, b])
        for j in list(q):                          # moneta sparita: chiusa all'ultima chiusura con scambi
            if j != b and d.ultimo[j] == g and g < len(d.C) - 1:
                cont["sparite"] += 1
                attesa.discard(j)
                scambia(j, 0.0, float(d.C[g, j]), "sparita")
        conto = cash + sum(v * d.lc[g, j] for j, v in q.items())
        peggio = cash + sum(v * ((d.L[g, j] if v > 0 else d.H[g, j]) if d.vivo[g, j] else d.lc[g, j]) for j, v in q.items())
        giorni.append((giorno, conto / prec - 1, spese_g / prec, fund_g / prec, peggio, conto))
        prec = conto
    assert not q, "posizioni rimaste aperte"
    g = pd.DataFrame(giorni, columns=["giorno", "netto", "spese", "funding", "conto_peggiore", "conto"]).set_index("giorno")
    sett = pd.Series({m: float(np.prod(1 + g["netto"].loc[m:m + 6]) - 1) for m in range(t.PRIMO, CHIUSURA, 7)})
    out = dict(giorni=g, settimane=sett)
    if dettagli:
        out.update(operazioni=pd.DataFrame(chiuse).drop(columns="j"), conteggi=cont, spese_usdt=spese_usdt, nozionale=nozionale,
                   stato=pd.DataFrame(stato, columns=["giorno", "n_su", "n_giu", "lungo", "corto", "piu_grande"]))
    return out


def composto(x) -> float:
    return float(np.prod(1 + np.asarray(x)) - 1)


def discesa(conto: pd.Series, basso: pd.Series | None = None) -> float:
    cima = np.maximum.accumulate(np.r_[1000.0, conto.to_numpy()])[:-1]
    sotto = (conto if basso is None else basso).to_numpy()
    return float(min(0.0, (sotto / np.maximum(cima, 1e-9) - 1).min()))


def sharpe(x, n) -> float:
    x = np.asarray(x)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(n)) if x.std() > 0 else 0.0


def misure(r: dict) -> dict:
    g, s = r["giorni"], r["settimane"]
    return dict(netto_composto=composto(g["netto"]), netto_somma_settimane=float(s.sum()), sharpe_giorni=sharpe(g["netto"], 365),
                sharpe_settimane=sharpe(s, 52), discesa=discesa(g["conto"]), discesa_prezzi_peggiori=discesa(g["conto"], g["conto_peggiore"]),
                spese=float(g["spese"].sum()), funding=float(g["funding"].sum()))


def anni(g: pd.DataFrame) -> pd.Series:
    return pd.Series(pd.to_datetime(g.index, unit="D").year, index=g.index)


def per_anno(r: dict) -> pd.DataFrame:
    g, ops = r["giorni"], r.get("operazioni")
    righe = []
    for a, x in g.groupby(anni(g)):
        riga = dict(anno=a, composto=composto(x["netto"]), netto=x["netto"].sum(), lordo=(x["netto"] + x["spese"] + x["funding"]).sum(),
                    spese=x["spese"].sum(), funding=x["funding"].sum())
        if ops is not None:
            o = ops[pd.to_datetime(ops["uscita"], unit="D").dt.year == a]
            resa = o["pnl"] / o["base"]
            riga.update(operazioni=len(o), entrate=int((pd.to_datetime(ops["entrata"], unit="D").dt.year == a).sum()),
                        durata_giorni=(o["uscita"] - o["entrata"]).mean(), vinte=(o["pnl"] > 0).mean(),
                        vincita_media=resa[resa > 0].mean(), perdita_media=resa[resa <= 0].mean(), peggiore=resa.min())
        righe.append(riga)
    return pd.DataFrame(righe)


def controlli(d: Dati, v: str, sc: dict, base: dict) -> dict:
    cop = "segue" if v == "B" else None
    piani = {m: (x[1], x[2]) for m, x in sc.items()}
    out = {}
    lati = {"solo_comprate": simula(d, {m: (a, []) for m, (a, _) in piani.items()}),
            "solo_vendute": simula(d, piani, "sola") if v == "B" else simula(d, {m: ([], b) for m, (_, b) in piani.items()})}
    for k, r in lati.items():
        out[k] = misure(r) | {"per_anno_composto": {int(a): composto(x) for a, x in r["giorni"]["netto"].groupby(anni(r["giorni"]))}}
    x = base["giorni"]["netto"].copy()
    x.loc[x.nlargest(5).index] = 0.0
    out["senza_5_giorni"] = {"netto_composto": composto(x), "netto_somma_giorni": float(x.sum())}
    out["ritardo_un_ora"] = misure(simula(d, piani, cop, ritardo=True))
    rng = np.random.default_rng(SEME)
    caso = []
    for _ in range(ESTRAZIONI):
        finti = {}
        for m, (s, su, giu) in sc.items():
            nomi = sorted(s, key=lambda j: d.nomi[j])
            estratte = [nomi[i] for i in rng.permutation(len(nomi))[:len(su) + len(giu)]]
            finti[m] = (estratte[:len(su)], estratte[len(su):])
        r = simula(d, finti, cop)
        caso.append((composto(r["giorni"]["netto"]), sharpe(r["settimane"], 52), float(r["settimane"].sum())))
    c = np.array(caso)
    vero = (composto(base["giorni"]["netto"]), sharpe(base["settimane"], 52), float(base["settimane"].sum()))
    pd.DataFrame(c, columns=["composto", "sharpe_settimane", "somma"]).to_csv(USCITA / f"caso_{v}.csv", index=False)
    out["caso"] = {n: dict(vero=vero[i], mediana=float(np.median(c[:, i])), p95=float(np.quantile(c[:, i], 0.95)),
                           quota_sotto_il_vero=float((c[:, i] < vero[i]).mean())) for i, n in enumerate(("composto", "sharpe_settimane", "somma"))}
    return out


def main() -> None:
    d = Dati()
    sel = {v: scelte(d, v) for v in VERSIONI}
    for sc in sel.values():
        for s, _, _ in sc.values():
            for j in s:
                d.prepara(j)
    d.prepara(d.btc)
    # prova contro lo sguardo nel futuro: pannello tagliato alla domenica
    diversi = 0
    for m in LUNEDI[::8]:
        f = m - d.t0
        corto = {k: (v[:f] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in d.p.items()}
        vb, _ = t.volumi(corto, d.giorni[:f])
        for v, (breve, prima) in VERSIONI.items():
            s = t.segnale(corto, vb, d.giorni[:f], m, t.piccole(corto, d.giorni[:f], m), breve, prima)
            diversi += int(s != sel[v][m][0])
    ris, serie = {}, {}
    for v, (breve, prima) in VERSIONI.items():
        parametri = dict(versione=v, breve=breve, prima=prima, copertura_btc=v == "B", posti="31-100", quinto=True, lato=0.5)
        try:
            r = simula(d, {m: (x[1], x[2]) for m, x in sel[v].items()}, "segue" if v == "B" else None, dettagli=True)
        except Exception as e:
            registra("365", v, parametri, "settimana", 0, {}, "errore", repr(e)[:200], seme=SEME)
            raise
        vault.controlla_serie(r["settimane"], "settimane")
        vault.controlla_serie(r["giorni"]["netto"])
        r["settimane"].rename_axis("settimana").rename("netto").to_csv(USCITA / f"settimane_{v}.csv")
        r["giorni"].to_csv(USCITA / f"giorni_dettaglio_{v}.csv")
        r["operazioni"].set_index("uscita").to_csv(USCITA / f"operazioni_{v}.csv")
        r["stato"].to_csv(USCITA / f"stato_{v}.csv", index=False)
        ris[v], serie[v] = r, r["settimane"]
    voto = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    tutto = {"sguardo_nel_futuro_differenze": diversi, "giorni_funding_diversi_dal_pannello": d.scarto_funding}
    for v, r in ris.items():
        o, st = r["operazioni"], r["stato"]
        acc = st[st.n_su + st.n_giu > 0]
        m = misure(r)
        vt = voto[v]["in_vigore"]
        info = dict(misure=m, esame=vt, per_anno_esame=voto[v].get("per_anno"), operazioni=len(o), uscite=o["motivo"].value_counts().to_dict(),
                    costo_medio=r["spese_usdt"] / r["nozionale"], conteggi=r["conteggi"], conto_finale=float(r["giorni"]["conto"].iloc[-1]),
                    esposizione=dict(lungo=acc.lungo.mean(), corto=acc.corto.mean(), n_su=acc.n_su.mean(), n_giu=acc.n_giu.mean(), piu_grande=acc.piu_grande.max(),
                                     settimane_con_posizioni=len(acc), sbilancio_medio=(acc.lungo - acc.corto).abs().mean()),
                    vendite_oltre_100=int(((o.lato < 0) & (o.pnl / o.base < -1)).sum()),
                    peggiori_operazioni=o.assign(resa=o.pnl / o.base).nsmallest(5, "resa")[["moneta", "lato", "entrata", "uscita", "resa"]].to_dict("records"),
                    peggiori_settimane=r["settimane"].nsmallest(5).to_dict(),
                    senza_la_migliore_settimana=composto(r["settimane"].drop(r["settimane"].idxmax())),
                    prima_e_ultimi_giorni=dict(gennaio_1_3=composto(r["giorni"]["netto"].loc[INIZIO:INIZIO + 2]), dicembre_30_31=composto(r["giorni"]["netto"].loc[CHIUSURA:FINE])))
        per_anno(r).to_csv(USCITA / f"per_anno_{v}.csv", index=False)
        info["controlli"] = controlli(d, v, sel[v], r)
        tutto[v] = info
        (USCITA / "risultati.json").write_text(json.dumps(tutto, indent=1, default=float, ensure_ascii=False))
        breve, prima = VERSIONI[v]
        registra("365", v, dict(versione=v, breve=breve, prima=prima, copertura_btc=v == "B", posti="31-100", quinto=True, lato=0.5), "settimana", len(o),
                 {k: round(x, 4) for k, x in m.items()}, str(vt.get("esito", vt)) if isinstance(vt, dict) else str(vt), "", seme=SEME)
        print(v, {k: round(x, 3) for k, x in m.items()}, "op", len(o))
        print(" ", json.dumps(vt, default=float, ensure_ascii=False)[:400])
    print("futuro", diversi, "funding diversi", d.scarto_funding)


if __name__ == "__main__":
    main()
