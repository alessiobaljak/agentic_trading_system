"""Prova 290 (DUECENTONOVANTESIMA.md, con «Chiuso prima del calcolo»): smettere di aspettare il prezzo quando scappa, sugli ordini del lunedì di F5
(e di F5 con la tendenza e il tetto al 50%). Misura dell'esecuzione: regole fisse, nessun caso (seme non usato). Solo dal 4 gennaio 2021 al 30 dicembre 2024.

Uso: python3 -m research.programma7.duecentonovantesima
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import cinquantaseiesima as cs, cinquantunesima as cu, ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
from research.programma6.motore import MAKER, TAKER
from research.programma7 import duecentosettantottesima as d278, duecentottantaduesima as d282
from research.programma7.duecentosettantacinquesima import pesi_sm
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentonovantesima"
ID = "duecentonovantesima"
SCALA = "lunedì, candele da 1 minuto dalle 00:00 alle 01:00 UTC"
DATI = QUI.parent / "data" / "minuti_lunedi" / "minuti_2021-01-04_2024-12-30.npz"
N_FILE = 12757
ULTIMO = vault.GIORNO_FINE - 1                                  # 30 dicembre 2024
LEVA, TETTO = 1.5, 0.50
VARIANTI = {"S25": ("soglia", 0.0025), "S50": ("soglia", 0.005), "S100": ("soglia", 0.01), "A15": ("attesa", 15), "A30": ("attesa", 30)}
TUTTE = ["base", *VARIANTI, "subito"]
FAMIGLIE = ("F5", "F5T50")


def pesi(pan):
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    w5 = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, lun), np.nan), ps["U"], sig)
    wt = pesi_sm(w5, sig, d278.tendenze278(pan, lun)["T1"], "s")[0]
    return ps, {"F5": w5, "F5T50": d282.tetto(wt, TETTO)[0]}


def allunga(pan):
    """7 righe vuote dopo il 31 dicembre 2024, solo per avere il lunedì 30 dicembre (nessun dato del periodo chiuso)."""
    n, out = pan["close"].shape[0], {}
    for k, v in pan.items():
        if isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == n:
            pad = np.zeros((7,) + v.shape[1:], dtype=v.dtype)
            if v.dtype.kind == "f" and k != "funding":
                pad[:] = np.nan
            out[k] = np.concatenate([v, pad])
        else:
            out[k] = v
    return out


def ordini():
    """Una riga per variazione di peso del lunedì (al 300%, senza stop) delle due famiglie."""
    pan = vault.pannello_sviluppo()
    ps, W = pesi(allunga(pan))
    costo = sc.costi_moneta(ps["simboli"])
    righe = []
    for fam in FAMIGLIE:
        D = cu.variazioni(LEVA * W[fam], ps["R"])
        for w, j in zip(*np.nonzero(np.abs(D) > 1e-9)):
            g = int(ps["lunedi"][w])
            if se.INIZIO <= g <= ULTIMO:
                righe.append((fam, g, ps["simboli"][j], sc.simbolo_base(ps["simboli"][j])[0], float(D[w, j]), float(costo[j])))
    return pd.DataFrame(righe, columns=["fam", "lunedi", "colonna", "moneta", "d", "costo"])


def minuti(attesa_massima_s=420):
    """I minuti scaricati dalla sessione principale: si aspetta che ci siano tutte le coppie."""
    fine = time.time() + attesa_massima_s
    while True:
        try:
            z = np.load(DATI, allow_pickle=False)
            if len(z["lunedi"]) >= N_FILE:
                return {(int(a), str(b)): (int(c), o) for a, b, c, o in zip(z["lunedi"], z["moneta"], z["stato"], z["ohlc"])}
        except (OSError, ValueError, KeyError):
            pass
        if time.time() > fine:
            raise RuntimeError("i dati da 1 minuto non sono completi: mi fermo")
        time.sleep(15)


def apertura_da(o, k):
    """La prima apertura esistente dal minuto k al 60; None se non ce n'è."""
    x = o[k:, 0]
    x = x[np.isfinite(x)]
    return float(x[0]) if len(x) else None


def esito(o, compra, tipo, par):
    """(eseguito a p0 con il limite?, prezzo a mercato o None, scattato prima della fine dell'ora?). None se i dati non bastano."""
    p0 = o[0, 0]
    verso = 1.0 if compra else -1.0
    fine = par if tipo == "attesa" else 60
    for m in range(fine):
        if not np.isfinite(o[m, 3]):
            continue
        if tipo == "soglia" and verso * (o[m, 3] / p0 - 1) >= par - 1e-12:
            p = apertura_da(o, m + 1)
            return None if p is None else (False, p, m + 1 < 60)
        if (o[m, 2] < p0) if compra else (o[m, 1] > p0):
            return True, None, False
    p = apertura_da(o, fine)
    return None if p is None else (False, p, tipo == "attesa")


