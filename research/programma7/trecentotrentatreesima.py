"""Prova 333 (TRECENTOTRENTATREESIMA.md con «Chiuso prima del calcolo», commit cb67c67): la tendenza del rapporto Ether / Bitcoin.

Uso (dalla radice del repo):  python3 -W ignore -m research.programma7.trecentotrentatreesima
Solo periodo di sviluppo (2021-2024) e 2018-2020 a pronti. Prima il cancello sui casi, poi il resto. Seme 378.
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast
from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305
from research.programma7 import trecentotrentaduesima as t332
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.programma7.trecentodiciottesima import BASI
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentotrentatreesima"
ID = "trecentotrentatreesima"
SEME, SPOSTAMENTI = 378, 200
SCALA = "giorno (segnale alla chiusura, ordine all'apertura dopo)"
MINIMI = {"B": 100.0, "E": 20.0}
CAPITALE = 1000.0
COSTI = {"normali": (m5.TAKER, m5.scarto("BTCUSDT"), m5.scarto("ETHUSDT")), "allora": (0.001, 0.0005, 0.0005)}
VARIANTI = ("A", "B", "C")
# giorni comprato / venduto (/ piatto) e cambi, per anno (tabella delle regole)
CASI = {2018: ((120, 245, 8), (93, 216, 56, 78), (111, 254, 6)), 2019: ((145, 220, 11), (83, 207, 75, 89), (151, 214, 11)),
        2020: ((203, 163, 12), (170, 118, 78, 86), (224, 142, 10)), 2021: ((237, 128, 11), (210, 81, 74, 105), (239, 126, 10)),
        2022: ((162, 203, 11), (125, 170, 70, 117), (149, 216, 10)), 2023: ((126, 239, 18), (54, 222, 89, 129), (153, 212, 15)),
        2024: ((112, 254, 18), (89, 231, 46, 102), (121, 245, 15))}


def gg(s: str) -> int:
    return (pd.Timestamp(s) - pd.Timestamp(0)).days


def data(g) -> str:
    return str((pd.Timestamp(0) + pd.Timedelta(days=int(g))).date())


PERIODI = {"2021_2024": (gg("2021-01-04"), gg("2024-12-29"), 208), "2018_2020": (gg("2018-01-01"), gg("2020-12-27"), 156)}


def segnali(r: np.ndarray, t0: int) -> dict:
    """p del giorno del segnale (si usa solo la storia fino a quel giorno)."""
    s, T = pd.Series(r), len(r)
    domenica = (np.arange(T) + t0 + 3) % 7 == 6
    A, C = np.full(T, np.nan), np.full(T, np.nan)
    a = c = np.nan
    su = s.rolling(20).max().shift(1).to_numpy()
    giu = s.rolling(20).min().shift(1).to_numpy()
    for d in range(T):
        if domenica[d] and d >= 28 and np.isfinite(r[d] - r[d - 28]):
            a = np.sign(r[d] - r[d - 28])
        if r[d] > su[d]:
            c = 1.0
        elif r[d] < giu[d]:
            c = -1.0
        A[d], C[d] = a, c
    B = (sum(np.sign(s - s.shift(k)) for k in (10, 20, 40, 80)) / 4).to_numpy()
    return {"A": A, "B": B, "C": C}


def mercato(pan: dict) -> dict:
    j = {k: list(pan["simboli"]).index(n) for k, n in (("B", "BTCUSDT"), ("E", "ETHUSDT"))}
    m = {"t0": int(pan["t0"])}
    for c in ("open", "high", "low", "close", "funding"):
        m[c] = np.column_stack([pan[c][:, j["B"]], pan[c][:, j["E"]]]).astype(float)
    return m


def conto(m: dict, S: np.ndarray, pesi: tuple, primo: int, ultimo: int, costi: tuple, dettagli: bool = False) -> dict:
    """S[n] = p da eseguire all'apertura del giorno primo+n; pesi = (Bitcoin, Ether) per p = 1."""
    fee, sc_b, sc_e = costi
    tasso = (fee + sc_b, fee + sc_e)
    minimo = (MINIMI["B"], MINIMI["E"])
    i0 = primo - m["t0"]
    N = ultimo - primo + 1
    O, H, L, C, F = (m[k][i0:i0 + N].tolist() for k in ("open", "high", "low", "close", "funding"))
    E, q, ultimo_p, prezzo = CAPITALE, [0.0, 0.0], 0.0, None
    eq, voci = np.empty(N), np.zeros((N, 3))                       # lordo, spese, funding (in USDT)
    avv, lev, ratio = np.full(N, np.nan), np.zeros(N), np.full(N, np.nan)
    ops, op, saltati, saltate_coppie, cambi = [], None, 0, 0, []

    def chiudi_op(n, motivo):
        nonlocal op
        o = op
        o.update(giorno_uscita=primo + n, durata=primo + n - o["giorno_entrata"] + (1 if motivo == "fine periodo" else 0), uscita=motivo)
        for k in ("lordo", "spese", "funding"):
            o[k] /= o["capitale"]
        o["netto"] = o["lordo"] - o["spese"] - o["funding"]
        ops.append(o)
        op = None

    def nuova_op(n, verso):
        nonlocal op
        op = {"giorno_entrata": primo + n, "verso": verso, "capitale": E, "lordo": 0.0, "spese": 0.0, "funding": 0.0}

    for n in range(N):
        o = O[n]
        if prezzo is not None:                                      # dalla chiusura di ieri all'apertura
            g = sum(q[k] * (o[k] - prezzo[k]) for k in (0, 1) if q[k])
            E += g
            voci[n, 0] += g
            if op:
                op["lordo"] += g
        prima = eq[n - 1] if n else CAPITALE
        p = float(S[n])
        cambiato = p != ultimo_p
        if cambiato:
            cambi.append(primo + n)
        if cambiato or (primo + n + 3) % 7 == 0:
            obiettivo = [pesi[k] * p * E / o[k] if pesi[k] else 0.0 for k in (0, 1)]
            delta = [obiettivo[k] - q[k] for k in (0, 1)]
            verso_ora = float(np.sign(sum(q[k] * pesi[k] for k in (0, 1))))
            verso_nuovo = float(np.sign(p))
            if p == 0:
                esegui = [delta[k] != 0 for k in (0, 1)]
            elif verso_nuovo != verso_ora:                          # apertura o inversione: tutte le gambe o nessuna
                ok = all(abs(delta[k]) * o[k] >= minimo[k] for k in (0, 1) if pesi[k])
                esegui = [ok and bool(pesi[k]) for k in (0, 1)]
                saltate_coppie += not ok
            else:
                esegui = []
                for k in (0, 1):
                    si = bool(pesi[k]) and abs(delta[k]) * o[k] >= minimo[k]
                    saltati += bool(pesi[k]) and delta[k] != 0 and not si
                    esegui.append(si)
            if any(esegui):
                spese = [abs(delta[k]) * o[k] * tasso[k] if esegui[k] else 0.0 for k in (0, 1)]
                nuove = [q[k] + delta[k] if esegui[k] else q[k] for k in (0, 1)]
                verso_dopo = float(np.sign(sum(nuove[k] * pesi[k] for k in (0, 1))))
                if verso_dopo != verso_ora:
                    # le spese si dividono fra la parte che chiude e la parte che apre
                    quota_chiude = [min(1.0, abs(q[k]) / abs(delta[k])) if delta[k] else 0.0 for k in (0, 1)]
                    if op:
                        x = sum(spese[k] * quota_chiude[k] for k in (0, 1))
                        op["spese"] += x
                        E -= x
                        chiudi_op(n, "inversione" if verso_dopo else "piatto")
                        resto = sum(spese) - x
                    else:
                        resto = sum(spese)
                    if verso_dopo:
                        nuova_op(n, verso_dopo)
                        op["spese"] += resto
                    E -= resto
                else:
                    E -= sum(spese)
                    if op:
                        op["spese"] += sum(spese)
                voci[n, 1] += sum(spese)
                q = nuove
        ultimo_p = p
        gamba = sum(abs(q[k]) * o[k] for k in (0, 1) if q[k])
        lev[n] = gamba / E
        if dettagli and gamba:
            peggio = [L[n][k] if q[k] > 0 else H[n][k] for k in (0, 1)]
            E_avv = E + sum(q[k] * (peggio[k] - o[k]) for k in (0, 1) if q[k])
            avv[n] = E_avv
            ratio[n] = E_avv / sum(abs(q[k]) * peggio[k] for k in (0, 1) if q[k])
        elif dettagli:
            avv[n] = E
        g = sum(q[k] * (C[n][k] - o[k]) for k in (0, 1) if q[k])
        fu = sum(q[k] * o[k] * F[n][k] for k in (0, 1) if q[k])
        E += g - fu
        voci[n, 0] += g
        voci[n, 2] += fu
        if op:
            op["lordo"] += g
            op["funding"] += fu
        prezzo = C[n]
        if n == N - 1 and any(q):
            x = sum(abs(q[k]) * C[n][k] * tasso[k] for k in (0, 1) if q[k])
            E -= x
            voci[n, 1] += x
            op["spese"] += x
            chiudi_op(n, "fine periodo")
        eq[n] = E
        assert np.isfinite(E) and E > 0, data(primo + n)

    g_idx = np.arange(primo, ultimo + 1)
    prec = np.concatenate([[CAPITALE], eq[:-1]])
    giornalieri = eq / prec - 1
    base_sett = np.repeat(prec[::7], 7)                             # capitale di inizio settimana
    lun = g_idx[::7]
    sett = {k: pd.Series((voci[:, i] / base_sett).reshape(-1, 7).sum(1), index=lun) for i, k in enumerate(("lordo", "spese", "funding"))}
    w = pd.Series(eq[6::7] / prec[::7] - 1, index=lun)
    assert np.allclose(w, sett["lordo"] - sett["spese"] - sett["funding"])
    return {"w": w, "voci": sett, "giorni": pd.Series(giornalieri, index=g_idx), "eq": eq, "ops": ops, "saltati": int(saltati),
            "saltate_coppie": int(saltate_coppie), "cambi": cambi, "leva": lev, "avverso": avv, "rapporto_margine": ratio,
            "finale": float(E)}


