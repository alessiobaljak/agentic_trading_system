"""Prova 185 (CENTOTTANTACINQUESIMA.md, regole in f78610e): F5 con la folla che paga (funding contro interesse aperto in dollari su dollari scambiati).

Periodo chiuso (research/VAULT.md): dati solo con research/src/vault.py, serie salvate dopo vault.controlla_serie, niente dal 1 gennaio 2025.

Uso (dalla radice del repo):
    python3 -m research.programma7.centottantacinquesima scarico     # scarica i file metrics necessari (fuori da git), in sola lettura dei file
    python3 -m research.programma7.centottantacinquesima cancello    # il cancello 0: conteggio delle monete con l'interesse aperto per ogni lunedi'
Se il cancello 0 passa, le varianti A e B (funzione `varianti`, non ancora scritta: il cancello 0 e' il primo passo).
"""
from __future__ import annotations

import hashlib
import io
import json
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_centottantacinquesima"
DATI = RADICE / "research" / "data" / "p7oi"
ID = "centottantacinquesima"
PARITA_DIR = QUI.parent / "programma6" / "risultati_controllo_parita"
SEME = 185
PRIMO_LUNEDI_DATI = 18630 + 0  # segnaposto non usato (il primo lunedi' F5 e' se.INIZIO, 4 gennaio 2021)


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def contesto():
    """Pannello di sviluppo (vault), settimane, universo di F5 per lunedi'."""
    from research.programma6 import terza as te
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    return pan, ps


def giorni_che_servono(pan, ps) -> dict:
    """{simbolo di base: giorni}: per ogni lunedi' di F5 dal 4 gennaio 2021 e per ogni moneta del suo universo, i 7 giorni dal lunedi' - 7 al lunedi'
    (il valore delle 00:00 di ognuno dei 7 giorni fino alle 00:00 del lunedi' compreso: lettura 1 in fondo al rapporto). Mai oltre GIORNO_FINE."""
    from research.programma6 import seconda as sc, sesta as se
    from research.src import vault
    out = {}
    for k, L in enumerate(ps["lunedi"]):
        if L < se.INIZIO or L + 6 > vault.GIORNO_FINE:
            continue
        for j in np.flatnonzero(ps["U"][k]):
            base, dal, al = sc.simbolo_base(ps["simboli"][j], pan.get("rilanci"))
            for g in range(int(L) - 6, int(L) + 1):
                if (dal is None or g >= dal) and (al is None or g < al) and g <= vault.GIORNO_FINE:
                    out.setdefault(base, set()).add(g)
    return out


def _un_giorno(s: str, g: int):
    from research.programma5.strumenti.scarico import BASE, _prendi
    from research.programma6 import seconda as sc
    from research.src.dati import leggi_checksum
    nome = f"{s}-metrics-{sc.data(g)}.zip"
    chiave = f"data/futures/um/daily/metrics/{s}/{nome}"
    grezzo = _prendi(BASE + chiave)
    if grezzo is None:
        return g, None, None
    somma = _prendi(BASE + chiave + ".CHECKSUM")
    impronta = hashlib.sha256(grezzo).hexdigest()
    if somma is not None and leggi_checksum(somma, chiave) != impronta:
        raise RuntimeError(f"CHECKSUM diverso per {chiave}")
    try:
        with zipfile.ZipFile(io.BytesIO(grezzo)) as z:
            df = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
        v = pd.to_numeric(df["sum_open_interest_value"], errors="coerce")
        t = pd.to_datetime(df["create_time"], utc=True, errors="coerce")
        prima = float(v.iloc[0]) if len(v) and pd.notna(v.iloc[0]) else np.nan
        ora0 = int(t.iloc[0].hour * 60 + t.iloc[0].minute) if len(t) else -1
        return g, {"oi00": prima, "minuto_prima_riga": ora0, "righe": int(len(df))}, f"{nome} {impronta}"
    except Exception:                                    # file vuoto o senza colonne: si conta ma non si usa
        return g, None, f"{nome} {impronta}"