def spese_ordine(voce, compra, costo):
    """Per ogni variante: (costo per unità, con lo scarto triplo, eseguito a p0, scattato); e se i dati mancano."""
    stato, o = voce
    scarto = costo - TAKER
    ok = stato == 200 and np.isfinite(o[0, 0])
    out = {}
    if ok:
        verso, p0 = (1.0 if compra else -1.0), o[0, 0]
        for nome, (tipo, par) in {"base": ("attesa", 60), **VARIANTI}.items():
            r = esito(o, compra, tipo, par)
            if r is None:
                ok = False
                break
            preso, p, scatto = r
            if preso:
                out[nome] = (MAKER, MAKER, True, False)
            else:
                mosso = verso * (p / p0 - 1)
                out[nome] = (costo + mosso, TAKER + 3 * scarto + mosso, False, scatto and nome != "base")
    if not ok:
        out = {n: (costo, TAKER + 3 * scarto, False, False) for n in ("base", *VARIANTI)}
    out["subito"] = (costo, TAKER + 3 * scarto, False, False)
    return out, not ok


def base_ore(d):
    """La base con le candele da 1 ora (`cinquantaseiesima.costo_limite`), come nella misura già fatta."""
    ore, out = {}, []
    for r in d.itertuples():
        if r.colonna not in ore:
            ore[r.colonna] = vault.ore_sviluppo(r.colonna)
        b, h, c = ore[r.colonna], r.lunedi * 24, r.costo
        if not b.empty and h in b.index and h + 1 in b.index and np.isfinite(b.loc[[h, h + 1], ["open", "high", "low"]].to_numpy(float)).all():
            c, _ = cs.costo_limite(b.at[h, "open"], b.at[h, "high"], b.at[h, "low"], b.at[h + 1, "open"], r.d > 0, r.costo)
        out.append(abs(r.d) * c)
    return np.array(out)


def t_semplice(x):
    return float(x.mean() / x.std(ddof=1) * np.sqrt(len(x)))


def t_robusto(x, ritardi=4):
    """Newey e West con 4 ritardi."""
    y = np.asarray(x, float) - np.mean(x)
    n = len(y)
    v = y @ y / n
    for L in range(1, ritardi + 1):
        v += 2 * (1 - L / (ritardi + 1)) * (y[L:] @ y[:-L]) / n
    return float(np.mean(x) / np.sqrt(v / n))


