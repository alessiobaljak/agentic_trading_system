"""Prova 382 (regole TRECENTOTTANTADUESIMA.md): la serie settimanale A della 363 come compagna (20%) di F5, F5 con la tendenza e G1.
Giudice: `compagna` della 305 con seme 382. La serie e le operazioni della compagna si leggono come sono salvate, non si rifanno.
Punto 4 (chiuso prima del calcolo): la serie ai prezzi peggiori non è salvata, si ricostruisce dalle operazioni salvate e dalle ore;
il voto usa la lettura severa (ogni posizione al suo minimo del giorno, F5 al peggiore fra chiusura di ieri e di oggi).
Uso: python3 -W ignore -m research.programma7.trecentottantaduesima"""
import json
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305
from research.programma7.duecentocinquesima import quota
from research.programma7.trecentosessantatreesima import tondo
from research.src import lettori as le, prove, vault

ID = "trecentottantaduesima"
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentottantaduesima"
P257, P289 = QUI / "risultati_duecentocinquantasettesima", QUI / "risultati_duecentottantanovesima"
BASI = {"F5": P257 / "base_F5.csv.gz", "F5T": P289 / "confronto_T1s_F5.csv.gz", "G1": P257 / "base_G1.csv.gz"}
CRITERI = ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso")
PARAMETRI = {"compagna": "363 A", "quota": 0.2, "ribilancio": "lunedi", "giri": d305.GIRI}
DAL, AL, SEME, MOLTI = 18628, 20088, 382, 2000
LUN = d295.LUNEDI