def _una_moneta(s: str, giorni: set) -> dict:
    DATI.mkdir(parents=True, exist_ok=True)
    dest = DATI / f"{s}.pkl"
    fatto = pd.read_pickle(dest) if dest.exists() else pd.DataFrame()
    fatti = set(fatto.index) | (set(pd.read_pickle(DATI / f"{s}.provati.pkl")) if (DATI / f"{s}.provati.pkl").exists() else set())
    da_fare = sorted(g for g in giorni if g not in fatti)
    with ThreadPoolExecutor(max_workers=6) as ex:
        esiti = list(ex.map(lambda g: _un_giorno(s, g), da_fare))
    righe = {g: r for g, r, _ in esiti if r}
    nuovi = pd.DataFrame.from_dict(righe, orient="index") if righe else pd.DataFrame()
    tutto = pd.concat([fatto, nuovi]).sort_index() if len(nuovi) else fatto
    if len(tutto):
        tutto.to_pickle(dest)
    pd.to_pickle(sorted(fatti | set(da_fare)), DATI / f"{s}.provati.pkl")          # anche i giorni senza file (404): non si richiedono ancora
    with open(DATI / "impronte.txt", "a") as f:
        for _, _, x in esiti:
            if x:
                f.write(x + "\n")
    return {"nuovi": len(righe), "provati": len(da_fare)}


def scarico() -> int:
    pan, ps = contesto()
    servono = giorni_che_servono(pan, ps)
    simboli = sorted(servono)
    print(f"[scarico] {len(simboli)} monete, {sum(len(v) for v in servono.values())} giorni", flush=True)
    t0 = time.time()
    tot = 0
    with ThreadPoolExecutor(max_workers=3) as ex:
        for s, r in zip(simboli, ex.map(lambda x: _una_moneta(x, servono[x]), simboli)):
            tot += r["nuovi"]
            print(f"[scarico] {s}: nuovi {r['nuovi']} su {r['provati']} chiesti ({time.time() - t0:.0f}s, totale {tot})", flush=True)
    imp = sorted(set((DATI / "impronte.txt").read_text().splitlines())) if (DATI / "impronte.txt").exists() else []
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "impronte_scarico.json").write_text(json.dumps({"file": len(imp), "sha256_elenco": hashlib.sha256("\n".join(imp).encode()).hexdigest(),
                                                           "elenco_completo": "research/data/p7oi/impronte.txt (fuori da git)"}, indent=1))
    print(f"[scarico] finito: {len(imp)} file con impronta", flush=True)
    return 0


def matrice_oi(pan) -> tuple:
    """(giorni x simboli) del valore delle 00:00 dell'interesse aperto in dollari; NaN dove manca. Taglio a GIORNO_FINE."""
    from research.programma6 import seconda as sc
    from research.src import vault
    t0, T = int(pan["t0"]), pan["close"].shape[0]
    oi = np.full((T, len(pan["simboli"])), np.nan)
    for j, s in enumerate(pan["simboli"]):
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        f = DATI / f"{base}.pkl"
        if not f.exists():
            continue
        d = pd.read_pickle(f)
        d = d[d.index <= vault.GIORNO_FINE]
        for g, v in d["oi00"].items():
            if (dal is None or g >= dal) and (al is None or g < al) and 0 <= g - t0 < T:
                oi[g - t0, j] = v
    return oi


