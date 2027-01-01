"""Prova 345: ordine lontano sul pronti delle monete piccole, agganciato al contratto e coperto lì. Regole: TRECENTOQUARANTACINQUESIMA.md.
Dati: `trecentoquarantacinquesima_scarico.py`. Le letture scelte dove le regole non dicono sono segnate con «LETTURA».
Uso: python3 -m research.programma7.trecentoquarantacinquesima prove|casi|calcola
`prove` usa solo dati inventati; `casi` conta senza rendimenti; `calcola` SOLO dopo che la sessione principale ha chiuso le ambiguità."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[2]
DATI = RADICE / "research" / "data" / "p345"
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentoquarantacinquesima"
VARIANTI = {"A": 0.03, "B": 0.02, "C": 0.05}
CONTO, ORDINE = 1000.0, 30.0                       # LETTURA: conto fisso a 1.000 USDT, ogni ordine 30 USDT
FP, FC, SCARTO_P = 0.001, 0.0005, 0.0002
PASSATA = 0.001                                    # conto severo 1
VOLUME_MIN, ATTESA, PAUSA = 300.0, 60, 60
FINE_MIN = 1735689600 // 60                        # 1° gennaio 2025, escluso


def scarto_contratto(s):
    return 0.0001 if s in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002


def prepara(m0, pronti, contratto, molt):
    """`pronti` = [apertura, massimo, minimo, chiusura, volume USDT], `contratto` = [apertura, massimo, minimo, chiusura]; NaN = manca."""
    po, ph, pl, pc, pv = pronti
    co, ch, cl, cc = (x / molt for x in contratto)
    b = pd.Series(pc / cc - 1).rolling(60, min_periods=30).median().shift(1).to_numpy()     # fino al minuto m-1
    # punto 1 chiuso: nei 60 minuti fino a m-1 il prezzo del contratto non si e' mai mosso
    alto, basso = pd.Series(ch).rolling(60, min_periods=1).max(), pd.Series(cl).rolling(60, min_periods=1).min()
    fermo = (alto == basso).shift(1, fill_value=False).to_numpy()
    return {"fermo": fermo, "m0": int(m0), "po": po, "ph": ph, "pl": pl, "pc": pc, "pv": pv, "co": co, "cl": cl, "cc": cc, "b": b,
            "cc1": np.r_[np.nan, cc[:-1]], "pc1": np.r_[np.nan, pc[:-1]]}


def candidati(x, d, dentro, severo=0):
    """I minuti in cui l'ordine c'è, non è rifiutato e si riempirebbe."""
    lim = x["cc1"] * (1 + x["b"]) * (1 - d)
    soglia = lim * (1 - PASSATA) if severo == 1 else lim
    with np.errstate(invalid="ignore"):
        ok = dentro & np.isfinite(x["pc1"]) & np.isfinite(lim) & (x["po"] > lim) & (x["pl"] < soglia) & (x["pv"] >= VOLUME_MIN)
    return np.flatnonzero(ok), lim


def primo_da(a, i):
    """(indice, prezzo) della prima apertura presente da `i`; None se non ce n'è."""
    k = np.flatnonzero(np.isfinite(a[i:]))
    return (i + int(k[0]), float(a[i + k[0]])) if len(k) else None


def ultimo(a):
    k = np.flatnonzero(np.isfinite(a))
    return int(k[-1]), float(a[k[-1]])