def letti():
    d = QUI / "risultati_trecentosessantatreesima"
    x = pd.read_csv(d / "settimane_A.csv")
    c = pd.Series(x["netto"].to_numpy(float), index=x["settimana"].to_numpy(np.int64))
    vault.controlla_serie(c, "settimane")
    assert list(c.index) == list(LUN) and len(c) == 208 and not c.isna().any()
    g = pd.read_csv(d / "giorni_A.csv").set_index("giorno")
    vault.controlla_serie(g)
    assert list(g.index) == list(range(DAL, AL + 1))
    w = (1 + g.netto).groupby(LUN[0] + (g.index - LUN[0]) // 7 * 7).prod() - 1
    assert np.allclose(w.reindex(LUN).to_numpy(), c.to_numpy(), atol=1e-9), "settimane e giorni salvati non tornano"
    o = pd.read_csv(d / "operazioni_A.csv")
    vault.controlla_serie(pd.Series(0.0, index=o["uscita_giorno"].to_numpy(np.int64)))
    return c, g, o


def peggiori(g, o):
    """Rendimento del conto della 363 nel momento peggiore di ogni giorno: severo (minimi di ogni posizione sommati) e orario (stessa ora)."""
    pan = le.giornaliere()
    t0, col = int(pan["t0"]), {n: j for j, n in enumerate(pan["simboli"])}
    ng = AL - DAL + 1
    severo, orario, chiusura = np.zeros(ng), np.zeros((ng, 24)), np.zeros(ng)
    errori, tempo = [], 0
    for moneta, gruppo in o.groupby("moneta"):
        h = le.ore(moneta)
        h = h[(h.index >= (DAL - 2) * 24) & (h.index < (AL + 1) * 24)]
        idx = np.arange((DAL - 2) * 24, (AL + 1) * 24)
        h = h.reindex(idx)
        fin = h["close"].ffill()
        for r in gruppo.itertuples():
            e, u = int(r.entrata_ora), int(r.uscita_ora)
            prezzo = tondo(pan["close"][e // 24 - 1 - t0, col[moneta]] / 1.01) * 0.98
            q, X = r.nozionale / prezzo, prezzo * (1 + r.lordo / r.nozionale)
            if r.tipo == "tempo":                                    # controllo del prezzo d'entrata ricostruito
                errori.append(abs(X / h["open"].get(u) - 1))
                tempo += 1
            fu = q * X * (0.0005 + (0.0001 if moneta.split("_")[0] in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002))
            fe = r.spese - fu
            for d in range(e // 24, u // 24 + 1):
                i, ore = d - DAL, np.arange(d * 24, d * 24 + 24)
                base = prezzo if d == e // 24 else float(fin.get(d * 24 - 1))
                low = h["low"].reindex(ore).fillna(fin.reindex(ore)).to_numpy(float)
                v = q * (low - base)
                fuori = ore > u if r.tipo == "fine periodo" else ore >= u
                if r.tipo == "fine periodo":
                    v = np.where(ore == u, np.minimum(v, q * (X - base)), v)
                v = np.where(fuori, q * (X - base) - (fu if d == u // 24 else 0.0), v)
                v = v - (fe if d == e // 24 else 0.0) - max(r.funding, 0.0)
                v[ore < e] = 0.0
                assert np.isfinite(v).all(), (moneta, d)
                severo[i] += min(0.0, float(v.min()))
                orario[i] += v
                fine = q * ((X if d == u // 24 else float(fin.get(d * 24 + 23))) - base)
                chiusura[i] += fine - (fe if d == e // 24 else 0.0) - (fu if d == u // 24 else 0.0)
    assert max(errori) < 1e-6, ("prezzo d'entrata ricostruito sbagliato", max(errori))
    ieri = 1000.0 * np.concatenate([[1.0], np.cumprod(1 + g.netto.to_numpy())[:-1]])
    fondi = g.funding.to_numpy() * ieri
    scarto = float(np.max(np.abs(chiusura - fondi - g.netto.to_numpy() * ieri) / ieri))
    assert scarto < 1e-6, ("il conto ricostruito non torna con i giorni salvati", scarto)
    netto = g.netto.to_numpy()
    s = {"severo": np.minimum(netto, severo / ieri), "orario": np.minimum(netto, np.minimum(0.0, orario.min(axis=1)) / ieri)}
    controlli = {"operazioni": len(o), "uscite_a_tempo_controllate": tempo, "errore_massimo_prezzo": float(max(errori)), "scarto_massimo_conto": scarto,
                 "giorno_peggiore": {k: float(v.min()) for k, v in s.items()}}
    return {k: pd.Series(v, index=g.index) for k, v in s.items()}, controlli


def discesa_miscela(f, s, basso, f_ieri):
    """Miscela 80/20 rifatta ogni lunedì, giorni delle 208 settimane. Ritorna (discesa ai prezzi peggiori, alle sole chiusure, di F5)."""
    V, picco, peggio, chius = 1.0, 1.0, 0.0, 0.0
    for lun in LUN:
        a, b = 1.0, 1.0
        for d in range(int(lun), int(lun) + 7):
            a1, b1 = a * (1 + f[d]), b * (1 + s[d])
            fa = min(a, a1) if f_ieri else a1
            giu = V * (0.8 * fa + 0.2 * b * (1 + basso[d]))
            su = V * (0.8 * a1 + 0.2 * b1)
            peggio = min(peggio, giu / picco - 1, su / picco - 1)
            picco = max(picco, su)
            chius = min(chius, su / picco - 1)
            a, b = a1, b1
        V *= 0.8 * a + 0.2 * b
    fg = np.array([f[d] for d in range(int(LUN[0]), int(LUN[-1]) + 7)])
    return float(peggio), float(chius), d305.disc(fg)


def contributi(c, g, o):
    """Per moneta: USDT totali e contributo settimanale (parti uguali sui giorni, diviso il conto a inizio settimana)."""
    conto = pd.Series(1000.0 * np.concatenate([[1.0], np.cumprod(1 + g.netto.to_numpy())[:-1]]), index=g.index)
    righe = []
    for r in o.itertuples():
        giorni = range(int(r.entrata_ora) // 24, int(r.uscita_ora) // 24 + 1)
        for d in giorni:
            righe.append((r.moneta, int(LUN[0] + (d - LUN[0]) // 7 * 7), r.netto / len(giorni)))
    t = pd.DataFrame(righe, columns=["moneta", "settimana", "usdt"])
    assert abs(t.usdt.sum() - o.netto.sum()) < 1e-6
    t = t[t.settimana.isin(c.index)].copy()
    t["contributo"] = t.usdt / conto.reindex(t.settimana).to_numpy()
    return o.groupby("moneta").netto.sum().sort_values(ascending=False), t


def corto(r):
    return {"passa": r["passa"], "criteri": {k: r[k] for k in CRITERI}, "guadagno_sharpe": r["guadagno_sharpe"], "p95_caso": r["p95_caso"],
            "percentile_del_guadagno": r["percentile_del_guadagno"]} | {k: {m: r[k][m] for m in ("sharpe", "discesa", "composto", "anni_negativi", "per_anno")}
                                                                      for k in ("base", "base_piu_btc", "miscela", "miscela_70_30")}


def due_su_tre(passa):
    return bool(len(passa) >= 2 and "F5" in passa)


def main():
    RIS.mkdir(exist_ok=True)
    d305.SEME = SEME
    c, g, o = letti()
    q = quota(vault.pannello_sviluppo(), pd.Index(LUN), False)
    basi = {n: d295.base_settimane(f) for n, f in BASI.items()}
    monete, t = contributi(c, g, o)
    prima = monete.index[0]
    migliore = int(c.idxmax())
    senza_sett = c.copy()
    senza_sett[migliore] = 0.0
    tolto = t[t.moneta == prima].groupby("settimana").contributo.sum().reindex(c.index).fillna(0.0)
    serie = {"senza_settimana_migliore": senza_sett, "senza_moneta_migliore": c - tolto, "senza_entrambe": (c - tolto).where(c.index != migliore, 0.0)}
    dal22 = c.index >= (pd.Timestamp("2022-01-03") - pd.Timestamp("1970-01-01")).days
    out = {"seme": SEME, "compagna": {"composto": float(np.prod(1 + c) - 1), "sharpe": d305.sharpe(c), "discesa": d305.disc(c)},
           "moneta_migliore": {"moneta": prima, "usdt": float(monete.iloc[0]), "usdt_totale": float(monete.sum())},
           "settimana_migliore": {"lunedi": str(pd.Timestamp(migliore * 86400, unit="s").date()), "netto": float(c[migliore])}, "basi": {}}
    tabella = pd.DataFrame({"settimana": c.index, "compagna": c.to_numpy()})
    for nome, b in basi.items():
        r = d305.compagna(c, b, q)
        corr = float(np.corrcoef(b, c)[0, 1])
        guadagno = {str(a): float(r["miscela"]["per_anno"][a] - r["base"]["per_anno"][a]) for a in r["base"]["per_anno"]}
        controlli = {k: corto(d305.compagna(s, b, q)) for k, s in serie.items()}
        controlli["dal_2022"] = corto(d305.compagna(c[dal22], b[dal22], q[dal22])) | {"settimane": int(dal22.sum())}
        out["basi"][nome] = corto(r) | {"correlazione": corr, "guadagno_miscela_per_anno": guadagno, "controlli": controlli}
        tabella[f"base_{nome}"], tabella[f"miscela_{nome}"] = b.to_numpy(), (0.8 * b + 0.2 * c).to_numpy()
        prove.registra(ID, f"A_{nome}", PARAMETRI | {"base": nome}, "settimane", 208, corto(r) | {"correlazione": corr},
                       "passa" if r["passa"] else "no", note="versione A; miscela di serie già nel conto; codice non ancora committato", seme=SEME)
    f5 = basi["F5"]
    gruppi = {"F5_sotto_-5": f5 < -0.05, "F5_da_-5_a_0": (f5 >= -0.05) & (f5 < 0), "F5_da_0": f5 >= 0}
    out["gruppi"] = {k: {"settimane": int(m.sum()), "compagna_media": float(c[m].mean()), "compagna_mediana": float(c[m].median()), "F5_media": float(f5[m].mean()),
                         "quota_positive": float((c[m] > 0).mean()), "quota_negative": float((c[m] < 0).mean()),
                         "media_per_anno": {str(a): [int(len(v)), float(v.mean())] for a, v in c[m].groupby([d295.anno(x) for x in c[m].index])}}
                     for k, m in gruppi.items()}
    # punto 3: 2.000 rimescolamenti accanto a F5, e il punto 1 senza il 2021
    rng = np.random.default_rng(SEME)
    sb = d305.sharpe(f5)
    guad = d305.sharpe(0.8 * f5 + 0.2 * c) - sb
    gains = np.array([d305.sharpe(0.8 * f5.to_numpy() + 0.2 * rng.permutation(c.to_numpy())) - sb for _ in range(MOLTI)])
    out["caso_2000_F5"] = {"guadagno": guad, "p99_9": float(np.percentile(gains, 99.9)), "p95": float(np.percentile(gains, 95)),
                           "massimo": float(gains.max()), "sopra_il_vero": int((gains >= guad).sum()), "percentile_del_guadagno": float((gains < guad).mean() * 100)}
    passa = [n for n, r in out["basi"].items() if r["passa"]]
    passa22 = [n for n, r in out["basi"].items() if r["controlli"]["dal_2022"]["passa"]]
    # punto 4
    basse, verifica = peggiori(g, o)
    f = pd.read_csv(BASI["F5"]).set_index("giorno")["rendimento"]
    vault.controlla_serie(f)
    d4 = {}
    for nome, serie_bassa, ieri in (("severa", basse["severo"], True), ("intermedia", basse["severo"], False), ("stessa_ora", basse["orario"], False)):
        peg, chius, sola = discesa_miscela(f.to_dict(), g.netto.to_dict(), serie_bassa.to_dict(), ieri)
        d4[nome] = {"miscela_prezzi_peggiori": peg, "miscela_chiusure": chius, "F5": sola, "tiene": bool(peg >= sola)}
    out["discesa_giorno"] = d4 | {"verifica_ricostruzione": verifica}
    cond1 = due_su_tre(passa)
    cond2 = out["gruppi"]["F5_sotto_-5"]["compagna_media"] > 0
    cond3a = guad > out["caso_2000_F5"]["p99_9"]
    cond3b = due_su_tre(passa22)
    cond4 = d4["severa"]["tiene"]
    out["esame"] = {"basi_che_passano": passa, "basi_che_passano_dal_2022": passa22, "1": cond1, "2": bool(cond2), "3_caso_99_9": bool(cond3a),
                    "3_senza_2021": cond3b, "4": cond4, "passa": bool(cond1 and cond2 and cond3a and cond3b and cond4)}
    # la compagna da sola, per anno (dai file salvati)
    anni_g = pd.to_datetime(g.index, unit="D").year
    anni_o = pd.to_datetime(o.uscita_giorno, unit="D").dt.year
    out["compagna_per_anno"] = {}
    for a in (2021, 2022, 2023, 2024):
        x, y = g[anni_g == a], o[anni_o.to_numpy() == a]
        out["compagna_per_anno"][str(a)] = {"netto": float(np.prod(1 + x.netto) - 1), "somma_giorni": float(x.netto.sum()), "lordo_somma": float(x.lordo.sum()),
                                            "spese_somma": float(x.spese.sum()), "funding_somma": float(x.funding.sum()), "operazioni": len(y),
                                            "durata_media_ore": float((y.uscita_ora - y.entrata_ora).mean()), "quota_vinte": float((y.netto > 0).mean()),
                                            "costo_medio_per_lato": float(y.costo.mean())}
    vault.controlla_serie(pd.Series(0.0, index=tabella.settimana.to_numpy()), "settimane")
    tabella.to_csv(RIS / "miscele_settimane.csv", index=False)
    (RIS / "misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")
    prove.registra(ID, "A", PARAMETRI, "settimane", 208, out["esame"] | {"guadagno_F5": guad, "p99_9": out["caso_2000_F5"]["p99_9"]},
                   "passa" if out["esame"]["passa"] else "no", note="esame complessivo della versione A", seme=SEME)
    print("ESAME", out["esame"])
    for n, r in out["basi"].items():
        print(n, "passa" if r["passa"] else "NO", "".join(k[0] + ("+" if v else "-") for k, v in r["criteri"].items()), "guad", round(r["guadagno_sharpe"], 3),
              "p95", round(r["p95_caso"], 3), "perc", r["percentile_del_guadagno"], "corr", round(r["correlazione"], 3))
        print("   sh/dd/comp/neg", " | ".join(f"{k[:9]} {r[k]['sharpe']:.3f} {r[k]['discesa']:.4f} {r[k]['composto']:.3f} {r[k]['anni_negativi']}"
                                            for k in ("base", "base_piu_btc", "miscela", "miscela_70_30")))
    print("gruppi", {k: (v["settimane"], round(v["compagna_media"], 5)) for k, v in out["gruppi"].items()})
    print("caso", {k: round(v, 4) for k, v in out["caso_2000_F5"].items()})
    print("discesa", {k: (round(v["miscela_prezzi_peggiori"], 4), round(v["F5"], 4)) for k, v in d4.items()}, verifica["giorno_peggiore"])


if __name__ == "__main__":
    try:
        main()
    except Exception:
        prove.registra(ID, "A", PARAMETRI, "settimane", 0, {}, "errore", note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