def cancello(pan, ps) -> dict:
    """Il cancello 0: per ogni lunedi' dal 4 gennaio 2021, quante monete dell'universo di F5 hanno il dato (>= 4 valori delle 00:00 su 7)."""
    from research.programma6 import seconda as sc, sesta as se
    from research.src import vault
    oi = matrice_oi(pan)
    t0 = int(pan["t0"])
    lun, U = ps["lunedi"], ps["U"]
    righe = [k for k, L in enumerate(lun) if L >= se.INIZIO and L + 6 <= vault.GIORNO_FINE]
    conta, univ = {}, {}
    for k in righe:
        i = int(lun[k] - t0)
        n = np.isfinite(oi[i - 6: i + 1]).sum(0)
        conta[k] = int(((n >= 4) & U[k]).sum())
        univ[k] = int(U[k].sum())
    c = np.array([conta[k] for k in righe])
    ok80 = np.flatnonzero(c >= 80)
    # primo lunedi' con >= 80 da cui in poi non si scende sotto 70 (lettura 2: conteggio assoluto, come scritto)
    inizio = None
    for q in ok80:
        if (c[q:] >= 70).all():
            inizio = int(q)
            break
    res = {"lunedi_totali": len(righe), "ultimo_lunedi": sc.data(int(lun[righe[-1]])),
           "conteggi": [(sc.data(int(lun[k])), conta[k], univ[k]) for k in righe]}
    res["primo_lunedi_con_80"] = sc.data(int(lun[righe[ok80[0]]])) if len(ok80) else None
    res["lunedi_sotto_70"] = [(sc.data(int(lun[righe[q]])), int(c[q]), univ[righe[q]]) for q in np.flatnonzero(c < 70) if q >= (ok80[0] if len(ok80) else 0)]
    res["inizio_periodo"] = sc.data(int(lun[righe[inizio]])) if inizio is not None else None
    if inizio is not None:
        g0 = int(lun[righe[inizio]])
        res["anni_periodo"] = (vault.GIORNO_FINE + 1 - g0) / 365.25
        res["parte_dopo_1_gennaio_2022"] = bool(g0 > sc.giorno(2022, 1, 1))
    # variante di lettura (solo per dirlo, non decide): quota invece del conteggio assoluto
    quota = np.array([conta[k] / max(univ[k], 1) for k in righe])
    q80 = np.flatnonzero(quota >= 0.80)
    for q in q80:
        if (quota[q:] >= 0.70).all():
            res["alternativa_quota"] = {"inizio": sc.data(int(lun[righe[q]])), "anni": (vault.GIORNO_FINE + 1 - int(lun[righe[q]])) / 365.25}
            break
    return res


def main_cancello() -> int:
    from research.src import prove
    pan, ps = contesto()
    res = cancello(pan, ps)
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "cancello0.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    pochi = res["inizio_periodo"] is None or res.get("parte_dopo_1_gennaio_2022", True)
    esito = "pochi dati: la prova si ferma al cancello 0" if pochi else "cancello 0 superato"
    print(f"[cancello] primo lunedi con 80: {res['primo_lunedi_con_80']}; sotto 70: {res['lunedi_sotto_70'][:6]}; inizio {res['inizio_periodo']}; "
          f"anni {res.get('anni_periodo')}; alternativa quota {res.get('alternativa_quota')} -> {esito}", flush=True)
    prove.registra(ID, "cancello0", {"dato": "sum_open_interest_value alle 00:00, >=4 di 7 giorni", "soglie": "80 per iniziare, 70 minimo, conteggio assoluto", "periodo_max": "fino al 2024-12-31"},
                   "settimanale", len(res["conteggi"]),
                   {k: res[k] for k in ("primo_lunedi_con_80", "lunedi_sotto_70", "inizio_periodo", "anni_periodo", "alternativa_quota") if k in res},
                   esito, note="cancello 0, non variante", seme=SEME, commit=commit())
    return 0




# ---------------------------------------------------------------------------------------------------------------------------------
# Le varianti (CENTOTTANTACINQUESIMA.md, cancello 0 chiuso in quote al commit 0225c74). Solo periodo di sviluppo.
# ---------------------------------------------------------------------------------------------------------------------------------
PRIMO_LUNEDI = (pd.Timestamp("2021-12-06") - pd.Timestamp("1970-01-01")).days


