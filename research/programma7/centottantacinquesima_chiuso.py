"""Prova 185, periodo chiuso (dal 1 gennaio 2025), variante B (e F5 di riferimento, A solo da mostrare). Una volta sola, stesso codice dello sviluppo.

Decisione del proprietario del 16 dicembre 2026; l'apertura la scrive la sessione principale dopo la revisione (research/vault/aperture.json, chiave "185").
Senza quell'apertura `vault.pannello_aperto(185)` si ferma da solo e questo programma non calcola nulla.

Criterio (CENTOTTANTACINQUESIMA.md, «Periodo di sviluppo e periodo chiuso»): rendimento netto positivo e Sharpe (52 settimane) almeno la meta' di quello
dello sviluppo, nessuna ritaratura. Accanto: il confronto con F5 sugli stessi lunedi'. Il criterio e' sulla variante B; A si mostra e basta.

Le funzioni sono quelle di centottantacinquesima.py, non cambiate (folla, riporta_lati, conta_lim). Due sostituzioni sul modulo, dichiarate:
  * `matrice_oi` del modulo -> versione che aggiunge ai giorni dello sviluppo (file .pkl) quelli del periodo chiuso (zip grezzi in research/data/p7oi/chiuso/);
  * `vault.ore_sviluppo` -> `vault.ore_aperte(185, simbolo)` (le candele a 1 ora senza il taglio al 2024), solo dentro conta_lim.

Uso (dalla radice del repo):
    python3 -m research.programma7.centottantacinquesima_chiuso stima      # quanti file dei metrics servono e in quanto tempo (non scarica)
    python3 -m research.programma7.centottantacinquesima_chiuso scarico    # scarica gli zip grezzi, senza aprirli; riprende da dove si e' fermato
    python3 -m research.programma7.centottantacinquesima_chiuso calcola    # il calcolo sul periodo chiuso (solo con l'apertura registrata)
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centottantacinquesima as m

QUI = Path(__file__).resolve().parent
RIS = m.RIS
ID = m.ID
SEME = m.SEME
PROVA = 185
CHIUSO = m.DATI / "chiuso"                 # research/data/p7oi/chiuso/<SIMBOLO>/<nome>.zip (fuori da git)
IMPRONTE = CHIUSO / "impronte_chiuso.txt"  # "<nome> <sha256>" per ogni zip scaricato
NON_ESISTE = CHIUSO / "non_esiste.txt"     # "<SIMBOLO> <giorno>": risposta 404 (il file non c'e'); non si richiede finche' non si chiede --ritenta
PRIMO_GIORNO_SCARICO = (date(2024, 12, 31) - date(1970, 1, 1)).days    # serve per la prima settimana del 2025 (giorni lunedi'-6..lunedi')


def _giorno_data(g: int) -> str:
    return (date(1970, 1, 1) + timedelta(days=int(g))).isoformat()


def ultimo_giorno_da_scaricare() -> int:
    """Ieri (UTC): i file giornalieri dei metrics escono il giorno dopo."""
    return (datetime.now(timezone.utc).date() - timedelta(days=1) - date(1970, 1, 1)).days


def simboli_dello_sviluppo() -> list:
    """Le stesse monete dello sviluppo (stessa funzione, solo pannello di sviluppo: nessun dato del periodo chiuso)."""
    pan, ps = m.contesto()
    return sorted(m.giorni_che_servono(pan, ps))


def _da_fare(simboli, ritenta: bool) -> list:
    nonesiste = set()
    if NON_ESISTE.exists() and not ritenta:
        nonesiste = set(NON_ESISTE.read_text().split("\n"))
    out = []
    for s in simboli:
        for g in range(PRIMO_GIORNO_SCARICO, ultimo_giorno_da_scaricare() + 1):
            nome = f"{s}-metrics-{_giorno_data(g)}.zip"
            if (CHIUSO / s / nome).exists() or f"{s} {g}" in nonesiste:
                continue
            out.append((s, g, nome))
    return out


def stima() -> int:
    simboli = simboli_dello_sviluppo()
    giorni = ultimo_giorno_da_scaricare() - PRIMO_GIORNO_SCARICO + 1
    print(f"[stima] {len(simboli)} monete x {giorni} giorni = {len(simboli) * giorni} file al massimo; ancora da fare: {len(_da_fare(simboli, False))}")
    return 0


def _scarica_uno(args):
    """Scarica lo zip e il suo CHECKSUM; salva i byte grezzi. Non apre lo zip."""
    from research.programma5.strumenti.scarico import BASE, _prendi
    from research.src.dati import leggi_checksum
    s, g, nome = args
    chiave = f"data/futures/um/daily/metrics/{s}/{nome}"
    grezzo = _prendi(BASE + chiave)
    if grezzo is None:
        return s, g, nome, None
    impronta = hashlib.sha256(grezzo).hexdigest()
    somma = _prendi(BASE + chiave + ".CHECKSUM")
    if somma is not None and leggi_checksum(somma, chiave) != impronta:
        raise RuntimeError(f"CHECKSUM diverso per {chiave}")
    (CHIUSO / s).mkdir(parents=True, exist_ok=True)
    tmp = CHIUSO / s / (nome + ".parte")
    tmp.write_bytes(grezzo)
    tmp.rename(CHIUSO / s / nome)
    return s, g, nome, impronta


def scarico(ritenta: bool = False) -> int:
    simboli = simboli_dello_sviluppo()
    lavoro = _da_fare(simboli, ritenta)
    print(f"[scarico] {len(simboli)} monete, {len(lavoro)} file da scaricare", flush=True)
    CHIUSO.mkdir(parents=True, exist_ok=True)
    t0, fatti, mancanti = time.time(), 0, 0
    with ThreadPoolExecutor(max_workers=8) as ex, open(IMPRONTE, "a") as fi, open(NON_ESISTE, "a") as fn:
        for s, g, nome, imp in ex.map(_scarica_uno, lavoro):
            if imp is None:
                fn.write(f"{s} {g}\n")
                mancanti += 1
            else:
                fi.write(f"{nome} {imp}\n")
                fatti += 1
            if (fatti + mancanti) % 500 == 0:
                fi.flush()
                fn.flush()
                print(f"[scarico] {fatti + mancanti}/{len(lavoro)} ({time.time() - t0:.0f}s), scaricati {fatti}, mancanti {mancanti}", flush=True)
    righe = sorted(set(IMPRONTE.read_text().splitlines())) if IMPRONTE.exists() else []
    (CHIUSO / "impronte_chiuso.json").write_text(json.dumps({"file": len(righe), "sha256_elenco": hashlib.sha256("\n".join(righe).encode()).hexdigest(),
                                                             "elenco_completo": "research/data/p7oi/chiuso/impronte_chiuso.txt (fuori da git)"}, indent=1))
    print(f"[scarico] finito: {fatti} nuovi, {mancanti} mancanti (404), {len(righe)} file con impronta in totale", flush=True)
    return 0


# ---------------------------------------------------------------------------------------------------------------------------------------------
def _leggi_zip(f: Path):
    """Come m._un_giorno: valore delle 00:00 (prima riga) di sum_open_interest_value. Solo dentro `calcola`, con l'apertura registrata."""
    try:
        with zipfile.ZipFile(f) as z:
            df = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
        v = pd.to_numeric(df["sum_open_interest_value"], errors="coerce")
        return float(v.iloc[0]) if len(v) and pd.notna(v.iloc[0]) else np.nan
    except Exception:  # noqa: BLE001
        return np.nan


