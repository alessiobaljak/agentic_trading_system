"""Prova 366 (regole TRECENTOSESSANTASEIESIMA.md): la quota del volume su Coinbase (versione A salvata) come compagna di F5,
F5 con la tendenza e G1, 80/20, giudice `compagna` della 305 con seme 366.

Uso: python3 -W ignore -m research.programma7.trecentosessantaseiesima
"""
from __future__ import annotations

import hashlib
import io
import json
import traceback
import zipfile
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from research.programma6 import asticella as ast
from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305
from research.programma7 import trecentosessantaduesima as m362, trecentosessantaduesima_conto as c362
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.src import lettori as le, prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentosessantaseiesima"
DATI = vault.RADICE / "research" / "data" / "p366"
A_SETT = QUI / "risultati_trecentosessantaduesima" / "settimane_A.csv"
A_OPS = QUI / "risultati_trecentosessantaduesima" / "operazioni_A.csv"
A_GIORNI = QUI / "risultati_trecentosessantaduesima" / "giorni_dettaglio_A.csv"
P257, P289 = QUI / "risultati_duecentocinquantasettesima", QUI / "risultati_duecentottantanovesima"
BASI = {"F5": P257 / "base_F5.csv.gz", "F5T": P289 / "confronto_T1s_F5.csv.gz", "G1": P257 / "base_G1.csv.gz"}
ID, SEME = "trecentosessantaseiesima", 366
EPOCA = date(1970, 1, 1)
G7 = (date(2022, 6, 7) - EPOCA).days
d305.SEME = SEME                                   # il giudice della 305 con il seme di questa prova


def gruppi(c, b):
    out = {}
    for nome, s in (("sotto_-5%", b < -0.05), ("da_-5%_a_0", (b >= -0.05) & (b < 0)), ("da_0_in_su", b >= 0)):
        out[nome] = {"settimane": int(s.sum()), "compagna": float(c[s].mean()), "F5": float(b[s].mean()),
                     "miscela": float((0.8 * b + 0.2 * c)[s].mean()), "compagna_in_guadagno": float((c[s] > 0).mean())}
    return out


def serie_controllo(c):
    """(senza UNFI, senza la settimana migliore, senza entrambe) e contributo di UNFI."""
    o, g = pd.read_csv(A_OPS), pd.read_csv(A_GIORNI).set_index("giorno")
    lun = (g.index.to_numpy() + 3) // 7 * 7 - 3
    w = (1 + g["netto"]).groupby(lun).prod() - 1
    assert np.allclose(w.reindex(c.index), c, atol=1e-9), "il dettaglio dei giorni non rifà la serie salvata"
    contr = pd.Series(0.0, index=c.index)
    u = o[o["moneta"].str.startswith("UNFIUSDT")]
    for x in u.itertuples():
        giorni = range(x.entrata, max(x.uscita, x.entrata + 1))
        for d in giorni:
            L = (d + 3) // 7 * 7 - 3
            if L in contr.index:
                contr[L] += x.pnl / len(giorni) / g["conto"].get(L - 1, c362.CAPITALE)
    su = c - contr
    sm = c.copy()
    sm[c.idxmax()] = 0.0
    se = su.copy()
    se[su.idxmax()] = 0.0
    info = {"operazioni_UNFI": int(len(u)), "pnl_UNFI_usdt": float(u["pnl"].sum()), "contributo_somma_settimane": float(contr.sum()),
            "settimana_migliore": str(EPOCA + timedelta(int(c.idxmax()))), "settimana_migliore_netto": float(c.max())}
    return {"senza_UNFI": su, "senza_settimana_migliore": sm, "senza_UNFI_e_migliore": se}, info


def rifai_A():
    """Rifà il conto di A con lo stesso codice e coglie le quantità tenute il 6 e il 7 giugno 2022."""
    mk = c362.Mercato()
    presi, originale = {}, c362._operazioni

    def spia(mk_, i, ver, prima_q, q, *a):
        if i + mk_.t0 in (G7 - 1, G7):
            presi[i + mk_.t0] = q.copy()
        return originale(mk_, i, ver, prima_q, q, *a)

    c362._operazioni = spia
    try:
        r = c362.simula(mk, "A", c362.scelte(mk, "A"))
    finally:
        c362._operazioni = originale
    return mk, r, presi