def folla(pan, ps, sig) -> np.ndarray:
    """Rango di folla (0..1) per ogni lunedi' e moneta dell'universo; monete senza dato (o senza dollari scambiati): 0,5.
    c = media 7 giorni dell'interesse aperto in dollari (giorni L-6..L, valore delle 00:00) / media 7 giorni dei dollari scambiati (giorni L-7..L-1,
    candele chiuse: lettura 3)."""
    oi = matrice_oi(pan)
    qv = pan["quote_volume"]
    t0 = int(pan["t0"])
    lun, U = ps["lunedi"], ps["U"]
    out = np.full(U.shape, 0.5)
    for k, L in enumerate(lun):
        i = int(L - t0)
        a, b = oi[i - 6: i + 1], qv[i - 7: i]
        mo = np.where(np.isfinite(a).sum(0) >= 4, np.nanmean(np.where(np.isfinite(a), a, np.nan), 0), np.nan)
        mv = np.where(np.isfinite(b).sum(0) >= 4, np.nanmean(np.where(np.isfinite(b), b, np.nan), 0), np.nan)
        with np.errstate(all="ignore"):
            c = mo / mv
        idx = np.flatnonzero(U[k] & np.isfinite(c) & (mv > 0))
        if len(idx) >= 2:
            out[k, idx] = pd.Series(c[idx]).rank(pct=False).to_numpy()
            out[k, idx] = (out[k, idx] - 1) / (len(idx) - 1)
    return out


def riporta_lati(Wn: np.ndarray, Wf: np.ndarray) -> np.ndarray:
    """Per ogni riga ogni lato (positivi, negativi) riportato alla stessa somma di F5."""
    out = Wn.copy()
    for k in range(Wn.shape[0]):
        for segno in (1, -1):
            m = (np.sign(Wn[k]) == segno)
            s_n, s_f = np.abs(Wn[k][m]).sum(), np.abs(Wf[k][np.sign(Wf[k]) == segno]).sum()
            if s_n > 0:
                out[k][m] = Wn[k][m] * (s_f / s_n)
    return out


def conta_lim(ctx, W, righe):
    from research.programma6 import cinquantaseiesima as cs, terza as te
    from research.src import vault
    R, F, lun = ctx["R"][righe], ctx["F"][righe], ctx["lunedi"][righe]
    d = te.conto(W[righe], R, F, ctx["costo"])
    d.index = lun
    sp, n_tot, n_lim, n_senza = cs.spese_a_limite(W[righe], R, lun, ctx["simboli"], ctx["costo"], ore_di=vault.ore_sviluppo)
    d["spese_mercato"] = d["spese"]
    d["spese"] = sp
    d["netto"] = d["lordo"] - d["spese"] - d["funding"]
    d.attrs["ordini"] = [int(n_tot), int(n_lim), int(n_senza)]
    return d