def main():
    RIS.mkdir(exist_ok=True)
    d = ordini()
    M = minuti()
    mancano = [(g, s) for g, s in zip(d.lunedi, d.moneta) if (g, s) not in M]
    if mancano:
        raise RuntimeError(f"{len(mancano)} ordini senza voce nel file dei minuti, per esempio {mancano[:5]}: mi fermo")
    ris = [spese_ordine(M[(r.lunedi, r.moneta)], r.d > 0, r.costo) for r in d.itertuples()]
    d["manca"] = [m for _, m in ris]
    for n in TUTTE:
        d[n] = [abs(x) * v[n][0] for x, (v, _) in zip(d.d, ris)]
        d[n + "_triplo"] = [abs(x) * v[n][1] for x, (v, _) in zip(d.d, ris)]
        d[n + "_preso"] = [v[n][2] for v, _ in ris]
        d[n + "_scatto"] = [v[n][3] for v, _ in ris]
    d["ore"] = base_ore(d)
    d["anno"] = pd.to_datetime(d.lunedi, unit="D").dt.year
    stati = pd.Series([M[k][0] for k in set(zip(d.lunedi, d.moneta))]).value_counts().to_dict()

    # il cancello
    f5 = d[d.fam == "F5"]
    canc = {"base_1_minuto": float(f5.base.sum()), "base_1_ora": float(f5.ore.sum())}
    canc["differenza"] = abs(canc["base_1_minuto"] - canc["base_1_ora"]) / canc["base_1_ora"]
    canc["passa"] = canc["differenza"] <= 0.05
    t = d[d.fam == "F5T50"]
    canc["F5T50_differenza_accanto"] = abs(float(t.base.sum() - t.ore.sum())) / float(t.ore.sum())
    out = {"ordini": d.fam.value_counts().to_dict(), "lunedi": int(d.lunedi.nunique()), "stati_dei_file": {int(k): int(v) for k, v in stati.items()},
           "ordini_senza_dati": d.groupby("fam").manca.sum().astype(int).to_dict(), "cancello": canc}
    prove.registra(ID, "cancello", {"prova": 290, "controllo": "base a 1 minuto contro 1 ora, F5 2021-2024"}, SCALA, int((d.fam == "F5").sum()), canc,
                   "passa" if canc["passa"] else "non passa")
    if not canc["passa"]:
        (RIS / "esame.json").write_text(json.dumps(out, indent=1))
        print("IL CANCELLO NON PASSA, mi fermo:", canc)
        return

    sett, tab = {}, {}
    for fam, x in d.groupby("fam"):
        s = x.groupby("lunedi")[[c for n in TUTTE for c in (n, n + "_triplo")]].sum()
        vault.controlla_serie(s, "giorni")
        s.to_csv(RIS / f"spese_lunedi_{fam}.csv")
        sett[fam] = s
        anno = pd.to_datetime(s.index, unit="D").year
        tab[fam] = {}
        for n in TUTTE:
            mancati = x[~x[n + "_preso"]] if n != "subito" else x
            tab[fam][n] = {"2021": float(s[n][anno == 2021].sum()), "2022_2024": float(s[n][anno >= 2022].sum()),
                           **{str(a): float(s[n][anno == a].sum()) for a in (2022, 2023, 2024)},
                           "triplo_2022_2024": float(s[n + "_triplo"][anno >= 2022].sum()),
                           "lunedi_peggiore_2022_2024": float(s[n][anno >= 2022].max()),
                           "spesa_dei_mancati_2022_2024": float(mancati[mancati.anno >= 2022][n].sum()),
                           "mancati_2022_2024": int((mancati.anno >= 2022).sum()),
                           "scattati_2022_2024": int(x[x.anno >= 2022][n + "_scatto"].sum()),
                           "scattati_che_la_base_prendeva_2022_2024": int((x[x.anno >= 2022][n + "_scatto"] & x[x.anno >= 2022]["base_preso"]).sum()),
                           "eseguiti_a_p0_2022_2024": float(x[x.anno >= 2022][n + "_preso"].mean())}
    scelta = min(VARIANTI, key=lambda n: tab["F5"][n]["2021"])
    punti = {}
    for n in VARIANTI:                                                   # i sei punti decidono solo per la scelta; per le altre sono accanto
        s = sett["F5"][sett["F5"].index >= sc.giorno(2022, 1, 3)]
        diff = s.base - s[n]
        togli = diff.nlargest(5).index
        a, b = tab["F5"][n], tab["F5"]["base"]
        p = {"1_risparmio": 1 - a["2022_2024"] / b["2022_2024"], "3_base_senza_5": float(s.base.drop(togli).sum()), "3_variante_senza_5": float(s[n].drop(togli).sum()),
             "4_t": t_semplice(diff), "4_t_robusto": t_robusto(diff), "5_triplo_base": b["triplo_2022_2024"], "5_triplo_variante": a["triplo_2022_2024"],
             "6_F5T50_base": tab["F5T50"]["base"]["2022_2024"], "6_F5T50_variante": tab["F5T50"][n]["2022_2024"], "lunedi_2022_2024": len(s)}
        p["esiti"] = [bool(p["1_risparmio"] >= 0.15), all(a[str(y)] < b[str(y)] for y in (2022, 2023, 2024)), bool(p["3_variante_senza_5"] < p["3_base_senza_5"]),
                      bool(p["4_t"] >= 2), bool(p["5_triplo_variante"] < p["5_triplo_base"]), bool(p["6_F5T50_variante"] < p["6_F5T50_base"])]
        punti[n] = p
    out.update({"tabella": tab, "scelta_sul_2021": scelta, "punti": punti, "passa": all(punti[scelta]["esiti"])})
    (RIS / "esame.json").write_text(json.dumps(out, indent=1))
    for n in TUTTE:
        for fam in FAMIGLIE:
            x = tab[fam][n]
            esito_ = "accanto" if n in ("base", "subito") or fam != "F5" else (("passa" if out["passa"] else "non passa") if n == scelta else "non scelta")
            prove.registra(ID, f"{n}_{fam}", {"prova": 290, "variante": n, "famiglia": fam, "periodo": "2021-01-04..2024-12-30"}, SCALA,
                           int((d.fam == fam).sum()), {k: x[k] for k in ("2021", "2022_2024", "2022", "2023", "2024", "triplo_2022_2024")}, esito_)
    print("cancello", {k: round(float(v), 4) for k, v in canc.items()}, "senza dati", out["ordini_senza_dati"], "stati", out["stati_dei_file"])
    for n in TUTTE:
        print(n, " | ".join(f"{fam} 2021 {100 * tab[fam][n]['2021']:.2f}% 22-24 {100 * tab[fam][n]['2022_2024']:.2f}%" for fam in FAMIGLIE))
    print("scelta", scelta, "punti", punti[scelta]["esiti"], "passa", out["passa"], {k: round(v, 4) for k, v in punti[scelta].items() if isinstance(v, float)})


if __name__ == "__main__":
    main()
