"""Prova 124: «Stocks in Play», rottura dei primi 5 minuti sui titoli con volume anomalo, leva 4 in giornata. Regole: REGOLE.md (+ Chiarimenti del 21/12), letture in AMBIGUITA.md.
Dalla radice:  python3 -m stock.ricerca.prova_124.prova a        (misura dello scarto, SENZA rendimenti -> risultati/costi_minuto.csv)
               python3 -m stock.ricerca.prova_124.prova prepara  (operazioni per titolo e giorno -> dati/operazioni.pkl)
               python3 -m stock.ricerca.prova_124.prova b        (le 6 varianti e i controlli a, d)
               python3 -m stock.ricerca.prova_124.prova c        (controlli a caso b, c: 200 estrazioni, seme 124)
Solo dati fino al 31/12/2024."""
import datetime
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, misure, sharpe
from stock.ricerca.vault import controlla_serie

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
DATI = QUI / "dati"
SEME = 124
CONTO = 40000.0
SEC = 0.00206 / 100                     # tassa SEC sulle vendite
NSLOT, ULT, FINE_ENTRATA = 78, 77, 72   # barre da 5 minuti 9:30..15:55; uscita all'apertura della 77 (15:55); entrata fino alla 72 (15:30)
GRUPPI = ("top100", "altre")
CODICE_ESAME_SPY = 0.144


# ------------------------------------------------------------------ utilità
def _offset(g):
    return int(pd.Timestamp(g.year, g.month, g.day, 12, tz=dc.NEW_YORK).utcoffset().total_seconds() // 60)


def _minuti(d, g):
    t = pd.to_datetime(d["ora"], utc=True)
    return (t.dt.hour * 60 + t.dt.minute).to_numpy() + _offset(g)


def universo_gruppi():
    """Per mese: simbolo -> posizione per scambi (0 = il più scambiato). I primi 100 sono la fascia «top100»."""
    u = dc.universo_mensile(500); u["mese"] = pd.to_datetime(u["mese"])
    u["rango"] = u.groupby("mese").cumcount()
    return {m: dict(zip(x["simbolo"], x["rango"])) for m, x in u.groupby("mese")}


def calendario():
    from stock.ricerca.prova_124.scarica import calendario as c
    return c()


# ------------------------------------------------------------------ parte A: lo scarto misurato con le barre al minuto (nessun rendimento)
def parte_a():
    cal = calendario(); ug = universo_gruppi(); righe = []
    for g in cal:
        f = DATI / f"c_{g.date()}.csv.gz"
        if not f.exists():
            continue
        d = pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False)
        if d.empty:
            continue
        d["min"] = _minuti(d, g)
        d = d[(d["Volume"] > 0) & (d["Close"] > 0) & (d["High"] >= d["Low"])]
        mese = pd.Timestamp(g.year, g.month, 1); rg = ug.get(mese, {})
        for lato, m0 in (("entrata_9:35", 9 * 60 + 35), ("uscita_15:55", 15 * 60 + 55)):
            x = d[d["min"].isin([m0, m0 + 1])]
            if x.empty:
                continue
            b1 = x[x["min"] == m0].set_index("simbolo")
            m1 = (b1["High"] - b1["Low"]) / b1["Close"] / 2
            gg = x.groupby("simbolo").agg(H=("High", "max"), L=("Low", "min"), C=("Close", "last"))
            m2 = (gg["H"] - gg["L"]) / gg["C"] / 2
            for nome, s in (("M1", m1), ("M2", m2)):
                for sim, v in s.items():
                    if sim in rg:
                        righe.append((g, nome, "top100" if rg[sim] < 100 else "altre", lato, v))
    t = pd.DataFrame(righe, columns=["giorno", "misura", "gruppo", "lato", "S"]); t["anno"] = t["giorno"].dt.year
    out = []
    for (mis, gr, lato), x in t.groupby(["misura", "gruppo", "lato"]):
        for per, xx in [("tutti", x)] + [(str(a), y) for a, y in x.groupby("anno")]:
            out.append({"misura": mis, "gruppo": gr, "lato": lato, "periodo": per, "S_mediana": float(xx["S"].median()), "S_media": float(xx["S"].mean()), "n": len(xx)})
    o = pd.DataFrame(out); o.to_csv(RIS / "costi_minuto.csv", index=False)
    print(o[o["periodo"] == "tutti"].round(6).to_string(index=False))
    return o