def main_varianti() -> int:
    import traceback
    from research.programma6 import asticella as ast, ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    cfg = {"periodo": "2021-12-06..2024-12-29", "universo": "F5, 100 monete", "banda": "entrata 20%, uscita 40%", "esposizione": "m=1 (200%)",
           "cancello0": "quote 80%/70% (0225c74)", "ordini": "limite come la 56"}
    try:
        pan = vault.pannello_sviluppo()
        assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
        ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
        lun = ps["lunedi"] - pan["t0"]
        sig = ot.sigma_30(pan, lun)
        S7 = se.funding_7(pan, lun)
        ct = np.where(np.isfinite(sig), -S7, np.nan)
        ctx = {"R": ps["R"], "F": ps["F"], "lunedi": ps["lunedi"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"])}
        W5 = vq.pesi_banda(ct, ps["U"], sig)
        rango = folla(pan, ps, sig)
        righe = np.flatnonzero((ps["lunedi"] >= PRIMO_LUNEDI) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
        WA = vq.pesi_banda(ct, ps["U"] & (rango >= 0.5), sig)
        WB = riporta_lati(W5 * (0.5 + rango), W5)
        # nota: la banda di A parte dal primo lunedi' del pannello (stato di entrata/uscita come in F5), il periodo si conta dal 6 dicembre 2021
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        for v in ("riferimento", "A", "B"):
            prove.registra(ID, v, cfg, "settimanale", 0, {}, "ERRORE", f"interrotta: {e!r}", seme=SEME, commit=commit())
        return 1
    out, serie, dett = {}, {}, {}
    for v, W in (("riferimento", W5), ("A", WA), ("B", WB)):
        try:
            d = conta_lim(ctx, W, righe)
            s = d["netto"]
            vault.controlla_serie(s, "settimane")
            s.rename("netto").to_frame().to_csv(RIS / f"settimane_{'riferimento' if v == 'riferimento' else v}.csv.gz")
            d.to_csv(RIS / f"dettaglio_{v}.csv.gz")
            serie[v] = s
            dett[v] = d
            if v == "A":
                print("A: monete medie scelte", float((WA[righe] != 0).sum(1).mean()), "su", float((W5[righe] != 0).sum(1).mean()), "di F5")
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            prove.registra(ID, v, cfg | {"variante": v}, "settimanale", 0, {}, "ERRORE", f"interrotta: {e!r}", seme=SEME, commit=commit())
    if "riferimento" not in serie:
        return 1
    # controllo di parita': il riferimento contro la tabella di F5 a limite (F9) e a mercato (F5) sugli stessi lunedi'
    par = {}
    for nome, f, col in (("F9_limite", "settimane_F9.csv.gz", "netto"), ("F5_mercato", "settimane_F5.csv.gz", "netto")):
        p = pd.read_csv(PARITA_DIR / f, index_col=0)
        d = dett["riferimento"]
        c = d.index.intersection(p.index)
        x = d["netto"] if nome == "F9_limite" else (d["lordo"] - d["spese_mercato"] - d["funding"])
        par[nome] = {"lunedi_comuni": int(len(c)), "diff_max_netto": float((x.loc[c] - p.loc[c, col]).abs().max()),
                     "diff_max_lordo": float((d.loc[c, "lordo"] - p.loc[c, "lordo"]).abs().max()),
                     "diff_max_funding": float((d.loc[c, "funding"] - p.loc[c, "funding"]).abs().max())}
    ref = serie["riferimento"]
    nuove = {f"185 {v}": serie[v] for v in ("A", "B") if v in serie}
    ex = ast.esame(nuove, list(nuove))
    anno = lambda s: pd.to_datetime(s.index.values * 86400, unit="s").year

    def misure(d):
        s = d["netto"]
        eq = (1 + s).cumprod()
        a = anno(s)
        return {"settimane": int(len(s)), "rendimento_composto": float(eq.iloc[-1] - 1), "discesa_fine_settimana": float((eq / eq.cummax() - 1).min()),
                "sharpe_52": float(s.mean() / s.std(ddof=1) * np.sqrt(52)),
                "per_anno_composto": {int(y): float((1 + s[a == y]).prod() - 1) for y in sorted(set(a))},
                "spese_anno": {int(y): float(d["spese"][a == y].sum()) for y in sorted(set(a))},
                "funding_anno": {int(y): float(d["funding"][a == y].sum()) for y in sorted(set(a))},
                "spese_totali": float(d["spese"].sum()), "funding_totale": float(d["funding"].sum()),
                "costo_medio_per_giro": float(d["spese"].sum() / d["giro"].sum()), "giro_medio": float(d["giro"].mean()),
                "ordini_totali_limite_senza": d.attrs.get("ordini")}
    for v in ("riferimento", "A", "B"):
        if v in dett:
            out[v] = misure(dett[v])
    ere = dett["riferimento"]["netto"]
    for v in ("A", "B"):
        if v not in serie:
            continue
        s = serie[v]
        dif = (s - ere).dropna()
        migl = dif.idxmax()
        senza = dif.drop(migl)
        n = len(dif)
        sm = float(dif.mean() / dif.std(ddof=1) * np.sqrt(n)) if dif.std(ddof=1) > 0 else float("nan")
        tr = float(sm * np.sqrt(ast.rapporto_robusto(dif, ast.RITARDI)))
        eqd = (1 + s).cumprod().iloc[-1] - (1 + ere).cumprod().iloc[-1]
        eq_senza_A = float(np.prod(1 + np.where(s.index == migl, ere.loc[migl], s.to_numpy())) - 1)   # la settimana migliore sostituita con quella di F5
        c = ex["candidate"][f"185 {v}"]
        iv = c["in_vigore"]
        out[v]["confronto_F5"] = {"vantaggio_composto": float(out[v]["rendimento_composto"] - out["riferimento"]["rendimento_composto"]),
                                  "differenza_media_settimana": float(dif.mean()), "t_semplice": sm, "t_robusto_stimato": tr,
                                  "settimana_migliore": int(migl), "differenza_migliore": float(dif.loc[migl]),
                                  "quota_somma_diff_dalla_migliore": float(dif.loc[migl] / dif.sum()) if dif.sum() != 0 else float("nan"),
                                  "composto_senza_la_migliore": eq_senza_A, "batte_F5_senza_la_migliore": bool(eq_senza_A > out["riferimento"]["rendimento_composto"]),
                                  "correlazione_con_F5": float(pd.concat([s, ere], axis=1).corr().iloc[0, 1]),
                                  "settimane_meglio_di_F5": int((dif > 0).sum())}
        out[v]["esame"] = {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "per_anno", "ogni_anno_positivo")} | {
            "annuo": c["misure"]["annuo"], "regola_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]}
        out[v]["promettente"] = bool(out[v]["confronto_F5"]["vantaggio_composto"] > 0 and out[v]["confronto_F5"]["batte_F5_senza_la_migliore"]
                                     and str(iv.get("esito", "")).startswith("PROMETT"))
        prove.registra(ID, v, cfg | {"variante": v}, "settimanale", out[v]["settimane"],
                       {"rend": out[v]["rendimento_composto"], "dd": out[v]["discesa_fine_settimana"], "sharpe": out[v]["sharpe_52"],
                        "t": iv.get("t"), "p": iv.get("probabilita"), "rend_F5": out["riferimento"]["rendimento_composto"],
                        "vantaggio": out[v]["confronto_F5"]["vantaggio_composto"], "spese": out[v]["spese_totali"]},
                       f"{iv.get('esito')}; {'batte' if out[v]['confronto_F5']['vantaggio_composto'] > 0 else 'non batte'} F5", "", seme=SEME, commit=commit())
    prove.registra(ID, "riferimento", cfg | {"variante": "riferimento"}, "settimanale", out["riferimento"]["settimane"],
                   {"rend": out["riferimento"]["rendimento_composto"], "dd": out["riferimento"]["discesa_fine_settimana"], "sharpe": out["riferimento"]["sharpe_52"],
                    "parita": par}, "riferimento F5 (non variante)", "", seme=SEME, commit=commit())
    out["parita"] = par
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False))
    for v in ("riferimento", "A", "B"):
        if v in out:
            m = out[v]
            print(v, f"rend {m['rendimento_composto']:+.1%} dd {m['discesa_fine_settimana']:.1%} sharpe {m['sharpe_52']:.2f} spese {m['spese_totali']:.3f} funding {m['funding_totale']:.3f}",
                  "|", m.get("esame", {}).get("esito"), "p", m.get("esame", {}).get("probabilita"), "t", m.get("esame", {}).get("t"))
    print("parita", par)
    return 0


def correggi_t() -> int:
    """Corregge in esame.json il t robusto della differenza A-F5 e B-F5 (la prima stesura aveva la formula sbagliata: rapporto per radice di n)."""
    from research.programma6 import asticella as ast
    f = RIS / "esame.json"
    o = json.loads(f.read_text())
    ref = pd.read_csv(RIS / "settimane_riferimento.csv.gz", index_col=0)["netto"]
    for v in ("A", "B"):
        dif = (pd.read_csv(RIS / f"settimane_{v}.csv.gz", index_col=0)["netto"] - ref).dropna()
        sm = float(dif.mean() / dif.std(ddof=1) * np.sqrt(len(dif)))
        o[v]["confronto_F5"]["t_robusto_stimato"] = float(sm * np.sqrt(ast.rapporto_robusto(dif, ast.RITARDI)))
        print(v, "t semplice", round(sm, 2), "t robusto", round(o[v]["confronto_F5"]["t_robusto_stimato"], 2))
    f.write_text(json.dumps(o, indent=1, default=str, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    raise SystemExit({"scarico": scarico, "cancello": main_cancello, "varianti": main_varianti, "t": correggi_t}.get(cmd, lambda: print(__doc__) or 2)())
