"""Prova 126: la rottura dei primi 5 minuti su QQQ, SPY e TQQQ, stop controllato sulle barre al minuto. Regole: REGOLE.md, letture: AMBIGUITA.md.
Dalla radice:  python3 -m stock.ricerca.prova_126.prova a   (dati, controlli dei dati, scarto misurato -> risultati/costi_minuto.csv; SENZA rendimenti)
               python3 -m stock.ricerca.prova_126.prova b   (6 varianti + controlli a, c, d, e, f)
               python3 -m stock.ricerca.prova_126.prova c   (controllo b: direzione a caso, 200 estrazioni, seme 126; scelta per il periodo chiuso)
Solo dati fino al 31/12/2024."""
import datetime
import hashlib
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, sharpe
from stock.ricerca.prova_126 import scarica as S
from stock.ricerca.vault import controlla_serie

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
DATI = QUI / "dati"
SEME = 126
CONTO = 40000.0
SEC = 0.00206 / 100
MINIMO = 0.0002                      # scarto minimo 0,02% (README)
N = 390                              # minuti 9:30..15:59
ULT = 385                            # minuto 15:55
LAST_STOP = 384                      # ultimo minuto in cui si controlla lo stop (15:54)
FONDI = ["QQQ", "SPY", "TQQQ"]
LEVE = (4, 2, 1)
SOGLIA_DISCESA = -0.34

CONFIG = {
    "V1": dict(fondo="QQQ", barra=5, stop=True, salto=False),
    "V2": dict(fondo="SPY", barra=5, stop=True, salto=False),
    "V3": dict(fondo="TQQQ", barra=5, stop=True, salto=False),
    "V4": dict(fondo="QQQ", barra=5, stop=False, salto=False),
    "V5": dict(fondo="QQQ", barra=15, stop=True, salto=False),
    "V6": dict(fondo="QQQ", barra=5, stop=True, salto=True),
}


