"""Prova 84: la notte scelta (SPY, QQQ, IWM tenuti solo certe notti). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_084.prova --controllo   # solo controllo dei dati (nessun rendimento), scrive risultati/controllo_dati.md
    python3 -m stock.ricerca.prova_084.prova               # 6 varianti + controllo a caso, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_084.prova --prova       # come sopra senza registrare
Seme 7. Dati fino al 31/12/2024 (vault). Minuti: file p19 già scaricati (prove 8, 19, 68), mai modificati.
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_084.dati084 import carica_minuti, FONDI, MIN_BARRE

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
SEME = 7
SOGLIA = 0.5                       # in unità U, scritta nelle regole
COSTO = 0.0001 + 0.0001 + 20.60e-6  # 0,02206% a notte
PRESTITO = 0.01
BARRA_X0, BARRA_X1 = 315, 374
INIZIO_ENTRATE = pd.Timestamp("2016-02-01")
SIMULAZIONI = 1000
N_SCONTO, N_ACCANTO = 8, (6, 82)
VARIANTI = {
    "V1": ("SPY", "lungo_dopo_debole"), "V2": ("SPY", "contro"), "V3": ("SPY", "con"),
    "V4": ("QQQ", "contro"), "V5": ("IWM", "contro"), "V6": ("SPY", "calendario"),
}


# ------------------------------------------------------------------ dati e segnali
def _prezzo_uscita(O):
    """Apertura della barra 0; se manca, apertura della prima barra presente."""
    out = O[:, 0].copy(); manca0 = np.isnan(out)
    for i in np.flatnonzero(manca0):
        v = O[i][np.isfinite(O[i])]
        out[i] = v[0] if len(v) else np.nan
    return out, manca0


def _ultima_chiusura(Cm, k):
    """Chiusura dell'ultima barra presente con indice <= k."""
    out = np.full(len(Cm), np.nan); manca = np.zeros(len(Cm), bool)
    for i in range(len(Cm)):
        v = Cm[i, :k + 1]; ok = np.flatnonzero(np.isfinite(v))
        if len(ok):
            out[i] = v[ok[-1]]; manca[i] = ok[-1] != k
    return out, manca


def _prima_apertura(O, k0, k1):
    out = np.full(len(O), np.nan); manca = np.zeros(len(O), bool)
    for i in range(len(O)):
        v = O[i, k0:k1 + 1]; ok = np.flatnonzero(np.isfinite(v))
        if len(ok):
            out[i] = v[ok[0]]; manca[i] = ok[0] != 0
    return out, manca


def costruisci():
    """Tutte le notti (entrata nella seduta t, uscita all'apertura della seduta dopo) per i tre fondi, con segnale, U e tipo di notte."""
    d = carica_minuti(); date = d["date"]
    spy_ok = d["SPY"]["q"] >= MIN_BARRE
    S = np.flatnonzero(spy_ok)                      # indici delle sedute complete dello SPY (il calendario)
    ds = date[S]
    giorni_con_file = set(date)
    feriali = pd.bdate_range(date[0], date[-1])
    feste = set(feriali.difference(date))           # giorni feriali senza barre dello SPY = feste
    out = {"calendario": ds, "feste": sorted(feste), "controllo": {}}
    per = {}
    for fo in FONDI:
        b = d[fo]; q = b["q"][S]
        O, H, L, Cm = b["O"][S], b["H"][S], b["L"][S], b["C"][S]
        ok_seduta = q >= MIN_BARRE
        ent, ent_manca = _ultima_chiusura(Cm, 389)
        usc, usc_manca = _prezzo_uscita(O)
        c374, c374_manca = _ultima_chiusura(Cm, BARRA_X1)
        o315, o315_manca = _prima_apertura(O, BARRA_X0, BARRA_X1)
        o0, _ = _prezzo_uscita(O)
        rng = (np.nanmax(H, axis=1) - np.nanmin(L, axis=1)) / o0
        rng = np.where(ok_seduta, rng, np.nan)
        n = len(S); U = np.full(n, np.nan)
        for i in range(n):
            w = rng[max(0, i - 20):i]
            w = w[np.isfinite(w)]
            if i >= 1 and len(w) >= 15:
                U[i] = w.mean()
        x = c374 / o315 - 1
        r = np.full(n, np.nan); r[:-1] = usc[1:] / ent[:-1] - 1       # rendimento lordo della notte t -> t+1
        giorni = np.full(n, np.nan); giorni[:-1] = [(ds[i + 1] - ds[i]).days for i in range(n - 1)]
        valida = np.zeros(n, bool); valida[:-1] = ok_seduta[:-1] & ok_seduta[1:] & np.isfinite(r[:-1]) & np.isfinite(x[:-1]) & np.isfinite(U[:-1])
        valida &= (ds >= INIZIO_ENTRATE)
        per[fo] = {"x": x, "U": U, "r": r, "valida": valida, "giorni_cal": giorni, "chiusura": ent, "ok_seduta": ok_seduta}
        out["controllo"][fo] = {
            "sedute_dello_spy": int(n), "sedute_con_meno_di_380_barre_del_fondo": int((~ok_seduta).sum()),
            "barra_389_assente": int((ent_manca & ok_seduta).sum()), "barra_0_assente": int((usc_manca & ok_seduta).sum()),
            "barra_374_assente": int((c374_manca & ok_seduta).sum()), "barra_315_assente": int((o315_manca & ok_seduta).sum()),
            "notti_valide": int(valida.sum()),
        }
    # tipo di notte
    tipo = np.array(["ordinaria"] * len(ds), dtype=object)
    for i in range(len(ds) - 1):
        a, b_ = ds[i], ds[i + 1]
        fra = pd.bdate_range(a + pd.Timedelta(days=1), b_ - pd.Timedelta(days=1))
        if any(g in feste for g in fra):
            tipo[i] = "vigilia"
        elif a.weekday() == 4 and (b_ - a).days == 3:
            tipo[i] = "weekend"
    out.update({"fondi": per, "tipo": tipo, "date": date, "S": S,
                "spy_c": per["SPY"]["chiusura"]})
    # sedute con meno di 380 barre dello SPY che cadono dentro una notte (tenute come parte della notte)
    dentro = [str(g.date()) for g in date[~spy_ok] if ds[0] < g < ds[-1]]
    out["controllo"]["sedute_corte_dello_spy_dentro_le_notti"] = dentro
    return out