def tabella_scarti():
    """(anno, gruppo, lato) -> scarto M1 (mediana) per lato: 'in' = 9:35, 'out' = 15:55."""
    o = pd.read_csv(RIS / "costi_minuto.csv"); o = o[(o["misura"] == "M1") & (o["periodo"] != "tutti")]
    return {(int(r.periodo), r.gruppo, "in" if r.lato.startswith("entrata") else "out"): r.S_mediana for r in o.itertuples()}


# ------------------------------------------------------------------ il motore delle operazioni (una barra da 5 minuti alla volta)
def simula(O, H, L, C, d, livello, t0, dist, s_in, s_out, mercato=False):
    """Vettoriale su n titoli. O,H,L,C: (n,78) con NaN dove manca la barra. d = +1 lungo, -1 corto. livello = prezzo dell'ordine stop.
    Ritorna (riempito, t, e, x, fermato): prezzo d'entrata e di uscita REALI (con lo scarto), t = barra d'entrata."""
    n = len(d); dd = d[:, None]
    Os = O * dd; Hs = np.where(dd > 0, H, -L); Ls = np.where(dd > 0, L, -H)
    ls = d * livello
    with np.errstate(invalid="ignore"):
        if mercato:
            t = np.full(n, t0); ok = ~np.isnan(O[:, t0]); base = Os[:, t0]
        else:
            tocca = Hs[:, t0:FINE_ENTRATA + 1] >= ls[:, None]
            ok = tocca.any(1); t = t0 + tocca.argmax(1)
            ot = Os[np.arange(n), t]; base = np.maximum(ls, ot)
        e = (d * base) * (1 + d * s_in)
        stop_s = d * (e - d * dist)
        k = np.arange(NSLOT)[None, :]
        toc = (Ls <= stop_s[:, None]) & (k >= t[:, None]) & (k <= ULT - 1)
        ferm = toc.any(1) & ok; kk = toc.argmax(1)
        ok_k = Os[np.arange(n), kk]
        base_x = np.where(kk == t, stop_s, np.minimum(stop_s, ok_k))
        x_stop = (d * base_x) * (1 - d * s_in)
        # uscita normale: apertura della barra 15:55 (altrimenti l'ultima chiusura del giorno), scarto delle 15:55
        v = ~np.isnan(C); ultimo = NSLOT - 1 - v[:, ::-1].argmax(1)
        p_fin = np.where(~np.isnan(O[:, ULT]), O[:, ULT], C[np.arange(n), ultimo])
        x_fin = p_fin * (1 - d * s_out)
        x = np.where(ferm, x_stop, x_fin)
    ok = ok & ~np.isnan(e) & ~np.isnan(x)
    return ok, t, e, x, ferm & ok


# ------------------------------------------------------------------ preparazione: le operazioni di ogni titolo e giorno
def caratteristiche_giornaliere():
    a = dc.giornalieri_universo(500).sort_values(["simbolo", "ora"])
    r = pd.read_csv(DATI / "giornalieri_grezzi.csv.gz", parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False).sort_values(["simbolo", "ora"])
    a = a.merge(r[["simbolo", "ora", "Open", "Close", "Volume"]].rename(columns={"Open": "rO", "Close": "rC", "Volume": "rV"}), on=["simbolo", "ora"], how="left")
    gs = a.groupby("simbolo")
    pc = gs["Close"].shift(1)
    tr = np.maximum.reduce([a["High"] - a["Low"], (a["High"] - pc).abs(), (a["Low"] - pc).abs()])
    a["tr"] = tr
    g2 = a.groupby("simbolo")
    a["atr_adj"] = g2["tr"].transform(lambda s: s.rolling(14).mean().shift(1))
    a["vol14"] = g2["rV"].transform(lambda s: s.rolling(14).mean().shift(1))
    rapp = (a["rC"] / a["Close"]); a["rapp_prec"] = rapp.groupby(a["simbolo"]).shift(1)
    a["atr_raw"] = a["atr_adj"] * a["rapp_prec"]
    return a[["simbolo", "ora", "rO", "vol14", "atr_adj", "atr_raw"]]