# ------------------------------------------------------------------ dati
def _offset(g):
    return int(pd.Timestamp(g.year, g.month, g.day, 12, tz=S.NY).utcoffset().total_seconds() // 60)


def carica():
    """Matrici (giorni x 390 minuti) per fondo. Cache in dati/arr.npz."""
    cal = S.calendario(); f = DATI / "arr.npz"
    if f.exists():
        z = np.load(f)
        return cal, {F: {k: z[f"{F}_{k}"] for k in ("Open", "High", "Low", "Close")} for F in FONDI}
    A = {F: {k: np.full((len(cal), N), np.nan) for k in ("Open", "High", "Low", "Close")} for F in FONDI}
    for i, g in enumerate(cal):
        p = DATI / f"m_{g.date()}.csv.gz"
        d = pd.read_csv(p, dtype={"simbolo": str}, keep_default_na=False) if p.exists() else pd.DataFrame()
        if d.empty:
            continue
        t = pd.to_datetime(d["ora"], utc=True)
        d["slot"] = (t.dt.hour * 60 + t.dt.minute).to_numpy() + _offset(g) - 570
        d = d[(d["slot"] >= 0) & (d["slot"] < N) & (d["Volume"] > 0) & (d["Close"] > 0) & (d["High"] >= d["Low"])]
        for F in FONDI:
            x = d[d["simbolo"] == F]
            for k in A[F]:
                A[F][k][i, x["slot"].to_numpy()] = x[k].to_numpy(float)
    np.savez_compressed(f, **{f"{F}_{k}": A[F][k] for F in FONDI for k in A[F]})
    return cal, A


def giornalieri(cal):
    d = pd.read_csv(DATI / "giornalieri.csv.gz", parse_dates=["ora"])
    out = {}
    for F in FONDI:
        x = d[d["simbolo"] == F].set_index("ora").sort_index()
        pc = x["Close"].shift(1)
        tr = np.maximum.reduce([x["High"] - x["Low"], (x["High"] - pc).abs(), (x["Low"] - pc).abs()])
        x["atr"] = pd.Series(tr, index=x.index).rolling(14).mean().shift(1)     # i 14 giorni PRIMA
        x["prec"] = pc
        out[F] = x.reindex(cal)
    return out


def valido_giorni(cal):
    """Mezza giornata = chiusura anticipata delle 13:00: il volume al minuto dello SPY fra 15:30 e 15:59 è meno del 30% di quello fra 12:00 e 12:59
    (le barre dopo le 13:00 sono solo dopo-borsa). Misurato: 18 giorni sotto 0,011, tutti gli altri sopra 1,0. Saltate per tutti i fondi."""
    f = DATI / "rapporto_volume_chiusura.csv"
    if not f.exists():
        r = {}
        for g in cal:
            d = pd.read_csv(DATI / f"m_{g.date()}.csv.gz", dtype={"simbolo": str}, keep_default_na=False); d = d[d["simbolo"] == "SPY"]
            t = pd.to_datetime(d["ora"], utc=True); sl = (t.dt.hour * 60 + t.dt.minute).to_numpy() + _offset(g) - 570; v = d["Volume"].to_numpy(float)
            a = v[(sl >= 150) & (sl < 210)].sum(); b = v[(sl >= 360) & (sl < 390)].sum()
            r[g] = (b / 30) / (a / 60) if a > 0 else np.nan
        pd.Series(r).to_csv(f)
    s = pd.read_csv(f, index_col=0, parse_dates=True).iloc[:, 0].reindex(cal)
    return (s >= 0.3).to_numpy()


# ------------------------------------------------------------------ parte A: dati e scarto (nessun rendimento)
def registra(variante, parametri, giorni, sh, annuo, esito, note="", scala="giornaliera, barre al minuto"):
    f = QUI / "varianti.csv"
    p = json.dumps(parametri, sort_keys=True, default=str) if not isinstance(parametri, str) else parametri
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 126, "variante": variante,
                       "parametri": p, "impronta": hashlib.sha1(p.encode()).hexdigest()[:10], "scala_di_tempo": scala, "commit": "non committato",
                       "seme": SEME, "giorni": giorni, "sharpe_oltre_contanti": sh, "annuo_conto": annuo, "esito": esito, "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


def parte_a():
    cal, A = carica(); G = giornalieri(cal)
    valido = valido_giorni(cal)
    c = {"giorni_calendario": len(cal), "mezze_giornate_o_senza_dati_SPY": int((~valido).sum())}
    for F in FONDI:
        O, H, L, C = (A[F][k] for k in ("Open", "High", "Low", "Close"))
        c[F] = {"giorni_senza_nessuna_barra": int(np.isnan(O).all(1).sum()),
                "senza_barra_9:30": int((np.isnan(O[:, 0]) & valido).sum()), "senza_barra_9:35": int((np.isnan(O[:, 5]) & valido).sum()),
                "senza_barra_9:45": int((np.isnan(O[:, 15]) & valido).sum()), "senza_barra_15:55": int((np.isnan(O[:, ULT]) & valido).sum()),
                "senza_nessuna_barra_15:55-15:59": int((np.isnan(O[:, ULT:]).all(1) & valido).sum()),
                "barre_medie_al_giorno": float(np.isfinite(O).sum(1)[valido].mean()),
                "giorni_con_meno_di_200_barre": int(((np.isfinite(O).sum(1) < 200) & valido).sum())}
        gd = G[F]
        gap = (gd["Open"] / gd["prec"] - 1).abs()
        c[F]["salti_giornalieri_oltre_25%"] = [str(x.date()) for x in gap[gap > 0.25].index]
        ultimo = np.array([r[~np.isnan(r)][-1] if (~np.isnan(r)).any() else np.nan for r in C])
        rapp = (ultimo / gd["Close"].to_numpy() - 1)
        c[F]["ultimo_minuto_contro_chiusura_giornaliera_oltre_3%"] = int((np.abs(rapp[valido]) > 0.03).sum())
        c[F]["atr_mancante_o_nullo_nel_calendario"] = int((~(gd["atr"] > 0)).sum())
    json.dump(c, open(RIS / "controlli_dati.json", "w"), indent=1)
    anno = np.array([g.year for g in cal])
    righe = []
    for F in FONDI:
        for nome, s in (("entrata_9:35", 5), ("uscita_15:55", ULT), ("info_9:45", 15)):
            amp = (A[F]["High"][:, s] - A[F]["Low"][:, s]) / A[F]["Close"][:, s] / 2
            for a in sorted(set(anno)):
                v = amp[(anno == a) & valido]; v = v[np.isfinite(v)]
                if len(v):
                    m = float(np.median(v)); righe.append({"fondo": F, "anno": int(a), "lato": nome, "mediana": m, "scarto_usato": max(MINIMO, m), "n": len(v)})
    o = pd.DataFrame(righe); o.to_csv(RIS / "costi_minuto.csv", index=False)
    registra("dati_controllo", {"fondi": FONDI}, len(cal), "", "", "OK: controlli dei dati scritti in risultati/controlli_dati.json", json.dumps({k: c[k] for k in ("giorni_calendario", "mezze_giornate_o_senza_dati_SPY")}))
    registra("costi_minuto", {"lati": ["9:35", "15:55", "9:45 info"], "minimo": MINIMO}, len(cal), "", "", "OK: scarto misurato PRIMA di ogni rendimento", "risultati/costi_minuto.csv")
    print(json.dumps({k: c[k] for k in ("giorni_calendario", "mezze_giornate_o_senza_dati_SPY")}))
    for F in FONDI:
        print(F, {k: v for k, v in c[F].items() if k != "salti_giornalieri_oltre_25%"}, "salti>25%:", c[F]["salti_giornalieri_oltre_25%"][:4])
    t = o[o["anno"].isin([2016, 2020, 2024])].pivot_table(index=["fondo", "lato"], columns="anno", values="scarto_usato")
    print((t * 100).round(3).to_string())


def tabella_scarti():
    o = pd.read_csv(RIS / "costi_minuto.csv")
    return {(r.fondo, int(r.anno), r.lato): r.scarto_usato for r in o.itertuples()}


# ------------------------------------------------------------------ il motore: una operazione al giorno, minuto per minuto
def simula(O, H, L, C, d, t0, dist, s_in, s_out, lettura="media", stop=True, mult=1.0, asta=False):
    """Vettoriale su n giorni. O,H,L,C: (n,390) con NaN dove manca la barra. d = +1 lungo, -1 corto (0 = nessuna operazione).
    s_in, s_out = scarti già col minimo; mult li moltiplica (controllo c). lettura = minuto d'entrata: prudente, media, ottimista.
    Ritorna ok, e (entrata con scarto), x (uscita con scarto), e_raw, x_raw, fermato."""
    n = len(d); idx = np.arange(n); dd = d[:, None]
    Os = O * dd; Ls = np.where(dd > 0, L, -H); Cs = C * dd
    e_raw = O[:, t0]; ok = (d != 0) & ~np.isnan(e_raw)
    e = e_raw * (1 + d * s_in * mult)
    stop_s = d * e - dist                                            # nello spazio col segno: lungo = e - dist, corto = -(e + dist)
    with np.errstate(invalid="ignore"):
        k = np.arange(N)[None, :]
        toc = (Ls <= stop_s[:, None]) & (k >= t0) & (k <= LAST_STOP)
        if lettura == "media":
            toc[:, t0] = Cs[:, t0] <= stop_s
        elif lettura == "ottimista":
            toc[:, t0] = False
        elif lettura != "prudente":
            raise ValueError(lettura)
        ferm = toc.any(1) & ok & stop
        kk = toc.argmax(1)
        px_s = np.where(kk == t0, stop_s, np.minimum(stop_s, Os[idx, kk]))     # il peggiore fra lo stop e l'apertura del minuto (salto)
        px = d * px_s
        sb = np.maximum(MINIMO, (H[idx, kk] - L[idx, kk]) / C[idx, kk] / 2) * mult
        x_stop = px * (1 - d * sb)
        # uscita normale: apertura della prima barra esistente fra 15:55 e 15:59, altrimenti l'ultima chiusura del giorno
        p = np.full(n, np.nan)
        for j in range(N - 1, ULT - 1, -1):
            p = np.where(np.isnan(O[:, j]), p, O[:, j])
        ultimo = N - 1 - (~np.isnan(C))[:, ::-1].argmax(1)
        p = np.where(np.isnan(p), C[idx, ultimo], p)
        if asta:                                                      # non ufficiale: chiusura del minuto 15:59, scarto 0 (README: aste senza scarto)
            p = np.where(np.isnan(C[:, N - 1]), C[idx, ultimo], C[:, N - 1]); x_fin = p
        else:
            x_fin = p * (1 - d * s_out * mult)
        x = np.where(ferm, x_stop, x_fin); x_raw = np.where(ferm, px, p)
    ok = ok & ~np.isnan(e) & ~np.isnan(x) & (e > 0)
    return ok, e, x, e_raw, x_raw, ferm & ok


def opera(cfg, A, G, cal, valido, S_, dirmode="segnale", lettura="media", mult=1.0, d_forzata=None, asta=False):
    """Una variante su tutti i giorni. dirmode: 'segnale' (come da regole), 'contraria'. d_forzata: vettore ±1 (controllo b).
    Ritorna dict con x (serie del giorno = profitto netto / conto), e il dettaglio delle operazioni."""
    F = cfg["fondo"]; O, H, L, C = (A[F][k] for k in ("Open", "High", "Low", "Close")); b = cfg["barra"]
    o0 = O[:, 0]
    with np.errstate(all="ignore"):
        cs = np.array([r[~np.isnan(r)][-1] if (~np.isnan(r)).any() else np.nan for r in C[:, :b]])
        d = np.sign(cs - o0)
        if cfg["salto"]:
            d = np.where(np.sign(o0 - G[F]["prec"].to_numpy()) == d, d, 0)
    d = np.where(np.isnan(d) | np.isnan(o0), 0, d)
    atr = G[F]["atr"].to_numpy()
    d = np.where(valido & (atr > 0), d, 0)
    d_segnale = d.copy()
    if dirmode == "contraria":
        d = -d
    if d_forzata is not None:
        d = np.where(d_segnale != 0, d_forzata, 0)
    anno = np.array([g.year for g in cal])
    s_in = np.array([S_.get((F, a, "entrata_9:35"), MINIMO) for a in anno]); s_out = np.array([S_.get((F, a, "uscita_15:55"), MINIMO) for a in anno])
    ok, e, x, er, xr, ferm = simula(O, H, L, C, d, b, 0.10 * np.nan_to_num(atr), s_in, s_out, lettura, cfg["stop"], mult, asta)
    sh = np.where(ok, np.floor(CONTO / np.where(ok, e, 1.0)), 0.0)
    ok = ok & (sh > 0)
    venduto = np.where(d > 0, x, e) * sh
    pnl = np.where(ok, sh * d * (x - e) - SEC * venduto, 0.0)
    ret_netto = np.where(ok, pnl / (sh * np.where(ok, e, 1.0)), np.nan)
    ret_lordo = np.where(ok, d * (xr - er) / np.where(ok, er, 1.0), np.nan)
    return {"x": pnl / CONTO, "ok": ok, "d": d, "ferm": ferm, "netto": ret_netto, "lordo": ret_lordo, "d_segnale": d_segnale}


# ------------------------------------------------------------------ misure
def mis_conto(conto):
    eq = np.cumprod(1 + np.asarray(conto, float))
    if (eq <= 0).any():
        return float("nan"), -1.0
    return float(eq[-1] ** (252 / len(eq)) - 1), float((eq / np.maximum.accumulate(eq) - 1).min())


def contesto():
    cal = S.calendario()
    d = pd.read_csv(DATI / "giornalieri.csv.gz", parse_dates=["ora"])
    s = d[d["simbolo"] == "SPY"].set_index("ora").sort_index()
    spy_cc = (s["Close"] / s["Close"].shift(1) - 1)
    spy_cc.iloc[0] = s["Close"].iloc[0] / s["Open"].iloc[0] - 1          # 4/1/2016: nessuna chiusura di ieri (Alpaca parte dal 2016): apertura-chiusura
    spy_cc = spy_cc.reindex(cal)
    cc = contanti_giornalieri(cal); controlla_serie(cc, prova=126)
    return cal, spy_cc, cc


def scelta_leva(x, cc, soglia=SOGLIA_DISCESA):
    """Leva più alta fra 4, 2, 1 con discesa non oltre la soglia; se nemmeno 1 ci sta, 1 (e il criterio non è soddisfatto)."""
    for L in LEVE:
        a, dd = mis_conto(L * x + cc)
        if dd >= soglia:
            return L
    return 1


def valuta(x, spy_cc, cc):
    """x = serie del giorno oltre i contanti (tipo E). Conto = contanti + L x serie; l'esame toglie i contanti UNA volta (contanti=)."""
    cc = cc.reindex(x.index); sp = spy_cc.reindex(x.index)
    e = esame(x + cc, sp, contanti=cc)
    sa, sd = mis_conto(sp)
    e["spy_conto"] = {"annuo": sa, "discesa": sd}
    e["conto"] = {}
    for L in LEVE:
        a, dd = mis_conto(L * x + cc); e["conto"][str(L)] = {"annuo": a, "discesa": dd}
    L = scelta_leva(x, cc); c = e["conto"][str(L)]
    e["leva_criterio"] = L
    e["criterio"] = bool(c["annuo"] == c["annuo"] and c["annuo"] > sa and c["discesa"] >= SOGLIA_DISCESA)
    Lb = scelta_leva(x, cc, sd); cb = e["conto"][str(Lb)]
    e["criterio_discesa_spy"] = bool(cb["annuo"] == cb["annuo"] and cb["annuo"] > sa and cb["discesa"] >= sd)
    e["correlazione_spy"] = float(x.corr(sp))
    return e


def dettaglio(r, nd):
    ok = r["ok"]; n = int(ok.sum()); anni = nd / 252
    return {"operazioni": n, "operazioni_anno": float(n / anni), "quota_stop": float(r["ferm"][ok].mean()) if n else float("nan"),
            "lordo_bp": float(np.nanmean(r["lordo"]) * 1e4) if n else float("nan"), "netto_bp": float(np.nanmean(r["netto"]) * 1e4) if n else float("nan"),
            "costo_bp": float((np.nanmean(r["lordo"]) - np.nanmean(r["netto"])) * 1e4) if n else float("nan"),
            "quota_lunghe": float((r["d"][ok] > 0).mean()) if n else float("nan")}


def riga(nome, e, dt):
    m = e["misure"]; L = e["leva_criterio"]; c = e["conto"][str(L)]
    return (f"{nome:14s} | op/anno {dt['operazioni_anno']:.0f} | Sh {m['sharpe']:.2f} | t {e['in_vigore']['t_robusto']:.2f} | neg {len(e['esame']['anni_non_positivi'])} | "
            f"L{L} conto {c['annuo']*100:.1f}%/dd {c['discesa']*100:.0f}% (SPY {e['spy_conto']['annuo']*100:.1f}/{e['spy_conto']['discesa']*100:.0f}) | stop {dt['quota_stop']:.2f} | "
            f"lordo {dt['lordo_bp']:.1f} netto {dt['netto_bp']:.1f} costo {dt['costo_bp']:.1f}bp | crit {e['criterio']} | esame {e['esame']['passa_esame_e_confronto']}")


def esito_testo(e, controllo=False):
    motivi = e["esame"]["motivi"] + ([] if e["criterio"] else ["criterio del proprietario non soddisfatto"])
    return ("CONTROLLO: " if controllo else "") + ("PASSA esame+criterio" if (not motivi and e["esame"]["passa_esame_e_confronto"]) else "NON PASSA: " + "; ".join(motivi))


def esegui_e_registra(nome, cfg, ctx, controllo=False, **kw):
    cal, A, G, valido, S_, spy_cc, cc = ctx
    try:
        r = opera(cfg, A, G, cal, valido, S_, **kw)
        x = pd.Series(r["x"], index=pd.DatetimeIndex(cal, name="giorno")); controlla_serie(x, prova=126)
        e = valuta(x, spy_cc, cc); dt = dettaglio(r, len(cal)); c = e["conto"][str(e["leva_criterio"])]
        registra(nome, {**cfg, **{k: v for k, v in kw.items() if k != "d_forzata"}}, dt["operazioni"], round(e["misure"]["sharpe"], 3), round(c["annuo"], 4), esito_testo(e, controllo),
                 f"leva {e['leva_criterio']}; lordo {dt['lordo_bp']:.1f}bp netto {dt['netto_bp']:.1f}bp")
        return {"x": x, "e": e, "dt": dt, "r": r}
    except Exception as ex:
        traceback.print_exc(); registra(nome, {**cfg, **{k: v for k, v in kw.items() if k != "d_forzata"}}, 0, "", "", "FALLITA: " + repr(ex)); return None


def contesto_completo():
    cal, spy_cc, cc = contesto(); cal2, A = carica(); assert (cal2 == cal).all()
    G = giornalieri(cal); valido = valido_giorni(cal)
    return cal, A, G, valido, tabella_scarti(), spy_cc, cc


def parte_b():
    ctx = contesto_completo(); cal = ctx[0]; ris = {}; serie = {}
    voci = [(n, c, {}, False) for n, c in CONFIG.items()]
    v1 = CONFIG["V1"]
    voci += [("ctrl_a_direzione_contraria", v1, dict(dirmode="contraria"), True), ("ctrl_c_scarto_doppio", v1, dict(mult=2.0), True),
             ("ctrl_e_lettura_prudente", v1, dict(lettura="prudente"), True), ("ctrl_e_lettura_ottimista", v1, dict(lettura="ottimista"), True)]
    for nome, cfg, kw, ctl in voci:
        o = esegui_e_registra(nome, cfg, ctx, ctl, **kw)
        if o is None:
            continue
        serie[nome] = o["x"]
        o["x"].to_csv(RIS / f"serie_{nome}.csv", header=["serie_oltre_i_contanti"], index_label="giorno")
        ris[nome] = {"esame": o["e"], "dettaglio": o["dt"]}
        print(riga(nome[:14], o["e"], o["dt"]))
    # controllo d: V1 senza i 10 giorni migliori (messi a 0)
    try:
        x = serie["V1"].copy(); migliori = x.nlargest(10).index; x[migliori] = 0.0
        cal_, spy_cc, cc = ctx[0], ctx[5], ctx[6]
        e = valuta(x, spy_cc, cc); c = e["conto"][str(e["leva_criterio"])]
        ris["ctrl_d_senza_10_migliori"] = {"esame": e, "giorni_tolti": [str(g.date()) for g in migliori], "somma_giorni_tolti": float(serie["V1"][migliori].sum())}
        registra("ctrl_d_senza_10_migliori", {"base": "V1", "tolti": 10}, int((x != 0).sum()), round(e["misure"]["sharpe"], 3), round(c["annuo"], 4), esito_testo(e, True),
                 "i 10 giorni messi a 0: " + ",".join(str(g.date()) for g in migliori))
        print(f"ctrl_d senza 10 migliori | Sh {e['misure']['sharpe']:.2f} | t {e['in_vigore']['t_robusto']:.2f} | conto L{e['leva_criterio']} {c['annuo']*100:.1f}%")
    except Exception as ex:
        traceback.print_exc(); registra("ctrl_d_senza_10_migliori", {"base": "V1"}, 0, "", "", "FALLITA: " + repr(ex))
    # controllo f: correlazioni
    try:
        t13 = pd.read_csv(QUI.parent / "prova_013/risultati/serie_1.csv", index_col=0, parse_dates=True)["netto"]
        cor = {}
        for n in ("V1", "V2", "V3", "V4", "V5", "V6"):
            x = serie[n]; cor[n] = {"spy": float(x.corr(ctx[5].reindex(x.index))), "prova13": float(x.reindex(t13.index).corr(t13)), "giorni_in_comune_13": int(len(t13.reindex(x.index).dropna()))}
        ris["ctrl_f_correlazioni"] = cor
        registra("ctrl_f_correlazioni", {"con": ["SPY", "prova 13 serie_1 netto"]}, len(cal), "", "", "CONTROLLO: V1 con SPY %.3f, con la 13 %.3f" % (cor["V1"]["spy"], cor["V1"]["prova13"]), json.dumps(cor))
        print("correlazioni V1: SPY %.3f, 13 %.3f" % (cor["V1"]["spy"], cor["V1"]["prova13"]))
    except Exception as ex:
        traceback.print_exc(); registra("ctrl_f_correlazioni", {}, 0, "", "", "FALLITA: " + repr(ex))
    json.dump(ris, open(RIS / "risultati.json", "w"), indent=1, default=str)
    return ris


def parte_asta():
    """Accanto, NON ufficiale (regole, sezione Uscita): uscita alla chiusura del minuto 15:59, scarto 0, per le sei varianti (lettura media)."""
    ctx = contesto_completo(); out = {}
    for n, cfg in CONFIG.items():
        o = esegui_e_registra(f"asta_non_ufficiale_{n}", cfg, ctx, True, asta=True)
        if o:
            out[n] = {"esame": o["e"], "dettaglio": o["dt"]}; print(riga("asta_" + n, o["e"], o["dt"])[:260])
    json.dump(out, open(RIS / "uscita_all_asta_non_ufficiale.json", "w"), indent=1, default=str)


def controllo_b(nome_var, ctx, n_estr=200):
    """Direzione a caso per la variante nome_var: stessi giorni operabili, entrata, stop e uscite uguali, lettura media."""
    cal, A, G, valido, S_, spy_cc, cc = ctx; cfg = CONFIG[nome_var]
    lun = opera(cfg, A, G, cal, valido, S_, d_forzata=np.ones(len(cal)))
    cor = opera(cfg, A, G, cal, valido, S_, d_forzata=-np.ones(len(cal)))
    elegg = lun["d_segnale"] != 0
    pl, ps = np.where(elegg, lun["x"], 0.0), np.where(elegg, cor["x"], 0.0)
    rng = np.random.default_rng(SEME)
    sc = rng.random((n_estr, len(cal))) < 0.5
    X = np.where(sc, pl[None, :], ps[None, :])
    base = json.load(open(RIS / "risultati.json"))[nome_var]["esame"]; L = base["leva_criterio"]
    ccc = cc.reindex(cal).to_numpy()
    ann = np.array([mis_conto(L * X[r] + ccc)[0] for r in range(n_estr)]); shs = np.array([sharpe(pd.Series(X[r])) for r in range(n_estr)])
    out = {"variante": nome_var, "leva": L, "annuo_p95": float(np.nanpercentile(ann, 95)), "sharpe_p95": float(np.nanpercentile(shs, 95)), "annuo_mediano": float(np.nanmedian(ann)),
           "sharpe_mediano": float(np.median(shs)), "annuo_max": float(np.nanmax(ann)), "sharpe_max": float(np.max(shs)),
           "variante_annuo": base["conto"][str(L)]["annuo"], "variante_sharpe": base["misure"]["sharpe"], "giorni_operabili": int(elegg.sum())}
    out["batte_p95"] = bool(out["variante_annuo"] > out["annuo_p95"] and out["variante_sharpe"] > out["sharpe_p95"])
    pd.DataFrame({"annuo": ann, "sharpe": shs}).to_csv(RIS / f"ctrl_b_a_caso_{nome_var}.csv", index_label="estrazione")
    registra(f"ctrl_b_direzione_a_caso_{nome_var}", {"estrazioni": n_estr, "seme": SEME, "variante": nome_var}, int(elegg.sum()), round(out["sharpe_mediano"], 3), round(out["annuo_mediano"], 4),
             f"CONTROLLO: {nome_var} {'batte' if out['batte_p95'] else 'NON batte'} il 95° percentile (annuo e Sharpe)", json.dumps(out))
    return out


def parte_c():
    ctx = contesto_completo(); ris = json.load(open(RIS / "risultati.json")); b = controllo_b("V1", ctx)
    print(json.dumps(b)[:900])
    # scelta per il periodo chiuso: variante con annuo più alto che passa il criterio e il controllo (b) (applicato a lei con lo stesso metodo)
    cand = [(n, ris[n]["esame"]["conto"][str(ris[n]["esame"]["leva_criterio"])]["annuo"]) for n in CONFIG if ris[n]["esame"]["criterio"]]
    cand.sort(key=lambda t: -t[1]); scelta = None; dettagli = {"candidate_che_passano_il_criterio": cand}
    for n, a in cand:
        bb = b if n == "V1" else controllo_b(n, ctx)
        dettagli[f"ctrl_b_{n}"] = bb
        if bb["batte_p95"]:
            scelta = n; break
    dettagli["scelta"] = scelta
    if scelta:
        ctx_ = ctx
        pr = esegui_e_registra(f"scelta_{scelta}_lettura_prudente", CONFIG[scelta], ctx_, True, lettura="prudente") if CONFIG[scelta]["stop"] else None
        dettagli["criterio_con_lettura_prudente"] = bool(pr["e"]["criterio"]) if pr else True
        dettagli["non_decidibile"] = bool(pr is not None and not pr["e"]["criterio"])
    json.dump(dettagli, open(RIS / "scelta_chiuso.json", "w"), indent=1, default=str)
    print(json.dumps(dettagli, default=str)[:900])


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else ""
    if cosa == "a": parte_a()
    elif cosa == "b": parte_b()
    elif cosa == "c": parte_c()
    elif cosa == "asta": parte_asta()
