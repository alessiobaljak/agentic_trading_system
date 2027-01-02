"""Prova 044, secondo tempo ed esame: liste lette dai file salvati dal primo tempo, poi tutto il 2016-2024.

python3 -m forex.ricerca.prova_044.secondo"""
from __future__ import annotations
import json
import time
import numpy as np
import pandas as pd
from forex.ricerca import esame
from forex.ricerca.prova_044 import base, motore as mt
from forex.ricerca.prova_044 import segnali as sg

ADESSO = lambda: pd.Timestamp.now("UTC").strftime("%H:%M:%S")
QUI = base.QUI
SPECIALI = ["2016-10-07", "2019-01-03", "2024-08-05"]


def secondo_tempo(x: np.ndarray) -> dict:
    s = pd.Series(x.astype(float), index=mt.CAL)[mt.CAL.year >= 2021]
    anni = (1 + s).groupby(s.index.year).prod() - 1; somme = s.groupby(s.index.year).sum()
    sh, t = mt.sharpe_t(s.to_numpy()[None, :])
    return {"regge": mt.regge(somme.to_numpy(), anni.to_numpy()), "netto": float((1 + s).prod() - 1), "t": float(t[0]), "sharpe": float(sh[0])}


def scheda(x: np.ndarray, versioni: list) -> dict:
    s = pd.Series(x.astype(float), index=mt.CAL); e = esame.esame(s, versioni)
    primo = s[mt.CAL.year <= 2020].to_numpy(); sh, t = mt.sharpe_t(primo[None, :])
    e.update({"primo_netto": float(np.prod(1 + primo) - 1), "primo_t": float(t[0]), "secondo": secondo_tempo(x),
              "perdita_peggiore_giorno_chiusure": float(s.min()), "giorni_speciali": {g: float(s.get(pd.Timestamp(g), 0.0)) for g in SPECIALI}})
    return e


def voci_miscela(per: dict, peso: float) -> dict:
    out = {k: float(sum(peso * m[k].sum() for m in per.values())) / 9 for k in ("lordo", "dif", "sc", "netto")}
    out["interessi_incassati_anno"] = float(sum(peso * np.maximum(m["int"], 0).sum() for m in per.values())) / 9
    out["interessi_pagati_anno"] = float(sum(peso * np.maximum(-m["int"], 0).sum() for m in per.values())) / 9
    return out


def operazioni(per: dict) -> pd.DataFrame:
    """Un'operazione = un tratto con lo stesso segno su una coppia. Guadagni in frazione del valore della posizione piena della coppia."""
    righe = []
    for coppia, m in per.items():
        Q = m["Q"]; P = np.r_[0.0, Q[:-1]]; seg = np.sign(np.round(Q, 9)); prima_ = np.r_[0.0, seg[:-1]]
        inizi = np.flatnonzero((seg != prima_) & (seg != 0)); fini = np.flatnonzero((seg != prima_) & (prima_ != 0))
        if not len(inizi): continue
        te = pd.to_datetime(m["te"])
        for a, b in zip(inizi, fini):
            corpo = float(m["netto"][a + 1:b].sum()); lordo = float(m["lordo"][a:b].sum())
            apre = abs(Q[a]); spesa_a = apre * m["scarto"][a] + (apre * m["compera"][a] if Q[a] > 0 else 0)
            primo = float(m["lordo"][a] + m["int"][a]) - spesa_a
            chiude = abs(P[b]); spesa_b = chiude * m["scarto"][b] + (chiude * m["compera"][b] if P[b] < 0 else 0)
            netto = (primo + corpo if b > a else 0.0) - spesa_b
            righe.append((coppia, te[a].strftime("%Y-%m-%d %H:%M"), te[b].strftime("%Y-%m-%d %H:%M"), int(seg[a]), round(float(np.abs(Q[a:b]).max()), 4), round(lordo, 7), round(netto, 7)))
    return pd.DataFrame(righe, columns=["coppia", "entrata_utc", "uscita_utc", "lato", "peso_massimo", "lordo", "netto"])


