"""Prova 370: le monete col volume che si sveglia, contro il Bitcoin (regole: TRECENTOSETTANTESIMA.md). Solo 2021-2024 (e 2018-2020 a pronti)."""
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori, prove, vault

QUI = Path("/home/user/agentic_trading_system/research")
OUT = QUI / "programma7" / "risultati_trecentosettantesima"
ID, SEME, ESTRAZIONI = "trecentosettantesima", 370, 200
VERSIONI = ("A", "B", "C")


def g(data):
    return (pd.Timestamp(data) - pd.Timestamp(0)).days


DAL, AL = g("2021-01-01"), g("2024-12-31")
PRIMO_L, ULTIMO_L = g("2021-01-04"), g("2024-12-30")      # il 30 dicembre si chiude soltanto
FILTRI = json.loads((QUI / "src" / "minimi_binance.json").read_text())["filtri"]


class Mercato:
    def __init__(self, pan):
        self.t0 = int(pan["t0"])
        self.sim = list(pan["simboli"])
        self.O, self.H, self.L, self.C, self.V = (np.asarray(pan[k], float) for k in ("open", "high", "low", "close", "quote_volume"))
        self.T, self.S = self.C.shape
        self.vivo = np.isfinite(self.C) & np.isfinite(self.O) & (self.V > 0)
        self.btc = self.sim.index("BTCUSDT")
        self.ultimo = np.array([np.flatnonzero(self.vivo[:, j])[-1] if self.vivo[:, j].any() else -1 for j in range(self.S)])
        nomi = [s.split("_prima_del_")[0] for s in self.sim]
        self.passo = np.array([FILTRI.get(n, {}).get("passo", 0.0) for n in nomi])
        self.minimo = np.array([FILTRI.get(n, {}).get("valore_minimo", 5.0) for n in nomi])
        self.passo[self.btc], self.minimo[self.btc] = 0.001, 50.0
        self.F = np.zeros((self.T, self.S))                # USDT di funding per unità comprata, giorno per giorno
        self.P = self.O.copy()                             # prezzo a cui si esegue
        self.stima = np.zeros((self.T, self.S), bool)
        self.spesa = np.where(np.isin(nomi, ["BTCUSDT", "ETHUSDT", "SOLUSDT"]), 0.0006, 0.0007)


