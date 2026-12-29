"""Prova 302 sul periodo chiuso (TRECENTODUESIMA.md, ultima sezione, regole f1f3fb5 e criterio corretto b756697, che decide; apertura in research/vault/aperture.json).
SQ-C, F5TB e F5 con il codice della prova: `trecentoduesima.pesi` e `parita_e_cancello` (296, 275, 278, 282), `d257.periodi_F5`,
`d275.simula` e `d275.metriche` (motore orario, 300%, stop orario, spese, funding), importati e non modificati.
Qui solo: il contesto F5 sul periodo aperto (come `duecentottantaduesima_chiuso.contesto_aperto`), le due funzioni che hanno il numero
208 (settimane dello sviluppo) scritto dentro, ripetute dal loro stesso testo con il numero di settimane di adesso, e le misure dal
30 dicembre 2024 con il capitale riportato a 1. Come nella 282, il motore parte dal 4 gennaio 2021 (lo stato dello stop viene dal passato).

Modi (dalla radice del repo, `python3 -m research.programma7.trecentoduesima_chiuso <modo>`):
  sviluppo  rifà F5, F5TB e SQ-C fino al 29 dicembre 2024 e li confronta con i file salvati della prova. Non registra niente.
  scarica   candele a 1 ora che mancano nel 2025-2026 per le monete di F5, con `programma6.scarico_ore` (nessun rendimento).
  chiuso    il calcolo sul periodo aperto (una volta).
  confronto282  dopo il calcolo: spiega i giorni diversi dalla 282.
"""
from __future__ import annotations

import inspect
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentonovantaseiesima as d296
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import trecentoduesima as p

PROVA = 302
ID = "trecentoduesima_chiuso"
RIS = p.RIS
INIZIO_CHIUSO = 20087          # lunedì 30 dicembre 2024
FINE_CHIUSO = 20814            # domenica 27 dicembre 2026
SERIE = ("F5", "F5TB", "SQ-C")
RIS282 = p.QUI / "risultati_duecentottantaduesima_chiuso"
FILE282 = {"F5": "giorni_F5_R_chiuso.csv.gz", "F5TB": "giorni_F5T_B_chiuso.csv.gz"}


def data(g):
    return str(pd.Timestamp(int(g) * 86400, unit="s").date())


def _con_le_settimane(modulo, funzione, sostituzioni):
    """La stessa funzione dal suo testo, con le sole sostituzioni date (il numero 208 dello sviluppo)."""
    src = inspect.getsource(getattr(modulo, funzione))
    for vecchio, nuovo, volte in sostituzioni:
        assert src.count(vecchio) == volte, (funzione, vecchio, src.count(vecchio))
        src = src.replace(vecchio, nuovo)
    ns = dict(vars(modulo))
    exec(compile(src, funzione, "exec"), ns)
    return ns[funzione]


periodi_F5 = _con_le_settimane(d257, "periodi_F5", [("assert len(righe) == 208 and righe[0] + 207 == righe[-1], len(righe)",
                                                     "assert righe[0] + len(righe) - 1 == righe[-1], len(righe)", 1)])


def contesto_aperto():
    """Il contesto di `d296.contesto` (solo F5) con pannello e ore del periodo aperto. Prima si controlla l'apertura scritta."""
    from research.src import vault
    vault._deve_essere_aperto(PROVA)
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    pan = vault.pannello_aperto(PROVA)
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_aperte(PROVA, s)
        return cache[s]

    simboli = pan["simboli"]
    costo = sc.costi_moneta(simboli)
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig_s), -se.funding_7(pan, lun), np.nan), ps["U"], sig_s)
    # solo le settimane fino a domenica 27 dicembre 2026
    n = int((ps["lunedi"] + 6 <= FINE_CHIUSO).sum())
    ps = {**ps, "lunedi": ps["lunedi"][:n], "U": ps["U"][:n], "R": ps["R"][:n], "F": ps["F"][:n]}
    lun, sig_s, W5 = lun[:n], sig_s[:n], W5[:n]
    ctx5 = {"W5": W5, "R": ps["R"], "F": ps["F"], "simboli": simboli, "costo": costo, "lunedi": ps["lunedi"], "ore": ore}
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    giorni = np.arange(se.INIZIO, int(ps["lunedi"][-1]) + 7, dtype=np.int64)
    assert len(giorni) == 7 * len(righe)
    return {"pan": pan, "ps": ps, "ore": ore, "simboli": simboli, "costo": costo, "ctx5": ctx5, "W5": W5, "sig_s": sig_s, "lun": lun,
            "r0": int(righe[0]), "giorni": giorni}


