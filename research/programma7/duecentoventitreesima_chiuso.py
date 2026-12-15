"""Prova 223 sul periodo chiuso 2025-2026 (DUECENTOVENTITREESIMA.md, sezione «Il periodo chiuso (2025-2026): regole scritte prima dell'apertura»).

N3 (F5 neutra al mercato, pesi della 86 x 1,5) e R (F5 al 300%, prova 174) con lo stop del conto vero, ripartenza «12dic», conti che
ripartono da capo con capitale 1 il lunedi' 6 gennaio 2025, fino all'ultima settimana finita con candele a 1 ora e funding vero.
Costi come nello sviluppo (limite al tocco) e, accanto, tutto a mercato. Chiama senza cambiarle le funzioni della 223, 174 e 86.
Scrive solo file `vault_*` in risultati_duecentoventitreesima/.

Uso:
  python3 -m research.programma7.duecentoventitreesima_chiuso chiuso      # SOLO dopo vault.segna_apertura(223, ...) e dopo la revisione
  python3 -m research.programma7.duecentoventitreesima_chiuso secco      # prova a secco: le 208 settimane dello sviluppo (fino al 29 dicembre 2024)
Senza l'apertura scritta, `chiuso` si ferma con vault.PeriodoChiuso prima di leggere qualunque dato.
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from datetime import date

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7 import duecentoventitreesima as d223
from research.programma7 import ventiquattresima as v86
from research.programma7.duecentoquattordicesima import anni_di

RIS = d223.RIS
ID = d223.ID
SEME = d223.SEME
M = d223.M
PARTENZA = (date(2025, 1, 6) - date(1970, 1, 1)).days       # lunedi' 6 gennaio 2025
SOGLIA_SHARPE_VAULT = 1.126                                   # regola 3 di VAULT.md: meta' di 2,2522
SOGLIA_DISCESA_VAULT = -0.398                                 # 1,5 x -26,5%


def costruisci(pannello: dict, ore_di):
    """Come `prepara()` della 214, ma con il pannello e le candele a 1 ora che si danno. Restituisce (pan, ps, ctx, lun)."""
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    pan = pannello
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = ore_di(s)
        return cache[s]
    ctx = {"pan": pan, "ps": ps, "W5": W5, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    return pan, ps, ctx, lun


FINE_CHIUSO = (date(2026, 11, 29) - date(1970, 1, 1)).days    # domenica: l'ultima settimana finita entro questo giorno (lunedi' 23 novembre 2026)
FINE_SECCO = (date(2024, 12, 29) - date(1970, 1, 1)).days    # sviluppo: 208 settimane dal 4 gennaio 2021


def impronta_pannello(pan: dict) -> str:
    """Impronta (sha256, 16 caratteri) del pannello usato: date, monete e le matrici di prezzi, volumi e funding."""
    import hashlib
    h = hashlib.sha256()
    h.update(json.dumps([int(pan["t0"]), list(pan["simboli"])]).encode())
    for k in ("open", "high", "low", "close", "quote_volume", "funding", "funding_stimato"):
        x = np.ascontiguousarray(np.asarray(pan[k]))
        h.update(k.encode() + str(x.shape).encode() + x.tobytes())
    return h.hexdigest()[:16]


def quote_toccate(ctx, pan, r0: int, n: int) -> dict:
    """Settimane e peso (somma dei pesi assoluti di F5) toccati da funding stimato o da moneta senza candela di chiusura in qualche giorno della settimana."""
    W5, lunedi, t0 = ctx["W5"], ctx["lunedi"], int(pan["t0"])
    stim, C = pan["funding_stimato"], pan["close"]
    out = {"settimane": n, "funding_stimato": [0, 0.0], "senza_candela_giornaliera": [0, 0.0], "peso_totale": 0.0}
    for k in range(r0, r0 + n):
        nz = np.flatnonzero(W5[k])
        g = int(lunedi[k]) - t0
        pk = np.abs(W5[k])
        out["peso_totale"] += float(pk.sum())
        fs = stim[g:g + 7][:, nz].any(axis=0)
        sc_ = ~np.isfinite(C[g:g + 7][:, nz]).all(axis=0)
        out["funding_stimato"][0] += int(fs.any()); out["funding_stimato"][1] += float(pk[nz][fs].sum())
        out["senza_candela_giornaliera"][0] += int(sc_.any()); out["senza_candela_giornaliera"][1] += float(pk[nz][sc_].sum())
    for k in ("funding_stimato", "senza_candela_giornaliera"):
        out[k] = {"settimane": out[k][0], "peso": out[k][1], "quota_peso": out[k][1] / out["peso_totale"] if out["peso_totale"] else 0.0}
    return out


def taglia(ctx, WN, r0: int, n: int):
    """I due contesti (F5 e N3) con le sole righe r0..r0+n: il conto riparte da zero (nessuna deriva da prima)."""
    sl = slice(r0, r0 + n)
    base = dict(ctx, W5=ctx["W5"][sl], R=ctx["R"][sl], F=ctx["F"][sl], lunedi=ctx["lunedi"][sl])
    return base, dict(base, W5=WN[sl])


def conti_e_varianti(cR, cN, n: int, cm: str, log):
    """Chiama conta/rapporti_orari/simula/metriche della 174 e ap_di della 223, senza cambiarle. Restituisce (risultati, serie, simulazioni)."""
    from research.programma6 import cinquantaseiesima as cs
    righe = np.arange(n)
    lg = cR["lunedi"]
    anno = anni_di(lg)
    dR, dN = b.conta(cR, M, n), b.conta(cN, M, n)
    for d in (dR, dN):
        d.attrs["ordini"] = [0, 0, 0]
    GR, stR = b.rapporti_orari(cR, righe, lg, anno)
    GN, stN = b.rapporti_orari(cN, righe, lg, anno)
    res, ser, sim = {}, {}, {}
    scala = "settimanale con candele a 1 ora, stop del conto vero"
    for costi in ("limite", "mercato"):
        for nome, cx, d0, G in (("R", cR, dR, GR), ("N3", cN, dN, GN)):
            idv = f"vault_{nome}_{costi}"
            par_v = {"variante": nome, "m": M, "esposizione_lorda": 3.0, "stop": 0.35, "pavimento": 0.65, "ripartenza": "12dic", "costi": costi,
                     "periodo": f"{int(lg[0])}..{int(lg[-1])} giorni dall'epoca", "partenza": "capitale 1 il 2025-01-06"}
            tv = time.time()
            try:
                if costi == "limite":
                    d, ap = d0, d223.ap_di(cx, righe, lg, M, cs)
                else:
                    d = d0.copy()
                    d["spese"], d["netto"] = d0["spese_mercato"], d0["netto_mercato"]
                    ap = (lambda k, cx=cx: float((np.abs(cx["W5"][k] * M) * cx["costo"]).sum()))
                with d223.regola("12dic"):
                    s = b.simula(cx, righe, lg, G, d, M, True, "lunedi", ap)
                mt, ws = b.metriche(s, lg, anno, d["netto"].to_numpy())
                mt["costo_medio_per_unita_di_giro"] = float(d["spese"].sum() / d["giro"].sum())
                mt["spese_annue_senza_stop"] = float(d["spese"].mean() * 52)
                mt["senza_stop_composto"] = float(np.prod(1 + d["netto"].to_numpy()) - 1)
                mt["lunedi_peso_moneta_oltre_60"] = int((np.abs(cx["W5"]) * M > 0.60 + 1e-9).any(axis=1).sum())
                res[idv], ser[idv], sim[idv] = mt, ws, s
                log(f"[{idv}] {time.time() - tv:.0f}s sett {n} comp {mt['rendimento_composto']:+.3f} stop {mt['stop_scatti']} liq {mt['liquidazioni_1pc']}")
            except Exception as e:
                from research.src import prove
                prove.registra(ID, idv, par_v, scala, n, {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
                log(f"[{idv}] FALLITA {e!r}")
                raise
    return res, ser, sim, {"R": stR, "N3": stN}, scala


def main(modo: str) -> int:
    from research.programma6 import sesta as se, seconda as sc
    from research.src import prove, vault
    t0 = time.time()
    log = lambda s: print(s, flush=True)
    chiuso = modo == "chiuso"
    if chiuso:
        pan = vault.pannello_aperto(223)                      # rifiuta (PeriodoChiuso) senza l'apertura scritta, prima di ogni altra cosa
        ore_di = lambda s: vault.ore_aperte(223, s)
    else:
        pan = vault.pannello_sviluppo()
        ore_di = vault.ore_sviluppo
    cm = b.commit()
    RIS.mkdir(parents=True, exist_ok=True)
    pan, ps, ctx, lun = costruisci(pan, ore_di)
    beta = v86.beta_delle_monete(pan, ps["U"], lun)
    WN, a_, b_, bl_, bs_ = v86.scala_neutra(ctx["W5"], beta)
    inizio = PARTENZA if chiuso else se.INIZIO
    r0 = int(np.flatnonzero(ctx["lunedi"] >= inizio)[0])
    assert int(ctx["lunedi"][r0]) == inizio, "il primo lunedi' non e' quello previsto"
    fine = FINE_CHIUSO if chiuso else FINE_SECCO
    ok = np.flatnonzero((ctx["lunedi"] >= inizio) & (ctx["lunedi"] + 6 <= fine))
    n = len(ok)
    assert n and ok[0] == r0 and ok[-1] == r0 + n - 1, "settimane non consecutive nel pannello"
    assert (n == 208) if not chiuso else n >= 4, n
    imp = impronta_pannello(pan)
    qt = quote_toccate(ctx, pan, r0, n)
    cR, cN = taglia(ctx, WN, r0, n)
    lg = cR["lunedi"]
    log(f"[{modo}] impronta pannello {imp}; quote {json.dumps(qt)}")
    log(f"[{modo}] settimane {n}: dal {sc.data(int(lg[0]))} al {sc.data(int(lg[-1]))} (ultimo giorno {sc.data(int(lg[-1]) + 6)})")
    res, ser, sim, st, scala = conti_e_varianti(cR, cN, n, cm, log)

    if not chiuso:
        # prova a secco: le prime N settimane devono dare le settimane della 223 sullo sviluppo (stop compreso)
        out = {}
        for idv, f in (("vault_N3_limite", "settimane_A.csv.gz"), ("vault_R_limite", "settimane_riferimento.csv.gz")):
            rif = pd.read_csv(RIS / f, index_col=0).iloc[:, 0]
            mio = ser[idv]
            c = [i for i in mio.index if i in rif.index]
            dif = (mio.loc[c] - rif.loc[c]).abs()
            # la prima settimana si esclude: qui il conto parte da zero, la 223 aveva gia' il portafoglio della settimana prima (18 settimane di pesi prima del 4 gen 2021)
            out[idv] = {"settimane_confrontate": len(c), "differenza_prima_settimana": float(dif.iloc[0]), "differenza_massima_dalla_seconda": float(dif.iloc[1:].max()),
                        "uguali_entro_1e-9": bool(len(c) == n and dif.iloc[1:].max() < 1e-9),
                    "prime_diverse": [(sc.data(int(i)), float(v), float(mio.loc[i]), float(rif.loc[i])) for i, v in dif[dif > 1e-9].head(4).items()]}
        (RIS / "vault_secco.json").write_text(json.dumps(out, indent=1, default=b.conv))
        out["impronta_pannello"], out["quote_toccate"] = imp, qt
        (RIS / "vault_secco.json").write_text(json.dumps(out, indent=1, default=b.conv))
        prove.registra(ID, "vault_secco", {"settimane": n, "da": int(lg[0]), "impronta_pannello": imp}, "settimanale", n, out, "controllo a secco, non variante",
                       note="periodo di sviluppo; nessun dato chiuso", seme=SEME, commit=cm)
        log("SECCO " + json.dumps(out))
        return 0 if all(v["uguali_entro_1e-9"] for k, v in out.items() if k.startswith("vault_N3") or k.startswith("vault_R")) else 1

    # ---- periodo chiuso: file vault_*
    corr = float(np.corrcoef(ser["vault_N3_limite"].to_numpy(), ser["vault_R_limite"].to_numpy())[0, 1])
    N, R = res["vault_N3_limite"], res["vault_R_limite"]
    regola3 = {"rendimento_netto_positivo": bool(N["rendimento_composto"] > 0), "sharpe_52": N["settimanale_da_equity"]["sharpe"],
               "sharpe_almeno_1_12": bool(N["settimanale_da_equity"]["sharpe"] >= SOGLIA_SHARPE_VAULT)}
    regola3["sharpe_almeno_1_126"] = regola3.pop("sharpe_almeno_1_12")
    regola3["discesa_fine_settimana"] = N["discesa_fine_settimana"]
    regola3["discesa_non_oltre_meno_39_8"] = bool(N["discesa_fine_settimana"] >= SOGLIA_DISCESA_VAULT)
    regola3["superata"] = regola3["rendimento_netto_positivo"] and regola3["sharpe_almeno_1_126"] and regola3["discesa_non_oltre_meno_39_8"]
    conf = {
        c: {k: {"N3": res[f"vault_N3_{c}"][k], "R": res[f"vault_R_{c}"][k]}
            for k in ("rendimento_composto", "per_anno_composto", "discesa_fine_settimana", "discesa_dentro_chiusure_orarie",
                      "discesa_dentro_caso_peggiore", "stop_scatti", "settimane_fuori", "liquidazioni_1pc", "liquidazioni_2_5pc")}
        for c in ("limite", "mercato")}
    out = {"commit": cm, "impronta_pannello": imp, "quote_toccate": qt, "periodo": [sc.data(int(lg[0])), sc.data(int(lg[-1]) + 6)], "settimane": n, "risultati": res, "regola_3_vault_N3_a_limite": regola3,
           "N3_contro_R": conf, "correlazione_N3_R": corr, "candele_a_1_ora": st,
           "beta_e_scalatura": {"beta_long_medio": float(np.nanmean(bl_[r0:r0 + n])), "beta_short_medio": float(np.nanmean(bs_[r0:r0 + n])),
                                "settimane_a_o_b_al_limite": int(((a_[r0:r0 + n] <= 0.5) | (a_[r0:r0 + n] >= 1.5) | (b_[r0:r0 + n] <= 0.5) | (b_[r0:r0 + n] >= 1.5)).sum())}}
    (RIS / "vault_risultati.json").write_text(json.dumps(out, indent=1, default=b.conv))
    for idv, ws in ser.items():
        ws.rename("netto").to_csv(RIS / f"{idv}_settimane.csv.gz")
    for idv, r in res.items():
        misure = {k: r[k] for k in ("rendimento_composto", "annuo_composto", "per_anno_composto", "discesa_fine_settimana", "discesa_dentro_chiusure_orarie",
                                    "discesa_dentro_caso_peggiore", "stop_scatti", "liquidazioni_1pc", "liquidazioni_2_5pc", "settimane_fuori",
                                    "costo_medio_per_unita_di_giro", "spese_annue_senza_stop", "lunedi_peso_moneta_oltre_60")}
        misure["sharpe_52"] = r["settimanale_da_equity"]["sharpe"]
        if idv == "vault_N3_limite":
            misure["regola_3_vault"] = regola3
        nome, costi = idv.split("_")[1], idv.split("_")[2]
        prove.registra(ID, idv, {"variante": nome, "m": M, "esposizione_lorda": 3.0, "stop": 0.35, "pavimento": 0.65, "ripartenza": "12dic", "costi": costi,
                                 "partenza": "capitale 1 il 2025-01-06", "impronta_pannello": imp}, scala, n, misure, "periodo chiuso, da giudicare (revisore e proprietario)",
                       note=f"periodo chiuso aperto per la 223; {sc.data(int(lg[0]))}..{sc.data(int(lg[-1]) + 6)}", seme=SEME, commit=cm)
    log(f"N3 limite: comp {N['rendimento_composto']:+.3f} sharpe {regola3['sharpe_52']:.2f} stop {N['stop_scatti']} | "
        f"R limite: comp {R['rendimento_composto']:+.3f} stop {R['stop_scatti']} | regola 3 {regola3['superata']}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("chiuso", "secco"):
        print(__doc__)
        sys.exit(2)
    sys.exit(main(a[0]))
