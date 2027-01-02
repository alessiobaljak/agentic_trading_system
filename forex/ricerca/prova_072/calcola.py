"""Prova 72: operazioni, spese, interessi, serie giornaliere ed esame. Una coppia alla volta in memoria. Solo 2016-2024."""
import gc
import json
import subprocess
from functools import lru_cache
import numpy as np
import pandas as pd
from segnale import LISTE, PRINCIPALE, QUI, SVILUPPO, VERSIONI, Prezzi, giri, londra16, segnale
from forex.ricerca import spese, vault
from forex.ricerca.coppie import TUTTE
from forex.ricerca.dati import calendario
from forex.ricerca.esame import esame, sharpe

CAL = calendario()
PESO = 1.5
DOLLARO = ["GBPUSD", "USDJPY", "AUDUSD", "NZDUSD", "USDCAD", "USDNOK"]
VALUTA_DI = {c: v for v, c in PRINCIPALE.items()}


@lru_cache(None)
def banche():
    zone = {"BCE": "Europe/Berlin", "FED": "America/New_York", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
            "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
    d = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
    out = [pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(zone[r.banca]).tz_convert("UTC").tz_localize(None) for r in d.itertuples()]
    return pd.DatetimeIndex(out)


def forte(ts):
    """Entro 5 minuti da un'ora di notizie forti."""
    u = pd.Timestamp(ts).tz_localize("UTC")
    fisse = [("America/New_York", "08:30"), ("America/New_York", "10:00"), ("America/New_York", "14:00"), ("Europe/London", "12:00"),
             ("Europe/London", "07:00" if u.year >= 2020 else "09:30"),
             ("Europe/Berlin", "13:45" if u < pd.Timestamp("2022-07-01", tz="UTC") else "14:15")]
    for z, ora in fisse:
        t = u.tz_convert(z)
        h, m = map(int, ora.split(":"))
        if abs((t.hour * 60 + t.minute) - (h * 60 + m)) <= 5:
            return True
    return bool((abs(banche() - pd.Timestamp(ts)) <= pd.Timedelta(minutes=5)).any())


def sera(giorno):
    return (pd.Timestamp(giorno) + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)


def giorno_di_scambio(ts):
    return (pd.Timestamp(ts).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()


def grezze(coppia, lato_serie, tenuta, P, minuti_dentro):
    """Le operazioni di una coppia: istanti, prezzi, notti. lato_serie: lato sulla coppia."""
    fatti, tentativi = giri(lato_serie, tenuta, P)
    out = []
    for f in fatti:
        i = P.primo(londra16(f["entrata"]))
        ts_u = londra16(f["uscita"])
        j = P.primo(ts_u)
        j = len(P.t) - 1 if j is None else j
        te, tu = pd.Timestamp(P.t[i]), pd.Timestamp(P.t[j])
        notti = [d for d in pd.bdate_range(giorno_di_scambio(te), giorno_di_scambio(tu)) if te < sera(d) <= tu and not (d.month, d.day) in ((12, 25), (1, 1))]
        op = {"coppia": coppia, "lato": f["lato"], "te": te, "tu": tu, "pe": float(P.o[i]), "pu": float(P.o[j]), "segnali": f["segnali"],
              "slittata": bool(tu - ts_u >= pd.Timedelta(minutes=5)), "notti": notti, "segni": [P.prima_di(sera(d)) for d in notti]}
        if minuti_dentro:
            op["m_t"] = P.t[i:j].copy()
            op["m_p"] = (P.l if f["lato"] > 0 else P.h)[i:j].copy()
        out.append(op)
    return out, tentativi


def cambi(ops):
    """Dollari per unità della seconda valuta all'entrata, la sera e all'uscita. Una coppia di cambio alla volta."""
    for op in ops:
        q = op["coppia"][3:]
        if q == "USD":
            op["ke"], op["ku"], op["ks"] = 1.0, 1.0, [1.0] * len(op["notti"])
        elif op["coppia"] == "USD" + q:
            op["ke"], op["ku"], op["ks"] = 1 / op["pe"], 1 / op["pu"], [1 / x for x in op["segni"]]
    for q in sorted({o["coppia"][3:] for o in ops if "ke" not in o}):
        diretto = q + "USD" in TUTTE
        P = Prezzi(q + "USD" if diretto else "USD" + q)
        f = (lambda x: x) if diretto else (lambda x: 1 / x)
        for op in ops:
            if op["coppia"][3:] == q and "ke" not in op:
                op["ke"], op["ku"] = f(P.prima_di(op["te"])), f(P.prima_di(op["tu"]))
                op["ks"] = [f(P.prima_di(sera(d))) for d in op["notti"]]
        del P
        gc.collect()


def conta(op, doppia=1):
    """Guadagno dell'operazione in frazione del valore della posizione, e la sua strada giorno per giorno."""
    c, lato = op["coppia"], op["lato"]
    compra = op["te"] if lato > 0 else op["tu"]
    diff = float(spese.differenza(c, [compra], [forte(compra)])[0]) * doppia
    se = spese.scarto(c) * (3 if forte(op["te"]) else 1)
    su = spese.scarto(c) * (3 if forte(op["tu"]) else 1)
    if lato > 0:
        entra, esce = op["pe"] * (1 + se) * (1 + diff), op["pu"] * (1 - su)
    else:
        entra, esce = op["pe"] * (1 - se), op["pu"] * (1 + diff) * (1 + su)
    k = op["ku"] / op["ke"]
    lordo = lato * (op["pu"] / op["pe"] - 1) * k
    prezzo = lato * (esce / entra - 1) * k
    inter = spese.notte(c, op["notti"], lato) if op["notti"] else np.array([])
    strada = [lato * (m / entra - 1) * ks / op["ke"] + float(inter[: n + 1].sum()) for n, (m, ks) in enumerate(zip(op["segni"], op["ks"]))]
    return {"lordo": lordo, "spese": lordo - prezzo, "incassati": float(inter[inter > 0].sum()), "pagati": float(inter[inter < 0].sum()),
            "netto": prezzo + float(inter.sum()), "strada": strada + [prezzo + float(inter.sum())], "entra": entra, "inter": inter}


def serie(ops, peso, doppia=1):
    x = pd.Series(0.0, index=CAL)
    for op in ops:
        r = conta(op, doppia)
        giorni = list(op["notti"]) + [giorno_di_scambio(op["tu"])]
        for g, v in zip(giorni, np.diff([0.0] + r["strada"]) * peso):
            i = CAL.searchsorted(g)
            x.iloc[min(i, len(CAL) - 1)] += v
    return x


def righe(ops, peso):
    out = []
    for op in ops:
        r = conta(op)
        out.append({"coppia": op["coppia"], "valuta": VALUTA_DI.get(op["coppia"], ""), "lato": op["lato"], "entrata": op["te"], "uscita": op["tu"],
                    "giorni_di_segnale": op["segnali"], "notti": len(op["notti"]), "uscita_slittata": op["slittata"],
                    **{k: r[k] for k in ("lordo", "spese", "incassati", "pagati", "netto")}, "netto_sul_conto": r["netto"] * peso})
    return pd.DataFrame(out).sort_values(["entrata", "coppia"]).reset_index(drop=True)


def dentro_il_giorno(ops, x):
    """La perdita peggiore dentro il giorno (minimi o massimi al minuto di ogni coppia, sommati: un po' pessimista) e la leva massima."""
    pezzi = {}
    for c in sorted({o["coppia"] for o in ops}):
        base, parti = 0.0, []
        for op in sorted((o for o in ops if o["coppia"] == c), key=lambda o: o["te"]):
            r = conta(op)
            t = pd.DatetimeIndex(op["m_t"])
            p = op["m_p"]
            k = (1 / p) / op["ke"] if c.startswith("USD") else 1.0
            v = op["lato"] * (p / r["entra"] - 1) * k
            cum = np.concatenate([[0.0], np.cumsum(r["inter"])])
            quante = np.searchsorted(np.array([sera(d) for d in op["notti"]], dtype="datetime64[ns]"), t.values.astype("datetime64[ns]"))
            parti.append(pd.Series(base + PESO * (v + cum[quante]), index=t))
            base += PESO * r["netto"]
            parti.append(pd.Series([base], index=pd.DatetimeIndex([op["tu"]])))
        s = pd.concat(parti)
        pezzi[c] = s[~s.index.duplicated(keep="last")]
    tutto = pd.concat(pezzi, axis=1).sort_index().ffill().fillna(0).sum(axis=1)
    g = (tutto.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    minimo = tutto.groupby(g).min()
    prima = x.cumsum().shift(1).fillna(0)
    diff = minimo - prima.reindex(minimo.index, method="ffill")
    ev = sorted([(o["te"], 1) for o in ops] + [(o["tu"], -1) for o in ops])
    n = massimo = 0
    for _, s in ev:
        n += s
        massimo = max(massimo, n)
    return float(diff.min()), str(diff.idxmin().date()), massimo * PESO


def lato_coppia(coppia, segnali):
    zero = pd.Series(0, index=SVILUPPO)
    return (segnali.get(coppia[3:], zero) - segnali.get(coppia[:3], zero)).astype(int)


def registra(nome, testo):
    h = subprocess.run(["git", "-C", "/home/user/agentic_trading_system", "log", "-1", "--format=%h"], capture_output=True, text=True).stdout.strip()
    p, t = VERSIONI.get(nome[0], (0.95, 1))
    with open(QUI / "varianti.csv", "a") as f:
        f.write(f"{pd.Timestamp.now(tz='UTC'):%Y-%m-%dT%H:%M},{nome},{int(round(p * 100))},{t},{h},sì,\"{testo}\"\n")


def main():
    coppie = [c for c in TUTTE if {c[:3], c[3:]} & set(LISTE)]
    assert len(coppie) == 21
    segnali = {n: {v: segnale(v, p).astype(int) for v in LISTE} for n, (p, _) in VERSIONI.items()}
    V, C, saltate = {n: [] for n in VERSIONI}, {}, {}
    for c in coppie:
        P = Prezzi(c)
        C[c], tent = grezze(c, lato_coppia(c, segnali["A"]), 1, P, False)
        saltate[c] = (len(tent), sum(not ok for _, ok in tent))
        if c in VALUTA_DI:
            for n, (p, tenuta) in VERSIONI.items():
                V[n] += grezze(c, lato_coppia(c, segnali[n]), tenuta, P, True)[0]
        del P
        gc.collect()
        print(".", end="", flush=True)
    cambi([o for n in V for o in V[n]] + [o for c in C for o in C[c]])
    # la parte del dollaro, solo descrittiva
    mosse = {id(o): [] for n in V for o in V[n]}
    for d in DOLLARO:
        P = Prezzi(d)
        for n in V:
            for o in V[n]:
                a, b = P.prima_di(o["te"]), P.prima_di(o["tu"])
                mosse[id(o)].append(b / a - 1 if d.startswith("USD") else a / b - 1)
        del P
        gc.collect()

    serie_v = {n: serie(V[n], PESO) for n in V}
    sh_v = [sharpe(serie_v[n]) for n in VERSIONI]
    serie_c = {c: serie(C[c], 1.0) for c in coppie}
    sh_tutte = [sharpe(serie_c[c]) for c in coppie] + sh_v
    ris, per_coppia = {}, []
    for n in VERSIONI:
        x, ops = serie_v[n], V[n]
        vault.controlla_serie(x)
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{n}.csv")
        t = righe(ops, PESO)
        t.to_csv(QUI / f"operazioni_{n}.csv.gz", index=False)
        e = esame(x, sh_v)
        doppia = serie(ops, PESO, 2)
        e2 = esame(doppia, sh_v)
        peggio, quando, leva = dentro_il_giorno(ops, x)
        per_v = {v: float(serie([o for o in ops if o["coppia"] == PRINCIPALE[v]], PESO).sum()) for v in LISTE}
        dol = sum(PESO * float(np.mean(mosse[id(o)])) for o in ops)
        anni_n = t.entrata.dt.year
        ris[n] = {"esame": e, "doppia": {"rendimento_annuo": e2["rendimento_annuo"], "scritta": e2["scritta"], "anni": e2["per_anno"]},
                  "operazioni": len(t), "operazioni_per_anno": anni_n.value_counts().sort_index().to_dict(),
                  "medio_lordo_pb": float(t.lordo.mean() * 1e4), "medio_spese_pb": float(t.spese.mean() * 1e4),
                  "medio_interessi_pb": float((t.incassati + t.pagati).mean() * 1e4), "medio_netto_pb": float(t.netto.mean() * 1e4),
                  "in_guadagno_su_100": float((t.netto > 0).mean() * 100),
                  "conto": {k: float(t[k].sum() * PESO) for k in ("lordo", "spese", "incassati", "pagati", "netto")},
                  "per_valuta": per_v, "quota_valuta": {v: per_v[v] / x.sum() for v in per_v},
                  "giorni": {g: float(x.get(pd.Timestamp(g), 0.0)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
                  "aperte_nei_giorni": {g: [o["coppia"] for o in ops if giorno_di_scambio(o["te"]) <= pd.Timestamp(g) <= giorno_di_scambio(o["tu"])] for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
                  "dentro_il_giorno": peggio, "quando": quando, "leva_massima": leva, "slittate": int(t.uscita_slittata.sum()),
                  "notizie_forti": int(sum(forte(o["te"]) or forte(o["tu"]) for o in ops)),
                  "dollaro_somma": dol, "resto_somma": float(t.lordo.sum() * PESO - dol), "somma_serie": float(x.sum())}
        for v in LISTE:
            c = PRINCIPALE[v]
            oc = [o for o in ops if o["coppia"] == c]
            per_coppia.append(riga_coppia(n, c, oc, PESO, sh_v, saltate=None))
        registra(n, f"{e['scritta']}; rendimento annuo {e['rendimento_annuo']:.5f}; Sharpe {e['sharpe']:.3f}; operazioni {len(t)}")
    for c in coppie:
        per_coppia.append(riga_coppia("A_sola", c, C[c], 1.0, sh_tutte, saltate[c]))
    registra("A_coppie", "lettura in più: la regola A su 21 coppie, una per una, 1 volta il conto (per_coppia.csv)")
    pd.DataFrame(per_coppia).to_csv(QUI / "per_coppia.csv", index=False)
    pd.DataFrame(serie_c).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz")
    (QUI / "risultati.json").write_text(json.dumps(ris, indent=1, default=float) + "\n")
    print()
    for n, r in ris.items():
        e = r["esame"]
        print(n, e["scritta"], f"| annuo {e['rendimento_annuo']:.4%} sh {e['sharpe']:.3f} t {e['t_robusto']:.2f} p {e['probabilita']:.3f}")


def riga_coppia(versione, c, ops, peso, sharpe_tutte, saltate):
    x = serie(ops, peso)
    e = esame(x, sharpe_tutte)
    t = righe(ops, peso) if ops else pd.DataFrame(columns=["spese", "incassati", "pagati", "netto", "lordo"])
    return {"versione": versione, "coppia": c, "operazioni": len(ops), "entrate_tentate": saltate[0] if saltate else "", "entrate_mancate": saltate[1] if saltate else "",
            "rendimento_annuo": e["rendimento_annuo"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"], "probabilita": e["probabilita"],
            "discesa_max": e["discesa_max"], "anni_in_perdita": len(e["anni_in_perdita"]), "passa": e["passa"],
            **{k: float(t[k].sum() * peso) for k in ("lordo", "spese", "incassati", "pagati", "netto")}}


if __name__ == "__main__":
    main()