def corsa(cx, W, periodi):
    """Come `d296.corsa` per il lunedì, senza il controllo che la serie resti nello sviluppo."""
    P = periodi({**cx, "ctx5": {**cx["ctx5"], "W5": W}})
    s = d275.simula(P, None, True, "giusto")
    m, rg, _ = d275.metriche(s, cx["giorni"], None)
    m["senza_candele"] = {k: v for k, v in P["stat"].items() if k in ("coppie", "totale", "quota_peso_senza_candele", "ordini")}
    return s, m, rg


# ------------------------------------------------------------------------------------------------------------- sviluppo
def sviluppo() -> int:
    from research.src import vault
    vault._deve_essere_aperto(PROVA)
    cx = d296.contesto()
    fin = p.pesi(cx)[0]
    salvato = json.loads((RIS / "riepilogo.json").read_text())["misure"]
    out = {"commit": d275.commit()}
    for n in SERIE:
        s, m, rg = corsa(cx, fin[n], periodi_F5)          # la funzione ripetuta dal testo
        _, m0, rg0 = d296.corsa(cx, "lunedi", fin[n])     # quella originale della prova
        f = pd.read_csv(RIS / f"giorni_{n}.csv.gz")
        assert (f["giorno"].to_numpy() == cx["giorni"]).all()
        out[n] = {"composto": m["rendimento_composto"], "composto_salvato": salvato[n]["rendimento_composto"],
                  "scarto_massimo_giorno_dal_salvato": float(np.abs(rg - f["rendimento"].to_numpy()).max()),
                  "scarto_dalla_funzione_originale": float(np.abs(rg - rg0).max()), "sharpe_365": m["sharpe_365"],
                  "discesa_oraria": m["discesa_con_chiusure_orarie"]}
        out[n]["regge"] = bool(out[n]["scarto_massimo_giorno_dal_salvato"] < 1e-9 and out[n]["scarto_dalla_funzione_originale"] == 0.0)
        print(n, f"comp {m['rendimento_composto']:+.4f} salvato {salvato[n]['rendimento_composto']:+.4f} scarto {out[n]['scarto_massimo_giorno_dal_salvato']:.1e} regge {out[n]['regge']}")
    out["regge"] = all(out[n]["regge"] for n in SERIE)
    (RIS / "vault_controllo_sviluppo.json").write_text(json.dumps(out, indent=1, default=d275.conv))
    return 0 if out["regge"] else 1


# ------------------------------------------------------------------------------------------------------------- dati
def mancanti(cx):
    """(settimana, moneta) di F5 nel 2025-2026 senza le candele a 1 ora fino all'ultima ora della settimana."""
    W, lun = cx["W5"], cx["ps"]["lunedi"]
    out = []
    for k in np.flatnonzero(lun >= INIZIO_CHIUSO):
        for j in np.flatnonzero(W[k]):
            s = cx["simboli"][j]
            o = cx["ore"](s)
            ore = np.arange(lun[k] * 24, (lun[k] + 7) * 24)
            n = 0 if o.empty else int(np.isfinite(o["close"].reindex(ore).to_numpy(float)).sum())
            if n < 168:
                out.append((int(lun[k]), s, n))
    return out