def segnale(m, lun):
    """Le liste del lunedì ``lun`` (giorno dall'epoca): usa solo righe prima di lun."""
    i = lun - m.t0
    if i < 70:
        return None
    ok = m.vivo[i - 70:i].all(0)
    idx = np.flatnonzero(ok)
    med = np.round(np.median(m.V[i - 37:i - 7][:, idx], 0), 12)
    uni = [j for _, _, j in sorted((-v, m.sim[j], j) for v, j in zip(med, idx))][:100]
    somme = np.array([np.round(m.V[i - 7 * (k + 1):i - 7 * k][:, uni].sum(0), 6) for k in range(10)])
    rapporto = somme[0] / somme[1:].mean(0)
    record = [(j, r, s) for j, r, s, b in zip(uni, rapporto, somme[0], somme[0] > somme[1:].max(0)) if b and j != m.btc]
    rend = m.C[i - 1, uni] / m.C[i - 8, uni] - 1
    alti = {j for _, _, j in sorted((-np.round(r, 12), m.sim[j], j) for r, j in zip(rend, uni))[:len(uni) // 5]}

    def scegli(c):
        c = [j for j, _, _ in sorted(c, key=lambda x: (-np.round(x[1], 12), -x[2], m.sim[x[0]]))][:20]
        return c if len(c) >= 5 else []

    return {"A": scegli(record), "C": scegli([x for x in record if x[0] not in alti]),
            "ammesse": [j for j in uni if j != m.btc], "ammesse_C": [j for j in uni if j != m.btc and j not in alti],
            "contati": len(record), "contati_C": len([x for x in record if x[0] not in alti]), "uni": len(uni)}


def pesi_da_liste(m, liste, versione, lunedi):
    """{lunedì: vettore dei pesi voluti}. ``liste``: {lunedì: monete scelte}."""
    out = {}
    for k, lun in enumerate(lunedi):
        w = np.zeros(m.S)
        gruppi = [lunedi[x] for x in range(max(0, k - 3), k + 1)] if versione == "B" else [lun]
        for x in gruppi:
            c = liste[x]
            if c:
                w[c] += min(0.5 / len(c), 0.10) * (0.25 if versione == "B" else 1.0)
        out[lun] = w
    return out


def conto(m, pesi, dal, al, operazioni=False):
    b, S = m.btc, m.S
    q, mark, pend = np.zeros(S), np.zeros(S), np.zeros(S, bool)
    E, righe, ops, aperte = 1000.0, [], [], {}
    cont = dict(sotto_minimo=0, senza_scambi=0, copertura_sotto_passo=0, sparite=0, funding_stimato=0, scambiato=0.0, aperture_saltate=0)
    for d in range(dal, al + 1):
        i = d - m.t0
        E0, vivo = E, m.vivo[i]
        pnl, costo, fond = np.zeros(S), np.zeros(S), np.zeros(S)
        P = np.where(vivo, m.P[i], mark)
        pnl += q * (P - mark)
        mark = P.copy()
        E += pnl.sum()
        valore_prima = np.abs(q * mark)
        uscita = {}

        def ordine(j, tgt, tipo):
            nonlocal E
            delta = tgt - q[j]
            if abs(delta) < 1e-9:
                return
            if tgt != 0 and abs(delta) * P[j] < m.minimo[j]:
                cont["sotto_minimo"] += 1
                cont["aperture_saltate"] += bool(q[j] == 0)
                return
            c = abs(delta) * P[j] * m.spesa[j]
            costo[j] += c
            cont["scambiato"] += abs(delta) * P[j]
            E -= c
            if tgt == 0:
                uscita[j] = tipo
            q[j] = tgt

        def copri():
            lunghi = q * mark
            lunghi[b] = 0
            v, p = lunghi.sum(), P[b]
            ordine(b, -np.floor(v / p / 0.001 + 1e-9) * 0.001, "copertura")

        if d in pesi:
            w, Eop = pesi[d], E
            pend[:] = False
            voluto = (w * Eop).sum()
            if 0 < voluto < 0.001 * P[b]:
                cont["copertura_sotto_passo"] += 1
                w = np.where(q > 0, w, 0.0)
            for j in np.flatnonzero((w > 0) | (q > 0)):
                if j == b:
                    continue
                if not vivo[j]:
                    if w[j] == 0:
                        pend[j] = True
                    elif q[j] == 0:
                        cont["senza_scambi"] += 1
                    continue
                tgt = w[j] * Eop / P[j]
                if m.passo[j] > 0:
                    tgt = np.floor(tgt / m.passo[j] + 1e-9) * m.passo[j]
                ordine(j, tgt, "lunedi")
            copri()
        elif pend.any() and (pend & vivo).any():
            for j in np.flatnonzero(pend & vivo):
                ordine(j, 0.0, "dopo fermo")
                pend[j] = False
            copri()
        valore_dopo = np.abs(q * mark)
        scoperto = float((q * mark).sum() / E)                 # comprate meno Bitcoin venduto, dopo gli ordini
        base_btc = np.maximum(valore_prima, valore_dopo)
        E_aperto = E
        peggio_p = np.where(vivo, np.where(q >= 0, m.L[i], m.H[i]), mark)
        chiu = np.where(vivo, m.C[i], mark)
        giorno_f = q * np.where(vivo, m.F[i], 0.0)
        for j in np.flatnonzero((q != 0) & m.stima[i]):
            if j != b:
                giorno_f[j] = abs(q[j]) * mark[j] * 0.0015
                cont["funding_stimato"] += 1
        fond += giorno_f
        peggio = E_aperto + (q * (peggio_p - mark)).sum() - giorno_f.sum()
        p2 = q * (chiu - mark)
        pnl += p2
        E += p2.sum() - giorno_f.sum()
        mark = np.where(vivo, chiu, mark)
        for j in np.flatnonzero(q != 0):
            if j == b:
                continue
            if (d == al) or (m.ultimo[j] == i and i < m.T - 1 and d < al):
                P = mark
                cont["sparite"] += d != al
                ordine(j, 0.0, "finale" if d == al else "sparita")
        if q[b] != 0 and not (np.delete(q, b) != 0).any():
            P = mark
            ordine(b, 0.0, "copertura")
        assert E > 0, f"conto a zero il giorno {d}"
        L = np.arange(S) != b
        righe.append((d, E / E0 - 1, pnl.sum() / E0, costo.sum() / E0, fond.sum() / E0, (pnl[L].sum() - costo[L].sum() - fond[L].sum()) / E0,
                      (pnl[b] - costo[b] - fond[b]) / E0, E, peggio, int((q[L] != 0).sum()), float(np.max(valore_dopo[L], initial=0) / E0), scoperto if d in pesi else np.nan))
        if operazioni:
            netto = pnl - costo - fond
            tot_b = netto[b]
            base_btc[b] = 0
            if base_btc.sum() > 0:
                netto = netto + tot_b * base_btc / base_btc.sum()
            netto[b] = 0
            toccate = set(np.flatnonzero((base_btc > 0) | (q != 0))) - {b}
            for j in toccate:
                if j not in aperte:
                    aperte[j] = [d, 0.0, max(valore_dopo[j], 1e-9)]
                aperte[j][1] += netto[j]
                if q[j] == 0:
                    d0, n, v = aperte.pop(j)
                    ops.append((d, m.sim[j], d0, d - d0, n, n / v, uscita.get(j, "lunedi")))
    col = "giorno netto lordo spese funding comprate copertura conto peggio posizioni peso_max scoperto".split()
    return pd.DataFrame(righe, columns=col), ops, cont


def settimane(gi, dal_l, al_l):
    s = gi.set_index("giorno")["netto"]
    idx = np.arange(dal_l, al_l, 7)
    return pd.Series([np.prod(1 + s.loc[x:x + 6].to_numpy()) - 1 for x in idx], index=idx)


def discesa(r):
    c = np.concatenate([[1.0], np.cumprod(1 + np.asarray(r))])
    return float((c / np.maximum.accumulate(c) - 1).min())


def misure(gi, sett):
    r, conto_ = gi["netto"].to_numpy(), gi["conto"].to_numpy()
    picco = np.maximum.accumulate(np.concatenate([[1000.0], conto_]))[:-1]
    migliori = np.argsort(-r)[:5]
    senza = r.copy()
    senza[migliori] = 0
    return {"composto": float(np.prod(1 + r) - 1), "somma": float(r.sum()), "discesa": discesa(r), "discesa_prezzi_peggiori": float((gi["peggio"] / picco - 1).min()),
            "sharpe_giorni": float(r.mean() / r.std(ddof=1) * np.sqrt(365)), "sharpe_settimane": float(sett.mean() / sett.std(ddof=1) * np.sqrt(52)),
            "lordo": float(gi.lordo.sum()), "spese": float(gi.spese.sum()), "funding": float(gi.funding.sum()), "comprate": float(gi.comprate.sum()),
            "copertura": float(gi.copertura.sum()), "senza_5_giorni": float(np.prod(1 + senza) - 1), "giorni": int(len(r)),
            "senza_settimana_migliore": float(np.prod(1 + np.delete(sett.to_numpy(), sett.to_numpy().argmax())) - 1)}


def per_anno(gi, ops):
    anno = pd.to_datetime(gi.giorno * 86400, unit="s").dt.year
    out = {}
    for a, x in gi.groupby(anno):
        o = [k for k in ops if pd.Timestamp(k[0] * 86400, unit="s").year == a]
        n = np.array([k[4] for k in o])
        e = sum(1 for k in ops if pd.Timestamp(k[2] * 86400, unit="s").year == a)
        tipi = pd.Series([k[6] for k in o]).value_counts().to_dict() if o else {}
        out[int(a)] = {"netto": float(np.prod(1 + x.netto) - 1), "somma": float(x.netto.sum()), "lordo": float(x.lordo.sum()), "spese": float(x.spese.sum()),
                       "funding": float(x.funding.sum()), "comprate": float(x.comprate.sum()), "copertura": float(x.copertura.sum()), "discesa": discesa(x.netto),
                       "entrate": e, "operazioni": len(o), "durata_giorni": float(np.mean([k[3] for k in o])) if o else 0.0,
                       "vinte": float((n > 0).mean()) if o else 0.0, "vincita_media_usdt": float(n[n > 0].mean()) if (n > 0).any() else 0.0,
                       "perdita_media_usdt": float(n[n <= 0].mean()) if (n <= 0).any() else 0.0, "peggiore_usdt": float(n.min()) if o else 0.0,
                       "peggiore_sul_valore": float(min(k[5] for k in o)) if o else 0.0, "uscite": tipi, "posizioni_medie": float(x.posizioni.mean()),
                       "peso_max_moneta": float(x.peso_max.max())}
    return out


def prepara():
    m = Mercato(lettori.giornaliere())
    assert m.t0 + m.T - 1 <= AL
    lunedi = list(range(PRIMO_L, ULTIMO_L + 1, 7))
    segni = {x: segnale(m, x) for x in lunedi[:-1]}
    usate = sorted({m.btc} | {j for s in segni.values() for j in s["ammesse"]})
    P1 = m.O.copy()
    mancano = []
    for j in usate:
        try:
            o = lettori.ore(m.sim[j])
            f = lettori.funding(m.sim[j])
        except lettori.DatoMancante:
            mancano.append(m.sim[j])
            continue
        aperture = o["open"]
        minuti = (f["ts"].to_numpy() // 1 + 30_000) // 60_000
        prezzo = aperture.reindex(minuti // 60).to_numpy()
        righe = (minuti - 1) // 1440 - m.t0
        dentro = (righe >= 0) & (righe < m.T)
        ultima = pd.Series(m.C[:, j]).where(m.vivo[:, j]).ffill().to_numpy()
        prezzo = np.where(np.isfinite(prezzo), prezzo, ultima[np.clip(righe, 0, m.T - 1)])
        np.add.at(m.F[:, j], righe[dentro], np.nan_to_num(f["tasso"].to_numpy()[dentro] * prezzo[dentro]))
        una = aperture.reindex((np.arange(m.T) + m.t0) * 24 + 1).to_numpy()
        P1[:, j] = np.where(np.isfinite(una), una, m.O[:, j])
    pan = lettori.giornaliere()
    m.stima = np.asarray(pan["funding_stimato"], bool) & m.vivo
    return m, lunedi, segni, P1, mancano


M = LUN = SEGNI = None


def a_caso(args):
    versione, n = args
    rng = np.random.default_rng([SEME, "ABC".index(versione), n])
    chiave, amm = ("C", "ammesse_C") if versione == "C" else ("A", "ammesse")
    liste = {x: (list(rng.choice(SEGNI[x][amm], len(SEGNI[x][chiave]), replace=False)) if SEGNI[x][chiave] else []) for x in LUN[:-1]}
    liste[LUN[-1]] = []
    w = pesi_da_liste(M, liste, versione, LUN)
    if versione == "B":
        w[LUN[-1]] = np.zeros(M.S)
    gi, _, _ = conto(M, w, DAL, AL)
    s = settimane(gi, PRIMO_L, ULTIMO_L)
    return float(np.prod(1 + gi.netto) - 1), float(s.mean() / s.std(ddof=1) * np.sqrt(52))


def main():
    global M, LUN, SEGNI
    M, LUN, SEGNI, P1, mancano = prepara()
    m = M
    anni = lambda x: pd.Timestamp(x * 86400, unit="s").year
    casi = {v: {a: {"settimane_5": sum(1 for x, s in SEGNI.items() if anni(x) == a and s["contati" + k] >= 5),
                    "monete_settimana_tutte": sum(s["contati" + k] for x, s in SEGNI.items() if anni(x) == a),
                    "monete_settimana_nelle_5": sum(s["contati" + k] for x, s in SEGNI.items() if anni(x) == a and s["contati" + k] >= 5),
                    "scelte": sum(len(s[v]) for x, s in SEGNI.items() if anni(x) == a)} for a in range(2021, 2025)} for v, k in (("A", ""), ("C", "_C"))}
    # sguardo nel futuro: il segnale rifatto con il pannello tagliato alla domenica deve essere identico
    diversi = 0
    pieno = lettori.giornaliere()
    for x in LUN[:-1]:
        taglio = {k: (v[:x - m.t0] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in pieno.items()}
        s = segnale(Mercato(taglio), x)
        diversi += any(s[k] != SEGNI[x][k] for k in ("A", "C", "ammesse"))
    risultati, serie, pesi = {"casi": casi, "monete_senza_file": mancano, "lunedi_diversi_col_taglio": diversi}, {}, {}
    for v in VERSIONI:
        liste = {x: SEGNI[x]["C" if v == "C" else "A"] for x in LUN[:-1]}
        liste[LUN[-1]] = []
        pesi[v] = pesi_da_liste(m, liste, v, LUN)
        pesi[v][LUN[-1]] = np.zeros(m.S)
        gi, ops, cont = conto(m, pesi[v], DAL, AL, operazioni=True)
        sett = settimane(gi, PRIMO_L, ULTIMO_L)
        vault.controlla_serie(sett, "settimane")
        serie[f"{ID}_{v}"] = sett
        pd.DataFrame({"settimana": sett.index, "netto": sett.values}).to_csv(OUT / f"settimane_{v}.csv", index=False)
        gi.to_csv(OUT / f"giorni_{v}.csv", index=False)
        pd.DataFrame(ops, columns="giorno moneta entrata durata netto_usdt sul_valore uscita".split()).to_csv(OUT / f"operazioni_{v}.csv", index=False)
        tot = misure(gi, sett)
        cont["scoperto_medio_lunedi"] = float(gi.scoperto.mean())
        cont["scoperto_massimo_lunedi"] = float(gi.scoperto.abs().max())
        cont["costo_medio"] = float((gi.spese * np.concatenate([[1000], gi.conto[:-1]])).sum() / cont["scambiato"])
        fuori = gi[(gi.giorno < PRIMO_L) | (gi.giorno >= ULTIMO_L)]
        risultati[v] = {"totale": tot, "per_anno": per_anno(gi, ops), "contatori": {k: float(x) for k, x in cont.items()}, "operazioni": len(ops),
                        "giorni_fuori_esame": float(np.prod(1 + fuori.netto) - 1),
                        "gruppi_o_settimane_piene": sum(1 for x in LUN[:-1] if liste[x])}
    voto = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    for v in VERSIONI:
        r = risultati[v]
        r["esame"] = voto[f"{ID}_{v}"]["in_vigore"]
        e, t = r["esame"], r["totale"]
        prove.registra(ID, f"versione_{v}", {"versione": v, "tenuta_settimane": 4 if v == "B" else 1, "toglie_quinto_alto": v == "C", "massimo": 20, "minimo": 5},
                       "settimanale", r["operazioni"], {"composto": round(t["composto"], 4), "sharpe_sett": round(t["sharpe_settimane"], 3), "discesa": round(t["discesa"], 4),
                       "t": round(e["t"], 3), "probabilita": round(e["probabilita"], 3)}, str(e["esito"]), "2021-2024", seme=SEME)
    # entrata e uscita alle 01:00
    O = m.P
    m.P = P1
    for v in VERSIONI:
        gi, _, _ = conto(m, pesi[v], DAL, AL)
        risultati[v]["alle_01"] = misure(gi, settimane(gi, PRIMO_L, ULTIMO_L))
    m.P = O
    with Pool(3) as p:
        for v in VERSIONI:
            x = np.array(p.map(a_caso, [(v, n) for n in range(ESTRAZIONI)]))
            t = risultati[v]["totale"]
            risultati[v]["a_caso"] = {"mediana_composto": float(np.median(x[:, 0])), "p95_composto": float(np.quantile(x[:, 0], 0.95)),
                                      "quota_sotto_composto": float((x[:, 0] < t["composto"]).mean()), "mediana_sharpe": float(np.median(x[:, 1])),
                                      "quota_sotto_sharpe": float((x[:, 1] < t["sharpe_settimane"]).mean())}
    (OUT / "risultati.json").write_text(json.dumps(risultati, indent=1, default=float))
    for v in VERSIONI:
        r = risultati[v]
        e, t = r["esame"], r["totale"]
        print(v, f"comp {t['composto']:.3f} somma {t['somma']:.3f} t {e['t']:.2f} prob {e['probabilita']:.3f} {e['esito']} disc {t['discesa']:.3f}/{t['discesa_prezzi_peggiori']:.3f}")
        print(v, "anni esame", {a: round(x, 3) for a, x in e["per_anno"].items()}, "veri", {a: round(x["netto"], 3) for a, x in r["per_anno"].items()})
    print("casi A", {a: (c["settimane_5"], c["monete_settimana_tutte"], c["monete_settimana_nelle_5"]) for a, c in casi["A"].items()})
    print("diversi col taglio", diversi, "senza file", mancano[:5])


if __name__ == "__main__":
    main()