def controllo_dati(P):
    ds, tipo = P["calendario"], P["tipo"]
    res = P["controllo"]
    ini = INIZIO_ENTRATE
    v = P["fondi"]["SPY"]["valida"]
    righe = ["# Prova 84: controllo dei dati (nessun rendimento calcolato per decidere)\n",
             "Minuti: file `p19_min_*.npz` (prove 8, 19, 68; SPY, QQQ, IWM, barre 0-389), letti senza modificarli. Nessun dato dopo il 31/12/2024.",
             f"Sedute complete dello SPY (calendario, almeno {MIN_BARRE} barre): {len(ds)}; prima {ds[0].date()}, ultima {ds[-1].date()}.",
             f"Giorni feriali senza barre (feste): {len(P['feste'])}.",
             f"Sedute dello SPY con meno di {MIN_BARRE} barre, dentro le notti (la notte le attraversa): {len(res['sedute_corte_dello_spy_dentro_le_notti'])}: "
             + ", ".join(res["sedute_corte_dello_spy_dentro_le_notti"]), ""]
    for fo in FONDI:
        righe.append(f"- {fo}: " + json.dumps(res[fo], ensure_ascii=False))
    c = pd.Series(tipo[v]).value_counts().to_dict()
    righe += ["", f"Tipi di notte (notti valide dello SPY dal 1/2/2016): {c}; notti per anno: " + json.dumps(
        {int(a): int(n) for a, n in pd.Series(ds[1:][v[:-1]].year).value_counts().sort_index().items()})]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    return righe


# ------------------------------------------------------------------ serie delle varianti
def posizione(P, fo, regola):
    f = P["fondi"][fo]; x, U, v = f["x"], f["U"], f["valida"]
    deb, forte = x <= -SOGLIA * U, x >= SOGLIA * U
    pos = np.zeros(len(x))
    if regola == "lungo_dopo_debole":
        pos[deb] = 1
    elif regola == "contro":
        pos[deb] = 1; pos[forte] = -1
    elif regola == "con":
        pos[forte] = 1; pos[deb] = -1
    elif regola == "calendario":
        pos[(P["tipo"] == "weekend") | (P["tipo"] == "vigilia")] = 1
    return np.where(v, pos, 0.0)


