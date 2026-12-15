"""Prova 63: le societa' «zombie» vendute allo scoperto, coperte, tenute un anno. Regole: REGOLE.md; letture: VERIFICA.md.
Lancio (dopo scarica.py, prepara.py, scarica_raw.py): python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_063/prova.py
Scrive varianti.csv (una riga per variante, anche fallita, in sola aggiunta), risultati/ (serie, composizione, per anno) e un riepilogo di 20 righe.
Seme 63 (scelta dei titoli sani). Periodo di sviluppo: nessun dato dopo il 31 dicembre 2024 (stock/VAULT.md)."""
from __future__ import annotations

import csv
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
from stock.ricerca import dati_comuni as dc, vault  # noqa: E402
from stock.ricerca.prova_001 import esame as es  # noqa: E402
from stock.ricerca.prova_018 import conto  # noqa: E402
from stock.ricerca.prova_063 import motore63 as m  # noqa: E402

QUI = RADICE / "stock/ricerca/prova_063"
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
SEME = 63
ANNI = list(range(2016, 2025))
N_FAMIGLIE_CONTATE = 146       # conteggio grezzo di REGISTRO.md (righe 1-62): da confermare dalla sessione principale
N_SCONTO = 6 + N_FAMIGLIE_CONTATE
N_ALTRI = {"N=6": 6, "N=8 (6 + prove 22 e 46 vicine)": 8}
PREST_5, PREST_10 = 0.05, 0.10
CAP_MIN, CAP_MAX, PREZZO_MIN, DOLLARI_MIN, ETA_MIN = 1e8, 1e10, 2.0, 1e6, 10.0
VARIANTI = {
    1: {"nome": "corto zombie + lungo SPY in dollari", "def": "z1", "cop": "dollari"},
    2: {"nome": "corto zombie + lungo SPY per beta", "def": "z1", "cop": "beta"},
    3: {"nome": "corto zombie + lungo titoli sani", "def": "z1", "cop": "sani"},
    4: {"nome": "zombie con cassa operativa negativa + SPY", "def": "z4", "cop": "dollari"},
    5: {"nome": "zombie per due anni + SPY", "def": "z5", "cop": "dollari"},
    6: {"nome": "zombie con soglia 1,5 + SPY", "def": "z6", "cop": "dollari"},
}
CAMPI = ["ora_utc", "prova", "variante", "parametri", "impronta", "scala_di_tempo", "commit", "seme", "giorni", "rotazioni", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "prob_sconto", "prob_battere_paniere", "prob_battere_spy", "anni_non_positivi", "esito", "note"]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


