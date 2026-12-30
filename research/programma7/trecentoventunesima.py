"""Prova 321: la rottura dell'area di rumore in giornata su Bitcoin ed Ether (regole in `TRECENTOVENTUNESIMA.md`, sezione «Chiuso prima del calcolo»).

Solo il periodo di sviluppo (ordini dal 4 gennaio 2021 al 29 dicembre 2024). Nessuna parte casuale: stesso codice e stessi dati, stesso risultato.
Uso:  python3 -m research.programma7.trecentoventunesima            calcola, salva e stampa il riepilogo
      python3 -m research.programma7.trecentoventunesima registra   scrive le tre righe in research/trials/ dal file riassunto.json (una volta sola)
"""
import hashlib
import json
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import seconda as sc
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentoventunesima"
DATI = QUI.parent / "data" / "p321"
ID = "trecentoventunesima"
MONETE = ("BTCUSDT", "ETHUSDT")
MINIMO = {"BTCUSDT": 100.0, "ETHUSDT": 20.0}
PASSO = 0.001
COMM = 0.0005
SCARTO = 0.0001
MEZZ = 30 * 60_000
EPOCA = date(1970, 1, 1)
DA, A = (date(2021, 1, 4) - EPOCA).days, (date(2024, 12, 29) - EPOCA).days
ANNI = (2021, 2022, 2023, 2024)
VARIANTI = ("A", "B", "C")
TIPI = ("uscita", "inversione", "fine giornata", "stop")
# cancello del punto 12: (giornate con segnale, entrate) per anno
CANCELLO = {
    ("A", "BTCUSDT"): ((344, 975), (318, 918), (328, 943), (336, 1035)), ("A", "ETHUSDT"): ((339, 974), (327, 932), (333, 937), (336, 1022)),
    ("B", "BTCUSDT"): ((344, 1027), (317, 985), (328, 1034), (336, 1117)), ("B", "ETHUSDT"): ((339, 1029), (327, 1018), (333, 1021), (336, 1090)),
    ("C", "BTCUSDT"): ((150, 209), (143, 205), (143, 194), (158, 235)), ("C", "ETHUSDT"): ((151, 219), (126, 191), (148, 216), (153, 234)),
}