def serie(P, fo, pos, prestito=PRESTITO):
    """Serie sulla data di uscita (seduta dopo). Ritorna DataFrame: lordo, netto (con costo e prestito), pos, tipo, data di entrata."""
    f = P["fondi"][fo]; ds = P["calendario"]
    r = np.nan_to_num(f["r"], nan=0.0)
    cost = np.where(pos != 0, COSTO, 0.0)
    prest = np.where(pos < 0, prestito * np.nan_to_num(f["giorni_cal"], nan=0.0) / 365.0, 0.0)
    lordo = pos * r
    netto = lordo - cost - prest
    idx = ds[1:]
    d = pd.DataFrame({"lordo": lordo[:-1], "netto": netto[:-1], "pos": pos[:-1], "tipo": P["tipo"][:-1], "entrata": ds[:-1],
                      "valida": f["valida"][:-1]}, index=idx)
    return d[d["entrata"] >= INIZIO_ENTRATE]


def spy_tenuto(P):
    c = pd.Series(P["spy_c"], index=P["calendario"])
    r = (c / c.shift(1) - 1).iloc[1:]
    return r[r.index > INIZIO_ENTRATE]


def serie_esame(s, contanti, col):
    """Serie da dare a esame(): sulle notti in posizione il rendimento della colonna, altrove i contanti (esame ne toglie i contanti)."""
    c = contanti.reindex(s.index).fillna(0.0)
    return pd.Series(np.where(s["pos"] != 0, s[col], c), index=s.index)


# ------------------------------------------------------------------ controllo a caso
def sharpe_matrice(M):
    sd = M.std(axis=1, ddof=1)
    return np.where(sd > 0, M.mean(axis=1) / np.where(sd > 0, sd, 1) * np.sqrt(E.GIORNI), 0.0)


def controllo_a_caso(s, contanti, fo_serie, pos, seme=SEME, n=SIMULAZIONI):
    """1.000 scelte casuali delle notti valide con lo stesso numero di notti lunghe e corte per anno (anno della data d'uscita)."""
    rng = np.random.default_rng(seme)
    c = contanti.reindex(s.index).fillna(0.0).to_numpy()
    r = np.nan_to_num(fo_serie["r"][:-1], nan=0.0)
    r = r[(s["entrata"].to_numpy() >= np.datetime64(INIZIO_ENTRATE))] if False else r
    # allineo: s ha solo le righe con entrata >= INIZIO; ricavo r per le stesse righe
    sel = (P_CAL[:-1] >= INIZIO_ENTRATE)
    r = r[sel]
    gc = np.nan_to_num(fo_serie["giorni_cal"][:-1], nan=0.0)[sel]
    netL = r - COSTO - c
    netS = -r - COSTO - PRESTITO * gc / 365.0 - c
    valida = s["valida"].to_numpy()
    anni = s.index.year.to_numpy()
    posv = s["pos"].to_numpy()
    M = np.zeros((n, len(s)))
    for a in np.unique(anni):
        pool = np.flatnonzero((anni == a) & valida)
        nl, ns = int(((posv > 0) & (anni == a)).sum()), int(((posv < 0) & (anni == a)).sum())
        if nl + ns == 0 or len(pool) == 0:
            continue
        ordine = np.argsort(rng.random((n, len(pool))), axis=1)
        sc = pool[ordine]
        if nl:
            np.put_along_axis(M, sc[:, :nl], netL[sc[:, :nl]], axis=1)
        if ns:
            np.put_along_axis(M, sc[:, nl:nl + ns], netS[sc[:, nl:nl + ns]], axis=1)
    return sharpe_matrice(M)


P_CAL = None


