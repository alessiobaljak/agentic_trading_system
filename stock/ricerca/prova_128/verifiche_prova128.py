"""Controlli della prova 128. Lanciare dalla radice (dopo prova.py):
    PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_128.verifiche_prova128
Scrive risultati/verifiche.json e risultati/quadratura_3_casi.txt."""
from __future__ import annotations

import json
import warnings

import numpy as np
import pandas as pd

from stock.ricerca.prova_128 import prova as P
from stock.ricerca.prova_128 import scarica_entita as SE
from stock.ricerca.prova_128.scarica_prezzi import acquisti_con_carica

warnings.filterwarnings("ignore")
ESITI: dict = {}


def controllo(nome, ok, nota=""):
    ESITI[nome] = {"ok": bool(ok), "nota": str(nota)}
    print(("ok   " if ok else "NO   ") + nome, nota)


def main():
    cal, extra = P.calendario()
    M, e = P.mercato_eventi(cal, extra)
    ev = P.prepara_eventi(M, e)
    pos = pd.read_csv(P.RIS / "posizioni.csv", parse_dates=["ingresso", "uscita"], keep_default_na=False)
    ser = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    scelte = {v: P.variante(M, ev, v) for v in P.VARIANTI}

    # 1 periodo
    grezzi = pd.read_csv(P.DATI / "openinsider_P_2015_2024.csv.gz", dtype=str, keep_default_na=False)
    ultime = [ser.index.max(), pos["uscita"].max(), pd.to_datetime(grezzi["Filing Date"]).max()]
    ultime += [pd.Timestamp(SE.leggi(f)["data"].max()) for f in sorted(P.DATI.glob("*_all.csv.gz"))]
    controllo("niente dopo il 31/12/2024", max(ultime) < pd.Timestamp("2025-01-01"), max(ultime).date())
    controllo("periodo chiuso non aperto", not P.vault.aperta(128))
    controllo("nessuna colonna di rendimenti futuri salvata", not {"1d", "1w", "1m", "6m"} & set(grezzi.columns), list(grezzi.columns))

    # 2 nessun ingresso prima del giorno dopo il deposito
    male = 0
    for v, (tenuti, ingressi, _, _) in scelte.items():
        c = P.candidati(M, ev, P.VARIANTI[v][0], P.VARIANTI[v][4])
        noti = set(zip(c["col"], c["e"]))
        male += sum((col, en) not in noti for col, en, _, _ in ingressi)
        g = c.set_index(["col", "e"])["giorno"]
        male += int((cal[c["e"].to_numpy()] <= c["giorno"].to_numpy()).sum())
    controllo("ogni ingresso ha un evento depositato un giorno prima", male == 0, male)

    # 3 tetto e tenuta
    massimo = max(len(a) for t, *_ in scelte.values() for a in t)
    controllo("mai più di 30 posizioni", massimo <= 30, massimo)
    corte = sum(1 for v, (_, ing, _, _) in scelte.items() for _, en, u, sp in ing if not sp and u < len(cal) - 1 and u - en < P.VARIANTI[v][1])
    controllo("chi entra resta almeno H giorni (salvo titoli spariti e fine periodo)", corte == 0, corte)

    # 4 segnale senza sguardo avanti: eventi e prezzi tagliati al 30/6/2020 danno le stesse posizioni fino a quel giorno
    taglio = int(cal.searchsorted(pd.Timestamp("2020-06-30")))
    grez = acquisti_con_carica()
    tutti = SE.eventi(grez)
    prima = SE.eventi(grez[grez["giorno"] <= cal[taglio]])
    chiave = ["segnale", "simbolo", "giorno", "valore"]
    a = tutti[tutti["giorno"] <= cal[taglio]][chiave].sort_values(chiave).reset_index(drop=True)
    b = prima[chiave].sort_values(chiave).reset_index(drop=True)
    controllo("eventi fino al 30/6/2020 uguali anche senza i depositi successivi", a.equals(b), f"{len(a)} contro {len(b)}")
    for v in ("V3", "V6"):
        c = P.candidati(M, ev, "GRUPPO", P.VARIANTI[v][4])
        t2, *_ = P.scegli(M, c[c["e"] <= taglio], 63)
        uguali = all(np.array_equal(np.sort(x), np.sort(y)) for x, y in zip(scelte[v][0][:taglio], t2[:taglio]))
        controllo(f"{v}: posizioni fino al taglio non dipendono dagli eventi dopo", uguali)
    R = [SE.leggi(P.DATI / f"ev_2019_{x}.csv.gz") for x in ("raw", "all")]
    raw = pd.concat({"chiusura": P.larga(R[0], "chiusura"), "volume": P.larga(R[0], "volume")}, axis=1)
    adj = P.larga(R[1], "chiusura")[raw["chiusura"].columns.intersection(P.larga(R[1], "chiusura").columns)]
    m1 = P.Mercato(cal, adj, raw, extra)
    m2 = P.Mercato(cal, adj[adj.index <= "2019-06-28"], raw[raw.index <= "2019-06-28"], extra)
    n = int(cal.searchsorted(pd.Timestamp("2019-06-28"), side="right"))
    controllo("filtro dell'universo: senza i prezzi dopo il 28/6/2019 non cambia", np.array_equal(m1.ok[:n], m2.ok[:n]))

    # 5 conto rifatto a parte (V1 senza costi), dalle posizioni salvate e dai file dei prezzi
    px = {}
    for y in range(2016, 2025):
        a_ = SE.leggi(P.DATI / f"ev_{y}_all.csv.gz")
        r_ = SE.leggi(P.DATI / f"ev_{y}_raw.csv.gz")
        px[y] = (dict(tuple(a_.groupby("simbolo"))), dict(tuple(r_.groupby("simbolo"))))
    tenuti, ingressi, _, _ = scelte["V1"]
    mio = P.simula(M, tenuti, 1.0, 0.0, 0.0, senza_costi=True)["x"]
    somma = np.zeros(len(cal))
    conta = np.zeros(len(cal))
    for col, en, u, sp in ingressi:
        y = cal[en].year
        col_nome = M.nomi[col].split("#")[0]
        s = None
        for yy in (y, y - 1, y + 1):
            if yy in px and col_nome in px[yy][0]:
                d = px[yy][0][col_nome]
                d = d[d["volume"].astype(float) > 0]
                q = pd.Series(d["chiusura"].astype(float).to_numpy(), pd.to_datetime(d["data"]))
                if cal[en] in q.index and (u < len(cal)) and q.index.max() >= cal[u] - pd.Timedelta(days=20):
                    s = q.reindex(cal).ffill()
                    break
        if s is None:
            r = M.r[en + 1:u + 1, col]
        else:
            r = s.pct_change().fillna(0).to_numpy()[en + 1:u + 1]
        somma[en + 1:u + 1] += r
        conta[en + 1:u + 1] += 1
    altro = somma / 30 + (30 - conta) / 30 * M.r[:, M.i_iwm]
    altro[0] = 0
    controllo("V1 senza costi rifatta a parte: scarto dell'annuo entro 0,5 punti", abs(P.annuo(mio) - P.annuo(altro)) < 0.005,
              f"{P.annuo(mio):.4f} contro {P.annuo(altro):.4f}")

    # 6 costi, debito, prestito
    sim = P.simula(M, scelte["V3"][0], 0.4, 1.0, 0.4)
    piena = next(t for t in range(100, len(cal)) if len(scelte["V3"][0][t - 1]) == 30)
    giorni = (cal[piena] - cal[piena - 1]).days
    controllo("debito V3 a posti pieni = 40% al 6,75%/360", np.isclose(sim["debito"][piena], 0.4 * 0.0675 / 360 * giorni), sim["debito"][piena])
    controllo("prestito V3 a posti pieni = 40% al 3%/360", np.isclose(sim["prestito"][piena], 0.4 * 0.03 / 360 * giorni), sim["prestito"][piena])
    controllo("la serie salvata di V3 si ricalcola uguale", np.allclose(sim["x"], ser["V3"].to_numpy(), atol=1e-7))
    controllo("primo giorno: solo il costo di entrata", sim["x"][0] < 0 and np.isclose(sim["x"][0], -sim["costo"][0]), sim["x"][0])
    vuoto = [np.zeros(0, int)] * len(cal)
    spy = P.simula(M, vuoto, 0.4, 1.0, 0.4, senza_costi=True)["x"]
    controllo("V3 senza titoli = SPY (IWM dei posti vuoti e corto si compensano)", np.allclose(spy[1:], M.r[1:, M.i_spy]))

    # 7 registro
    reg = pd.read_csv(P.REGISTRO)
    attese = [*P.VARIANTI, *(f"{v}_costi_doppi" for v in P.VARIANTI), *(f"{v}_sparito_meno30" for v in P.VARIANTI),
              *(f"V{k}_debito_compensato" for k in (3, 4, 5, 6)), "V3_spostata_63", "V3_sola_gamba", "V3_200_a_caso"]
    controllo("registro completo", set(attese) <= set(reg["variante"]) and (reg["esito"] == "ok").all(), f"{len(reg)} righe")

    # 8 tre casi veri a mano
    v3 = scelte["V3"][1]
    normale = [p for p in v3 if not p[3] and p[2] - p[1] == 63 and cal[p[1]].year == 2019]
    lunga = sorted((p for p in v3 if not p[3] and p[2] - p[1] > 63 and cal[p[1]].year == 2021), key=lambda p: p[2] - p[1])
    sparita = [p for p in v3 if p[3]]
    casi = [("normale", normale[0]), ("allungata", lunga[0]), ("titolo sparito", sparita[0])]
    testo, tutto_ok = [], True
    g2 = grez[~grez["Company Name"].str.contains(SE.FONDI_NOME, case=False, regex=True)]
    for tipo, (col, en, u, sp) in casi:
        s = M.nomi[col].split("#")[0]
        evs = ev[(ev["segnale"] == "GRUPPO") & (ev["col"] == col) & (ev["e"] >= en) & (ev["e"] <= u)].sort_values("e")
        primo = evs.iloc[0]
        righe = g2[(g2["simbolo"] == s) & (g2["giorno"] <= primo["giorno"]) & (g2["giorno"] > primo["giorno"] - pd.Timedelta(days=30))]
        righe = righe.drop_duplicates(["Insider Name", "Trade Date", "Qty", "Price"])
        y = cal[en].year
        d_all, d_raw = px[y][0].get(s), px[y][1].get(s)
        a_ = pd.Series(d_all["chiusura"].astype(float).to_numpy(), pd.to_datetime(d_all["data"]))
        r_ = pd.DataFrame({"c": d_raw["chiusura"].astype(float).to_numpy(), "v": d_raw["volume"].astype(float).to_numpy()}, pd.to_datetime(d_raw["data"]))
        noto = r_[r_.index <= primo["giorno"]].tail(20)
        med = float((noto["c"] * noto["v"]).median())
        giorno_dopo = a_.index[a_.index > primo["giorno"]][0]
        ultimo_dep = evs.iloc[-1]
        attesa = min(int(ultimo_dep["e"]) + 63, int(M.fine[en, col]))
        resa = a_.reindex(cal).ffill().iloc[u] / a_.loc[cal[en]] - 1
        resa_m = float(np.prod(1 + M.r[en + 1:u + 1, col]) - 1)
        ok = (righe["Insider Name"].nunique() >= 2 and righe["valore"].sum() >= 1e5 and giorno_dopo == cal[en] and noto["c"].iloc[-1] >= 5
              and med >= 2e6 and attesa == u and abs(resa - resa_m) < 1e-6)
        tutto_ok &= bool(ok)
        testo += [f"## Caso {tipo}: {s} ({'combacia' if ok else 'NON combacia'})"]
        testo += [f"  deposito {r['Filing Date']}  {r['Insider Name']} ({r['Title']})  {r['Price']} x {r['Qty']} = {r['Value']}" for _, r in righe.sort_values("fd").iterrows()]
        testo += [f"  persone {righe['Insider Name'].nunique()}, totale {righe['valore'].sum():,.0f} $; ultima chiusura nota {noto['c'].iloc[-1]:.2f} $, mediana 20 giorni {med / 1e6:.1f} milioni",
                  f"  ingresso alla chiusura del {cal[en].date()} (rettificata {a_.loc[cal[en]]:.4f}); eventi mentre è dentro {len(evs)}, ultimo del {ultimo_dep['giorno'].date()}",
                  f"  uscita {cal[u].date()} (attesa {cal[attesa].date()}; {u - en} giorni di borsa; sparito: {bool(sp)}); rendimento a mano {resa:+.4f}, nel conto {resa_m:+.4f}", ""]
    (P.RIS / "quadratura_3_casi.txt").write_text("\n".join(testo), encoding="utf-8")
    controllo("tre casi veri rifatti dai moduli e dai prezzi", tutto_ok)
    json.dump(ESITI, open(P.RIS / "verifiche.json", "w"), indent=1, ensure_ascii=False)
    print("falliti:", [k for k, v in ESITI.items() if not v["ok"]])


if __name__ == "__main__":
    main()