def matrice_oi_con_chiuso(pan) -> np.ndarray:
    """Lo sviluppo (m.matrice_oi, .pkl fino al 2024) piu' i giorni dal 2025 letti dagli zip grezzi, con gli stessi limiti [dal, al) di simbolo_base."""
    from research.programma6 import seconda as sc
    from research.src import vault
    vault._deve_essere_aperto(PROVA)               # anche qui: senza l'apertura registrata non si legge nessuno zip del periodo chiuso
    oi = m.matrice_oi_sviluppo(pan)
    t0, T = int(pan["t0"]), pan["close"].shape[0]
    if SECCO["si"]:
        _ULTIMA_OI["oi"] = oi
        return oi
    for j, s in enumerate(pan["simboli"]):
        base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
        cart = CHIUSO / base
        if not cart.exists():
            continue
        for g in range(PRIMO_GIORNO_SCARICO, t0 + T):
            if (dal is not None and g < dal) or (al is not None and g >= al):
                continue
            f = cart / f"{base}-metrics-{_giorno_data(g)}.zip"
            if f.exists():
                oi[g - t0, j] = _leggi_zip(f)
    _ULTIMA_OI["oi"] = oi
    return oi


_ULTIMA_OI: dict = {}
SECCO = {"si": False}                       # prova a secco sullo sviluppo (apertura finta in memoria): niente zip, niente scrittura vera
ULTIMO_LUNEDI_CHIUSO = (date(2026, 11, 23) - date(1970, 1, 1)).days   # regole 06c33c3: ultimo lunedi' 23 novembre 2026