# ------------------------------------------------------------------ una variante
def misure_variante(P, nome, contanti, spy_bh):
    global P_CAL
    P_CAL = P["calendario"]
    fo, regola = VARIANTI[nome]
    pos = posizione(P, fo, regola)
    s = serie(P, fo, pos)
    x_net = serie_esame(s, contanti, "netto")
    ris = E.esame(x_net, spy_bh, contanti=contanti)
    lordo = serie_esame(s, contanti, "lordo")
    c = contanti.reindex(s.index).fillna(0.0)
    sh_lordo = E.sharpe(lordo - c)
    iv = ris["in_vigore"]
    ng = len(s)
    n_eff = min(iv["giorni_efficaci"], ng)
    t_rob = ris["misure"]["sharpe"] * np.sqrt(n_eff / E.GIORNI)
    inpos = s["pos"] != 0
    notti = int(inpos.sum())
    per_tipo = {}
    for tp in ("ordinaria", "weekend", "vigilia"):
        m = inpos & (s["tipo"] == tp)
        per_tipo[tp] = {"notti": int(m.sum()), "lordo_bp": float(s.loc[m, "lordo"].mean() * 1e4) if m.any() else None}
    anni_spec = {}
    for a in (2018, 2020, 2022):
        m = inpos & (s.index.year == a)
        anni_spec[a] = {"notti": int(m.sum()), "lordo_bp": float(s.loc[m, "lordo"].mean() * 1e4) if m.any() else None,
                        "netto_bp": float(s.loc[m, "netto"].mean() * 1e4) if m.any() else None,
                        "rendimento_oltre_contanti_composto": ris["per_anno_composto"].get(a), "annuo_somma": ris["per_anno"].get(a)}
    corte = inpos & (s["pos"] < 0)
    out = {"nome": nome, "fondo": fo, "regola": regola, "giorni": ng, "notti": notti, "notti_lunghe": int((s["pos"] > 0).sum()),
           "notti_corte": int((s["pos"] < 0).sum()), "notti_l_anno": notti / 9.0 if notti else 0.0,
           "sharpe_oltre_contanti": ris["misure"]["sharpe"], "sharpe_lordo_oltre_contanti": sh_lordo,
           "annuo_composto": ris["misure"]["annuo_composto"], "annuo_somma": ris["misure"]["annuo_somma"], "discesa_max": ris["misure"]["discesa_max"],
           "t_robusto": float(t_rob), "giorni_efficaci": n_eff, "probabilita_N1": iv["probabilita"],
           "anni": ris["per_anno"], "anni_non_positivi": ris["esame"]["anni_non_positivi"],
           "lordo_bp_per_notte": float(s.loc[inpos, "lordo"].mean() * 1e4) if notti else None,
           "costo_bp_per_notte": float(COSTO * 1e4), "netto_bp_per_notte": float(s.loc[inpos, "netto"].mean() * 1e4) if notti else None,
           "prestito_bp_medio_corte": float((s.loc[corte, "lordo"] - s.loc[corte, "netto"]).mean() * 1e4 - COSTO * 1e4) if corte.any() else 0.0,
           "per_tipo": per_tipo, "anni_speciali": anni_spec,
           "spy": {"sharpe": ris["confronto_spy"]["misure"]["sharpe"], "annuo_composto": ris["confronto_spy"]["misure"]["annuo_composto"],
                   "prob_battere": ris["confronto_spy"]["probabilita_di_battere_lo_spy"]},
           "correlazione_spy": float(np.corrcoef((x_net - c).to_numpy(), (spy_bh.reindex(s.index) - c).to_numpy())[0, 1]) if (x_net - c).std() > 0 else None,
           "asim": ris["misure"]["asimmetria"], "curt": ris["misure"]["curtosi"], "motivi_esame": ris["esame"]["motivi"]}
    # prestito alternativo 0% e 3% (solo numeri accanto)
    alt = {}
    for pr in (0.0, 0.03):
        s2 = serie(P, fo, pos, prestito=pr)
        e2 = E.esame(serie_esame(s2, contanti, "netto"), spy_bh, contanti=contanti)
        alt[f"prestito_{int(pr * 100)}%"] = {"sharpe": e2["misure"]["sharpe"], "annuo_composto": e2["misure"]["annuo_composto"]}
    out["prestito_alternativo"] = alt
    if nome in ("V1", "V2", "V4", "V5", "V6"):
        rs = controllo_a_caso(s, contanti, P["fondi"][fo], pos)
        out["caso"] = {"p90": float(np.percentile(rs, 90)), "mediana": float(np.median(rs)), "quota_battute": float((rs < out["sharpe_oltre_contanti"]).mean()),
                       "sopra_p90": bool(out["sharpe_oltre_contanti"] > np.percentile(rs, 90))}
    return out, x_net


def sconto(sharpe, n_eff, asim, curt, V, N):
    return C.sharpe_corretto(sharpe, n_eff, asim, curt, V, N)


def impronta(d):
    return hashlib.sha1(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit():
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI, timeout=20).stdout.strip()
        return h + "+codice non committato"
    except Exception:
        return "sconosciuto"


def registra(riga):
    nuovo = not REGISTRO.exists()
    with open(REGISTRO, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(riga))
        if nuovo:
            w.writeheader()
        w.writerow(riga)