def prepara():
    assert (RIS / "costi_minuto.csv").exists(), "prima la parte A (scarto misurato)"
    cal = calendario(); ug = universo_gruppi(); S = tabella_scarti(); feat = caratteristiche_giornaliere()
    fd = {g: x.set_index("simbolo") for g, x in feat.groupby("ora")}
    ids = {}; nd = len(cal)
    H5 = np.full((3000, nd), np.nan); H15 = np.full((3000, nd), np.nan)
    pezzi = []; saltati = []
    for i, g in enumerate(cal):
        f = DATI / f"b_{g.date()}.csv.gz"
        d = pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False) if f.exists() else pd.DataFrame()
        if d.empty:
            continue
        d["slot"] = (_minuti(d, g) - 570) // 5
        d = d[(d["slot"] >= 0) & (d["slot"] < NSLOT) & (d["Volume"] > 0) & (d["Close"] > 0) & (d["High"] >= d["Low"])]
        sy, inv = np.unique(d["simbolo"].to_numpy(), return_inverse=True)
        n = len(sy); sl = d["slot"].to_numpy()
        A = {k: np.full((n, NSLOT), np.nan) for k in ("Open", "High", "Low", "Close", "Volume")}
        for k in A:
            A[k][inv, sl] = d[k].to_numpy(float)
        O, Hh, Ll, C, V = A["Open"], A["High"], A["Low"], A["Close"], A["Volume"]
        sid = np.array([ids.setdefault(s, len(ids)) for s in sy]); assert len(ids) < 3000
        V0 = V[:, 0]; V15 = np.where(np.isnan(V[:, :3]).all(1), np.nan, np.nansum(V[:, :3], axis=1))
        lo = max(0, i - 14)
        def relativo(Hm, cur):
            h = Hm[sid, lo:i]
            cnt = (~np.isnan(h)).sum(1)
            with np.errstate(all="ignore"):
                m = np.nanmean(h, axis=1)
                return np.where(cnt >= 10, cur / m, np.nan)
        rv5 = relativo(H5, V0); rv15 = relativo(H15, V15)
        H5[sid, i] = V0; H15[sid, i] = V15                                  # la storia si aggiorna DOPO il calcolo di oggi
        mese = pd.Timestamp(g.year, g.month, 1); rg = ug.get(mese, {})
        if not rg or g not in fd:
            continue
        if np.isfinite(O[:, ULT]).mean() < 0.3:
            saltati.append(str(g.date())); continue                         # mezza giornata: niente 15:55
        membro = np.array([s in rg for s in sy]); df = fd[g].reindex(sy)
        ok = (membro & (df["rO"].to_numpy() > 5) & (df["vol14"].to_numpy() >= 1e6) & (df["atr_raw"].to_numpy() > 0.5) & (df["atr_adj"].to_numpy() > 0)
              & ~np.isnan(rv5) & ~np.isnan(O[:, 0]) & ~np.isnan(C[:, 0]))
        if not ok.any():
            continue
        w = np.where(ok)[0]; sy = sy[w]; O, Hh, Ll, C, V = O[w], Hh[w], Ll[w], C[w], V[w]
        rv5, rv15 = rv5[w], rv15[w]; dist = 0.1 * df["atr_adj"].to_numpy()[w]
        grp = np.array([0 if rg[s] < 100 else 1 for s in sy])
        sin = np.array([S[(g.year, GRUPPI[k], "in")] for k in grp]); sout = np.array([S[(g.year, GRUPPI[k], "out")] for k in grp])
        d = np.sign(C[:, 0] - O[:, 0]); d[np.isnan(d)] = 0
        # primo quarto d'ora (V4)
        O15 = O[:, 0]; C15 = np.array([c[~np.isnan(c)][-1] for c in C[:, :3]]); H15x = np.nanmax(Hh[:, :3], axis=1); L15x = np.nanmin(Ll[:, :3], axis=1)
        d15 = np.sign(C15 - O15)
        r = pd.DataFrame({"i": i, "giorno": g, "simbolo": sy, "gruppo": grp, "rv5": rv5, "rv15": rv15, "dist": dist, "d": d, "d15": d15, "sin": sin, "sout": sout})
        liv = np.where(d > 0, Hh[:, 0], Ll[:, 0]); liv15 = np.where(d15 > 0, np.nanmax(Hh[:, :3], axis=1), np.nanmin(Ll[:, :3], axis=1))
        def aggiungi(nome, dir_, livello, t0, si, so, mercato=False):
            m = dir_ != 0
            res = [np.zeros(len(sy), bool), np.zeros(len(sy), int), np.full(len(sy), np.nan), np.full(len(sy), np.nan), np.zeros(len(sy), bool)]
            if m.any():
                o = simula(O[m], Hh[m], Ll[m], C[m], dir_[m], livello[m], t0, dist[m], si[m], so[m], mercato)
                for a_, b_ in zip(res, o):
                    a_[m] = b_
            for k, a_ in zip(("ok", "t", "e", "x", "st"), res):
                r[f"{nome}_{k}"] = a_
        aggiungi("A", d, liv, 1, sin, sout)
        aggiungi("A2", d, liv, 1, 2 * sin, 2 * sout)
        aggiungi("Ac", -d, np.where(-d > 0, Hh[:, 0], Ll[:, 0]), 1, sin, sout)
        aggiungi("B", d15, liv15, 3, sin, sout)
        aggiungi("C", d, liv, 1, sin, sout, mercato=True)
        pezzi.append(r)
        if i % 250 == 0:
            print("giorno", i, g.date(), flush=True)
    R = pd.concat(pezzi, ignore_index=True)
    R.to_pickle(DATI / "operazioni.pkl")
    json.dump({"mezze_giornate_saltate": saltati, "righe": len(R), "giorni": int(R["i"].nunique())}, open(RIS / "preparazione.json", "w"))
    print("operazioni", len(R), "giorni", R["i"].nunique(), "mezze giornate saltate", len(saltati))
    return R


