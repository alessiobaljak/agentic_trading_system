"""Previsioni, operazioni, serie, esame. Uso: python3 -m forex.ricerca.prova_022.corri mescolato|mano|tutto"""
import json
import sys
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame, spese, vault
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_022.comune import *
from forex.ricerca.prova_022.modello import costruisci, impara, prevedi, nomi
from forex.ricerca.prova_022.carica import tabelle
from forex.ricerca.prova_022.sim import Coppia

GRUPPO = PRINCIPALI + INCROCI
ALTRE = [c for c in TUTTE if c not in GRUPPO]
VERSIONI = {"A": 4, "B": 1, "C": 4}
CAL = dati.calendario()
CALG = CAL.values.astype("datetime64[D]").astype(np.int64)


def registra(**k):
    f = QUI / "varianti.csv"
    riga = pd.DataFrame([{"ora_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), **k}],
                        columns=["ora_utc", "versione", "gruppo", "operazioni", "rendimento_annuo", "sharpe", "t_robusto", "probabilita", "discesa", "esito"])
    riga.to_csv(f, mode="a", header=not f.exists(), index=False)


def candidati(versioni, mescola=False):
    """Per versione: tutte le righe 2016-2024 con un prezzo d'entrata e |previsione| sopra la soglia dell'anno."""
    out, info = {}, {}
    for dur in DURATE:
        vv = [v for v in versioni if VERSIONI[v] == dur]
        if not vv:
            continue
        R = costruisci(tabelle(dur), dur)
        for v in vv:
            M = impara(R, dur, v, set(GRUPPO), mescola)
            parti, corr, conti = [], [], {"righe": 0, "sopra": 0, "sopra_senza_prezzo": 0}
            for c in R:
                r = R[c]
                for anno in ANNI:
                    m = r["anno"] == anno
                    if not m.any():
                        continue
                    X = r["X"][m]
                    p = prevedi(M[anno], X)
                    ok = m.copy()
                    ok[m] = np.abs(p) > M[anno]["soglia"]
                    q = p[np.abs(p) > M[anno]["soglia"]]
                    e = r["entra"][ok]
                    conti["righe"] += int(m.sum())
                    conti["sopra"] += int(ok.sum())
                    conti["sopra_senza_prezzo"] += int((~e).sum())
                    parti.append(pd.DataFrame({"coppia": c, "slot": r["slot"][ok][e], "previsione": q[e], "passo": r["passo"][ok][e]}))
                    vm = r["valida"][m]
                    corr.append(pd.DataFrame({"anno": anno, "gruppo": c in GRUPPO, "p": p[vm], "y": r["y"][m][vm]}))
            t = pd.concat(parti, ignore_index=True)
            t["lato"] = np.sign(t["previsione"]).astype(int)
            out[v] = t
            corr = pd.concat(corr)
            info[v] = {"modelli": M, "conti": conti, "dur": dur,
                       "correlazione": {("gruppo" if g else "altre"): {int(a): float(np.corrcoef(x.p, x.y)[0, 1]) for a, x in q.groupby("anno")}
                                        for g, q in corr.groupby("gruppo")}}
        del R
    return out, info


def simula(cand, doppia=(), percorsi=True):
    """cand[versione] -> stesse righe con l'esito; le versioni in `doppia` anche con differenza doppia."""
    pezzi = {k: [] for k in list(cand) + [v + "x2" for v in doppia]}
    for c in TUTTE:
        C = None
        for k in pezzi:
            v, K = (k[:-2], 2.0) if k.endswith("x2") else (k, 1.0)
            q = cand[v][cand[v].coppia == c]
            if not len(q):
                continue
            C = C or Coppia(c)
            t = C.simula(q["slot"].to_numpy(), VERSIONI[v], q["lato"].to_numpy(), q["passo"].to_numpy(), K, percorsi and K == 1.0)
            pezzi[k].append(pd.concat([q.reset_index(drop=True), t], axis=1))
    return {k: pd.concat(v, ignore_index=True) for k, v in pezzi.items()}


def scegli(t, coppie):
    """Al massimo 4 posizioni insieme (anche quelle non ancora chiuse), le più forti alla stessa ora."""
    t = t[t.coppia.isin(coppie)].assign(forza=lambda x: x.previsione.abs()).sort_values(["slot", "forza", "coppia"], ascending=[True, False, True])
    prese, aperte = [], []
    for _, g in t.groupby("slot", sort=True):
        aperte = [x for x in aperte if x > g.e_utc.min()]
        nuove = []
        for i, e, x in zip(g.index, g.e_utc, g.x_utc):
            if sum(a > e for a in aperte) + len(nuove) < 4:
                prese.append(i)
                nuove.append(x)
        aperte += nuove
    return t.loc[prese].drop(columns="forza")


def serie(t):
    v = np.zeros(len(CAL))
    for parti in t.parti:
        for g, z in parti:
            i = np.searchsorted(CALG, g)
            if i < len(CALG):
                v[i] += z
    return pd.Series(v, index=CAL, name="netto")


def mescolato():
    cand, _ = candidati(list(VERSIONI), mescola=True)
    T = simula(cand, percorsi=False)
    out = []
    for v, t in T.items():
        for nome, coppie in (("gruppo", GRUPPO), ("altre", ALTRE)):
            q = scegli(t, coppie)
            g = serie(q.assign(parti=[[(int(e // GIORNO), z)] for e, z in zip(q.e_utc, q.lordo)]))
            riga = {"versione": v, "gruppo": nome, "operazioni": len(q), "lordo_medio_pct": q.lordo.mean() * 100, "netto_medio_pct": q.netto.mean() * 100,
                    "t_lordo_giorni": esame.sharpe(g) * np.sqrt(esame.giorni_efficaci(g.to_numpy()) / 260), "lordo_totale_pct": q.lordo.sum() * 100}
            out.append(riga)
            registra(versione=f"controllo bersaglio rimescolato {v}", gruppo=nome, operazioni=len(q), esito=f"lordo medio {riga['lordo_medio_pct']:.5f}% t {riga['t_lordo_giorni']:.2f}")
    d = pd.DataFrame(out)
    d.to_csv(QUI / "mescolato.csv", index=False)
    print(d.round(5).to_string(index=False))


def nel_giorno(t):
    """Perdita peggiore dentro il giorno, minuto per minuto (posizioni aperte al peggior prezzo del minuto), contro l'inizio del giorno."""
    giorno = np.concatenate([np.full(len(u), parti[0][0]) for (u, _), parti in zip(t.percorso, t.parti)])
    d = pd.DataFrame({"g": giorno, "t": np.concatenate([u for u, _ in t.percorso]), "v": np.concatenate([v for _, v in t.percorso]).astype(float)})
    d = d.groupby(["g", "t"], sort=True)["v"].sum()
    m = d.groupby(level=0).cumsum().groupby(level=0).min().clip(upper=0)
    return float(m.min()), str(np.datetime64(int(m.idxmin()), "D"))


def esposizione(t):
    """(massimo di posizioni insieme, massimo valore netto su una valuta in volte il conto, quale)."""
    aperte, n_max, e_max, quale = [], 0, 0, ""
    for e, x, c, l in t.sort_values("e_utc")[["e_utc", "x_utc", "coppia", "lato"]].itertuples(index=False):
        aperte = [a for a in aperte if a[0] > e] + [(max(x, e + 1), c, l)]
        netto = {}
        for _, cc, ll in aperte:
            netto[cc[:3]] = netto.get(cc[:3], 0) + ll
            netto[cc[3:]] = netto.get(cc[3:], 0) - ll
        n_max = max(n_max, len(aperte))
        for k, v in netto.items():
            if abs(v) > e_max:
                e_max, quale = abs(v), k
    return n_max, e_max, quale


def misure(q, e, x):
    notti = q.parti.map(len) > 1
    return {"operazioni": len(q), "operazioni_anno": len(q) / 9, "esame": e["scritta"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"],
            "probabilita": e["probabilita"], "rendimento_annuo": e["rendimento_annuo"], "discesa_max": e["discesa_max"], "mesi_in_guadagno": e["mesi_in_guadagno"],
            "per_anno": e["per_anno"], "lordo_medio": float(q.lordo.mean()), "netto_medio": float(q.netto.mean()), "spesa_media": float((q.lordo - q.netto).mean()),
            "differenza_somma": float(q.differenza.sum()), "scarto_somma": float(q.scarto.sum()), "interessi_pagati": float(q.int_pagati.sum()),
            "interessi_incassati": float(q.int_incassati.sum()), "lordo_somma": float(q.lordo.sum()), "netto_somma": float(q.netto.sum()),
            "protezioni": int(q.protezione.sum()), "con_notte": int(notti.sum()), "lira_con_notte": int((notti & q.coppia.str.contains("TRY")).sum()),
            "entrata_oltre_1_minuto": int((q.ritardo_entrata >= 60).sum()), "uscita_in_ritardo_oltre_5_minuti": int((q.ritardo_uscita > 300).sum()),
            "giorni_speciali": {g: float(x.get(pd.Timestamp(g), 0)) for g in ("2016-10-07", "2019-01-03", "2024-08-05")}}


def per_anno_op(q):
    anno = pd.Series(anno_di((q.slot // (24 // q.dur)).to_numpy()), index=q.index)
    ora = (17 + (q.slot % (24 // q.dur)) * q.dur) % 24
    return {"anno": q.groupby(anno)[["lordo", "netto"]].mean().assign(n=q.groupby(anno).size()).to_dict("index"),
            "ora_di_inizio": q.groupby(ora)[["lordo", "netto"]].mean().assign(n=q.groupby(ora).size()).to_dict("index")}


def controlla_notte(t):
    """Una notte di interessi rifatta a mano dai tassi (se ce n'è)."""
    q = t[t.parti.map(len) > 1]
    if not len(q):
        return None
    r = q.sample(1, random_state=SEME).iloc[0]
    g0, g1 = r.parti[0][0], r.parti[-1][0]
    tt = spese.tassi()
    m = max(spese.MARGINE.get(r.coppia[:3], 0.0075), spese.MARGINE.get(r.coppia[3:], 0.0075))
    tot = 0.0
    for g in range(g0, g1):
        d = pd.Timestamp("1970-01-01") + pd.Timedelta(days=int(g))
        if d.dayofweek < 5:
            riga = tt.loc[:d].iloc[-1]
            tot += (r.lato * (riga[r.coppia[:3]] - riga[r.coppia[3:]]) - m) / 360 * (3 if d.dayofweek == (3 if r.coppia in spese.GIOVEDI else 2) else 1)
    return {"coppia": r.coppia, "lato": int(r.lato), "giorno": str(np.datetime64(int(g0), "D")), "a_mano": tot, "programma": r.int_pagati + r.int_incassati}


def tutto():
    cand, info = candidati(list(VERSIONI))
    T = simula(cand, doppia=list(VERSIONI))
    for k, t in T.items():
        t["dur"] = VERSIONI[k[0]]
    esiti = {"versioni": {}}
    # coppie da sole: sharpe di tutte le coppie nelle tre versioni
    sole = {v: {c: serie(T[v][T[v].coppia == c]) for c in TUTTE} for v in VERSIONI}
    sh = [esame.sharpe(sole[v][c]) for v in VERSIONI for c in TUTTE]
    righe = []
    for v in VERSIONI:
        for c in TUTTE:
            q = T[v][T[v].coppia == c]
            e = esame.esame(sole[v][c], sh)
            righe.append({"coppia": c, "gruppo": "28" if c in GRUPPO else "20", "versione": v, "operazioni": len(q), "rendimento_annuo": e["rendimento_annuo"],
                          "sharpe": e["sharpe"], "t_robusto": e["t_robusto"], "probabilita": e["probabilita"], "passa": e["passa"],
                          "anni_in_perdita": len(e["anni_in_perdita"]), "lordo_medio": q.lordo.mean(), "netto_medio": q.netto.mean(),
                          "differenza_somma": q.differenza.sum(), "interessi_pagati": q.int_pagati.sum(), "interessi_incassati": q.int_incassati.sum()})
    pc = pd.DataFrame(righe)
    pc.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
    pd.DataFrame(sole["A"]).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f")
    scelte = {(v, n): scegli(T[v], cc) for v in VERSIONI for n, cc in (("gruppo", GRUPPO), ("altre", ALTRE))}
    serie_ = {k: serie(q) for k, q in scelte.items()}
    sh3 = [esame.sharpe(serie_[v, "gruppo"]) for v in VERSIONI]
    for v in VERSIONI:
        x = serie_[v, "gruppo"]
        x.to_csv(QUI / f"serie_{v}.csv", index_label="giorno", float_format="%.10f")
        tutte = []
        for nome, cc in (("gruppo", GRUPPO), ("altre", ALTRE)):
            if nome == "altre" and v != "A":
                continue
            q, y = scelte[v, nome], serie_[v, nome]
            if nome == "gruppo":
                e = esame.esame(y, sh3)
            else:
                e = esame.esame(y, sh3 + [esame.sharpe(y)])
            m = misure(q, e, y)
            if nome == "altre":
                m["probabilita_contando_solo_se_stessa"] = esame.esame(y, [e["sharpe"]])["probabilita"]
            m["peggiore_nel_giorno"] = nel_giorno(q)
            m["posizioni_max_esposizione_valuta"] = esposizione(q)
            d = scegli(T[v + "x2"], cc)
            yd = serie(d)
            ed = esame.esame(yd, [esame.sharpe(yd)])
            m["differenza_doppia"] = {"rendimento_annuo": ed["rendimento_annuo"], "sharpe": ed["sharpe"], "netto_medio": float(d.netto.mean())}
            m.update(per_anno_op(q))
            pp = q.groupby("coppia")[["netto", "lordo"]].sum().assign(n=q.groupby("coppia").size())
            m["per_coppia"] = pp.to_dict("index")
            m["per_valuta"] = {val: float(q[q.coppia.str[:3].eq(val) | q.coppia.str[3:].eq(val)].netto.sum()) for val in sorted({c[:3] for c in cc} | {c[3:] for c in cc})}
            esiti["versioni"][f"{v}_{nome}"] = m
            registra(versione=v, gruppo=nome, operazioni=len(q), rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], t_robusto=e["t_robusto"],
                     probabilita=e["probabilita"], discesa=e["discesa_max"], esito=e["scritta"])
        for nome in ("gruppo", "altre"):
            tutte.append(scelte[v, nome].assign(gruppo="28" if nome == "gruppo" else "20"))
        o = pd.concat(tutte)
        o["entrata_utc"] = pd.to_datetime(o.e_utc, unit="s")
        o["uscita_utc"] = pd.to_datetime(o.x_utc, unit="s")
        o["interessi"] = o.int_pagati + o.int_incassati
        o.sort_values("entrata_utc")[["entrata_utc", "uscita_utc", "coppia", "gruppo", "lato", "previsione", "lordo", "netto", "differenza", "scarto",
                                      "interessi", "protezione"]].to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.7g")
        # righe senza candela del segnale, segnali senza prezzo d'entrata
        esiti.setdefault("conti", {})[v] = info[v]["conti"]
    esiti["correlazione"] = {v: info[v]["correlazione"] for v in VERSIONI}
    pesi = []
    for v, d in info.items():
        n = np.array(nomi(d["dur"]))
        for anno, m in d["modelli"].items():
            pesi.append(pd.DataFrame({"versione": v, "anno": anno, "dato": n[m["col"]], "peso": m["w"], "media": m["mu"], "scarto": m["sd"], "soglia": m["soglia"], "esempi": m["N"]}))
    pd.concat(pesi).to_csv(QUI / "pesi_modello.csv", index=False, float_format="%.6g")
    esiti["notte_a_mano"] = controlla_notte(pd.concat([T[v] for v in VERSIONI], ignore_index=True))
    esiti["coppie_sole"] = {v: {"in_guadagno_su_48": int((q.rendimento_annuo > 0).sum()), "passano": q[q.passa].coppia.tolist()} for v, q in pc.groupby("versione")}
    (QUI / "esiti.json").write_text(json.dumps(esiti, indent=1, default=float))
    print("fatto")


if __name__ == "__main__":
    {"mescolato": mescolato, "tutto": tutto}[sys.argv[1]]()