def quota_senza_dato(pan, ps, righe) -> dict:
    """Solo descrittivo: per ogni lunedi' la quota delle monete dell'universo di F5 senza il dato (meno di 4 valori su 7 giorni, come in folla)."""
    from research.programma6 import seconda as sc
    oi, t0 = _ULTIMA_OI["oi"], int(pan["t0"])
    q = []
    for k in righe:
        i = int(ps["lunedi"][k] - t0)
        U = ps["U"][k]
        senza = (np.isfinite(oi[i - 6: i + 1]).sum(0) < 4) & U
        q.append(float(senza.sum() / max(int(U.sum()), 1)))
    return {"media": float(np.mean(q)), "minimo": float(np.min(q)), "massimo": float(np.max(q)), "ultimo": q[-1],
            "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": len(q)}


def _misure(d):
    s = d["netto"]
    eq = (1 + s).cumprod()
    a = pd.to_datetime(s.index.values * 86400, unit="s").year
    return {"settimane": int(len(s)), "rendimento_composto": float(eq.iloc[-1] - 1), "discesa_fine_settimana": float((eq / eq.cummax() - 1).min()),
            "sharpe_52": float(s.mean() / s.std(ddof=1) * np.sqrt(52)),
            "per_anno_composto": {int(y): float((1 + s[a == y]).prod() - 1) for y in sorted(set(a))},
            "spese_anno": {int(y): float(d["spese"][a == y].sum()) for y in sorted(set(a))},
            "funding_anno": {int(y): float(d["funding"][a == y].sum()) for y in sorted(set(a))},
            "spese_totali": float(d["spese"].sum()), "funding_totale": float(d["funding"].sum()),
            "costo_medio_per_giro": float(d["spese"].sum() / d["giro"].sum()), "giro_medio": float(d["giro"].mean()),
            "ordini_totali_limite_senza": d.attrs.get("ordini")}


def scarica_mancanti(pan, ps, primo_lun: int, ultimo_lun: int) -> dict:
    """Dopo l'apertura: l'elenco (moneta, giorno) che serve all'universo di F5 del periodo chiuso, e scarico di quelli che mancano (zip grezzi, nessun valore stampato)."""
    from research.programma6 import seconda as sc
    nonesiste = set(NON_ESISTE.read_text().split("\n")) if NON_ESISTE.exists() else set()
    servono = set()
    for k, L in enumerate(ps["lunedi"]):
        if L < primo_lun or L > ultimo_lun:
            continue
        for j in np.flatnonzero(ps["U"][k]):
            base, dal, al = sc.simbolo_base(ps["simboli"][j], pan.get("rilanci"))
            for g in range(max(int(L) - 6, PRIMO_GIORNO_SCARICO), int(L) + 1):
                if (dal is None or g >= dal) and (al is None or g < al):
                    servono.add((base, g))
    lavoro = [(s, g, f"{s}-metrics-{_giorno_data(g)}.zip") for s, g in sorted(servono)
              if not (CHIUSO / s / f"{s}-metrics-{_giorno_data(g)}.zip").exists() and f"{s} {g}" not in nonesiste]
    CHIUSO.mkdir(parents=True, exist_ok=True)
    fatti = mancanti = 0
    with ThreadPoolExecutor(max_workers=8) as ex, open(IMPRONTE, "a") as fi, open(NON_ESISTE, "a") as fn:
        for s, g, nome, imp in ex.map(_scarica_uno, lavoro):
            if imp is None:
                fn.write(f"{s} {g}\n")
                mancanti += 1
            else:
                fi.write(f"{nome} {imp}\n")
                fatti += 1
    return {"monete": len({s for s, _ in servono}), "coppie_moneta_giorno": len(servono), "da_scaricare": len(lavoro), "scaricati": fatti, "404": mancanti}