def carica() -> dict:
    """Le candele a 30 minuti (controllo di impronta, griglia senza buchi, niente dal 2025) e il funding dell'archivio."""
    impronte = json.loads((QUI / "trecentoventesima_scarico.json").read_text())["321"]["coppie"]
    out = {}
    for s in MONETE:
        f = DATI / f"{s}-30m.csv"
        assert hashlib.sha256(f.read_bytes()).hexdigest() == impronte[s]["sha256"], f"impronta diversa: {s}"
        d = pd.read_csv(f)
        t = d["open_time"].to_numpy(np.int64)
        assert t.max() < (vault.GIORNO_FINE + 1) * 86_400_000, "candele nel periodo chiuso"
        assert (np.diff(t) == MEZZ).all(), "candele mancanti"
        r = sc._regolamenti(s, api=False)[0]
        ts = ((r["ts"].to_numpy(np.int64) + 30_000) // 60_000) * 60_000
        k = (ts >= DA * 86_400_000) & (ts < (A + 1) * 86_400_000)
        assert k.sum() == 3 * (A - DA + 1), f"funding incompleto {s}: {k.sum()}"
        assert np.isin(ts[k], t).all()
        fr = np.zeros(len(t))
        fr[np.searchsorted(t, ts[k])] = r["tasso"].to_numpy(float)[k]
        out[s] = dict(t=t, funding=fr, **{c: d[c].to_numpy(float) for c in ("open", "high", "low", "close", "volume", "quote_volume")})
    assert (out[MONETE[0]]["t"] == out[MONETE[1]]["t"]).all()
    return out


def giorno_e_ora(t: np.ndarray, var: str):
    """Per ogni candela: giorno della giornata (dall'epoca), minuto dall'inizio del giorno, giorno della settimana (0 = lunedì)."""
    x = pd.to_datetime(t, unit="ms", utc=True)
    if var == "C":
        x = x.tz_convert("America/New_York")
    loc = x.tz_localize(None)
    g = ((loc.normalize() - pd.Timestamp("1970-01-01")).days).to_numpy()
    return g, (loc.hour * 60 + loc.minute).to_numpy(), loc.dayofweek.to_numpy()


def sigma_giorni(m: dict) -> pd.Series:
    """σ della giornata: deviazione campionaria dei 14 rendimenti semplici fra chiusure a mezzanotte UTC che la precedono."""
    g = m["t"] // 86_400_000
    ch = pd.Series(m["close"]).groupby(g).last()
    return ch.pct_change().rolling(14).std().shift(1)


def segnali(m: dict, var: str, piatta: bool = False):
    """(ordine presente, posizione voluta) all'apertura di ogni candela: deciso alla chiusura della candela prima."""
    g, minuto, sett = giorno_e_ora(m["t"], var)
    if var == "C":
        dentro, n, n_ctrl = (sett < 5) & (minuto >= 570) & (minuto < 960), 13, 12
    else:
        dentro, n, n_ctrl = np.ones(len(g), bool), 48, 46
    idx = np.flatnonzero(dentro)
    assert len(idx) % n == 0
    I = idx.reshape(-1, n)
    assert (g[I] == g[I[:, :1]]).all()
    O = m["open"][I[:, 0]]
    P = m["close"][I]
    mov = pd.DataFrame(np.abs(P / O[:, None] - 1))
    s = mov.rolling(14).mean().shift(1).to_numpy()
    if piatta:
        s = np.repeat(s[:, :n_ctrl].mean(axis=1)[:, None], n, axis=1)
    prec = np.r_[np.nan, P[:-1, -1]]
    U = np.maximum(O, prec)[:, None] * (1 + s)
    L = np.minimum(O, prec)[:, None] * (1 - s)
    if var != "A":
        cv = m["volume"][I].cumsum(1)
        assert (cv[1:] > 0).all()
        with np.errstate(invalid="ignore", divide="ignore"):
            V = m["quote_volume"][I].cumsum(1) / cv
        U, L = np.maximum(U, V), np.minimum(L, V)
    pos = np.where(P > U, 1, np.where(P < L, -1, 0))[:, :n_ctrl]
    esame = (g[I[:, 0]] >= DA) & (g[I[:, 0]] <= A)
    has, des = np.zeros(len(g), bool), np.zeros(len(g), np.int8)
    dove = I[esame][:, :n_ctrl] + 1
    assert np.isfinite(s[esame]).all() and np.isfinite(prec[esame]).all()
    has[dove] = True
    des[dove] = pos[esame]
    return has, des, g, I[esame, 0]


def cancello(D: dict) -> list:
    """Segnali senza stop né ritardo: giornate con segnale ed entrate per anno, contro il punto 12."""
    diversi = []
    for (var, s), atteso in CANCELLO.items():
        has, des, g, _ = segnali(D[s], var)
        i = np.flatnonzero(has)
        gg, p = g[i], des[i].astype(int)
        nuovo_giorno = np.r_[True, gg[1:] != gg[:-1]]
        prima = np.where(nuovo_giorno, 0, np.r_[0, p[:-1]])
        entra = (p != 0) & (p != prima)
        anno = np.array([date.fromordinal(EPOCA.toordinal() + int(x)).year for x in gg])
        trovato = tuple((int(len(np.unique(gg[entra & (anno == a)]))), int(entra[anno == a].sum())) for a in ANNI)
        if trovato != atteso:
            diversi.append((var, s, trovato, atteso))
    return diversi


def simula(D: dict, var: str, ritardo: int = 0, piatta: bool = False, passo: bool = False) -> dict:
    t = D[MONETE[0]]["t"]
    N = len(t)
    g, minuto, sett = giorno_e_ora(t, var)
    fine_a = (minuto == 1410) if var != "C" else np.zeros(N, bool)                 # uscita alla chiusura delle 23:30
    fine_o = ((sett < 5) & (minuto == 960 + 30 * ritardo)) if var == "C" else np.zeros(N, bool)   # uscita all'apertura delle 16:00 / 16:30
    sig, o, h, l, c, fr, has, des, sg = {}, {}, {}, {}, {}, {}, {}, {}, {}
    for s in MONETE:
        m = D[s]
        has[s], des[s], _, _ = segnali(m, var, piatta)
        if ritardo:
            has[s], des[s] = np.r_[False, has[s][:-1]], np.r_[0, des[s][:-1]].astype(np.int8)
        sig[s] = sigma_giorni(m).reindex(g).to_numpy().tolist()
        o[s], h[s], l[s], c[s], fr[s] = (m[k].tolist() for k in ("open", "high", "low", "close", "funding"))
        has[s], des[s] = has[s].tolist(), des[s].tolist()
    tl, gl, fa_, fo_ = t.tolist(), g.tolist(), fine_a.tolist(), fine_o.tolist()
    cassa = 1000.0
    pos = {s: None for s in MONETE}
    fermo = {s: None for s in MONETE}
    ops, sotto_minimo = [], {s: 0 for s in MONETE}
    eq_c, eq_min = np.full(N, np.nan), np.full(N, np.nan)
    i0 = int(np.flatnonzero(t // 86_400_000 >= DA)[0])                             # conto per giorni UTC anche in C
    i1 = int(np.flatnonzero(t // 86_400_000 <= A)[-1]) + 1

    def chiudi(s, i, grezzo, tipo):
        nonlocal cassa
        p = pos[s]
        lato, q = p["lato"], p["q"]
        pieno = grezzo * (1 - lato * SCARTO)
        lordo = lato * q * (grezzo - p["grezzo"])
        sc_u, co_u = q * grezzo * SCARTO, q * pieno * COMM
        cassa += lordo - sc_u - co_u
        spese = p["spese"] + sc_u + co_u
        netto = lordo - spese + p["funding"]
        ops.append((int(tl[i] // 86_400_000), s, lato, p["t"], tl[i] + (MEZZ if tipo == "fine giornata" and var != "C" else 0), TIPI.index(tipo),
                    q, p["pieno"], pieno, p["capitale"], lordo, spese, p["funding"], netto))
        pos[s] = None

    for i in range(i0, i1):
        # 1. funding sulle posizioni aperte prima dell'istante
        for s in MONETE:
            p = pos[s]
            if p is not None and fr[s][i] != 0.0:
                f = -p["lato"] * fr[s][i] * p["q"] * o[s][i]
                cassa += f
                p["funding"] += f
        # 2. stop con l'apertura già oltre
        for s in MONETE:
            p = pos[s]
            if p is not None and p["lato"] * (o[s][i] - p["stop"]) <= 0:
                chiudi(s, i, o[s][i], "stop")
                fermo[s] = gl[i]
        # 3. uscite e inversioni all'apertura
        voglio = {}
        for s in MONETE:
            p = pos[s]
            if fo_[i]:
                if p is not None:
                    chiudi(s, i, o[s][i], "fine giornata")
                continue
            if not has[s][i] or fermo[s] == gl[i]:
                continue
            d = des[s][i]
            if p is not None and d != p["lato"]:
                chiudi(s, i, o[s][i], "uscita" if d == 0 else "inversione")
            if d != 0 and pos[s] is None:
                voglio[s] = d
        # 4. entrate: capitale a mercato dopo le uscite, prima dei costi delle entrate
        if voglio:
            capitale = cassa + sum(p["lato"] * p["q"] * (o[s][i] - p["grezzo"]) for s, p in pos.items() if p is not None)
            for s, d in voglio.items():
                sg_ = sig[s][i]
                nozionale = capitale * 0.5 * min(2.0, 0.02 / sg_)
                prezzo = o[s][i]
                q = nozionale / prezzo
                if passo:
                    q = math.floor(q / PASSO + 1e-9) * PASSO
                    nozionale = q * prezzo
                if nozionale < MINIMO[s]:
                    sotto_minimo[s] += 1
                    continue
                pieno = prezzo * (1 + d * SCARTO)
                spese = q * prezzo * SCARTO + q * pieno * COMM
                cassa -= spese
                pos[s] = dict(lato=d, q=q, grezzo=prezzo, pieno=pieno, stop=pieno * (1 - d * 3 * sg_), t=tl[i], spese=spese,
                              funding=0.0, capitale=capitale)
        # 5. stop dentro la candela e conto al prezzo peggiore
        minimo = 0.0
        for s in MONETE:
            p = pos[s]
            if p is None:
                continue
            peggio = l[s][i] if p["lato"] > 0 else h[s][i]
            if p["lato"] * (peggio - p["stop"]) <= 0:
                chiudi(s, i, p["stop"], "stop")
                fermo[s] = gl[i]
            else:
                minimo += p["lato"] * p["q"] * (peggio - p["grezzo"])
        eq_min[i] = cassa + minimo
        # 6. uscita di fine giornata alla chiusura
        if fa_[i]:
            for s in MONETE:
                if pos[s] is not None:
                    chiudi(s, i, c[s][i], "fine giornata")
        eq_c[i] = cassa + sum(p["lato"] * p["q"] * (c[s][i] - p["grezzo"]) for s, p in pos.items() if p is not None)
        eq_min[i] = min(eq_min[i], eq_c[i])
    assert all(p is None for p in pos.values()), "posizioni aperte alla fine"
    ops = pd.DataFrame(ops, columns=["giorno_uscita", "moneta", "lato", "entrata_ms", "uscita_ms", "tipo", "quantita", "prezzo_entrata",
                                     "prezzo_uscita", "capitale", "lordo", "spese", "funding", "netto"])
    return dict(ops=ops, giorno=t[i0:i1] // 86_400_000, eq=eq_c[i0:i1], eq_min=eq_min[i0:i1], sotto_minimo=sotto_minimo, finale=cassa)


def lunedi(g):
    return g - (g + 3) % 7


def misure(R: dict) -> dict:
    ops = R["ops"].copy()
    eq = pd.Series(R["eq"], index=R["giorno"])
    giorni = eq.groupby(level=0).last()
    fine_sett = giorni.groupby(lunedi(giorni.index.to_numpy())).last()
    assert len(fine_sett) == 208
    inizio = fine_sett.shift(1).fillna(1000.0)
    ops["lunedi"] = lunedi(ops["giorno_uscita"].to_numpy())
    somme = ops.groupby("lunedi")[["lordo", "spese", "funding", "netto"]].sum().reindex(fine_sett.index, fill_value=0.0)
    w = somme.div(inizio, axis=0)
    assert np.allclose(w["netto"], fine_sett / inizio - 1, atol=1e-9)
    w.index.name = "lunedi"
    base = inizio.reindex(ops["lunedi"]).to_numpy()
    for k in ("lordo", "spese", "funding", "netto"):
        ops["c_" + k] = ops[k] / base
    ops["r"] = ops["netto"] / ops["capitale"]
    ops["anno"] = [date.fromordinal(EPOCA.toordinal() + int(x)).year for x in ops["lunedi"]]
    anni_w = np.array([date.fromordinal(EPOCA.toordinal() + int(x)).year for x in w.index])
    # discese: a fine giornata e ai prezzi peggiori di ogni candela
    picco_g = np.maximum.accumulate(np.r_[1000.0, giorni.to_numpy()])
    dg = giorni.to_numpy() / picco_g[1:] - 1
    picco_c = np.maximum.accumulate(np.r_[1000.0, R["eq"]])[:-1]
    dm = pd.Series(R["eq_min"] / picco_c - 1, index=R["giorno"]).groupby(level=0).min()
    apertura = giorni.shift(1).fillna(1000.0)
    rg = giorni / apertura - 1
    rg_min = pd.Series(R["eq_min"], index=R["giorno"]).groupby(level=0).min() / apertura - 1

    def blocco(o, ww, sel_g):
        v, p = o[o["netto"] > 0], o[o["netto"] <= 0]
        nw = len(ww)
        return dict(netto=float(ww["netto"].mean() * 52), lordo=float(ww["lordo"].mean() * 52), spese=float(ww["spese"].mean() * 52),
                    funding=float(ww["funding"].mean() * 52), composto=float((1 + ww["netto"]).prod() - 1), settimane=nw,
                    entrate=int(len(o)), durata_ore=float((o["uscita_ms"] - o["entrata_ms"]).mean() / 3_600_000),
                    vinte=float((o["netto"] > 0).mean()), vincita_media=float(v["r"].mean()), perdita_media=float(p["r"].mean()),
                    peggiore_operazione=float(o["r"].min()), uscite={n: int((o["tipo"] == i).sum()) for i, n in enumerate(TIPI)},
                    peggiore_giorno=float(rg[sel_g].min()), peggiore_settimana=float(ww["netto"].min()),
                    discesa_ai_peggiori=float(dm[sel_g].min()))

    anno_g = np.array([date.fromordinal(EPOCA.toordinal() + int(x)).year for x in lunedi(giorni.index.to_numpy())])
    per_anno = {a: blocco(ops[ops["anno"] == a], w[anni_w == a], anno_g == a) for a in ANNI}
    tot = blocco(ops, w, np.ones(len(giorni), bool))
    n = len(w)

    def quota(m):
        o = ops[m]
        return dict(entrate=int(len(o)), **{k: float(o["c_" + k].sum() * 52 / n) for k in ("netto", "lordo", "spese", "funding")})

    tot.update(discesa_a_fine_giorno=float(dg.min()), finale=float(R["finale"]), conto_minimo=float(np.min(R["eq_min"])),
               peggiore_giorno_minimo=float(rg_min.min()), sotto_minimo=R["sotto_minimo"],
               lungo=quota(ops["lato"] == 1), corto=quota(ops["lato"] == -1),
               **{s: quota(ops["moneta"] == s) for s in MONETE},
               stop_in_perdita_media=float(ops.loc[ops["tipo"] == 3, "r"].mean()) if (ops["tipo"] == 3).any() else None,
               giorni_peggiori=[(date.fromordinal(EPOCA.toordinal() + int(i)).isoformat(), float(x)) for i, x in rg.nsmallest(5).items()],
               tre_date={str(d): (float(rg[(d - EPOCA).days]), float(rg_min[(d - EPOCA).days]))
                         for d in (date(2021, 5, 19), date(2022, 11, 9), date(2024, 8, 5))})
    return dict(w=w, ops=ops, rg=rg, per_anno=per_anno, tot=tot)


def correlazioni(D: dict, rg: pd.Series) -> dict:
    r = {s: pd.Series(D[s]["close"]).groupby(D[s]["t"] // 86_400_000).last().pct_change().reindex(rg.index) for s in MONETE}
    r["metà e metà"] = (r[MONETE[0]] + r[MONETE[1]]) / 2
    return {k: float(np.corrcoef(rg, v)[0, 1]) for k, v in r.items()}


def esegui():
    D = carica()
    diversi = cancello(D)
    if diversi:
        print("CANCELLO NON SUPERATO", diversi)
        raise SystemExit(1)
    print("cancello del punto 12 superato; candele mancanti 0, giornate saltate 0", flush=True)
    RIS.mkdir(exist_ok=True)
    out, settimane = {}, {}
    for var in VARIANTI:
        M = misure(simula(D, var))
        vault.controlla_serie(M["w"]["netto"], "settimane")
        M["w"].to_csv(RIS / f"settimane_{var}.csv.gz")
        o = M["ops"][["giorno_uscita", "moneta", "lato", "entrata_ms", "uscita_ms", "tipo", "quantita", "prezzo_entrata", "prezzo_uscita",
                      "capitale", "lordo", "spese", "funding", "netto"]].copy()
        o["tipo"] = [TIPI[i] for i in o["tipo"]]
        vault.controlla_serie(pd.Series(0.0, index=o["giorno_uscita"].to_numpy()), "giorni")
        o.set_index("giorno_uscita").to_csv(RIS / f"operazioni_{var}.csv.gz")
        settimane[f"321{var}"] = M["w"]["netto"]
        out[var] = dict(per_anno=M["per_anno"], totale=M["tot"], correlazioni=correlazioni(D, M["rg"]),
                        numeri=ast.te.numeri_settimana(M["w"]["netto"]))
        for nome, arg in (("ritardo", dict(ritardo=1)), ("banda_piatta", dict(piatta=True)), ("passo_0001", dict(passo=True))):
            C = misure(simula(D, var, **arg))
            out[var][nome] = dict(totale=C["tot"], per_anno={a: {k: x[k] for k in ("netto", "lordo", "spese", "funding", "entrate")}
                                                           for a, x in C["per_anno"].items()},
                                  numeri=ast.te.numeri_settimana(C["w"]["netto"]),
                                  t_robusto=float(ast.te.numeri_settimana(C["w"]["netto"])["sharpe"] * math.sqrt(208 / 52)
                                                  * math.sqrt(ast.rapporto_robusto(C["w"]["netto"], ast.RITARDI))))
        print("fatta", var, flush=True)
    E = ast.esame(settimane, list(settimane))["candidate"]
    for var in VARIANTI:
        # «altre_prove» legge il mazzo delle altre prove: non è ufficiale, non si salva e non si guarda
        out[var]["esame"] = {k: v for k, v in E[f"321{var}"]["in_vigore"].items() if k != "altre_prove"}
    (RIS / "riassunto.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")
    for var in VARIANTI:
        x = out[var]
        print(var, "netto/lordo/spese per anno",
              " | ".join(f"{a} {p['netto']:+.1%}/{p['lordo']:+.1%}/{p['spese']:.1%}" for a, p in x["per_anno"].items()))
        print(var, f"netto {x['totale']['netto']:+.1%} sharpe {x['numeri']['sharpe']:.2f} fine {x['totale']['finale']:.0f}",
              f"| ritardo {x['ritardo']['totale']['netto']:+.1%} piatta {x['banda_piatta']['totale']['netto']:+.1%}",
              f"passo {x['passo_0001']['totale']['netto']:+.1%}")
    for var in VARIANTI:
        e = out[var]["esame"]
        print(var, f"t robusto {e['t']:.2f} probabilità {e['probabilita']:.3f} {e['esito']}")


def registra():
    out = json.loads((RIS / "riassunto.json").read_text())
    assert not (prove.CARTELLA / f"{ID}.csv").exists(), "registro già scritto"
    for var in VARIANTI:
        x = out[var]
        e, tot = x["esame"], x["totale"]
        prove.registra(ID, var, dict(variante=var, giornata="09:30-16:00 New York, lun-ven" if var == "C" else "00:00 UTC",
                                     prezzo_medio_volumi=var != "A", giorni_banda=14, moltiplicatore=1, controllo_minuti=30,
                                     bersaglio=0.02, tetto=2, stop_sigma=3, commissione=COMM, scarto=SCARTO, monete=list(MONETE),
                                     dal="2021-01-04", al="2024-12-29"),
                       "30 minuti", tot["entrate"],
                       dict(netto_annuo=tot["netto"], lordo_annuo=tot["lordo"], spese_annue=tot["spese"], funding_annuo=tot["funding"],
                            sharpe=x["numeri"]["sharpe"], t_robusto=e.get("t"), probabilita=e.get("probabilita"),
                            discesa_ai_peggiori=tot["discesa_ai_peggiori"],
                            per_anno={a: p["netto"] for a, p in x["per_anno"].items()},
                            ritardo_netto=x["ritardo"]["totale"]["netto"], banda_piatta_netto=x["banda_piatta"]["totale"]["netto"],
                            passo_0001_netto=x["passo_0001"]["totale"]["netto"]),
                       e.get("esito", ""), note="codice non ancora committato", seme=0)
    print("tre righe scritte")


if __name__ == "__main__":
    registra() if sys.argv[1:] == ["registra"] else esegui()