def opera(x, d, mese_da, mese_a, libero, filtro, funding, s_c, severo=0):
    """Le operazioni di una moneta in un mese. `libero` = primo minuto (assoluto) in cui si può rimettere l'ordine.
    `filtro` = (passo, valore minimo) del contratto in unità di moneta a pronti; `funding` = (minuti, tassi). Ritorna (righe, libero, saltate)."""
    m0, n = x["m0"], len(x["po"])
    t = np.arange(n) + m0
    idx, lim = candidati(x, d, (t >= mese_da) & (t < mese_a), severo)
    righe, saltate, ferme = [], 0, 0
    passo, minimo = filtro
    for m in idx:
        if t[m] < libero:
            continue
        if x["fermo"][m]:
            ferme += 1                                # minuti in cui si sarebbe riempito
            continue
        p, bb = float(lim[m]), float(x["b"][m])
        q = math.floor(ORDINE / p / passo + 1e-9) * passo
        cop = primo_da(x["co"], m + 1)
        mc, cpx = cop if cop else ultimo(x["cc"])
        if severo == 2 and np.isfinite(x["cl"][m + 1] if m + 1 < n else np.nan):
            cpx = float(x["cl"][m + 1])
        if q <= 0 or q * cpx < minimo:
            saltate += 1                              # LETTURA: nessuna posizione e nessuna pausa
            continue
        k_pronti = k_contr = None
        for k in range(m + 1, min(m + 1 + ATTESA, n)):
            liv = x["cc"][k - 1] * (1 + bb)
            if x["ph"][k] > liv * (1 + PASSATA if severo == 1 else 1):      # NaN: nessun confronto vero
                uscita, pp_lordo, pp = "limite", float(liv), float(liv)
                k_pronti = k
                ric = primo_da(x["co"], k + 1)
                k_contr, cu = ric if ric else ultimo(x["cc"])
                break
        if k_pronti is None:
            uscita = "tempo"
            v = primo_da(x["po"], min(m + 1 + ATTESA, n))
            k_pronti, pp_lordo = v if v else ultimo(x["pc"])
            pp = pp_lordo * (1 - SCARTO_P)
            ric = primo_da(x["co"], min(m + 1 + ATTESA, n))
            k_contr, cu = ric if ric else ultimo(x["cc"])
        entra_c, esce_c = m0 + mc, m0 + max(k_contr, mc)
        fm, ft = funding
        paga = (fm > entra_c) & (fm <= esce_c)
        fin = 0.0
        for s, tasso in zip(fm[paga], ft[paga]):
            i = min(max(int(s) - m0 - 1, 0), n - 1)
            prezzo = x["cc"][i] if np.isfinite(x["cc"][i]) else cpx
            fin += tasso * q * float(prezzo)              # venduto il contratto: tasso positivo incassato
        vend, comp = cpx * (1 - s_c), cu * (1 + s_c)
        lordo = q * (pp_lordo - p) + q * (cpx - cu)
        netto_prezzo = q * (pp - p) + q * (vend - comp)
        spese = lordo - netto_prezzo + q * (p + pp) * FP + q * (vend + comp) * FC
        chiusa = m0 + max(k_pronti, k_contr)
        righe.append({"entra": m0 + m, "esce": chiusa, "uscita": uscita, "quantita": q, "prezzo": p, "b": bb, "lordo": lordo,
                      "spese": spese, "funding": fin, "netto": lordo - spese + fin, "durata": chiusa - (m0 + m)})
        libero = chiusa + PAUSA                           # LETTURA: primo ordine 60 minuti dopo la chiusura
    return righe, libero, saltate, ferme


def casi_strategist(x, d, mese_da, mese_a):
    """Conteggio come nelle regole: stessi segnale e riempimento, al massimo un caso ogni 120 minuti per moneta."""
    t = np.arange(len(x["po"])) + x["m0"]
    out, lib = [], 0
    for m in candidati(x, d, (t >= mese_da) & (t < mese_a))[0]:
        if t[m] >= lib and not x["fermo"][m]:
            out.append(int(t[m]))
            lib = t[m] + 120
    return out


def limiti_mese(mese):
    p = pd.Period(mese, "M")
    return int(p.start_time.timestamp()) // 60, int((p + 1).start_time.timestamp()) // 60


def carica(contratto, mese, molt):
    """I dati di una moneta in un mese; None se manca il file. Rifiuta minuti dal 2025."""
    f = DATI / contratto / f"{mese}.npz"
    if not f.exists():
        raise SystemExit(f"manca lo scarico di {contratto} {mese}")
    z = np.load(f)
    if int(z["m0"]) + z["pronti"].shape[1] > FINE_MIN:
        raise SystemExit("minuti nel periodo chiuso")
    return prepara(z["m0"], z["pronti"], z["contratto"], molt)


def universo():
    return pd.read_csv(RIS / "universo.csv").sort_values(["contratto", "mese"])