# ------------------------------------------------------------------ dimensione e serie
def dimensiona(ok, t, e, x, d, dist, N, L):
    """Per R estrazioni di k titoli: riempimento in ordine di tempo, rischio 1%/N del conto sul movimento dello stop, tetto di esposizione L x conto
    (l'esposizione di una posizione fermata dallo stop non si libera), quote intere. Ritorna (profitto netto in $, quote (R,k) nell'ordine di tempo, ordine)."""
    R, k = ok.shape
    ordine = np.argsort(np.where(ok, t, 999), axis=1, kind="stable")
    tk = lambda a: np.take_along_axis(a, ordine, 1)
    okS, eS, xS, dS, distS = tk(ok), np.where(tk(ok), tk(e), 1.0), np.where(tk(ok), tk(x), 1.0), tk(d), np.where(tk(ok), tk(dist), 1.0)
    rischio = 0.01 * CONTO / N; tetto = L * CONTO; usato = np.zeros(R); sh = np.zeros((R, k))
    for j in range(k):
        s0 = np.floor(rischio / distS[:, j]); s1 = np.floor((tetto - usato) / eS[:, j])
        s = np.where(okS[:, j], np.maximum(np.minimum(s0, s1), 0.0), 0.0)
        usato += s * eS[:, j]; sh[:, j] = s
    venduto = np.where(dS > 0, xS, eS) * sh
    pnl = (sh * dS * (xS - eS)).sum(1) - SEC * venduto.sum(1)
    return pnl, sh, (okS, eS, xS, dS, distS, ordine)


def serie_variante(R, cal, sel, N, L, dir_col="d", solo_lungo=False, raccogli=False, prefisso="A", pool=None):
    """sel: 'rv5' o 'rv15' (classifica per volume relativo, almeno 1,0). Una serie giornaliera (profitto/conto) su tutti i giorni del calendario."""
    pn = np.zeros(len(cal)); npos = np.zeros(len(cal)); tr = []
    for i, x in R.groupby("i"):
        x = x[x[sel] >= 1.0].sort_values(sel, ascending=False, kind="stable").head(N)
        if x.empty:
            continue
        ok = x[f"{prefisso}_ok"].to_numpy()[None, :].copy()
        dd = x[dir_col].to_numpy()[None, :] * (-1 if prefisso == "Ac" else 1)
        if solo_lungo:
            ok &= dd > 0
        p, sh, (okS, eS, xS, dS, distS, ordine) = dimensiona(ok, x[f"{prefisso}_t"].to_numpy()[None, :], x[f"{prefisso}_e"].to_numpy()[None, :],
                                                           x[f"{prefisso}_x"].to_numpy()[None, :], dd, x["dist"].to_numpy()[None, :], N, L)
        pn[i] = p[0] / CONTO; npos[i] = (sh[0] > 0).sum()
        if raccogli:
            st = np.take_along_axis(x[f"{prefisso}_st"].to_numpy()[None, :], ordine, 1)[0]
            sin = np.take_along_axis(x["sin"].to_numpy()[None, :], ordine, 1)[0]; sout = np.take_along_axis(x["sout"].to_numpy()[None, :], ordine, 1)[0]
            mult = 2.0 if prefisso == "A2" else 1.0
            m = sh[0] > 0
            ret = dS[0] * (xS[0] - eS[0]) / eS[0]
            costo = mult * (sin + np.where(st, sin, sout))
            for a_ in np.where(m)[0]:
                tr.append((i, ret[a_], costo[a_], bool(st[a_]), bool(dS[0][a_] > 0)))
    idx = pd.DatetimeIndex(cal, name="giorno")
    return pd.Series(pn, index=idx), pd.Series(npos, index=idx), pd.DataFrame(tr, columns=["i", "ret", "costo", "stop", "lungo"]) if raccogli else None


