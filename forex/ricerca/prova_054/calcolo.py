"""Prova 054: il calcolo intero delle versioni dichiarate, con registro in varianti.csv. I numeri finiscono solo nei file di dati."""
import csv, json, subprocess, sys, traceback
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as E, spese
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_054 import motore as M

QUI = M.QUI
T0 = np.datetime64("2016-01-01T00:00", "ns"); N = int((np.datetime64("2025-01-02", "ns") - T0) / M.MIN)
CAL = M.CAL; NC = len(CAL)
GRIGLIA = pd.DatetimeIndex(T0 + np.arange(N) * M.MIN)
GIORNO_GRIGLIA = (GRIGLIA.tz_localize("UTC").tz_convert(M.NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
IG = CAL.searchsorted(GIORNO_GRIGLIA)          # posizione in calendario() del giorno di ogni minuto (le feste vanno al giorno dopo)
IG = np.minimum(IG, NC - 1)


def registra(versione, stato, campi):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    testa = ["ora_utc", "versione", "parametri", "gruppo", "stato", "operazioni", "sharpe", "t_robusto", "probabilita", "esito", "commit", "seme", "nota"]
    commit = subprocess.run(["git", "-C", str(QUI), "log", "-1", "--format=%h"], capture_output=True, text=True).stdout.strip()
    soglia, dopo, ora = M.VERSIONI[versione]
    riga = {"ora_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), "versione": versione, "parametri": f"soglia={soglia} giorni_dopo={dopo} ora_uscita={ora}",
            "stato": stato, "commit": commit, "seme": M.SEME} | campi
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, testa)
        if nuovo: w.writeheader()
        w.writerow(riga)


def percorsi(o, m, cambio):
    """Per ogni operazione: valutazione alle 17:00 di ogni giorno e minuto per minuto."""
    giorni_op, valori_op, i0, i1, cam = [], [], [], [], cambio
    cv, ci = cam.to_numpy(float), cam.index.values
    fx_cal = cv[np.maximum(np.searchsorted(ci, CAL.values) - 1, 0)]        # cambio del giorno prima, per ogni giorno di calendario
    chiusure = M.utc(CAL, 17)
    marche, sentieri = [], []
    for r in o.itertuples():
        a = CAL.searchsorted(r.venerdi)
        nu = pd.Timestamp(r.uscita).tz_localize("UTC").tz_convert(M.NY).tz_localize(None)
        b = int(CAL.searchsorted((nu + pd.Timedelta(hours=7)).normalize()))
        k = np.searchsorted(m["t"], chiusure[a:b]) - 1
        marca = r.lato * (m["c"][k] / r.ein - 1) * fx_cal[a:b] / r.fxe
        marche.append((a, b, np.append(marca, r.netto_prezzo)))
        g0 = int((r.entrata.to_datetime64() - T0) // M.MIN); g1 = min(int((r.uscita.to_datetime64() - T0) // M.MIN), N)
        j = np.searchsorted(m["t"], T0 + np.arange(g0, g1) * M.MIN, side="right") - 1
        v = r.lato * (m["c"][j] / r.ein - 1) * fx_cal[IG[g0:g1]] / r.fxe
        sentieri.append((g0, g1, v.astype(np.float32)))
    return marche, sentieri


def raccolta():
    ops = {v: [] for v in M.VERSIONI}; salti = []
    for coppia in M.GRUPPI["48"]:
        m = M.carica(coppia); s = M.segnali(m); cambio = dati.in_dollari(coppia[3:])
        a = s["p_ven"].isna(); b = ~a & s["p_prima"].isna(); c = ~a & ~b & ~(s["sigma"] > 0); d = ~a & ~b & ~c & (s["ie"] < 0)
        for anno in range(2016, 2025):
            q = s.index.year == anno
            salti.append({"coppia": coppia, "anno": anno, "venerdi": int(q.sum()), "senza_p_ven": int(a[q].sum()), "senza_p_prima": int(b[q].sum()),
                          "senza_sigma": int(c[q].sum()), "senza_entrata": int(d[q].sum())})
        s.loc[b | c, "ie"] = -1
        for v in M.VERSIONI:
            o = M.operazioni(coppia, m, v, s, cambio)
            if o.empty: continue
            o["marche"], o["sentiero"] = percorsi(o, m, cambio)
            ops[v].append(o)
        del m, s
    return {v: pd.concat(x).sort_values(["venerdi", "coppia"]).reset_index(drop=True) for v, x in ops.items()}, pd.DataFrame(salti)


def conto(o, peso_fisso=None, campo="netto", dettaglio=False):
    """Serie giornaliera del conto. campo: netto, doppia, lira. Restituisce serie, operazioni con peso e guadagno in dollari, dettagli."""
    n = o.groupby("venerdi")["coppia"].transform("size").to_numpy()
    w = np.full(len(o), peso_fisso) if peso_fisso else np.minimum(0.25, 4 / n)
    pos_ven = CAL.searchsorted(o["venerdi"])
    per_giorno = {}
    for i, p in enumerate(pos_ven): per_giorno.setdefault(p, []).append(i)
    pnl = np.zeros(NC); x = np.zeros(NC); eq = np.zeros(NC); E_ap = np.zeros(len(o)); soldi = np.zeros(len(o))
    valore = 10000.0
    marche, notti_, lira = o["marche"].to_numpy(), o["lista_notti"].to_numpy(), o["lira"].to_numpy()
    extra = o["netto_prezzo"].to_numpy() - o["prezzo_doppia"].to_numpy()
    n_notti = o["n_notti"].to_numpy()
    for d in range(NC):
        for i in per_giorno.get(d, ()):
            E_ap[i] = valore; a, b, cum = marche[i]; D = w[i] * valore
            delta = np.diff(cum, prepend=0.0)
            if campo == "doppia": delta[-1] -= extra[i]
            np.add.at(pnl, np.arange(a, a + len(delta)), D * delta)
            g, v = notti_[i]
            for gg, vv in zip(CAL.searchsorted(g), v):
                pnl[gg] += D * (vv - (lira[i] / n_notti[i] if campo == "lira" else 0.0))
            soldi[i] = D
        x[d] = pnl[d] / valore; valore += pnl[d]; eq[d] = valore
    serie = pd.Series(x, index=CAL); controlla_serie(serie)
    return serie, w, soldi, eq


def dentro_il_giorno(o, soldi, eq):
    arr = np.zeros(N); passo = np.zeros(N + 1); chiusure = M.utc(CAL, 17)
    for i, r in enumerate(o[["sentiero", "lista_notti", "netto_prezzo"]].itertuples(index=False)):
        g0, g1, v = r[0]; D = soldi[i]
        arr[g0:g1] += D * v; passo[g1] += D * r[2]
        g, iv = r[1]
        for gg, vv in zip(CAL.searchsorted(g), iv): passo[min(int((chiusure[gg] - T0) // M.MIN), N)] += D * vv
    val = 10000 + np.cumsum(passo[:N]) + arr
    minimo = pd.Series(val).groupby(IG).min().reindex(range(NC))
    prima = np.append(10000.0, eq[:-1])
    y = pd.Series(minimo.to_numpy() / prima - 1, index=CAL)
    return float(y.min()), str(y.idxmin().date())


def esposizioni(o, w, soldi, eq):
    valute = sorted({c[:3] for c in o.coppia} | {c[3:] for c in o.coppia}); netta = {v: 0.0 for v in valute}; leva = 0.0
    e, u = o.entrata.to_numpy(), o.uscita.to_numpy()
    for f, g in o.groupby("venerdi"):
        idx = g.index.to_numpy(); t = e[idx].max()
        aperte = np.flatnonzero((e <= t) & (u > t))
        valore = eq[CAL.searchsorted(f) - 1] if CAL.searchsorted(f) > 0 else 10000.0
        leva = max(leva, float(soldi[aperte].sum() / valore))
        s = {}
        for i in aperte:
            c, l, q = o.coppia.iat[i], o.lato.iat[i], soldi[i] / valore
            s[c[:3]] = s.get(c[:3], 0) + l * q; s[c[3:]] = s.get(c[3:], 0) - l * q
        for k, val in s.items(): netta[k] = max(netta[k], abs(val))
    return leva, netta


def riassunto(serie, sharpe_versioni):
    r = E.esame(serie, sharpe_versioni)
    somma = serie.groupby(serie.index.year).sum()
    r["per_anno_somma"] = {int(a): float(c) for a, c in somma.items()}
    for g in ("2016-10-07", "2019-01-03", "2024-08-05"): r["giorno_" + g] = float(serie.get(pd.Timestamp(g), 0.0))
    return r


def main():
    ops, salti = raccolta()
    salti.to_csv(QUI / "settimane_saltate.csv", index=False)
    out = {}; serie = {}
    for gruppo, coppie in M.GRUPPI.items():
        parti = {v: ops[v][ops[v].coppia.isin(coppie)].reset_index(drop=True) for v in M.VERSIONI}
        conti = {v: conto(parti[v]) for v in M.VERSIONI}
        sh = [E.sharpe(conti[v][0]) for v in M.VERSIONI]
        for v in M.VERSIONI:
            o = parti[v]; s, w, soldi, eq = conti[v]; r = riassunto(s, sh)
            anni = o.venerdi.dt.year
            netto = o.netto_prezzo + o.interessi
            r.update(operazioni=len(o), acquisti=int((o.lato > 0).sum()), operazioni_per_anno={int(a): int(c) for a, c in anni.value_counts().sort_index().items()},
                     venerdi_con_operazioni=int(o.venerdi.nunique()), massimo_per_venerdi=int(o.groupby("venerdi").size().max()),
                     conto_finale=float(eq[-1]), volume_annuo=float(2 * 0 + w.sum() / (NC / 260)),
                     lordo_medio_pb=float(o.lordo.mean() * 1e4), netto_medio_pb=float(netto.mean() * 1e4),
                     lordo_pesato_pb=float((w * o.lordo).sum() / w.sum() * 1e4), netto_pesato_pb=float((w * netto).sum() / w.sum() * 1e4),
                     differenza_media_pb=float(o.differenza.mean() * 1e4), scarto_medio_pb=float(o.scarto.mean() * 1e4),
                     interessi_pagati_pb=float(o.interessi.clip(upper=0).mean() * 1e4), interessi_incassati_pb=float(o.interessi.clip(lower=0).mean() * 1e4),
                     sera_pb=float(o.sera.mean() * 1e4), salto_pb=float(o.salto.mean() * 1e4), resto_pb=float(o.resto.mean() * 1e4),
                     ordini_con_notizie=int(o.forte.sum()), uscite_dopo_il_previsto=int((o.n_notti > M.VERSIONI[v][1]).sum()),
                     uscite_oltre_venerdi_dopo=int((o.uscita - o.entrata > pd.Timedelta(days=6)).sum()))
            for nome, valori in (("lordo", o.lordo), ("differenza", o.differenza), ("scarto", o.scarto), ("interessi_pagati", o.interessi.clip(upper=0)),
                                 ("interessi_incassati", o.interessi.clip(lower=0)), ("netto", netto)):
                r["annuo_" + nome] = float((w * valori).sum() / (NC / 260))
            for campo in ("doppia", "lira"):
                sx = conto(o, campo=campo)[0]; r[campo] = riassunto(sx, sh)
            if gruppo == "48":
                r["peggior_dentro_il_giorno"], r["giorno_peggiore"] = dentro_il_giorno(o, soldi, eq)
                r["leva_massima"], r["netta_per_valuta"] = esposizioni(o, w, soldi, eq)
                g = soldi * netto.to_numpy(); tot = g.sum()
                r["guadagno_totale_dollari"] = float(tot)
                r["per_valuta_dollari"] = {k: float(g[(o.coppia.str[:3] == k).to_numpy() | (o.coppia.str[3:] == k).to_numpy()].sum())
                                           for k in sorted({c[:3] for c in coppie} | {c[3:] for c in coppie})}
                r["per_coppia_dollari"] = {k: float(g[(o.coppia == k).to_numpy()].sum()) for k in coppie}
                serie[v] = s
                s.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv")
                q = o[["coppia", "entrata", "uscita", "lato", "lordo", "differenza", "scarto", "interessi", "sera", "salto", "resto"]].copy()
                q["netto"] = netto; q["peso"] = w
                q.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")
            out[f"{gruppo}_{v}"] = r
    # ogni coppia da sola
    righe = []; larghe = {}
    for v in M.VERSIONI:
        soli = {}
        for c in M.GRUPPI["48"]:
            o = ops[v][ops[v].coppia == c].reset_index(drop=True)
            soli[c] = (conto(o, peso_fisso=1.0)[0], o) if len(o) else (pd.Series(0.0, index=CAL), o)
        sh = [E.sharpe(s) for s, _ in soli.values()]
        for c, (s, o) in soli.items():
            r = E.esame(s, sh); netto = o.netto_prezzo + o.interessi if len(o) else pd.Series(dtype=float)
            righe.append({"versione": v, "coppia": c, "operazioni": len(o), "rendimento_annuo": r["rendimento_annuo"], "discesa_max": r["discesa_max"], "sharpe": r["sharpe"],
                          "t_robusto": r["t_robusto"], "probabilita_su_48": r["probabilita"], "anni_in_perdita": len(r["anni_in_perdita"]), "passa": r["passa"],
                          "lordo_medio_pb": o.lordo.mean() * 1e4 if len(o) else 0, "netto_medio_pb": netto.mean() * 1e4 if len(o) else 0,
                          "differenza_media_pb": o.differenza.mean() * 1e4 if len(o) else 0, "interessi_pagati_pb": o.interessi.clip(upper=0).mean() * 1e4 if len(o) else 0,
                          "interessi_incassati_pb": o.interessi.clip(lower=0).mean() * 1e4 if len(o) else 0})
            if v == "A": larghe[c] = s
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    pd.DataFrame(larghe).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f")
    (QUI / "riassunto.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    for k, r in out.items():
        g, v = k.split("_")
        registra(v, "eseguita", {"gruppo": g, "operazioni": r["operazioni"], "sharpe": round(r["sharpe"], 4), "t_robusto": round(r["t_robusto"], 4),
                                  "probabilita": round(r["probabilita"], 4), "esito": r["scritta"], "nota": "fissata" if v == "A" else ""})
    for k, r in out.items(): print(k, r["operazioni"], f"{r['sharpe']:.3f} {r['rendimento_annuo']:.4f} {r['scritta']}")


if __name__ == "__main__":
    try: main()
    except Exception as err:
        for v in M.VERSIONI: registra(v, "errore", {"nota": f"{type(err).__name__}: {err}"[:200]})
        traceback.print_exc(limit=5); sys.exit(1)