def anno_di(giorni) -> np.ndarray:
    return pd.to_datetime(np.asarray(giorni, dtype=np.int64) * 86400, unit="s").year.to_numpy()


def blocco_op(ops: pd.DataFrame) -> dict:
    if not len(ops):
        return {"operazioni": 0}
    v, p = ops.netto[ops.netto > 0], ops.netto[ops.netto <= 0]
    return {"operazioni": int(len(ops)), "durata_media": float(ops.durata.mean()), "quota_vinte": float(len(v) / len(ops)),
            "vincita_media": float(v.mean()) if len(v) else 0.0, "perdita_media": float(p.mean()) if len(p) else 0.0,
            "uscite": {k: int(n) for k, n in ops.uscita.value_counts().items()},
            "perdite_peggiori": [{"entrata": data(r.giorno_entrata), "uscita": data(r.giorno_uscita), "netto": float(r.netto)}
                                 for r in ops.nsmallest(3, "netto").itertuples() if r.netto < 0]}


def misure(c: dict, prezzi_veri: bool) -> dict:
    w, g, eq = c["w"], c["giorni"], c["eq"]
    ops = pd.DataFrame(c["ops"])
    anni_w = anno_di(w.index)
    anni_g = np.repeat(anni_w, 7)                                   # il giorno sta nell'anno del lunedì della sua settimana
    anni_e = anno_di(ops.giorno_entrata)
    anni = sorted(set(anni_w))

    def netto_senza_5(serie):
        z = serie.copy()
        z.loc[z.nlargest(5).index] = 0.0
        return float(((1 + z).groupby(np.repeat(np.arange(len(z) // 7), 7)).prod() - 1).sum())

    def blocco(mw, mo, mg):
        x = w[mw]
        return {"netto": float(x.sum()), "composto": comp(x), **{k: float(s[mw].sum()) for k, s in c["voci"].items()},
                "discesa": disc(x), "discesa_giorni": disc(g[mg]), "sharpe_52": sharpe(x), "giorno_peggiore": float(g[mg].min()),
                "settimana_peggiore": float(x.min()), "cambi": int(sum(mg[d - g.index[0]] for d in c["cambi"])),
                "senza_5_giorni": netto_senza_5(g[mg]), **blocco_op(ops[mo])}

    tutto = blocco(np.ones(len(w), bool), np.ones(len(ops), bool), np.ones(len(g), bool))
    tutto["costo_medio_a_operazione"] = float(c["voci"]["spese"].sum() / len(ops))
    r = {"tutto": tutto, "per_anno": {int(a): blocco(anni_w == a, anni_e == a, anni_g == a) for a in anni},
         "capitale_finale": c["finale"], "aggiustamenti_saltati": c["saltati"], "aperture_saltate": c["saltate_coppie"],
         "esposizione_massima": float(c["leva"].max())}
    if prezzi_veri:
        prec = np.concatenate([[CAPITALE], eq[:-1]])
        picco = np.maximum.accumulate(prec)
        av = c["avverso"]
        g_av = av / prec - 1
        w_av = av.reshape(-1, 7).min(1) / prec[::7] - 1
        r["prezzi_peggiori"] = {"giorno": float(g_av.min()), "giorno_data": data(g.index[int(np.argmin(g_av))]),
                                "settimana": float(w_av.min()), "discesa": float((av / picco - 1).min()),
                                "margine_su_esposizione_minimo": float(np.nanmin(c["rapporto_margine"]))}
    return r


def main() -> int:
    t_in = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    pans = {"2021_2024": vault.pannello_sviluppo(), "2018_2020": t332.pannello()}
    M = {k: mercato(p) for k, p in pans.items()}
    lc = {k: np.log(m["close"]) for k, m in M.items()}
    P = {k: {"rapporto": segnali(lc[k][:, 1] - lc[k][:, 0], m["t0"]), "bitcoin": segnali(lc[k][:, 0], m["t0"]),
             "ether": segnali(lc[k][:, 1], m["t0"])} for k, m in M.items()}

    # cancello: i casi scritti nelle regole, sul giorno del segnale
    differenze = []
    for a, atteso in CASI.items():
        k = "2021_2024" if a >= 2021 else "2018_2020"
        i = np.arange(gg(f"{a}-01-01"), gg(f"{a}-12-31") + 1) - M[k]["t0"]
        for v, att in zip(VARIANTI, atteso):
            y, pr = P[k]["rapporto"][v][i], P[k]["rapporto"][v][i - 1]
            trovato = [int((y > 0).sum()), int((y < 0).sum())] + ([int((y == 0).sum())] if v == "B" else []) + [int((y != pr).sum())]
            if trovato != list(att):
                differenze.append((a, v, trovato, list(att)))
    # il rapporto a pronti coincide con la coppia Ether/Bitcoin
    coppia = pd.read_csv(t332.DATI / "ETHBTC.csv", usecols=["open_time", "close"])
    i = (coppia.open_time // 86_400_000).to_numpy(int) - M["2018_2020"]["t0"]
    c = M["2018_2020"]["close"]
    scarto_coppia = float(np.nanmax(np.abs(c[i, 1] / c[i, 0] / coppia.close.to_numpy() - 1)))
    cancello = {"differenze": differenze, "scarto_massimo_dalla_coppia": scarto_coppia, "passa": not differenze and scarto_coppia < 1e-9}
    (RIS / "cancello.json").write_text(json.dumps(cancello))
    print("cancello", "passa" if cancello["passa"] else f"NON passa {differenze[:3]}", f"scarto dalla coppia {scarto_coppia:.1e}")
    if not cancello["passa"]:
        return 2

    ris = {v: {} for v in VARIANTI}
    serie = {}
    for periodo, (primo, ultimo, n_sett) in PERIODI.items():
        m = M[periodo]
        i = np.arange(primo, ultimo + 1) - m["t0"]
        anni = anno_di(np.arange(primo, ultimo + 1))
        sviluppo = periodo == "2021_2024"
        principali = "normali" if sviluppo else "allora"
        for v in VARIANTI:
            S = P[periodo]["rapporto"][v][i - 1]
            assert np.isfinite(S).all()
            cc = conto(m, S, (-0.5, 0.5), primo, ultimo, COSTI[principali], dettagli=True)
            assert len(cc["w"]) == n_sett
            cc["cambi"] = list(np.arange(primo, ultimo + 1)[S != P[periodo]["rapporto"][v][i - 2]])
            serie[(periodo, v)] = cc["w"]
            r = misure(cc, sviluppo)
            if not sviluppo:
                altro = conto(m, S, (-0.5, 0.5), primo, ultimo, COSTI["normali"])
                r["costi_normali"] = misure(altro, False)
                s = altro["w"].rename("netto")
                s.index.name = "lunedi"
                vault.controlla_serie(s, "settimane")
                s.to_frame().to_csv(RIS / f"controllo_settimane_{v}_2018_2020_costi_normali.csv.gz")
            # 1. una barra di ritardo
            rit = conto(m, P[periodo]["rapporto"][v][i - 2], (-0.5, 0.5), primo, ultimo, COSTI[principali])
            r["ritardo"] = {"netto": float(rit["w"].sum()), "per_anno": rit["w"].groupby(anno_di(rit["w"].index)).sum().to_dict()}
            # 2. solo Bitcoin, solo Ether
            for nome, pesi in (("bitcoin", (1.0, 0.0)), ("ether", (0.0, 1.0))):
                x = conto(m, P[periodo][nome][v][i - 1], pesi, primo, ultimo, COSTI[principali])["w"]
                r["solo_" + nome] = {"netto": float(x.sum()), "sharpe_52": sharpe(x), "discesa": disc(x),
                                     "per_anno": x.groupby(anno_di(x.index)).sum().to_dict()}
            r["meglio_delle_due_monete"] = bool(sharpe(cc["w"]) > max(r["solo_bitcoin"]["sharpe_52"], r["solo_ether"]["sharpe_52"]))
            # 3. spostamenti circolari dentro ogni anno
            casi = []
            for k in range(SPOSTAMENTI):
                rng = np.random.default_rng([SEME, k])
                z = S.copy()
                for a in np.unique(anni):
                    mk = anni == a
                    z[mk] = np.roll(S[mk], int(rng.integers(1, mk.sum())))
                casi.append(float(conto(m, z, (-0.5, 0.5), primo, ultimo, COSTI[principali])["w"].sum()))
            casi = np.array(casi)
            vero = float(cc["w"].sum())
            r["caso"] = {"percentile": float((casi < vero).mean() * 100), "media": float(casi.mean()),
                         "p05": float(np.quantile(casi, 0.05)), "p95": float(np.quantile(casi, 0.95))}
            ris[v][periodo] = r
            s = cc["w"].rename("netto")
            s.index.name = "lunedi"
            ops = pd.DataFrame(cc["ops"])
            ops = ops[["giorno_uscita"] + [k for k in ops.columns if k != "giorno_uscita"]].set_index("giorno_uscita")
            vault.controlla_serie(s, "settimane")
            vault.controlla_serie(ops, "giorni")
            suff = f"{v}" if sviluppo else f"{v}_2018_2020"
            pre = "" if sviluppo else "controllo_"
            s.to_frame().to_csv(RIS / f"{pre}settimane_{suff}.csv.gz")
            ops.to_csv(RIS / f"{pre}operazioni_{suff}.csv.gz", float_format="%.10g")

    # esame da sola: solo le serie di questa prova
    nuove = {f"333 {v}": serie[("2021_2024", v)] for v in VARIANTI}
    es = ast.esame(nuove, list(nuove), base=({}, []))
    # compagna
    assert np.array_equal(serie[("2021_2024", "A")].index.to_numpy(), d295.LUNEDI)
    q = quota(vault.pannello_sviluppo(), pd.Index(d295.LUNEDI), False)
    basi = {n: d295.base_settimane(f) for n, f in BASI.items()}
    f5 = basi["F5"]
    gruppi = {"F5 sotto -5%": f5 < -0.05, "F5 da -5% a 0": (f5 >= -0.05) & (f5 < 0), "F5 da 0 in su": f5 >= 0}
    for v in VARIANTI:
        x = serie[("2021_2024", v)]
        e = es["candidate"][f"333 {v}"]["in_vigore"]
        ris[v]["esame"] = {k: e[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "per_anno", "ogni_anno_positivo")}
        ris[v]["gruppi"] = {n: {"settimane": int(mk.sum()), "media": float(x[mk.to_numpy()].mean())} for n, mk in gruppi.items()}
        gruppo_ok = ris[v]["gruppi"]["F5 sotto -5%"]["media"] > 0
        ris[v]["compagna"] = {}
        for nome, b in basi.items():
            r = d305.compagna(x, b, q)
            r["correlazione"] = float(np.corrcoef(b, x)[0, 1])
            r["passa_con_i_gruppi"] = bool(r["passa"] and gruppo_ok)
            ris[v]["compagna"][nome] = r
        promossa = e["esito"] == "PROMETTENTE" or any(c_["passa_con_i_gruppi"] for c_ in ris[v]["compagna"].values())
        ris[v]["promossa"] = bool(promossa)
        ris[v]["verso_il_periodo_chiuso"] = bool(promossa and ris[v]["2018_2020"]["tutto"]["netto"] > 0)

    puro = lambda o: json.loads(json.dumps(o, default=lambda z: z.item() if hasattr(z, "item") else str(z)))
    (RIS / "risultati.json").write_text(json.dumps(puro({"commit": cm, "seme": SEME, "cancello": cancello, "varianti": ris}),
                                                   indent=1, ensure_ascii=False))
    reg = prove.CARTELLA / f"{ID}.csv"
    gia = set(pd.read_csv(reg)["id_variante"]) if reg.exists() else set()
    par = {"A": {"segnale": "segno di r - r di 28 giorni prima", "decisione": "domenica"},
           "B": {"segnale": "media dei segni a 10, 20, 40, 80 giorni", "decisione": "ogni giorno"},
           "C": {"segnale": "rottura a 20 chiusure", "decisione": "ogni giorno"}}
    for v in VARIANTI:
        if v in gia:
            continue
        x = ris[v]
        t = x["2021_2024"]["tutto"]
        prove.registra(ID, v, par[v] | {"periodo": "2021-01-04..2024-12-29; accanto 2018-01-01..2020-12-27", "gamba": 0.5, "capitale": CAPITALE,
                                        "minimi": MINIMI, "regole": "cb67c67"}, SCALA, t["operazioni"],
                       puro({"netto": t["netto"], "per_anno": {a: y["netto"] for a, y in x["2021_2024"]["per_anno"].items()},
                             "discesa": t["discesa"], "sharpe_52": t["sharpe_52"], "t": x["esame"]["t"], "probabilita": x["esame"]["probabilita"],
                             "costo_medio_a_operazione": t["costo_medio_a_operazione"], "netto_2018_2020_costi_di_allora": x["2018_2020"]["tutto"]["netto"],
                             "compagna_passa": {n: c_["passa_con_i_gruppi"] for n, c_ in x["compagna"].items()}}),
                       "promettente" if x["promossa"] else "non promettente", note="codice non committato", seme=SEME, commit=cm)

    for v in VARIANTI:
        x = ris[v]
        print(v, " | ".join(f"{a} {100 * y['netto']:+.1f}" for p in ("2018_2020", "2021_2024") for a, y in x[p]["per_anno"].items()),
              f"| tot {100 * x['2021_2024']['tutto']['netto']:+.1f} t {x['esame']['t']:.2f} p {x['esame']['probabilita']:.2f} {x['esame']['esito']}")
        print("  compagne", {n: [c_["passa"], "".join(str(int(c_[k])) for k in ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso"))] for n, c_ in x["compagna"].items()},
              "gruppi", {n: round(100 * g["media"], 3) for n, g in x["gruppi"].items()})
    print(f"tempo {time.time() - t_in:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