def mis_conto(conto):
    eq = np.cumprod(1 + np.asarray(conto, float))
    if (eq <= 0).any():
        return float("nan"), -1.0
    return float(eq[-1] ** (252 / len(eq)) - 1), float((eq / np.maximum.accumulate(eq) - 1).min())


def valuta(x, spy_cc, cc):
    """x = serie del giorno oltre i contanti (tipo E). Conto = contanti + serie; l'esame toglie i contanti UNA volta (contanti=)."""
    cc = cc.reindex(x.index); sp = spy_cc.reindex(x.index)
    e = esame(x + cc, sp, contanti=cc)
    ann, dd = mis_conto(x + cc); sa, sd = mis_conto(sp)
    e["conto"] = {"annuo": ann, "discesa": dd, "spy_annuo": sa, "spy_discesa": sd, "criterio": bool(ann == ann and ann > sa and dd >= sd)}
    att = x[x != 0]
    e["correlazione_spy"] = float(x.corr(sp))
    return e


def registra(variante, parametri, giorni, sh, annuo, esito, note=""):
    f = QUI / "varianti.csv"
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 124, "variante": variante,
                       "parametri": parametri, "seme": SEME, "giorni": giorni, "sharpe_oltre_contanti": sh, "annuo_conto": annuo, "esito": esito,
                       "commit": "non committato", "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


CONFIG = {
    "V1": dict(sel="rv5", N=20, L=4, prefisso="A", dir_col="d"),
    "V2": dict(sel="rv5", N=20, L=4, prefisso="A", dir_col="d", solo_lungo=True),
    "V3": dict(sel="rv5", N=50, L=4, prefisso="A", dir_col="d"),
    "V4": dict(sel="rv15", N=20, L=4, prefisso="B", dir_col="d15"),
    "V5": dict(sel="rv5", N=20, L=2, prefisso="A", dir_col="d"),
    "V6": dict(sel="rv5", N=20, L=4, prefisso="C", dir_col="d"),
    "ctrl_a_contrario": dict(sel="rv5", N=20, L=4, prefisso="Ac", dir_col="d"),
    "ctrl_d_costo_doppio": dict(sel="rv5", N=20, L=4, prefisso="A2", dir_col="d"),
}


def contesto():
    cal = calendario(); R = pd.read_pickle(DATI / "operazioni.pkl")
    cal = cal[cal >= pd.Timestamp("2016-02-01")]
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"); spy.index = spy.index.tz_localize(None).normalize()
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna().reindex(cal)
    cc = contanti_giornalieri(cal); controlla_serie(cc, prova=124)
    return R, cal, spy_cc, cc