def copertura_peso(pan, ps, W5, righe) -> dict:
    """Per ogni lunedi': quota del peso di F5 (somma dei valori assoluti) su monete con il dato (>= 4 valori su 7 giorni, come in folla)."""
    from research.programma6 import seconda as sc
    oi, t0 = _ULTIMA_OI["oi"], int(pan["t0"])
    q = []
    for k in righe:
        i = int(ps["lunedi"][k] - t0)
        ha = np.isfinite(oi[i - 6: i + 1]).sum(0) >= 4
        tot = np.abs(W5[k]).sum()
        q.append(float(np.abs(W5[k])[ha].sum() / tot) if tot > 0 else float("nan"))
    q = np.array(q)
    ok = bool(q[0] >= 0.80 and np.nanmin(q) >= 0.70)
    return {"per_lunedi": [(sc.data(int(ps["lunedi"][k])), float(x)) for k, x in zip(righe, q)], "primo": float(q[0]), "minimo": float(np.nanmin(q)),
            "media": float(np.nanmean(q)), "ultimo": float(q[-1]), "regola_80_70": ok}


def calcola(secco: bool = False, cartella_secco: Path | None = None) -> int:
    import traceback
    from research.programma6 import asticella as ast, ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.src import prove, vault
    SECCO["si"] = secco
    REG = {"cartella": cartella_secco} if secco else {}
    pan = vault.pannello_aperto(PROVA)            # si ferma da solo (PeriodoChiuso) se l'apertura per la 185 non e' registrata
    ap = vault.aperture()[str(PROVA)]
    RIS_OUT = cartella_secco if secco else RIS
    RIS_OUT.mkdir(parents=True, exist_ok=True)
    gia = [] if secco else sorted(RIS.glob("vault_*"))
    if gia:
        raise SystemExit(f"il periodo chiuso si apre una volta sola: esistono gia' {[g.name for g in gia][:3]}; non si ricalcola")
    dev = json.loads((RIS / "esame.json").read_text())            # risultati dello sviluppo (gia' consegnati)
    sh_dev = {v: dev[v]["sharpe_52"] for v in ("riferimento", "A", "B")}
    primo = (pd.Timestamp("2021-12-06") if secco else pd.Timestamp("2025-01-01")).__sub__(pd.Timestamp("1970-01-01")).days
    cfg = {"periodo": "dal primo lunedi' del 2025 al 23 novembre 2026 (regole 06c33c3)", "universo": "F5, 100 monete", "banda": "entrata 20%, uscita 40%",
           "esposizione": "m=1 (200%)", "ordini": "limite come la 56", "apertura": ap, "criterio": "B batte F5 (composto e discesa) sugli stessi lunedi; accanto netto>0 e Sharpe>=meta' dello sviluppo"}
    try:
        m.matrice_oi_sviluppo = m.matrice_oi            # la funzione di prima, intatta
        m.matrice_oi = matrice_oi_con_chiuso            # folla() la chiama per nome dal modulo
        vault.ore_sviluppo = lambda simbolo: vault.ore_aperte(PROVA, simbolo)   # solo per conta_lim (spese a limite)
        ultimo = int(pan["t0"]) + pan["close"].shape[0] - 1
        ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
        lun = ps["lunedi"] - pan["t0"]
        sig = ot.sigma_30(pan, lun)
        S7 = se.funding_7(pan, lun)
        ct = np.where(np.isfinite(sig), -S7, np.nan)
        ctx = {"R": ps["R"], "F": ps["F"], "lunedi": ps["lunedi"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"])}
        W5 = vq.pesi_banda(ct, ps["U"], sig)
        lunedi_primo = int(ps["lunedi"][ps["lunedi"] >= primo].min())
        fine_lun = int(ps["lunedi"][ps["lunedi"] + 6 <= ultimo].max()) if secco else ULTIMO_LUNEDI_CHIUSO
        scar = None
        if not secco:
            scar = scarica_mancanti(pan, ps, lunedi_primo, fine_lun)       # dopo l'apertura, prima del calcolo; nessun valore stampato
            print("[scarico mancanti]", scar, flush=True)
        rango = m.folla(pan, ps, sig)               # chiama matrice_oi_con_chiuso e riempie _ULTIMA_OI
        righe = np.flatnonzero((ps["lunedi"] >= lunedi_primo) & (ps["lunedi"] <= fine_lun) & (ps["lunedi"] + 6 <= ultimo))
        WA = vq.pesi_banda(ct, ps["U"] & (rango >= 0.5), sig)
        WB = m.riporta_lati(W5 * (0.5 + rango), W5)
        cop = copertura_peso(pan, ps, W5, righe)
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        for v in ("riferimento", "A", "B"):
            prove.registra(ID, f"chiuso_{v}", cfg, "settimanale", 0, {}, "ERRORE", f"interrotta: {e!r}", seme=SEME, commit=m.commit(), **REG)
        return 1
    dett, out = {}, {}
    for v, W in (("riferimento", W5), ("A", WA), ("B", WB)):
        try:
            d = m.conta_lim(ctx, W, righe)
            d.to_csv(RIS_OUT / f"vault_dettaglio_{v}.csv.gz")
            d["netto"].rename("netto").to_frame().to_csv(RIS_OUT / f"vault_settimane_{v}.csv.gz")
            dett[v] = d
            out[v] = _misure(d)
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            prove.registra(ID, f"chiuso_{v}", cfg, "settimanale", 0, {}, "ERRORE", f"interrotta: {e!r}", seme=SEME, commit=m.commit(), **REG)
    if "riferimento" not in dett:
        return 1
    ere = dett["riferimento"]["netto"]
    for v in ("A", "B"):
        if v not in dett:
            continue
        s = dett[v]["netto"]
        dif = (s - ere).dropna()
        migl = dif.idxmax()
        sm = float(dif.mean() / dif.std(ddof=1) * np.sqrt(len(dif))) if dif.std(ddof=1) > 0 else float("nan")
        senza = float(np.prod(1 + np.where(s.index == migl, ere.loc[migl], s.to_numpy())) - 1)
        out[v]["confronto_F5"] = {"vantaggio_composto": out[v]["rendimento_composto"] - out["riferimento"]["rendimento_composto"],
                                  "differenza_media_settimana": float(dif.mean()), "t_semplice": sm,
                                  "t_robusto": float(sm * np.sqrt(ast.rapporto_robusto(dif, ast.RITARDI))),
                                  "settimana_migliore": int(migl), "differenza_migliore": float(dif.loc[migl]),
                                  "composto_senza_la_migliore": senza, "batte_F5_senza_la_migliore": bool(senza > out["riferimento"]["rendimento_composto"]),
                                  "settimane_meglio_di_F5": int((dif > 0).sum())}
        out[v]["sharpe_sviluppo"] = sh_dev[v]
        pochi = not cop["regola_80_70"]
        out[v]["criterio_principale_contro_F5"] = (None if pochi else {
            "composto_piu_alto": bool(out[v]["rendimento_composto"] > out["riferimento"]["rendimento_composto"]),
            "discesa_non_piu_profonda": bool(out[v]["discesa_fine_settimana"] >= out["riferimento"]["discesa_fine_settimana"]),
            "passa": bool(out[v]["rendimento_composto"] > out["riferimento"]["rendimento_composto"]
                          and out[v]["discesa_fine_settimana"] >= out["riferimento"]["discesa_fine_settimana"])})
        out[v]["criterio_chiuso"] = None if pochi else {"netto_positivo": bool(out[v]["rendimento_composto"] > 0),
                                     "sharpe_almeno_meta_sviluppo": bool(out[v]["sharpe_52"] >= 0.5 * sh_dev[v]),
                                     "passa": bool(out[v]["rendimento_composto"] > 0 and out[v]["sharpe_52"] >= 0.5 * sh_dev[v])}   # criterio di prima, accanto
        prove.registra(ID, f"chiuso_{v}", cfg | {"variante": v}, "settimanale", out[v]["settimane"],
                       {"rend": out[v]["rendimento_composto"], "dd": out[v]["discesa_fine_settimana"], "sharpe": out[v]["sharpe_52"],
                        "sharpe_sviluppo": sh_dev[v], "rend_F5": out["riferimento"]["rendimento_composto"],
                        "vantaggio": out[v]["confronto_F5"]["vantaggio_composto"], "spese": out[v]["spese_totali"]},
                       ("pochi dati (copertura sotto 80/70): non si giudica" if pochi else
                        ("B batte F5 sugli stessi lunedi" if out[v]["criterio_principale_contro_F5"]["passa"] else "B non batte F5 sugli stessi lunedi")
                        + "; criterio di prima " + ("superato" if out[v]["criterio_chiuso"]["passa"] else "NON superato")) + ("" if v == "B" else " (solo da mostrare)"),
                       "periodo chiuso, una volta sola", seme=SEME, commit=m.commit(), **REG)
    prove.registra(ID, "chiuso_riferimento", cfg | {"variante": "riferimento"}, "settimanale", out["riferimento"]["settimane"],
                   {"rend": out["riferimento"]["rendimento_composto"], "dd": out["riferimento"]["discesa_fine_settimana"], "sharpe": out["riferimento"]["sharpe_52"]},
                   "riferimento F5 (non variante)", "periodo chiuso", seme=SEME, commit=m.commit(), **REG)
    out["copertura_peso_F5"] = cop
    out["scarico_mancanti"] = scar
    out["quota_universo_senza_dato_oi"] = quota_senza_dato(pan, ps, righe)
    (RIS_OUT / "vault_esame.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False))
    for v in ("riferimento", "A", "B"):
        if v in out:
            x = out[v]
            print(v, f"sett {x['settimane']} rend {x['rendimento_composto']:+.1%} dd {x['discesa_fine_settimana']:.1%} sharpe {x['sharpe_52']:.2f} "
                  f"spese {x['spese_totali']:.3f} funding {x['funding_totale']:.3f}", "|", x.get("criterio_principale_contro_F5"), x.get("criterio_chiuso"), x.get("confronto_F5", {}).get("vantaggio_composto"))
    print("copertura peso F5: primo", f"{cop['primo']:.3f}", "minimo", f"{cop['minimo']:.3f}", "regola 80/70", cop["regola_80_70"])
    return 0


def secco() -> int:
    """Prova a secco sullo sviluppo: apertura finta SOLO in memoria, pannello di sviluppo, nessuno zip, uscite e registro in una cartella temporanea
    (argomento 2). Poi confronta le serie con quelle consegnate: la differenza deve essere 0."""
    from research.src import vault
    cart = Path(sys.argv[2])
    vault.aperture = lambda: {str(PROVA): {"aperto": "finta, solo in memoria", "motivo": "prova a secco"}}
    vault.pannello_aperto = lambda prova: vault.pannello_sviluppo()
    vault.ore_aperte = lambda prova, simbolo: vault.ore_sviluppo(simbolo)
    ore_vere = vault.ore_sviluppo
    vault.ore_aperte = lambda prova, simbolo: ore_vere(simbolo)
    r = calcola(secco=True, cartella_secco=cart)
    for v in ("riferimento", "A", "B"):
        a = pd.read_csv(cart / f"vault_settimane_{v}.csv.gz", index_col=0)["netto"]
        b = pd.read_csv(RIS / f"settimane_{v}.csv.gz", index_col=0)["netto"]
        c = a.index.intersection(b.index)
        print("secco", v, "settimane", len(a), "comuni", len(c), "differenza massima", float((a.loc[c] - b.loc[c]).abs().max()))
    return r


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    raise SystemExit({"stima": stima, "scarico": lambda: scarico("--ritenta" in sys.argv), "calcola": calcola, "secco": secco}.get(cmd, lambda: print(__doc__) or 2)())