def casi():
    righe, massimo_b = [], 0.0
    for r in universo().itertuples():
        x = carica(r.contratto, r.mese, r.moltiplicatore)
        b = np.abs(x["b"][np.isfinite(x["b"])])
        massimo_b = max(massimo_b, float(b.max()) if len(b) else 0.0)
        a, z = limiti_mese(r.mese)
        minuti = int(np.isfinite(x["pc"]).sum())
        for v, d in VARIANTI.items():
            righe += [(v, r.mese, r.contratto, t // 1440) for t in casi_strategist(x, d, a, z)]
        righe.append(("minuti", r.mese, r.contratto, minuti))
    c = pd.DataFrame(righe, columns=["v", "mese", "contratto", "g"])
    senza = c[(c.v == "minuti") & (c.g < 1500)][["mese", "contratto"]]
    c = c[c.v != "minuti"]
    c.to_csv(RIS / "casi.csv", index=False)
    t = {}
    for v in VARIANTI:
        s = c[c.v == v]
        campione = s[s.mese.str[-2:].isin(["04", "10"])]
        per_giorno = s.groupby("g").size()
        t[v] = {"totale": len(s), "per_anno": s.mese.str[:4].value_counts().sort_index().to_dict(), "giorni": int(len(per_giorno)),
                "massimo_in_un_giorno": int(per_giorno.max()) if len(per_giorno) else 0,
                "nei_10_giorni_piu_pieni": int(per_giorno.sort_values(ascending=False).head(10).sum()),
                "campione_per_mese": campione.mese.value_counts().sort_index().to_dict()}
    t["coppie_moneta_mese_senza_pronti"] = senza.values.tolist()
    t["massimo_scarto_b_assoluto"] = massimo_b
    (RIS / "casi.json").write_text(json.dumps(t, indent=1) + "\n")
    for v in VARIANTI:
        print(v, t[v]["totale"], t[v]["per_anno"], "giorni", t[v]["giorni"], "max", t[v]["massimo_in_un_giorno"],
              "nei 10 pieni", t[v]["nei_10_giorni_piu_pieni"])
        print("  campione", t[v]["campione_per_mese"])
    print("moneta-mese senza pronti", len(senza), "massimo |b|", round(massimo_b, 3))


# ------------------------------------------------------------------ calcolo (solo dopo il via) ------------------------------------------------
def settimane(giorni):
    """LETTURA: settimane dal 4 gennaio 2021 al 29 dicembre 2024; i giorni fuori vanno nella prima o nell'ultima. Utile diviso 1.000."""
    primo, ult = (int(pd.Timestamp(g).timestamp()) // 86400 for g in ("2021-01-04", "2024-12-29"))
    g = giorni.copy()
    g.index = np.clip(g.index, primo, ult)
    s = g.groupby(level=0).sum().reindex(range(primo, ult + 1), fill_value=0.0) / CONTO
    return s.groupby(primo + (s.index - primo) // 7 * 7).sum()


def riassunto(d):
    if not len(d):
        return {"entrate": 0}
    g = d.groupby(d.esce // 1440)["netto"].sum()
    v, p = d.netto[d.netto > 0], d.netto[d.netto <= 0]
    return {"entrate": len(d), "netto": float(d.netto.sum()), "lordo": float(d.lordo.sum()), "spese": float(d.spese.sum()),
            "funding": float(d.funding.sum()), "costo_medio": float(d.spese.mean()), "durata_media": float(d.durata.mean()),
            "quota_vinte": float(len(v) / len(d)), "vincita_media": float(v.mean()) if len(v) else 0.0,
            "perdita_media": float(p.mean()) if len(p) else 0.0, "uscite": d.uscita.value_counts().to_dict(),
            "peggiori": [float(a) for a in d.netto.nsmallest(5)], "dieci_giorni_migliori": float(g.nlargest(10).sum()),
            "quota_dieci_giorni": float(g.nlargest(10).sum() / d.netto.sum()) if d.netto.sum() > 0 else None,
            "dieci_giorni": {str(pd.Timestamp(int(k) * 86400, unit="s").date()): float(q) for k, q in g.nlargest(10).items()}}


def aperte(d):
    """Il massimo di posizioni aperte insieme (capitale impegnato)."""
    if not len(d):
        return 0
    e = sorted([(a, 1) for a in d.entra] + [(a + 1, -1) for a in d.esce])
    return int(np.cumsum([x for _, x in e]).max())


def filtri_di(contratto, molt, filtri):
    f = filtri.get(contratto)                       # LETTURA: contratto non più in listino = minimo 5 USDT, nessun arrotondamento
    return (f["passo"] * molt, f["valore_minimo"]) if f else (1e-8, 5.0)


def calcola():
    from research.programma6 import asticella
    from research.programma6 import seconda as sc
    from research.src import vault
    from research.src.prove import registra
    filtri = json.loads((QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json").read_text())["vero"]
    casi_v = [(v, s) for v in VARIANTI for s in (0, 1, 2)]
    libri, libero, saltate, fund = {k: [] for k in casi_v}, {}, {k: 0 for k in casi_v}, {}
    ferme = {k: 0 for k in casi_v}
    for r in universo().itertuples():
        x = carica(r.contratto, r.mese, r.moltiplicatore)
        if r.contratto not in fund:
            a = sc._regolamenti(r.contratto, api=False)[0]
            a = a[a.ts < FINE_MIN * 60_000]
            fund[r.contratto] = (a.ts.to_numpy() // 60_000, a.tasso.to_numpy())
        da, fin = limiti_mese(r.mese)
        for v, s in casi_v:
            righe, lib, salt, fer = opera(x, VARIANTI[v], da, fin, libero.get((v, s, r.contratto), 0),
                                     filtri_di(r.contratto, r.moltiplicatore, filtri), fund[r.contratto],
                                     scarto_contratto(r.contratto), s)
            libero[(v, s, r.contratto)] = lib
            saltate[(v, s)] += salt
            ferme[(v, s)] += fer
            libri[(v, s)] += [{"contratto": r.contratto, **q} for q in righe]
    ris, serie = {}, {}
    for (v, s), righe in libri.items():
        nome = f"345 {v}" + ("" if s == 0 else f" severo {s}")
        d = pd.DataFrame(righe)
        giorni = d.groupby(d.esce // 1440)["netto"].sum() if len(d) else pd.Series(dtype=float)
        vault.controlla_serie(giorni)
        w = settimane(giorni)
        vault.controlla_serie(w, "settimane")
        if s == 0:
            g = d.esce // 1440
            tab = pd.DataFrame({c: settimane(d.groupby(g)[c].sum()) for c in ("lordo", "spese", "funding", "netto")})
            tab.rename_axis("lunedi").to_csv(RIS / f"settimane_{v}.csv.gz")
            o = d.copy()
            o.insert(0, "giorno", g)
            o.sort_values(["esce", "contratto"]).to_csv(RIS / f"operazioni_{v}.csv.gz", index=False, float_format="%.10g")
        serie[nome] = w
        curva = (giorni.sort_index() / CONTO).cumsum()
        anni = pd.to_datetime(w.index, unit="D").year
        d["anno"] = pd.to_datetime(d.esce * 60, unit="s").dt.year if len(d) else []
        ris[nome] = {**riassunto(d), "saltate_sotto_minimo": saltate[(v, s)], "minuti_saltati_contratto_fermo": ferme[(v, s)],
                     "aperte_insieme_massimo": aperte(d), "netto_anno_medio": float(w.sum() / 4),
                     "somma_per_anno": {int(a): float(q) for a, q in w.groupby(anni).sum().items()},
                     "composto_per_anno": {int(a): float((1 + q).prod() - 1) for a, q in w.groupby(anni)},
                     "discesa": float((curva.cummax().clip(lower=0) - curva).max()) if len(curva) else 0.0,
                     "sharpe_52": float(w.mean() / w.std() * np.sqrt(52)) if w.std() > 0 else 0.0,
                     "anni": {int(a): riassunto(q) for a, q in d.groupby("anno")} if len(d) else {}}
    nomi = [f"345 {v}" for v in VARIANTI]
    es = asticella.esame({n: serie[n] for n in nomi}, nomi)
    for n in nomi:
        ris[n]["esame"] = es["candidate"][n]["in_vigore"]                    # i numeri non ufficiali non si leggono
    (RIS / "risultati.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False, default=float) + "\n")
    for nome, r in ris.items():
        v = nome.split()[1]
        esito = ("esame: " + r["esame"]["esito"]) if "esame" in r else "controllo severo accanto (non decide)"
        registra("trecentoquarantacinquesima", nome.replace(" ", "-"), {"d": VARIANTI[v], "caso": nome}, "1m", r["entrate"],
                 {k: q for k, q in r.items() if k != "anni"}, esito)
        print(nome, "n", r["entrate"], "netto", round(r.get("netto", 0), 1), {a: round(q, 4) for a, q in r["somma_per_anno"].items()},
              r.get("esame", {}).get("esito", ""))


# ------------------------------------------------------------------ prove su dati inventati ---------------------------------------------------
def inventati(n=400):
    p = np.tile(np.array([[10.0], [10.0], [10.0], [10.0], [1000.0]]), (1, n))
    c = np.full((4, n), 10.0)
    c[1] = 10.001                                     # contratto vivo
    p[2, 100] = 9.0                                   # al minuto 100 il pronti scende a 9: limite 9,7
    return p, c


def prove():
    nofund = (np.array([], int), np.array([]))
    giro = lambda p, c, severo=0, f=nofund, molt=1, filtro=(0.001, 5.0): opera(prepara(0, p, c, molt), 0.03, 0, 10**9, 0, filtro, f, 0.0002, severo)
    p, c = inventati()
    p[1, 103] = 10.1                                  # uscita a limite al minuto 103
    r = giro(p, c)[0]
    assert len(r) == 1 and r[0]["entra"] == 100 and r[0]["uscita"] == "limite" and r[0]["esce"] == 104 and abs(r[0]["prezzo"] - 9.7) < 1e-9
    q = math.floor(30 / 9.7 / 0.001 + 1e-9) * 0.001
    spese = q * (9.7 + 10) * FP + q * (10 * 0.9998 + 10 * 1.0002) * FC + q * (10 * 0.0002 * 2)
    assert abs(r[0]["lordo"] - q * 0.3) < 1e-9 and abs(r[0]["spese"] - spese) < 1e-9
    r = giro(*inventati())[0]                         # mai riempito: a tempo, al minuto 161
    assert r[0]["uscita"] == "tempo" and r[0]["esce"] == 161
    r = giro(p, c, f=(np.array([101, 102, 104, 105]), np.array([.01, .01, .01, .01])))[0]
    assert abs(r[0]["funding"] - 2 * .01 * q * 10) < 1e-9          # contano 102 e 104: non il minuto d'entrata né dopo l'uscita
    p2, c2 = inventati()
    p2[0, 100] = 9.6                                  # apertura sotto il limite: ordine rifiutato
    assert not giro(p2, c2)[0]
    p3, c3 = inventati()
    p3[4, 100] = 200.0                                # volume sotto 300
    assert not giro(p3, c3)[0]
    p4, c4 = inventati()
    p4[2, 100] = 9.695                                # passa di meno dello 0,10%: sì nel conto normale, no nel severo 1
    assert len(giro(p4, c4)[0]) == 1 and not giro(p4, c4, severo=1)[0]
    p5, c5 = inventati()
    p5[2, 221] = 9.0                                  # la prima chiude al 161: ordine di nuovo dal 221
    assert len(giro(p5, c5)[0]) == 2
    p5[2, 221], p5[2, 220] = 10.0, 9.0
    assert len(giro(p5, c5)[0]) == 1
    p6, c6 = inventati()
    c6[2, 101] = 9.5
    assert giro(p6, c6, severo=2)[0][0]["lordo"] < giro(p6, c6)[0][0]["lordo"]
    p7, c7 = inventati()
    assert len(giro(p7, c7 * 1000, molt=1000)[0]) == 1              # contratto «1000X»
    assert giro(p7, c7, filtro=(0.001, 50.0))[2] == 1              # sotto il minimo: saltata
    pf, cf = inventati()
    cf[1] = 10.0                                      # contratto fermo: ordine saltato e contato
    r = giro(pf, cf)
    assert not r[0] and r[3] == 1
    p8, c8 = inventati()
    p8[:, 99] = np.nan                                # manca m-1: nessun ordine
    assert not giro(p8, c8)[0]
    a, b = inventati(), inventati()
    b[0][:, 300:] *= 1.5                              # il futuro non cambia il passato
    assert giro(*a)[0] == giro(*b)[0]
    p9, c9 = inventati()
    p9[:, 130:], c9[:, 130:] = np.nan, np.nan         # la moneta sparisce: ultimo prezzo
    r = giro(p9, c9)[0]
    assert r[0]["uscita"] == "tempo" and r[0]["esce"] == 129
    assert len(casi_strategist(prepara(0, p5, c5, 1), 0.03, 0, 10**9)) == 2
    print("prove su dati inventati: tutte passate")


if __name__ == "__main__":
    {"prove": prove, "casi": casi, "calcola": calcola}[sys.argv[1]]()
