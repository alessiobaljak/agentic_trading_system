"""Prova 351: differenza annua dei contratti a tre mesi come segnale di troppa leva (regole: TRECENTOCINQUANTUNESIMA.md).
Lancio: python3 -m research.programma7.trecentocinquantunesima   (le date sono parametri di `esegui`; per il periodo chiuso: lettori.apri prima)."""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori, prove, vault

ID, SEME = "trecentocinquantunesima", 351
QUI = Path(__file__).parent
USCITA = QUI / "risultati_trecentocinquantunesima"
H, D = 3_600_000, 86_400_000
MONETE = {"BTCUSDT": "BTCUSD", "ETHUSDT": "ETHUSD"}
FILTRI = json.loads((QUI.parent / "src" / "minimi_binance.json").read_text())["filtri"]
VERSIONI = ["A", "B", "C"]
COMMISSIONE, SCARTO = 0.0005, 0.0001


def gg(testo):
    return int(pd.Timestamp(testo).value // 10**6 // D)


def data(g):
    return f"{pd.Timestamp(int(g) * D, unit='ms'):%Y-%m-%d}"


def lunedi(g):
    return (g + 3) % 7 == 0


@lru_cache(maxsize=None)
def contratti(radice):
    out = []
    for n in lettori.contratti_trimestrali("cm"):
        if n.startswith(radice + "_"):
            c = lettori.trimestrali(n, "1h", mercato="cm")
            scad = int(pd.Timestamp("20" + n[-6:] + " 08:00").value // 10**6)
            out.append((scad, n, dict(zip(c.ts.tolist(), zip(c.close.tolist(), c.volume.tolist())))))
    return sorted(out, key=lambda x: x[0])


@lru_cache(maxsize=None)
def perpetuo(s):
    return lettori.ore(s)


def differenza(s, d0, d1, taglio_ms=None):
    """Differenza annua per ogni giorno d0..d1 (NaN = giorno non valido); `taglio_ms` serve solo al controllo dello sguardo nel futuro."""
    cont, p = contratti(MONETE[s]), perpetuo(s)["close"].to_dict()
    v = []
    for d in range(d0, d1 + 1):
        t1 = (d + 1) * D
        x = np.nan
        buoni = [c for c in cont if (c[0] - t1) / D >= 30]
        if buoni and (taglio_ms is None or t1 <= taglio_ms):
            scad, _, candele = buoni[0]
            r, pp = candele.get(t1 - H), p.get((d + 1) * 24 - 1)
            if r is not None and r[1] > 0 and pp is not None and np.isfinite(pp):
                x = (r[0] / pp - 1) * 365 / ((scad - t1) / D)
        v.append(x)
    return pd.Series(v, index=range(d0, d1 + 1))


def segnale(s, d0, d1, taglio_ms=None):
    """Per ogni domenica: M, percentili e stato («alta», «bassa», «neutro», oppure None se non calcolabile)."""
    diff = differenza(s, d0, d1, taglio_ms)
    M = diff.rolling(7, min_periods=5).mean().round(12)
    righe = {}
    for d in M.index:
        if (d + 3) % 7 != 6:
            continue
        f = M.loc[d - 89:d].dropna()
        m = M.loc[d]
        if np.isnan(m) or len(f) < 60:
            righe[d] = (m, np.nan, np.nan, None)
            continue
        alto, basso = (round(float(q), 12) for q in np.percentile(f.to_numpy(), [80, 20]))
        righe[d] = (m, alto, basso, "alta" if m > alto else "bassa" if m < basso else "neutro")
    return righe


def lato(versione, stato):
    if stato is None:
        return 0
    if versione == "A":
        return -1 if stato == "alta" else 0
    if versione == "B":
        return -1 if stato == "alta" else 1 if stato == "bassa" else 0
    return 0 if stato == "alta" else 1


class Mercato:
    def __init__(self, inizio, fine):
        self.g0, self.g1 = inizio, fine
        n = fine - inizio + 1
        ore = np.arange(inizio * 24, (fine + 1) * 24)
        self.px, self.chiusura, self.fund = {}, {}, {}
        for s in MONETE:
            o = perpetuo(s).reindex(ore)
            c = o["close"].ffill()
            ap = o["open"].fillna(c.shift(1)).bfill()
            self.px[s] = {"open": ap.to_numpy(), "high": o["high"].fillna(c).to_numpy(), "low": o["low"].fillna(c).to_numpy(), "close": c.to_numpy()}
            self.chiusura[s] = c.to_numpy()[23::24]
            f = lettori.funding(s)
            h = ((f["ts"].to_numpy() + 30_000) // 60_000 * 60_000) // H
            per_ora = np.zeros(n * 24 + 1)
            for ora, tasso in zip(h, f["tasso"].to_numpy()):
                k = int(ora) - inizio * 24
                if 0 < k <= n * 24:
                    prezzo = ap.iloc[k] if k < n * 24 else c.iloc[-1]
                    per_ora[k] += tasso * prezzo          # funding per unita' comprata, nell'ora del regolamento
            self.fund[s] = per_ora


def conto(mk, stati, versione, ultima, monete=tuple(MONETE), ritardo=0, dettagli=False):
    """`stati`: {moneta: {lunedi': stato della domenica prima, gia' riportato}}; `ultima`: il lunedi' dell'ultima uscita."""
    n = mk.g1 - mk.g0 + 1
    V = 1000.0
    q = {s: 0.0 for s in monete}
    ops, aperte, saltati = [], {}, {"aperture": 0, "ritocchi": 0}
    giorni = np.zeros((n, 5))                                  # valore, rendimento, spese, funding (frazioni), esposizione
    storia = []

    def chiudi(s, g, tipo):
        o = aperte.pop(s)
        o.update(uscita=g, tipo=tipo, netto=o["lordo"] - o["spese"] + o["funding"])
        ops.append(o)

    for i in range(n):
        g = mk.g0 + i
        inizio_v = V
        spese = 0.0
        opera = lunedi(g) and g <= ultima and (g in stati[monete[0]])
        h = i * 24 + ritardo
        if opera:
            for s in monete:
                if i:
                    V += q[s] * (mk.px[s]["open"][h] - mk.chiusura[s][i - 1])
            E = V
            ordini = []
            for s in monete:
                P = float(mk.px[s]["open"][h])
                l = 0 if g == ultima else lato(versione, stati[s][g])
                passo, minimo = FILTRI[s]["passo"], FILTRI[s]["valore_minimo"]
                voluto = l * np.floor(0.5 * E / P / passo + 1e-9) * passo
                nuovo = q[s]
                if q[s] and np.sign(voluto) != np.sign(q[s]):          # chiusura intera
                    ordini.append((s, -q[s], P, "chiude"))
                    nuovo = 0.0
                delta = round((voluto - nuovo) / passo) * passo
                if abs(delta) > 1e-9:
                    if abs(delta) * P < minimo:
                        saltati["aperture" if nuovo == 0 else "ritocchi"] += 1
                    else:
                        ordini.append((s, delta, P, "apre" if nuovo == 0 else "ritocca"))
            ordini.sort(key=lambda o: o[3] == "apre")                  # prima uscite e riduzioni
            for s, delta, P, tipo in ordini:
                costo = abs(delta) * P * (COMMISSIONE + SCARTO)
                V -= costo
                spese += costo
                q[s] += delta
                if abs(q[s]) < 1e-9:
                    q[s] = 0.0
                if dettagli:
                    if tipo == "apre":
                        aperte[s] = {"moneta": s, "lato": int(np.sign(delta)), "entrata": g, "nozionale": abs(delta) * P, "conto": E,
                                     "lordo": 0.0, "spese": 0.0, "funding": 0.0}
                    aperte[s]["lordo"] -= delta * P
                    aperte[s]["spese"] += costo
                    if q[s] == 0:
                        chiudi(s, g, "fine" if g == ultima else "segnale")
        flusso = 0.0
        for s in monete:
            paga = q[s] * float(mk.fund[s][i * 24 + 1:(i + 1) * 24 + 1].sum())   # dopo le 00:00 di g fino alle 00:00 di g+1
            if opera:
                V += q[s] * (mk.chiusura[s][i] - mk.px[s]["open"][h])
            elif i:
                V += q[s] * (mk.chiusura[s][i] - mk.chiusura[s][i - 1])
            V -= paga
            flusso -= paga
            if dettagli and q[s]:
                aperte[s]["funding"] -= paga
        spese_decisione = spese
        if i == n - 1:                                                   # ultimo giorno: quello che e' aperto si chiude
            for s in monete:
                if q[s]:
                    P = mk.chiusura[s][i]
                    costo = abs(q[s]) * P * (COMMISSIONE + SCARTO)
                    V -= costo
                    spese += costo
                    if dettagli:
                        aperte[s]["lordo"] += q[s] * P
                        aperte[s]["spese"] += costo
                        chiudi(s, g, "fine")
                    q[s] = 0.0
        if V <= 0:
            raise RuntimeError(f"conto a zero il {data(g)}")
        esp = sum(abs(q[s]) * mk.chiusura[s][i] for s in monete) / V
        giorni[i] = (V, V / inizio_v - 1, spese / inizio_v, flusso / inizio_v, esp)
        if dettagli:
            storia.append((dict(q), V, opera, h, spese_decisione))
    d = pd.DataFrame(giorni, index=range(mk.g0, mk.g1 + 1), columns=["valore", "rend", "spese", "funding", "esposizione"])
    return d, ops, saltati, storia


def settimane(d, primo, ultimo_lunedi):
    return pd.Series({L: float(np.prod(1 + d["rend"].loc[L:L + 6].to_numpy()) - 1) for L in range(primo, ultimo_lunedi + 1, 7)})


def discesa(valori):
    v = np.concatenate([[1000.0], np.asarray(valori)])
    return float((v / np.maximum.accumulate(v) - 1).min())


def discesa_prezzi_peggiori(mk, storia):
    """Punto 44: comprate al minimo, vendute al massimo di ogni ora, contro il massimo precedente del conto orario."""
    picco, peggio, minimi_giorno, V_prima = 1000.0, 0.0, [], 1000.0
    q_prima = {s: 0.0 for s in MONETE}
    for i, (q, V, opera, h, spese) in enumerate(storia):
        a = i * 24
        ch = np.full(24, V_prima)
        male = np.full(24, V_prima)
        if opera:
            ch[h - a:] -= spese
            male[h - a:] -= spese
        for s in q:
            base = mk.chiusura[s][i - 1] if i else mk.px[s]["open"][0]
            per_ora = np.full(24, q[s])
            rif = np.full(24, base)
            gia = np.zeros(24)
            if opera:
                p0 = mk.px[s]["open"][h]
                rif[h - a:] = p0
                per_ora[:h - a] = q_prima[s]
                gia[h - a:] = q_prima[s] * (p0 - base)
            fisso = gia - np.cumsum(mk.fund[s][a + 1:a + 25] * per_ora)
            ch += fisso + per_ora * (mk.px[s]["close"][a:a + 24] - rif)
            male += fisso + per_ora * (np.where(per_ora >= 0, mk.px[s]["low"][a:a + 24], mk.px[s]["high"][a:a + 24]) - rif)
        q_prima, V_prima = dict(q), V
        dmin = 0.0
        for k in range(24):
            dmin = min(dmin, male[k] / picco - 1)
            picco = max(picco, ch[k])
        peggio = min(peggio, dmin)
        minimi_giorno.append(dmin)
    return float(peggio), minimi_giorno


def misure(d, w):
    r = d["rend"]
    return {"netto_composto": float(d["valore"].iloc[-1] / 1000 - 1), "netto_somma_settimane": float(w.sum()),
            "sharpe_sett": float(w.mean() / w.std(ddof=1) * np.sqrt(52)) if w.std() > 0 else 0.0,
            "sharpe_365": float(r.mean() / r.std(ddof=1) * np.sqrt(365)) if r.std() > 0 else 0.0, "discesa_mezzanotte": discesa(d["valore"])}


def per_anno(d, ops):
    out = {}
    anni = np.array([int(data(g)[:4]) for g in d.index])
    for a in sorted(set(anni)):
        x = d[anni == a]
        o = [o for o in ops if int(data(o["uscita"])[:4]) == a]
        pct = np.array([o_["netto"] / o_["nozionale"] for o_ in o])
        vinte, perse = pct[pct > 0], pct[pct <= 0]
        out[int(a)] = {"netto_composto": float(np.prod(1 + x["rend"]) - 1), "netto_somma": float(x["rend"].sum()),
                       "lordo_somma": float((x["rend"] + x["spese"] - x["funding"]).sum()), "spese": float(x["spese"].sum()),
                       "funding": float(x["funding"].sum()), "entrate": sum(1 for o_ in ops if int(data(o_["entrata"])[:4]) == a),
                       "chiuse": len(o), "durata_media_giorni": float(np.mean([o_["uscita"] - o_["entrata"] for o_ in o])) if o else None,
                       "vinte": float(len(vinte) / len(pct)) if o else None, "vincita_media": float(vinte.mean()) if len(vinte) else None,
                       "perdita_media": float(perse.mean()) if len(perse) else None, "uscite_segnale": sum(o_["tipo"] == "segnale" for o_ in o),
                       "uscite_fine": sum(o_["tipo"] == "fine" for o_ in o)}
    return out


def riporta(righe, primo, ultimo_lunedi):
    """Stato usato ogni lunedi': quello della domenica prima; se non calcolabile resta il precedente (all'inizio: None)."""
    out, prima, saltate = {}, None, []
    for L in range(primo, ultimo_lunedi + 1, 7):
        st = righe[L - 1][3] if (L - 1) in righe else None
        if st is None:
            saltate.append(L - 1)
            st = prima
        out[L] = prima = st
    return out, saltate


def esegui(inizio="2021-01-01", fine="2024-12-31", primo="2021-01-04", ultima_uscita="2024-12-30", dati_dal="2020-06-01", cartella=USCITA):
    cartella = Path(cartella)
    cartella.mkdir(exist_ok=True)
    g0, g1, L0, LU = gg(inizio), gg(fine), gg(primo), gg(ultima_uscita)
    d0 = gg(dati_dal)
    mk = Mercato(g0, g1)
    righe = {s: segnale(s, d0, g1) for s in MONETE}
    diverse = 0                                                          # ogni domenica ricalcolata con i soli dati fino a lei
    for s in MONETE:
        for dom in range(L0 - 1, LU, 7):
            r = segnale(s, dom - 110, dom, taglio_ms=(dom + 1) * D)[dom]
            diverse += r[3] != righe[s][dom][3]
    stati, saltate = {}, {}
    for s in MONETE:
        stati[s], saltate[s] = riporta(righe[s], L0, LU)
    ultimo_sett = LU - 7
    ris = {"sguardo_nel_futuro_domeniche_diverse": int(diverse), "domeniche_non_calcolabili": {s: [data(x) for x in v] for s, v in saltate.items()},
           "versioni": {}}
    conteggi = {}
    for s in MONETE:
        prima = None
        for dom, r in sorted(righe[s].items()):
            if not L0 - 1 <= dom < g1:
                continue
            st = r[3] if r[3] is not None else prima
            c = conteggi.setdefault(s, {}).setdefault(data(dom + 1)[:4], {"alta": 0, "bassa": 0, "entrate_in_alta": 0})
            if r[3] in ("alta", "bassa"):
                c[r[3]] += 1
            c["entrate_in_alta"] += int(st == "alta" and prima != "alta")
            prima = st
    ris["conteggi"] = conteggi
    serie, tutte_ops, fogli_g = {}, [], {}
    for v in VERSIONI:
        d, ops, salt, storia = conto(mk, stati, v, LU, dettagli=True)
        w = settimane(d, L0, ultimo_sett)
        if lettori._aperta is None:
            vault.controlla_serie(w, "settimane")
            vault.controlla_serie(d["rend"])
        peggio, minimi = discesa_prezzi_peggiori(mk, storia)
        m = misure(d, w)
        m.update(discesa_prezzi_peggiori=peggio, entrate=len(ops), spese=float(d["spese"].sum()), funding=float(d["funding"].sum()),
                 costo_medio_per_operazione=float(np.mean([o["spese"] / o["nozionale"] for o in ops])), saltati=salt,
                 durata_media_giorni=float(np.mean([o["uscita"] - o["entrata"] for o in ops])),
                 vinte=float(np.mean([o["netto"] > 0 for o in ops])), esposizione_massima=float(d["esposizione"].max()),
                 fuori_esame_1_3_gennaio=float(np.prod(1 + d["rend"].iloc[:L0 - g0]) - 1),
                 fuori_esame_dopo_ultima_settimana=float(np.prod(1 + d["rend"].loc[LU:]) - 1))
        m["netto_composto_senza_settimana_migliore"] = float(np.prod(1 + w.drop(w.idxmax())) - 1)
        cinque = d["rend"].nlargest(5)
        m["netto_composto_senza_5_giorni"] = float(np.prod(1 + d["rend"].drop(cinque.index)) - 1)
        m["cinque_giorni_migliori"] = [(data(g), float(x)) for g, x in cinque.items()]
        peggiori = sorted(ops, key=lambda o: o["netto"] / o["nozionale"])[:5]
        m["perdite_peggiori"] = [(o["moneta"], data(o["entrata"]), data(o["uscita"]), o["lato"], o["netto"] / o["nozionale"]) for o in peggiori]
        m["da_sole"] = {}
        for s in MONETE:
            ds, os_, _, _ = conto(mk, stati, v, LU, monete=(s,), dettagli=True)
            ws = settimane(ds, L0, ultimo_sett)
            m["da_sole"][s] = {**misure(ds, ws), "entrate": len(os_), "per_anno": {a: x["netto_composto"] for a, x in per_anno(ds, os_).items()}}
        dr, or_, _, _ = conto(mk, stati, v, LU, ritardo=1, dettagli=True)
        wr = settimane(dr, L0, ultimo_sett)
        m["un_ora_dopo"] = {**misure(dr, wr), "per_anno": {a: x["netto_composto"] for a, x in per_anno(dr, or_).items()}}
        lun = list(range(L0, LU, 7))
        N = len(lun)
        ks = np.random.default_rng(SEME).choice(np.arange(1, N), size=200, replace=False)
        cc, sh = [], []
        for k in ks:
            st2 = {}
            for s in MONETE:
                giro = np.roll(np.array([stati[s][L] for L in lun], dtype=object), int(k))
                st2[s] = {**dict(zip(lun, giro)), LU: stati[s][LU]}
            dk = conto(mk, st2, v, LU)[0]
            mm = misure(dk, settimane(dk, L0, ultimo_sett))
            cc.append(mm["netto_composto"])
            sh.append(mm["sharpe_sett"])
        m["spostate"] = {"N": N, "estrazioni": 200, "almeno_come_composto": int(sum(x >= m["netto_composto"] for x in cc)),
                         "almeno_come_sharpe": int(sum(x >= m["sharpe_sett"] for x in sh)), "mediana_composto": float(np.median(cc)),
                         "p95_composto": float(np.percentile(cc, 95))}
        m["per_anno"] = per_anno(d, ops)
        m["dieci_giorni_peggiori_dentro_il_giorno"] = [(data(g0 + int(i)), float(minimi[i])) for i in np.argsort(minimi)[:10]]
        ris["versioni"][v] = m
        serie[v] = w
        fogli_g[v] = d["rend"]
        tutte_ops += [{**o, "versione": v} for o in ops]
    sempre = {s: {L: "neutro" for L in range(L0, LU + 1, 7)} for s in MONETE}
    d, ops, _, _ = conto(mk, sempre, "C", LU, dettagli=True)
    w = settimane(d, L0, ultimo_sett)
    ris["comprato_sempre"] = {**misure(d, w), "entrate": len(ops), "per_anno": {a: x["netto_composto"] for a, x in per_anno(d, ops).items()}}
    c, cs = ris["versioni"]["C"], ris["comprato_sempre"]
    ris["C_fa_meglio_del_comprato_sempre"] = bool(c["netto_composto"] > cs["netto_composto"] and c["sharpe_sett"] > cs["sharpe_sett"])
    e = asticella.esame(serie, list(serie), base=({}, []))
    for v in VERSIONI:
        ris["versioni"][v]["esame"] = e["candidate"][v]["in_vigore"]
    pd.DataFrame(serie).rename_axis("lunedi").to_csv(cartella / "settimane.csv")
    pd.DataFrame(fogli_g).rename_axis("giorno").to_csv(cartella / "giorni.csv")
    pd.DataFrame(tutte_ops)[["uscita", "versione", "moneta", "lato", "entrata", "tipo", "nozionale", "conto", "lordo", "spese", "funding", "netto"]].to_csv(cartella / "operazioni.csv", index=False)
    pd.DataFrame([{"giorno": int(d_), "moneta": s, "m": r[0], "p80": r[1], "p20": r[2], "stato": r[3] or "non calcolabile"}
                  for s in MONETE for d_, r in righe[s].items() if d_ >= L0 - 1]).to_csv(cartella / "giorni_segnale_domeniche.csv", index=False)
    (cartella / "riassunto.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False, default=lambda x: x.item()))
    return ris


def main():
    parametri = {v: {"versione": v, "media_giorni": 7, "finestra": 90, "percentili": [20, 80], "giorni_minimi_alla_scadenza": 30,
                     "quota": 0.5, "monete": list(MONETE), "periodo": "2021-2024"} for v in VERSIONI}
    try:
        ris = esegui()
    except Exception as ex:
        for v in VERSIONI:
            prove.registra(ID, v, parametri[v], "1h-settimana", 0, {}, "INTERROTTA", note=f"{type(ex).__name__}: {ex}"[:200], seme=SEME)
        raise
    for v, m in ris["versioni"].items():
        prove.registra(ID, v, parametri[v], "1h-settimana", m["entrate"],
                       {k: m[k] for k in ("netto_composto", "netto_somma_settimane", "sharpe_sett", "sharpe_365", "discesa_mezzanotte", "spese", "funding")},
                       str(m["esame"].get("esito", m["esame"].get("verdetto", ""))), note="principale" if v == "A" else "", seme=SEME)
        print(v, f"netto {m['netto_composto']:+.1%} sh {m['sharpe_sett']:.2f} disc {m['discesa_mezzanotte']:.1%}/{m['discesa_prezzi_peggiori']:.1%} op {m['entrate']}", json.dumps(m["esame"], ensure_ascii=False, default=float)[:420])
        print("  anni", {a: f"{x['netto_composto']:+.1%}" for a, x in m["per_anno"].items()}, "spostate", m["spostate"]["almeno_come_composto"], m["spostate"]["almeno_come_sharpe"])
    print("sempre", f"{ris['comprato_sempre']['netto_composto']:+.1%} {ris['comprato_sempre']['sharpe_sett']:.2f}", "C meglio", ris["C_fa_meglio_del_comprato_sempre"],
          "futuro", ris["sguardo_nel_futuro_domeniche_diverse"])
    print(json.dumps(ris["conteggi"]), ris["domeniche_non_calcolabili"])


if __name__ == "__main__":
    main()