def parte_b():
    R, cal, spy_cc, cc = contesto()
    calfull = calendario(); R = R.assign(i=R["i"])
    off = list(calfull).index(cal[0]); R["i"] = R["i"] - off
    ris = {}
    for nome, k in CONFIG.items():
        try:
            x, npos, tr = serie_variante(R, cal, k["sel"], k["N"], k["L"], k["dir_col"], k.get("solo_lungo", False), True, k["prefisso"])
            controlla_serie(x, prova=124)
            pd.DataFrame({"netto": x, "posizioni": npos}).to_csv(RIS / f"serie_{nome}.csv", index_label="giorno")
            e = valuta(x, spy_cc, cc); m = e["misure"]; cr = e["conto"]
            anni = int(len(cal) / 252)
            r = {"esame": e, "operazioni_anno": float(len(tr) / (len(cal) / 252)), "quota_stop": float(tr["stop"].mean()), "ret_medio_bp": float((tr["ret"].mean() - SEC) * 1e4),
                 "costo_medio_bp": float(tr["costo"].mean() * 1e4 + SEC * 1e4), "quota_lunghe": float(tr["lungo"].mean()), "posizioni_medie_giorno": float(npos[npos > 0].mean()),
                 "giorni_con_posizioni": int((npos > 0).sum())}
            ris[nome] = r
            motivi = e["esame"]["motivi"] + ([] if cr["criterio"] else ["criterio del proprietario non soddisfatto"])
            reg = nome.startswith("ctrl")
            esito = ("CONTROLLO: " if reg else "") + ("PASSA esame+criterio" if (not motivi and e["esame"]["passa_esame_e_confronto"]) else "NON PASSA: " + "; ".join(motivi))
            registra(nome, json.dumps(k), m["giorni"], round(m["sharpe"], 3), round(cr["annuo"], 4), esito)
        except Exception as ex:
            traceback.print_exc(); registra(nome, json.dumps(k), 0, "", "", "FALLITA: " + repr(ex))
    json.dump(ris, open(RIS / "risultati.json", "w"), indent=1, default=str)
    for n, r in ris.items():
        e = r["esame"]; m = e["misure"]; cr = e["conto"]
        print(f"{n[:12]:12s} | op/anno {r['operazioni_anno']:.0f} | Sh {m['sharpe']:.2f} | t {e['in_vigore']['t_robusto']:.2f} | neg {e['esame']['anni_non_positivi']} | conto {cr['annuo']*100:.1f}%/dd {cr['discesa']*100:.0f}% "
              f"(SPY {cr['spy_annuo']*100:.1f}/{cr['spy_discesa']*100:.0f}) | stop {r['quota_stop']:.2f} | ret {r['ret_medio_bp']:.1f}bp costo {r['costo_medio_bp']:.1f}bp | crit {cr['criterio']} | esame {e['esame']['passa_esame_e_confronto']}")
    return ris


# ------------------------------------------------------------------ controlli a caso (b) e (c)
def parte_c(n_estr=200):
    R, cal, spy_cc, cc = contesto()
    calfull = calendario(); off = list(calfull).index(cal[0]); R["i"] = R["i"] - off
    rng = np.random.default_rng(SEME)
    out = {}
    for nome, filtro in (("ctrl_b_a_caso_volume_sotto_1", lambda x: x[x["rv5"] < 1.0]), ("ctrl_c_a_caso_universo", lambda x: x)):
        pn = np.zeros((n_estr, len(cal)))
        for i, x in R.groupby("i"):
            x = filtro(x)
            if len(x) == 0:
                continue
            k = min(20, len(x))
            sc = np.argsort(rng.random((n_estr, len(x))), axis=1)[:, :k]
            g = lambda c: x[c].to_numpy()[sc]
            p, *_ = dimensiona(g("A_ok"), g("A_t"), g("A_e"), g("A_x"), g("d"), g("dist"), 20, 4)
            pn[:, i] = p / CONTO
        ann, shs = [], []
        for r in range(n_estr):
            x = pd.Series(pn[r], index=cal); a, _ = mis_conto(x + cc.reindex(cal)); ann.append(a); shs.append(sharpe(x))
        out[nome] = {"annuo_p95": float(np.nanpercentile(ann, 95)), "sharpe_p95": float(np.nanpercentile(shs, 95)), "annuo_mediano": float(np.nanmedian(ann)), "sharpe_mediano": float(np.median(shs)),
                     "annuo_min": float(np.nanmin(ann)), "annuo_max": float(np.nanmax(ann))}
        pd.DataFrame({"annuo": ann, "sharpe": shs}).to_csv(RIS / f"{nome}.csv", index_label="estrazione")
        v1 = json.load(open(RIS / "risultati.json"))["V1"]["esame"]
        out[nome]["V1_annuo"] = v1["conto"]["annuo"]; out[nome]["V1_sharpe"] = v1["misure"]["sharpe"]
        out[nome]["V1_batte_p95"] = bool(v1["conto"]["annuo"] > out[nome]["annuo_p95"] and v1["misure"]["sharpe"] > out[nome]["sharpe_p95"])
        registra(nome, json.dumps({"estrazioni": n_estr, "seme": SEME}), len(cal), round(out[nome]["sharpe_mediano"], 3), round(out[nome]["annuo_mediano"], 4),
                 f"CONTROLLO: V1 {'batte' if out[nome]['V1_batte_p95'] else 'NON batte'} il 95° percentile", json.dumps(out[nome]))
    json.dump(out, open(RIS / "controlli_a_caso.json", "w"), indent=1)
    print(json.dumps(out, indent=0)[:1500])
    return out


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else "tutto"
    if cosa == "a": parte_a()
    elif cosa == "prepara": prepara()
    elif cosa == "b": parte_b()
    elif cosa == "c": parte_c()