def nel_giorno(miscele: dict) -> dict:
    """Perdita peggiore dentro il giorno, minuto per minuto, contro il valore di fine giorno prima. miscele: nome -> [(coppia, miscela, peso)]."""
    coppie = sorted({c for v in miscele.values() for c, _, _ in v}); minuti = {}; griglia = []
    for c in coppie:
        d, ny = base.minuti_ny(c); q = d.index >= pd.Timestamp("2016-01-03")
        minuti[c] = (base.ns(d.index[q]), d["c"].to_numpy(float)[q])
        griglia.append(minuti[c][0])
    g = np.unique(np.concatenate(griglia)); del griglia
    td = (pd.to_datetime(g).tz_localize("UTC").tz_convert(base.NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    giorno = (td - pd.Timestamp("2016-01-01")).days.to_numpy()
    taglio = np.flatnonzero(np.r_[True, giorno[1:] != giorno[:-1]]); out = {}
    for nome, lista in miscele.items():
        V = np.zeros(len(g))
        for c, m, peso in lista:
            t, prezzo = minuti[c]; te = m["te"]
            fatto = np.r_[0.0, np.cumsum(m["netto"])]                                    # netto di tutti i passi prima di k
            k = np.searchsorted(te, t, side="right") - 1; kk = np.clip(k, 0, None)
            costo_subito = m["netto"] - m["lordo"]
            v = np.where(k >= 0, fatto[kk] + costo_subito[kk] + m["Q"][kk] * (prezzo / m["prezzo"][kk] - 1), 0.0) * peso
            i = np.searchsorted(t, g, side="right") - 1
            V += np.where(i >= 0, v[np.clip(i, 0, None)], 0.0)
        fine_prima = np.r_[0.0, V[taglio[1:] - 1]]
        basso = np.minimum.reduceat(V, taglio) - fine_prima; j = int(np.argmin(basso))
        out[nome] = {"perdita": float(basso[j]), "giorno": str(td[taglio[j]].date())}
    return out


def famiglie(ris: dict) -> pd.DataFrame:
    V = ris["voci"]["28"]; righe = []
    gruppi = {}
    for i in range(mt.TOT):
        d, r, s = mt.scomponi(i); tipo, fam = mt.FAMIGLIE_R[r]
        for chiave in ((d, "tutte", "tutte", "due versi"), (d, tipo, fam, "dritto" if s == 1 else "contrario"), ("tutte", tipo, fam, "due versi")):
            gruppi.setdefault(chiave, []).append(i)
    netto = V[:, :, 0] - V[:, :, 1] - V[:, :, 2] + V[:, :, 3] - V[:, :, 4]
    for (d, tipo, fam, verso), ii in sorted(gruppi.items()):
        x = {"durata": d, "tipo": tipo, "famiglia": fam, "verso": verso, "regole": len(ii)}
        for t, nome, anni in ((0, "2016_2020", 5), (1, "2021_2024", 4)):
            x[f"prima_delle_spese_anno_{nome}"] = V[ii, t, 0].mean() / anni
            x[f"netto_anno_{nome}"] = netto[ii, t].mean() / anni
            x[f"quota_in_guadagno_{nome}"] = float((netto[ii, t] > 0).mean())
        righe.append(x)
    return pd.DataFrame(righe)


def main():
    inizio = time.time(); ora0 = ADESSO()
    sg_ = pd.read_csv(QUI / "scelte_gruppo.csv"); sc_ = pd.read_csv(QUI / "scelte_coppie.csv")
    gruppo = [int(i) for i in sg_["numero"]]; coppie = [(r.coppia, int(r.numero)) for r in sc_.itertuples()]
    ris = mt.intero(base.ORDINE, gruppi=("28", "20"), con_voci=True)
    assert mt.scegli_gruppo(ris["serie"]["28"], ris["aper_g"]["28"])[0] == gruppo, "la scelta del gruppo cambia"
    assert [(c, i) for c, i, _ in mt.scegli_coppie(base.ORDINE, ris)[0]] == coppie, "la scelta delle coppie cambia"

    # Sharpe di tutte le regole
    sh28, t28 = mt.sharpe_t(ris["serie"]["28"]); sh20, t20 = mt.sharpe_t(ris["serie"]["20"])
    somma = ris["somme"].astype(float).sum(axis=2); quad = ris["quad"].sum(axis=2); media = somma / mt.N
    var = (quad - mt.N * media ** 2) / (mt.N - 1)
    sh_cop = np.where(var > 0, media / np.sqrt(np.maximum(var, 1e-30)), 0) * np.sqrt(260)
    lista_cop = sh_cop.ravel().tolist(); lista_g = sh28.tolist()
    assert len(lista_cop) == 48 * mt.TOT

    ver = {}; pezzi = {}
    K = len(gruppo)
    if K:
        for nome, quali in (("G", gruppo), ("M", gruppo[:1])):
            x, per = mt.serie_G(quali, base.GRUPPO28, 3 / 28); x20, per20 = mt.serie_G(quali, base.ALTRE20, 3 / 20)
            pezzi[nome] = (quali, x, per, x20, per20)
    KS = len(coppie)
    if KS:
        peso = min(1.0, 3 / KS); per = {c: mt.miscela(c, [i]) for c, i in coppie}
        x = sum(peso * mt.serie_di(m) for m in per.values())
        pezzi["S"] = (None, x, per, None, None)
    if "G" in pezzi: lista_g = lista_g + [esame.sharpe(pezzi["G"][1])]
    if "S" in pezzi: lista_cop = lista_cop + [esame.sharpe(pezzi["S"][1])]

    intraday = nel_giorno({n: [(c, m, (min(1.0, 3 / KS) if n == "S" else 3 / 28)) for c, m in p[2].items()] for n, p in pezzi.items()}) if pezzi else {}

    for nome, (quali, x, per, x20, per20) in pezzi.items():
        peso = min(1.0, 3 / KS) if nome == "S" else 3 / 28
        e = scheda(x, lista_cop if nome == "S" else lista_g)
        e["nel_giorno"] = intraday[nome]
        o = operazioni(per); e["operazioni"] = int(len(o)); e["voci_anno"] = voci_miscela(per, peso)
        e["netto_medio_operazione"] = float(o["netto"].mean()); e["lordo_medio_operazione"] = float(o["lordo"].mean())
        per_coppia = {c: float(peso * m["netto"].sum()) for c, m in per.items()}
        valute = {}
        for c, v in per_coppia.items():
            for w in (c[:3], c[3:]): valute[w] = valute.get(w, 0.0) + v / 2
        e["per_coppia_somma"] = per_coppia; e["per_valuta_somma"] = valute; e["coppie_in_guadagno"] = int(sum(v > 0 for v in per_coppia.values()))
        # differenza doppia e lira
        if nome == "S":
            def rifai(**k): return sum(peso * mt.serie_di(mt.miscela(c, [i], **k)) for c, i in coppie)
        else:
            def rifai(quali=quali, **k): return mt.serie_G(quali, base.GRUPPO28, 3 / 28, **k)[0]
        d = scheda(rifai(doppia=True), lista_cop if nome == "S" else lista_g)
        e["differenza_doppia"] = {k: d[k] for k in ("scritta", "rendimento_annuo", "per_anno", "secondo")}
        lunghe_lira = any(c.endswith("TRY") and (m["Q"] > 0).any() for c, m in per.items())
        if lunghe_lira:
            d = scheda(rifai(lira=True), lista_cop if nome == "S" else lista_g)
            e["lira_piu_20"] = {k: d[k] for k in ("scritta", "rendimento_annuo", "per_anno", "secondo")}
        if x20 is not None:
            d = scheda(x20, lista_g); e["altre_20"] = {k: d[k] for k in ("scritta", "sharpe", "t_robusto", "rendimento_annuo", "per_anno", "mesi_in_guadagno", "discesa_max", "primo_netto", "primo_t", "secondo")}
        ver[nome] = e
        pd.DataFrame({"giorno": mt.CAL.strftime("%Y-%m-%d"), "netto": x}).to_csv(QUI / f"serie_{nome}.csv", index=False, float_format="%.8f")
        o.to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False)
    if "G" in pezzi:
        df = pd.DataFrame({c: 3 / 28 * mt.serie_di(m) for c, m in pezzi["G"][2].items()}, index=mt.CAL.strftime("%Y-%m-%d"))
        df.rename_axis("giorno").to_csv(QUI / "serie_coppie_G.csv.gz", float_format="%.7g")

    # ogni singola scelta
    singole = []
    for n, i in enumerate(gruppo, 1):
        e = scheda(ris["serie"]["28"][i], lista_g); d = scheda(ris["serie"]["20"][i], lista_g)
        singole.append({"lista": "gruppo", "ordine": n, "coppia": "28", "regola": mt.codice(i), **{k: e[k] for k in ("scritta", "passa", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "per_anno", "mesi_in_guadagno", "primo_netto", "primo_t", "secondo")},
                        "altre_20": {k: d[k] for k in ("scritta", "primo_netto", "secondo")}})
    for n, (c, i) in enumerate(coppie, 1):
        e = scheda(mt.serie_di(mt.miscela(c, [i])), lista_cop)
        singole.append({"lista": "coppie", "ordine": n, "coppia": c, "regola": mt.codice(i), **{k: e[k] for k in ("scritta", "passa", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "per_anno", "mesi_in_guadagno", "primo_netto", "primo_t", "secondo")}})

    # per coppia: la migliore del primo tempo (Sharpe semplice, almeno 100 aperture) e le scelte
    righe = []
    for k, c in enumerate(base.ORDINE):
        so = ris["somme"][k][:, :5].astype(float).sum(axis=1); m1 = so / mt.N1
        v1 = (ris["quad"][k][:, 0] - mt.N1 * m1 ** 2) / (mt.N1 - 1)
        s1 = np.where((v1 > 0) & (ris["aper"][k][:, 0] >= 100), m1 / np.sqrt(np.maximum(v1, 1e-30)), -np.inf)
        migliore = int(np.argmax(s1))
        for quale, i in [("migliore del primo tempo", migliore)] + [("scelta", i) for cc, i in coppie if cc == c]:
            x = mt.serie_coppia(c, [i])[0]; _, t = mt.sharpe_t(x[None, :mt.N1]); sec = secondo_tempo(x); conti = ris["conti"][k, i] - 1
            righe.append({"coppia": c, "quale": quale, "regola": mt.codice(i), "t_2016_2020": t[0], "netto_2021_2024": sec["netto"], "t_2021_2024": sec["t"], "regge": sec["regge"],
                          **{str(2016 + a): conti[a] for a in range(9)}, "aperture_2016_2020": int(ris["aper"][k, i, 0]), "aperture_2021_2024": int(ris["aper"][k, i, 1])})
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.5f")

    # registro delle varianti, in sola aggiunta
    nomi = [mt.codice(i) for i in range(mt.TOT)]; tabelle = []
    for g, sh, t in (("28", sh28, t28), ("20", sh20, t20)):
        _, conto = mt.per_anno(ris["serie"][g], range(9)); _, tp = mt.sharpe_t(ris["serie"][g][:, :mt.N1])
        d = pd.DataFrame({"codice": nomi, "gruppo": g, "sharpe": np.round(sh, 3), "t": np.round(t, 3), "t_2016_2020": np.round(tp, 3)})
        for a in range(9): d[str(2016 + a)] = np.round(conto[:, a], 4)
        d["aperture"] = ris["aper_g"][g].sum(axis=1); tabelle.append(d)
    extra = []
    for nome, (quali, x, per, x20, per20) in pezzi.items():
        for g, y in (("S" if nome == "S" else "28", x), ("20", x20)):
            if y is None: continue
            s = pd.Series(y, index=mt.CAL); sh_, t_ = mt.sharpe_t(np.asarray(y, float)[None, :]); _, tp = mt.sharpe_t(np.asarray(y, float)[None, :mt.N1])
            comp = (1 + s).groupby(s.index.year).prod() - 1
            extra.append({"codice": f"VERSIONE {nome}", "gruppo": g, "sharpe": round(sh_[0], 3), "t": round(t_[0], 3), "t_2016_2020": round(tp[0], 3),
                          **{str(a): round(v, 4) for a, v in comp.items()}, "aperture": len(operazioni(per if g != "20" else per20))})
    reg = pd.concat(([pd.DataFrame(extra)] if extra else []) + tabelle); percorso = QUI / "varianti.csv.gz"
    reg.to_csv(percorso, mode="a", header=not percorso.exists(), index=False)

    fam = famiglie(ris); fam.to_csv(QUI / "famiglie.csv", index=False, float_format="%.5f")
    medie = {"regole_gruppo_netto_anni_tutti_positivi_2021_2024": int((mt.per_anno(ris["serie"]["28"], range(5, 9))[1] > 0).all(axis=1).sum()),
             "coppie_regola_in_guadagno_ogni_anno_2016_2024": int(((ris["somme"] > 0) & (ris["conti"] > 1)).all(axis=2).sum()),
             "t28_2016_2024_massimo": float(t28.max()), "regola_t28_massimo": mt.codice(int(np.argmax(t28))),
             "soglia_sharpe_versioni_gruppo": esame.soglia_versioni(lista_g, mt.N), "soglia_sharpe_versioni_coppie": esame.soglia_versioni(lista_cop, mt.N)}
    info = {"inizio": ora0, "fine": ADESSO(), "secondi": time.time() - inizio, "versioni": ver, "singole": singole, "altro": medie}
    (QUI / "riassunto.json").write_text(json.dumps(info, indent=1, default=float))
    print("fatto", info["secondi"])


if __name__ == "__main__":
    main()