# ------------------------------------------------------------------------------------------------ dati
class Dati:
    def __init__(self):
        kw = dict(parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
        cols = ["simbolo", "ora", "Open", "Close", "Volume", "PrezzoMedio"]
        d = pd.concat([pd.read_csv(dc.DATI / "giornalieri_universo_500.csv.gz", usecols=cols, **kw),
                       pd.read_csv(dc.DATI / "p21_giornalieri_nuove.csv.gz", usecols=cols, **kw)]).drop_duplicates(["simbolo", "ora"])
        d = vault.taglia(d.set_index("ora")).reset_index()
        d["V"] = d["Volume"] * d["PrezzoMedio"].fillna(d["Close"])
        spy = pd.read_csv(dc.DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
        spy = vault.taglia(spy).rename(columns={"Adj Close": "AdjClose"})
        spy = spy[spy.index >= "2015-01-01"]
        self.cal = spy.index[spy.index >= "2016-01-04"]
        C = d.pivot(index="ora", columns="simbolo", values="Close").reindex(self.cal)
        O = d.pivot(index="ora", columns="simbolo", values="Open").reindex(self.cal, columns=C.columns)
        V = d.pivot(index="ora", columns="simbolo", values="V").reindex(self.cal, columns=C.columns)
        C["__SPY__"] = spy["AdjClose"].reindex(self.cal)
        O["__SPY__"] = (spy["Open"] * spy["AdjClose"] / spy["Close"]).reindex(self.cal)
        V["__SPY__"] = np.nan
        vault.controlla_serie(C)
        self.simboli = list(C.columns)
        self.col = {s: i for i, s in enumerate(self.simboli)}
        self.C, self.O = C.to_numpy(float), O.to_numpy(float)
        self.V60 = V.rolling(60, min_periods=40).mean().to_numpy(float)
        ok = np.isfinite(self.C)
        self.ultimo = np.where(ok, np.arange(len(self.cal))[:, None], -1).max(0)
        self.ret = pd.DataFrame(self.C, index=self.cal).pct_change(fill_method=None).to_numpy(float)
        # prezzi non aggiustati: file della prova 20 (universo delle 500) + scaricati dalla prova 63 per gli altri
        r = pd.read_csv(dc.DATI / "p20_raw_universo.csv.gz", usecols=["simbolo", "ora", "Close"], parse_dates=["ora"], dtype={"simbolo": str},
                        keep_default_na=False)
        f2 = dc.DATI / "p63_raw_chiusure.csv.gz"
        if f2.exists():
            r = pd.concat([r, pd.read_csv(f2, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False)]).drop_duplicates(["simbolo", "ora"])
        r = vault.taglia(r.set_index("ora")).reset_index()
        self.raw = r.pivot(index="ora", columns="simbolo", values="Close").reindex(self.cal).ffill(limit=10)
        el = dc.elenco_titoli().set_index("simbolo")
        self.stato, self.vendibile = el["stato"].to_dict(), el["vendibile_scoperto"].to_dict()
        t = pd.read_csv(dc.DATI / "p61_fred_DTB3.csv")
        t["DTB3"] = pd.to_numeric(t["DTB3"], errors="coerce")
        s = t.set_index(pd.to_datetime(t["Date"]))["DTB3"].ffill()
        self.dtb3 = s.reindex(pd.date_range(s.index.min(), "2024-12-31")).ffill().reindex(self.cal)
        self.fond = pd.read_csv(RIS / "fondamentali.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
        for c in ("c1", "c2", "c3", "ocf", "eta", "azioni"):
            self.fond[c] = pd.to_numeric(self.fond[c], errors="coerce")


# ------------------------------------------------------------------------------------------------ universo per anno
def tabella_anno(D: Dati, anno: int, t0: pd.Timestamp) -> pd.DataFrame:
    """Tutti i simboli con bilanci utilizzabili nell'anno, con prezzo non aggiustato, dollari scambiati, capitalizzazione, possibilita' di entrare a t0."""
    f = D.fond[D.fond["anno"] == anno].copy()
    dec = D.cal[D.cal <= pd.Timestamp(anno, 4, 30)][-1]
    i = D.cal.get_loc(dec)
    f = f[f["simbolo"].isin(D.col)].copy()
    cols = [D.col[s] for s in f["simbolo"]]
    rawv = D.raw.iloc[i]
    f["prezzo"] = [rawv.get(s, np.nan) for s in f["simbolo"]]
    f["dollari"] = D.V60[i, cols]
    f["cap"] = f["prezzo"] * f["azioni"]
    f["entra"] = np.isfinite(D.O[D.cal.get_loc(t0), cols]) & (D.O[D.cal.get_loc(t0), cols] > 0)
    f["colonna"] = cols
    f["in_fascia"] = (f["cap"] >= CAP_MIN) & (f["cap"] <= CAP_MAX) & (f["prezzo"] >= PREZZO_MIN) & (f["dollari"] >= DOLLARI_MIN)
    return f


def un_titolo_per_societa(t: pd.DataFrame) -> pd.DataFrame:
    """Piu' simboli della stessa societa' (classi di azioni): resta quello con piu' dollari scambiati."""
    return t.sort_values("dollari", ascending=False).drop_duplicates("cik")


def insiemi(t: pd.DataFrame) -> dict:
    ok = t["in_fascia"] & t["entra"] & t["c1"].notna() & t["c2"].notna()
    zom_et = ok & (t["eta"] >= ETA_MIN)
    z1 = zom_et & t["c3"].notna() & (t["c1"] < 1) & (t["c2"] < 1) & (t["c3"] < 1)
    return {"z1": z1, "z4": z1 & (t["ocf"] < 0), "z5": zom_et & (t["c1"] < 1) & (t["c2"] < 1),
            "z6": zom_et & t["c3"].notna() & (t["c1"] < 1.5) & (t["c2"] < 1.5) & (t["c3"] < 1.5),
            "sani": ok & t["c3"].notna() & (t["c1"] > 5) & (t["c2"] > 5) & (t["c3"] > 5)}


def scegli_sani(zomb: pd.DataFrame, sani: pd.DataFrame, anno: int) -> pd.DataFrame:
    """Per ogni zombie un titolo sano dello stesso decile di capitalizzazione (i decili sono quelli dei sani nella fascia); se il decile e' vuoto
    o finito, il decile piu' vicino. Scelta a caso con seme 63 + anno, senza ripetizioni. Se i sani sono meno delle zombie, meno titoli."""
    if len(sani) == 0 or len(zomb) == 0:
        return sani.iloc[0:0]
    rs = np.random.RandomState(SEME * 10000 + anno)
    bp = np.quantile(sani["cap"], np.arange(1, 10) / 10)
    dec_s = np.searchsorted(bp, sani["cap"].to_numpy(), side="right")
    dec_z = np.searchsorted(bp, zomb["cap"].to_numpy(), side="right")
    libero = {d: list(np.flatnonzero(dec_s == d)) for d in range(10)}
    scelti = []
    for dz in sorted(dec_z):
        for d in sorted(range(10), key=lambda x: (abs(x - dz), x)):
            if libero[d]:
                k = libero[d].pop(rs.randint(len(libero[d])))
                scelti.append(k)
                break
    return sani.iloc[scelti]


# ------------------------------------------------------------------------------------------------ simulazione
def aggrega(D: Dati, frames: list, primo: pd.Timestamp, fine: pd.Timestamp, lordo_cassa: bool = True) -> pd.DataFrame:
    idx = D.cal[(D.cal >= primo) & (D.cal <= fine)]
    tot = pd.DataFrame(0.0, index=idx, columns=["pnl", "costi", "prestito", "investito"])
    for f in frames:
        tot = tot.add(f.reindex(idx).fillna(0.0), fill_value=0.0)
    gg = pd.Series(np.r_[1, np.diff(idx.values).astype("timedelta64[D]").astype(int)], index=idx)
    prima = D.dtb3.shift(1).reindex(idx).bfill()
    tot["cassa"] = prima / 100.0 / 365.0 * gg * (1.0 - tot["investito"].clip(0, 1))
    tot["lordo"] = tot["pnl"] + tot["cassa"]
    return tot


def esegui_variante(D: Dati, v: int, spec: dict) -> dict:
    fine = vault.FINE_SVILUPPO
    fr_s, fr_b, comp, riga_anni = [], [], [], {}
    for a in ANNI:
        t0, tX, tronca = m.giorni_entrata_uscita(D.cal, a, fine)
        t = un_titolo_per_societa(tabella_anno(D, a, t0))
        ins = insiemi(t)
        zomb = t[ins[spec["def"]]].copy()
        n = len(zomb)
        w = m.pesi_uguali(n)
        riga_anni[a] = {"zombie": n, "peso": w, "venduto": w * n}
        if n == 0:
            continue
        dec = D.cal[D.cal <= pd.Timestamp(a, 4, 30)][-1]
        i = D.cal.get_loc(dec)
        ultimo = D.ultimo
        gambe_s = [(int(c), w, -1, m.COSTO_AZ) for c in zomb["colonna"]]
        sp = D.col["__SPY__"]
        if spec["cop"] == "dollari":
            hedge = [(sp, w * n, +1, m.COSTO_SPY)]
        elif spec["cop"] == "beta":
            b = [m.beta_clip(D.ret[max(1, i - 251):i + 1, int(c)], D.ret[max(1, i - 251):i + 1, sp]) for c in zomb["colonna"]]
            zomb["beta"] = b
            hedge = [(sp, w * float(np.sum(b)), +1, m.COSTO_SPY)]
        else:
            sani = t[ins["sani"] & ~t["simbolo"].isin(zomb["simbolo"])]
            sc = scegli_sani(zomb, sani, a)
            riga_anni[a]["sani_scelti"] = len(sc)
            hedge = [(int(c), w, +1, m.COSTO_AZ) for c in sc["colonna"]]
            for _, r in sc.iterrows():
                comp.append({"variante": v, "anno": a, "simbolo": r["simbolo"], "ruolo": "lungo_sano", "peso": w, "c1": r["c1"], "c2": r["c2"], "c3": r["c3"],
                             "cap": r["cap"], "prezzo": r["prezzo"], "stato_oggi": D.stato.get(r["simbolo"], ""), "vendibile_oggi": D.vendibile.get(r["simbolo"], "")})
        for _, r in zomb.iterrows():
            comp.append({"variante": v, "anno": a, "simbolo": r["simbolo"], "ruolo": "corto_zombie", "peso": w, "c1": r["c1"], "c2": r["c2"], "c3": r["c3"],
                         "cap": r["cap"], "prezzo": r["prezzo"], "stato_oggi": D.stato.get(r["simbolo"], ""), "vendibile_oggi": D.vendibile.get(r["simbolo"], ""),
                         "beta": r.get("beta", np.nan), "ultimo_prezzo": str(D.cal[int(ultimo[int(r["colonna"])])].date())})
        fr_s.append((t0, m.simula_coorte(D.cal.copy(), D.O, D.C, t0, tX, tronca, gambe_s + hedge, ultimo, PREST_5, -1),
                     m.simula_coorte(D.cal.copy(), D.O, D.C, t0, tX, tronca, gambe_s + hedge, ultimo, PREST_10, -1)))
        longs = [(int(c), w, +1, m.COSTO_AZ) for c in zomb["colonna"]]
        fr_b.append(m.simula_coorte(D.cal.copy(), D.O, D.C, t0, tX, tronca, longs, ultimo, 0.0, +1))
    primo = min(f[0] for f in fr_s)
    s5 = aggrega(D, [f[1] for f in fr_s], primo, fine)
    s10 = aggrega(D, [f[2] for f in fr_s], primo, fine)
    bk = aggrega(D, fr_b, primo, fine)
    out = pd.DataFrame({"lordo": s5["lordo"], "costi": s5["costi"], "prestito5": s5["prestito"], "prestito10": s10["prestito"]})
    out["netto"] = s5["lordo"] - s5["costi"] - s5["prestito"]
    out["netto_prestito10"] = s10["lordo"] - s10["costi"] - s10["prestito"]
    out["paniere"] = bk["lordo"] - bk["costi"]
    spy = pd.Series(D.C[:, D.col["__SPY__"]], index=D.cal).pct_change().reindex(out.index)
    out["spy_tenuto"] = spy
    vault.controlla_serie(out)
    return {"serie": out, "anni": riga_anni, "comp": pd.DataFrame(comp), "rotazioni": sum(1 for a in riga_anni if riga_anni[a]["zombie"] > 0)}


# ------------------------------------------------------------------------------------------------ esame
def esame_variante(r: dict, sr_prove: list) -> dict:
    s = r["serie"]
    x = s["netto"].dropna()
    ex = es.esame(x, s["spy_tenuto"])
    mm, iv = ex["misure"], ex["in_vigore"]
    pb = es.prob_non_fortuna(mm["sharpe"], iv["giorni_efficaci"], mm["asimmetria"], mm["curtosi"], soglia_annua=es.sharpe(s["paniere"].reindex(x.index)))
    pn = conto.sharpe_corretto(mm["sharpe"], iv["giorni_efficaci"], mm["asimmetria"], mm["curtosi"], sr_prove, N_SCONTO)
    palt = {k: conto.sharpe_corretto(mm["sharpe"], iv["giorni_efficaci"], mm["asimmetria"], mm["curtosi"], sr_prove, n) for k, n in N_ALTRI.items()}
    motivi = list(ex["esame"]["motivi"])
    if pn < 0.80:
        motivi.append(f"probabilita' con sconto N={N_SCONTO} {pn:.2f} sotto 0,80")
    if pb < 0.80:
        motivi.append(f"batte il paniere comprato con probabilita' {pb:.2f} sotto 0,80")
    cs = ex.get("confronto_spy", {})
    if not cs.get("sharpe_piu_alto", False) or cs.get("probabilita_di_battere_lo_spy", 0) < 0.80:
        motivi.append(f"batte lo SPY con probabilita' {cs.get('probabilita_di_battere_lo_spy', 0):.2f} sotto 0,80")
    ex.update({"prob_sconto": pn, "prob_sconto_alt": palt, "prob_battere_paniere": pb, "motivi_tutti": motivi, "passa": not motivi,
               "sharpe_paniere": es.sharpe(s["paniere"].reindex(x.index)), "sharpe_spy": cs.get("misure", {}).get("sharpe")})
    return ex


def per_anno(s: pd.DataFrame) -> pd.DataFrame:
    g = s.groupby(s.index.year)
    f = lambda c: g[c].apply(lambda x: (1 + x).prod() - 1)
    return pd.DataFrame({"giorni": g.size(), "lordo": f("lordo"),
                         "netto": f("netto"), "netto_prestito10": f("netto_prestito10"), "paniere": f("paniere"), "spy": f("spy_tenuto")})


def main() -> None:
    RIS.mkdir(exist_ok=True)
    D = Dati()
    risultati, errori = {}, {}
    for v, spec in VARIANTI.items():
        try:
            risultati[v] = esegui_variante(D, v, spec)
        except Exception:  # noqa: BLE001
            errori[v] = traceback.format_exc()
            registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 63, "variante": v, "parametri": json.dumps(spec),
                      "scala_di_tempo": "una rotazione all'anno (1 maggio)", "commit": commit(), "seme": SEME, "esito": "errore", "note": errori[v][-400:]})
    sr = [es.sharpe(r["serie"]["netto"].dropna()) for r in risultati.values()]
    if len(sr) < 2:
        print("meno di 2 varianti calcolate: niente esame", errori)
        return
    riepilogo, comp = [], []
    for v, r in risultati.items():
        ex = esame_variante(r, sr)
        mm, iv = ex["misure"], ex["in_vigore"]
        r["serie"].to_csv(RIS / f"serie_{v}.csv")
        pa = per_anno(r["serie"])
        pa.to_csv(RIS / f"per_anno_{v}.csv")
        comp.append(r["comp"])
        s = r["serie"]
        sotto2 = s["spy_tenuto"] < -0.02
        dd = {"variante": v, "nome": VARIANTI[v]["nome"], "giorni": mm["giorni"], "rotazioni": r["rotazioni"], "zombie_per_anno": {a: r["anni"][a]["zombie"] for a in r["anni"]},
              "sharpe": mm["sharpe"], "annuo_composto": mm["annuo_composto"], "annuo_somma": mm["annuo_somma"], "discesa_max": mm["discesa_max"],
              "sharpe_lordo": es.sharpe(s["lordo"]), "sharpe_prestito10": es.sharpe(s["netto_prestito10"]), "annuo_prestito10": float(s["netto_prestito10"].mean() * 252),
              "t_robusto": iv["t_robusto"], "t_65": ex["controllo_65_ritardi"]["t_robusto"], "prob": iv["probabilita"], "prob_sconto": ex["prob_sconto"],
              "prob_sconto_alt": ex["prob_sconto_alt"], "prob_battere_paniere": ex["prob_battere_paniere"], "sharpe_paniere": ex["sharpe_paniere"],
              "prob_battere_spy": ex["confronto_spy"]["probabilita_di_battere_lo_spy"], "sharpe_spy": ex["sharpe_spy"],
              "anni_non_positivi": ex["esame"]["anni_non_positivi"], "per_anno_netto": ex["per_anno_composto"], "per_anno_paniere": pa["paniere"].to_dict(),
              "giorni_spy_sotto_2": int(sotto2.sum()), "rend_giorni_spy_sotto_2": float(s.loc[sotto2, "netto"].mean()) if sotto2.any() else None,
              "costi_bp_giorno": float(s["costi"].mean() * 1e4), "prestito_bp_giorno": float(s["prestito5"].mean() * 1e4),
              "costi_annui": float(s["costi"].sum() / len(s) * 252), "prestito_annuo": float(s["prestito5"].sum() / len(s) * 252),
              "passa": ex["passa"], "motivi": ex["motivi_tutti"]}
        riepilogo.append(dd)
        registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 63, "variante": v, "parametri": json.dumps(VARIANTI[v]),
                  "impronta": abs(hash(json.dumps(VARIANTI[v], sort_keys=True))) % 10 ** 8, "scala_di_tempo": "una rotazione all'anno (1 maggio), serie giornaliera",
                  "commit": commit(), "seme": SEME, "giorni": mm["giorni"], "rotazioni": r["rotazioni"], "sharpe": round(mm["sharpe"], 3),
                  "annuo_composto": round(mm["annuo_composto"], 4), "discesa_max": round(mm["discesa_max"], 4), "t_robusto": round(iv["t_robusto"], 2),
                  "probabilita": round(iv["probabilita"], 3), "prob_sconto": round(ex["prob_sconto"], 3), "prob_battere_paniere": round(ex["prob_battere_paniere"], 3),
                  "prob_battere_spy": round(dd["prob_battere_spy"], 3), "anni_non_positivi": ",".join(map(str, dd["anni_non_positivi"])),
                  "esito": "passa esame" if ex["passa"] else "non promettente", "note": "; ".join(ex["motivi_tutti"])[:300]})
    pd.concat([c for c in comp if len(c)]).to_csv(RIS / "composizione.csv", index=False)
    (RIS / "riepilogo.json").write_text(json.dumps({"N_sconto": N_SCONTO, "varianti": riepilogo, "errori": errori}, indent=1, default=str), encoding="utf-8")
    for d in riepilogo:
        print(f"v{d['variante']} sh {d['sharpe']:.2f} ann {d['annuo_composto']*100:.1f}% dd {d['discesa_max']*100:.0f}% t {d['t_robusto']:.2f} "
              f"sconto {d['prob_sconto']:.2f} panie {d['prob_battere_paniere']:.2f} spy {d['prob_battere_spy']:.2f} neg {d['anni_non_positivi']} "
              f"zombie {list(d['zombie_per_anno'].values())} -> {'PASSA' if d['passa'] else 'no'}")


if __name__ == "__main__":
    main()