def main(argv):
    RIS.mkdir(exist_ok=True)
    P = costruisci()
    if "--controllo" in argv:
        for l in controllo_dati(P)[:20]:
            print(l[:200])
        return
    registrare = "--prova" not in argv
    ds = P["calendario"]
    spy_bh = spy_tenuto(P)
    contanti = contanti_giornalieri(ds[1:])
    contanti = contanti.reindex(ds[1:])
    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    tutte, ser, falliti = {}, {}, []
    for nome in VARIANTI:
        try:
            tutte[nome], ser[nome] = misure_variante(P, nome, contanti, spy_bh)
        except Exception:
            falliti.append(nome)
            tr = traceback.format_exc()
            print("ERRORE", nome, tr[-300:])
            if registrare:
                registra({"ora_utc": ora, "id_prova": 84, "variante": nome, "parametri": json.dumps(VARIANTI[nome]), "impronta": impronta(VARIANTI[nome]),
                          "scala": "giorno (notte)", "commit": commit(), "seme": SEME, "notti": "", "sharpe_oltre_contanti": "", "esito": "errore", "note": tr[-200:].replace("\n", " ")})
    # sconto con V = Sharpe delle 6 varianti
    shs = [t["sharpe_oltre_contanti"] for t in tutte.values()]
    gr = [{"sharpe": t["sharpe_oltre_contanti"], "giorni": t["giorni"]} for t in tutte.values()]
    V = C.v_simmetrica(gr)
    nota_v = ""
    if len(V) < 2:
        V = shs; nota_v = "V con tutte le 6 (meno di 2 dopo la simmetrica)"
    for t in tutte.values():
        t["V_usate"] = len(V); t["nota_V"] = nota_v
        t["prob_N8"] = sconto(t["sharpe_oltre_contanti"], t["giorni_efficaci"], t["asim"], t["curt"], V, N_SCONTO)
        t["prob_N6"] = sconto(t["sharpe_oltre_contanti"], t["giorni_efficaci"], t["asim"], t["curt"], V, N_ACCANTO[0])
        t["prob_N82"] = sconto(t["sharpe_oltre_contanti"], t["giorni_efficaci"], t["asim"], t["curt"], V, N_ACCANTO[1])
        cond = {"oltre_contanti_positivo": t["annuo_somma"] > 0, "ogni_anno_positivo": not t["anni_non_positivi"], "t_robusto_3": t["t_robusto"] >= 3,
                "prob_N8_080": t["prob_N8"] >= 0.80, "sopra_p90_caso": bool(t.get("caso", {}).get("sopra_p90", False)) and t["nome"] != "V3",
                "batte_spy_080": t["spy"]["prob_battere"] >= 0.80, "almeno_200_notti": t["notti"] >= 200}
        t["condizioni"] = cond
        t["esito"] = "non misurabile" if t["notti"] < 200 else ("promettente" if all(cond.values()) else "non promettente")
        if t["nome"] == "V3" and t["esito"] == "promettente":
            t["esito"] = "controllo del segno (non giudicato)"
    if registrare:
        for nome, t in tutte.items():
            registra({"ora_utc": ora, "id_prova": 84, "variante": nome, "parametri": json.dumps(VARIANTI[nome]), "impronta": impronta(VARIANTI[nome]),
                      "scala": "giorno (notte)", "commit": commit(), "seme": SEME, "notti": t["notti"],
                      "sharpe_oltre_contanti": round(t["sharpe_oltre_contanti"], 4), "sharpe_lordo": round(t["sharpe_lordo_oltre_contanti"], 4),
                      "annuo_composto": round(t["annuo_composto"], 5), "t_robusto": round(t["t_robusto"], 3), "prob_N8": round(t["prob_N8"], 4),
                      "prob_battere_spy": round(t["spy"]["prob_battere"], 4), "anni_non_positivi": ",".join(map(str, t["anni_non_positivi"])),
                      "sopra_p90_caso": t.get("caso", {}).get("sopra_p90", ""), "esito": t["esito"], "note": t["nota_V"]})
    (RIS / "varianti.json").write_text(json.dumps(tutte, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    if ser:
        pd.DataFrame({k: v for k, v in ser.items()}).to_csv(RIS / "serie_giornaliere_passate_all_esame.csv")
    # riepilogo a schermo
    for nome, t in tutte.items():
        print(f"{nome} {t['fondo']} {t['regola']}: notti {t['notti']} Sharpe {t['sharpe_oltre_contanti']:.2f} (lordo {t['sharpe_lordo_oltre_contanti']:.2f}) "
              f"annuo {t['annuo_composto']*100:.2f}% t {t['t_robusto']:.2f} N8 {t['prob_N8']:.2f} SPY {t['spy']['prob_battere']:.2f} "
              f"neg {t['anni_non_positivi']} lordo/notte {t['lordo_bp_per_notte']} bp -> {t['esito']}")
    print("falliti", falliti)


if __name__ == "__main__":
    main(sys.argv[1:])