def scarica() -> int:
    from research.programma6 import scarico_ore, seconda as sc
    cx = contesto_aperto()
    prima = mancanti(cx)
    monete = sorted({sc.simbolo_base(s)[0] for _, s, _ in prima})
    print(f"ultimo giorno {data(cx['giorni'][-1])}; monete-settimana senza tutte le ore: {len(prima)}, monete {len(monete)}")
    if monete:
        os.environ["P6_IMPRONTE"] = str(RIS)
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            scarico_ore.main(monete)
        (RIS / "scarico_ore.json").replace(RIS / "vault_scarico_ore.json")
    cx = contesto_aperto()
    dopo = mancanti(cx)
    (RIS / "vault_ore_mancanti.json").write_text(json.dumps({"ultimo_giorno": data(cx["giorni"][-1]),
        "prima": [[data(a), b, c] for a, b, c in prima], "dopo": [[data(a), b, c] for a, b, c in dopo]}))
    ultime = [(data(a), b, c) for a, b, c in dopo if a >= cx["ps"]["lunedi"][-3]]
    print(f"dopo: {len(dopo)} (a zero ore {sum(c == 0 for *_, c in dopo)}); nelle ultime 3 settimane {len(ultime)}: {ultime[:8]}")
    return 0


# ------------------------------------------------------------------------------------------------------------- chiuso
def misure(s, rg_tutti, giorni, i0):
    E = s["E"]
    E2 = E[i0:] / E[i0 - 1]
    rg = rg_tutti[i0:]
    g = giorni[i0:]
    d = pd.to_datetime(g * 86400, unit="s")
    anno, mese = d.year.to_numpy(), d.strftime("%Y-%m").to_numpy()
    X = np.concatenate([[1.0], s["Xh"][i0 * 24:] / E[i0 - 1]])
    Eg = np.concatenate([[1.0], E2])
    return {"giorni": int(len(rg)), "composto": float(E2[-1] - 1), "per_anno": {int(a): float(np.prod(1 + rg[anno == a]) - 1) for a in (2025, 2026)},
            "resto_2024_dal_30_dicembre": float(np.prod(1 + rg[anno == 2024]) - 1),
            "per_mese": {m: float(np.prod(1 + rg[mese == m]) - 1) for m in sorted(set(mese))},
            "sharpe_365": float(rg.mean() / rg.std(ddof=1) * math.sqrt(365)),
            "discesa_con_chiusure_orarie": float((X / np.maximum.accumulate(X) - 1).min()),
            "discesa_fine_giorno": float((Eg / np.maximum.accumulate(Eg) - 1).min()), "giorni_fermi": int((rg == 0).sum()),
            "stop_nel_periodo": [(data(e["giorno"]), e["ora"]) for e in s["eventi"] if e["giorno"] >= INIZIO_CHIUSO],
            "stop_prima": [(data(e["giorno"]), e["ora"]) for e in s["eventi"] if e["giorno"] < INIZIO_CHIUSO]}, rg, E2