def minuti_unfi():
    """1440 x 4 (apertura, massimo, minimo, chiusura) del 7 giugno 2022."""
    r = le.minuti("UNFIUSDT", "2022-06")
    if r is not None and G7 in r[0]:
        return r[1][list(r[0]).index(G7)].astype(float), "in casa"
    DATI.mkdir(parents=True, exist_ok=True)
    url = "https://data.binance.vision/data/futures/um/daily/klines/UNFIUSDT/1m/UNFIUSDT-1m-2022-06-07.zip"
    f = DATI / "UNFIUSDT-1m-2022-06-07.zip"
    if not f.exists():
        q = requests.get(url, timeout=60, headers={"User-Agent": "ricerca"})
        q.raise_for_status()
        f.write_bytes(q.content)
    z = zipfile.ZipFile(io.BytesIO(f.read_bytes()))
    x = pd.read_csv(z.open(z.namelist()[0]), header=None)
    x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype({0: "int64"})
    i = (x[0].to_numpy() // 60_000 - G7 * 1440).astype(int)
    out = np.full((1440, 4), np.nan)
    out[i] = x[[1, 2, 3, 4]].to_numpy(float)
    return out, "scaricato, sha256 " + hashlib.sha256(f.read_bytes()).hexdigest()


def sette_giugno(mk, r, presi):
    q, i = presi[G7], G7 - mk.t0
    d = r["giorni"].set_index("giorno")
    E0, netto_lun, netto_mar = d.loc[G7 - 1, "conto"], d.loc[G7 - 1, "netto"], d.loc[G7, "netto"]
    mnt, fonte = minuti_unfi()
    u = mk.nomi.index("UNFIUSDT")
    ore_idx = np.arange(G7 * 24, (G7 + 1) * 24)
    chiusa, precedente, fund = np.zeros((24, mk.N)), np.zeros((24, mk.N)), np.zeros(1440)
    for j in np.flatnonzero(q):
        o = le.ore(mk.nomi[j])
        c0 = mk.pan["close"][i - 1, j]
        s = o["close"].reindex(ore_idx).ffill().fillna(c0).to_numpy()
        chiusa[:, j] = q[j] * (s - c0)
        precedente[:, j] = q[j] * (np.r_[c0, s[:-1]] - c0)
        f = le.funding(mk.nomi[j])
        mm = ((f["ts"].to_numpy() + 30_000) // 60_000).astype(np.int64)
        for t, tasso in zip(mm, f["tasso"].to_numpy(float)):
            if G7 * 1440 < t < (G7 + 1) * 1440:
                fund[t - G7 * 1440:] += q[j] * tasso * o["open"].get(t // 60, np.nan)
    c0u = mk.pan["close"][i - 1, u]
    righe = {}
    for nome, alt in (("ora_in_corso", chiusa), ("ora_chiusa", precedente)):
        altre = np.repeat(alt.sum(1) - alt[:, u], 60)
        for prezzo, px in (("chiusura_minuto", mnt[:, 3]), ("peggiore_minuto", mnt[:, 1] if q[u] < 0 else mnt[:, 2])):
            p = pd.Series(px).ffill().fillna(c0u).to_numpy()
            S = (E0 + altre + q[u] * (p - c0u) - fund) / E0          # fetta di A rispetto alla mezzanotte
            righe[f"{nome}_{prezzo}"] = S
    unfi = q[u] * (pd.Series(mnt[:, 3]).ffill().to_numpy() - c0u) / E0
    S = righe["ora_in_corso_chiusura_minuto"]
    k = int(np.nanargmin(S))
    out = {"fonte_minuti": fonte, "lato_UNFI": int(np.sign(q[u])), "peso_UNFI_a_mezzanotte": float(abs(q[u]) * c0u / E0),
           "prezzo_UNFI_mezzanotte": float(c0u), "UNFI_massimo_del_giorno": float(np.nanmax(mnt[:, 1])), "UNFI_chiusura": float(mnt[-1, 3]),
           "ora_del_minimo": f"{k // 60:02d}:{k % 60:02d}", "UNFI_nel_punto_peggiore": float(unfi[k]),
           "netto_A_del_giorno_nel_conto": float(netto_mar), "netto_A_del_6_giugno": float(netto_lun), "basi": {}}
    out["fetta_A"] = {n: {"minimo": float(x.min() - 1), "fine_giorno": float(x[-1] - 1)} for n, x in righe.items()}
    for b, f in BASI.items():
        bg = pd.read_csv(f).set_index("giorno")["rendimento"]
        wb, wa = 0.8 * (1 + bg[G7 - 1]), 0.2 * (1 + netto_lun)
        out["basi"][b] = {"peso_compagna_a_mezzanotte": float(wa / (wa + wb)),
                          "miscela": {n: {"minimo": float(wa / (wa + wb) * (x.min() - 1)), "fine_giorno": float(wa / (wa + wb) * (x[-1] - 1))}
                                      for n, x in righe.items()}}
    pd.DataFrame({"minuto": np.arange(1440), **{n: x - 1 for n, x in righe.items()}}).to_csv(RIS / "minuti_7_giugno.csv", index=False, float_format="%.6g")
    return out


def main():
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    c = pd.read_csv(A_SETT).set_index("settimana")["netto"].reindex(d295.LUNEDI)
    assert len(c) == 208 and not c.isna().any(), (len(c), int(c.isna().sum()))
    vault.controlla_serie(c, "settimane")
    q = quota(vault.pannello_sviluppo(), pd.Index(d295.LUNEDI), False)
    basi = {n: d295.base_settimane(f) for n, f in BASI.items()}
    controlli, info = serie_controllo(c)
    out = {"commit": cm, "seme": SEME, "basi": {}, "controlli": info}
    for n, b in basi.items():
        r = d305.compagna(c, b, q)
        r["correlazione"] = float(np.corrcoef(b, c)[0, 1])
        r["sharpe_miscela_70_30"] = r["miscela_70_30"]["sharpe"]
        r["guadagno_composto_per_anno"] = {a: float(v - r["base"]["per_anno"][a]) for a, v in r["miscela"]["per_anno"].items()}
        r["senza"] = {}
        for nome, s in controlli.items():
            x = d305.compagna(s, b, q)
            r["senza"][nome] = {"sharpe_miscela": x["miscela"]["sharpe"], "guadagno_sharpe": x["guadagno_sharpe"], "discesa": x["miscela"]["discesa"],
                                "composto": x["miscela"]["composto"], "p95_caso": x["p95_caso"], "passa": x["passa"],
                                "per_anno": x["miscela"]["per_anno"]}
        out["basi"][n] = r
        pd.DataFrame({"settimana": c.index, "netto": (0.8 * b + 0.2 * c).to_numpy()}).to_csv(
            RIS / ("settimane_A.csv" if n == "F5" else f"miscela_{n}.csv"), index=False)
    out["gruppi_F5"] = gruppi(c, basi["F5"])
    quante = sum(r["passa"] for r in out["basi"].values())
    primo = out["gruppi_F5"]["sotto_-5%"]["compagna"] > 0
    out["esame"] = {"basi_che_passano": int(quante), "F5_passa": out["basi"]["F5"]["passa"], "primo_gruppo_positivo": bool(primo),
                    "passa": bool(out["basi"]["F5"]["passa"] and quante >= 2 and primo)}
    out["compagna_sola"] = {"sharpe": sharpe(c), "composto": comp(c), "discesa_settimanale": disc(c), "per_anno": ast.per_anno_composto(c)}
    salva = lambda: (RIS / "misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")
    salva()
    for n, r in out["basi"].items():
        prove.registra(ID, f"A-{n}", {"base": n, "compagna": "362 A", "quota": 0.2}, "settimane", 208,
                       {k: r[k] for k in ("base", "base_piu_btc", "miscela", "guadagno_sharpe", "p95_caso", "correlazione", "a_sharpe_piu_0_10",
                                          "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso")},
                       "passa" if r["passa"] else "no", note="miscela 80/20; codice non ancora committato", seme=SEME, commit=cm)
    prove.registra(ID, "A", {"quota": 0.2, "basi": list(BASI)}, "settimane", 208, out["esame"] | {"primo_gruppo_media": out["gruppi_F5"]["sotto_-5%"]["compagna"]},
                   "passa" if out["esame"]["passa"] else "no", note="esame della prova; codice non ancora committato", seme=SEME, commit=cm)
    mk, r, presi = rifai_A()
    s = c362.settimane(r["giorni"])
    assert np.allclose(s.reindex(c.index), c, atol=1e-9), "il conto di A rifatto non è quello salvato"
    d, o = r["giorni"], r["ops"]
    out["conto_A"] = {"operazioni": len(o), "spese_usdt": float(d["spese_usdt"].sum()), "funding_usdt": float(d["funding_usdt"].sum()),
                      "costo_medio_lato": float(d["spese_usdt"].sum() / r["turno"])}
    salva()
    out["sette_giugno"] = sette_giugno(mk, r, presi)
    salva()
    for n, x in out["basi"].items():
        print(n, "passa" if x["passa"] else "NO", "".join(str(int(x[k])) for k in ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso")),
              "SR %.3f/%.3f/%.3f" % (x["base"]["sharpe"], x["base_piu_btc"]["sharpe"], x["miscela"]["sharpe"]),
              "disc %.3f/%.3f/%.3f" % (x["base"]["discesa"], x["base_piu_btc"]["discesa"], x["miscela"]["discesa"]), "p95 %.3f" % x["p95_caso"])
    print(out["esame"], {k: round(v["compagna"], 5) for k, v in out["gruppi_F5"].items()})


if __name__ == "__main__":
    try:
        main()
    except Exception:
        prove.registra(ID, "errore", {"variante": "A"}, "settimane", 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