def chiuso() -> int:
    from research.src import prove, vault
    vault._deve_essere_aperto(PROVA)
    t0 = time.time()
    cm = d275.commit()
    cx = contesto_aperto()
    giorni = cx["giorni"]
    i0 = int(np.flatnonzero(giorni == INIZIO_CHIUSO)[0])
    ultimo = data(giorni[-1])
    fin, pre, T1, forte, _ = p.pesi(cx)
    n = len(cx["ps"]["lunedi"]) - cx["r0"]
    parita = _con_le_settimane(p, "parita_e_cancello", [("slice(r0, r0 + 208)", f"slice(r0, r0 + {n})", 1),
                                                        ("range(r0, r0 + 208)", f"range(r0, r0 + {n})", 1)])
    par, _ = parita(cx, fin, pre, T1, forte)
    if max(par.values()) > 1e-12:
        print("PARITA' NON PASSA: mi fermo", par)
        return 1
    dev = json.loads((RIS / "riepilogo.json").read_text())["misure"]
    ser, out = {}, {"commit": cm, "dal": data(INIZIO_CHIUSO), "al": ultimo, "settimane": int((cx["ps"]["lunedi"] >= INIZIO_CHIUSO).sum()),
                    "parita": par, "serie": {}}
    for nome in SERIE:
        s, m, rg = corsa(cx, fin[nome], periodi_F5)
        mm, rgc, E2 = misure(s, rg, giorni, i0)
        mm["senza_candele_dal_2021"] = m["senza_candele"]
        out["serie"][nome] = mm
        ser[nome] = (rgc, E2)
        # il 2021-2024 rifatto dentro la corsa continua, contro il file dello sviluppo
        f = pd.read_csv(RIS / f"giorni_{nome}.csv.gz")
        mm["scarto_massimo_dai_giorni_di_sviluppo"] = float(np.abs(rg[:len(f)] - f["rendimento"].to_numpy()).max())
        pd.DataFrame({"giorno": giorni[i0:], "rendimento": rgc, "capitale_fine_giorno": E2}).to_csv(RIS / f"vault_giorni_{nome}.csv.gz", index=False)
    # criterio di research/VAULT.md, regola 3
    for nome in SERIE:
        m, d = out["serie"][nome], dev[nome]
        c = {"netto_positivo": bool(m["composto"] > 0), "sharpe_sviluppo": d["sharpe_365"], "sharpe_minimo": d["sharpe_365"] / 2,
             "sharpe_ok": bool(m["sharpe_365"] >= d["sharpe_365"] / 2), "discesa_sviluppo": d["discesa_con_chiusure_orarie"],
             "discesa_massima_ammessa": 1.5 * d["discesa_con_chiusure_orarie"], "discesa_ok": bool(m["discesa_con_chiusure_orarie"] >= 1.5 * d["discesa_con_chiusure_orarie"])}
        c["passa"] = c["netto_positivo"] and c["sharpe_ok"] and c["discesa_ok"]
        m["criterio"] = c
    # confronto con la 282 sul periodo chiuso (stop al minuto sul mark) negli stessi giorni
    out["contro_282"] = {}
    for nome, file in FILE282.items():
        a = pd.read_csv(RIS282 / file).set_index("giorno")["rendimento"]
        b = pd.Series(ser[nome][0], index=giorni[i0:])
        com = a.index.intersection(b.index)
        dif = (b[com] - a[com]).abs()
        diversi = dif[dif > 1e-9]
        sett = sorted({data(INIZIO_CHIUSO + 7 * ((int(g) - INIZIO_CHIUSO) // 7)) for g in diversi.index})
        stop_mio = [x[0] for x in out["serie"][nome]["stop_nel_periodo"]]
        out["contro_282"][nome] = {"giorni_comuni": int(len(com)), "composto_qui": float(np.prod(1 + b[com]) - 1), "composto_282": float(np.prod(1 + a[com]) - 1),
                                   "giorni_diversi": int(len(diversi)), "primo_diverso": data(diversi.index[0]) if len(diversi) else None,
                                   "scarto_massimo": float(dif.max()), "settimane_diverse": sett, "stop_qui": stop_mio,
                                   "giorni_diversi_oltre_0,1_punti": [(data(g), float(b[g]), float(a[g])) for g in diversi.index[diversi > 0.001]]}
    (RIS / "vault_risultati.json").write_text(json.dumps(out, indent=1, default=d275.conv))
    for nome in SERIE:
        m = out["serie"][nome]
        prove.registra(p.ID, f"vault_{nome}", {"strategia": nome, "m": p.MM, "stop": 0.35, "periodo": f"2024-12-30..{ultimo}", "periodo_chiuso": True},
                       p.SCALA, m["giorni"], {k: v for k, v in m.items() if k != "per_mese"},
                       ("passa il criterio di base" if m["criterio"]["passa"] else "non passa il criterio di base") if nome == "SQ-C" else "riferimento",
                       note="periodo chiuso aperto per la 302; il criterio decide (b756697); parenti avevano già visto il periodo", seme=p.SEME, commit=cm)
    print(f"dal 2024-12-30 al {ultimo} ({time.time() - t0:.0f}s)")
    for nome in SERIE:
        m = out["serie"][nome]
        print(f"{nome:5s} comp {m['composto']:+.4f} 2025 {m['per_anno'][2025]:+.3f} 2026 {m['per_anno'][2026]:+.3f} sh {m['sharpe_365']:.3f} disc {m['discesa_con_chiusure_orarie']:.3f} "
              f"stop {m['stop_nel_periodo']} passa {m['criterio']['passa']} scarto_sv {m['scarto_massimo_dai_giorni_di_sviluppo']:.1e}")
    for nome, c in out["contro_282"].items():
        print("282", nome, c["giorni_comuni"], f"qui {c['composto_qui']:+.3f} 282 {c['composto_282']:+.3f} diversi {c['giorni_diversi']} primo {c['primo_diverso']} max {c['scarto_massimo']:.2e}")
    return 0


# ------------------------------------------------------------------------------------------------------------- perché i giorni diversi dalla 282
def confronto282() -> int:
    """Controllo dopo il calcolo (non cambia i risultati): F5 e F5TB con i soli file orari che c'erano quando girò la 282 sul periodo chiuso
    (scritti prima del 20 dicembre 2026, 08:27 UTC); la lettura dei file si sostituisce in memoria, come `p.con_i_file_di_prima`."""
    import datetime as dt
    from research.programma5.strumenti import motore5 as m5
    from research.programma6 import quarta as qa
    soglia = dt.datetime(2026, 12, 20, 8, 27, tzinfo=dt.timezone.utc).timestamp()
    originale = qa.ore

    def ore_di_allora(simbolo):
        file = [f for f in sorted((qa.DATI / simbolo / "ore").glob("*.zip")) if f.stat().st_mtime < soglia]
        if not file:
            return pd.DataFrame()
        df = pd.concat([m5._csv_da_zip(f, m5.KLINE) for f in file], ignore_index=True)
        df["ora"] = m5._ms(df["open_time"]) // 3_600_000
        df = df.drop_duplicates("ora", keep="last").set_index("ora").sort_index()[["open", "high", "low", "close"]].astype(float)
        return df.reindex(np.arange(df.index.min(), df.index.max() + 1))

    qa.ore = ore_di_allora
    try:
        cx = contesto_aperto()
        fin = p.pesi(cx)[0]
        giorni = cx["giorni"]
        i0 = int(np.flatnonzero(giorni == INIZIO_CHIUSO)[0])
        out = {}
        for nome, file in FILE282.items():
            s, m, rg = corsa(cx, fin[nome], periodi_F5)
            a = pd.read_csv(RIS282 / file).set_index("giorno")["rendimento"]
            b = pd.Series(rg[i0:], index=giorni[i0:])[a.index]
            dif = (b - a).abs()
            out[nome] = {"giorni_comuni": int(len(a)), "giorni_diversi": int((dif > 1e-9).sum()), "scarto_massimo": float(dif.max()),
                         "composto_qui": float(np.prod(1 + b) - 1), "composto_282": float(np.prod(1 + a) - 1),
                         "giorni_oltre_0,1_punti": [(data(g), float(b[g]), float(a[g])) for g in dif.index[dif > 0.001]],
                         "stop_qui": [(data(e["giorno"]), e["ora"]) for e in s["eventi"] if e["giorno"] >= INIZIO_CHIUSO]}
    finally:
        qa.ore = originale
    (RIS / "vault_confronto282.json").write_text(json.dumps(out, indent=1))
    for n, c in out.items():
        print(n, {k: v for k, v in c.items() if k != "giorni_oltre_0,1_punti"}, "oltre", len(c["giorni_oltre_0,1_punti"]), c["giorni_oltre_0,1_punti"][:6])
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo not in ("sviluppo", "scarica", "chiuso", "confronto282"):
        print("uso: sviluppo | scarica | chiuso | confronto282")
        sys.exit(2)
    sys.exit({"sviluppo": sviluppo, "scarica": scarica, "chiuso": chiuso, "confronto282": confronto282}[modo]())
