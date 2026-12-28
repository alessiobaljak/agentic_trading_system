"""Prova 210 (REGOLE.md, AMBIGUITA.md): le 4 versioni e le 7 condizioni. Solo fino al 31/12/2024.
Uso, dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_210.prova corri|caso"""
import csv, hashlib, json, sys, traceback
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_210 import motore as M

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
VERSIONI = {"V0": dict(entrata="V0", quota=1.0), "V1": dict(entrata="V0", quota=0.5), "V2": dict(entrata="V2", quota=1.0),
            "V3": dict(entrata="V3", quota=1.0)}
GIRI, SEME, N_VERSIONI = 200, 210, 10


def annuo(x):
    return float(np.prod(1 + x) ** (252 / len(x)) - 1)


def discesa(x):
    q = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((q / np.maximum.accumulate(q) - 1).min())


def spy_r(periodo):
    s = M.spy_tot()
    r = s / s.shift(1) - 1
    return r[(r.index >= M.INIZIO[periodo]) & (r.index <= M.FINE[periodo])]


def registra(v, parametri, mis, esito, note):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    codice = hashlib.sha1(b"".join((QUI / n).read_bytes() for n in ("eventi.py", "prezzi.py", "motore.py", "prova.py"))).hexdigest()[:10]
    regole = hashlib.sha1((QUI / "REGOLE.md").read_bytes()).hexdigest()[:10]
    p = json.dumps(parametri, sort_keys=True)
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow("ora_utc prova variante parametri impronta_parametri scala_di_tempo commit impronta_regole impronta_codice seme giorni operazioni misure esito note".split())
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 210, v, p, hashlib.sha1(p.encode()).hexdigest()[:10], "1 giorno (chiusure)",
                    "codice non committato", regole, codice, SEME, mis.pop("giorni", ""), mis.pop("operazioni", ""),
                    json.dumps({k: (round(float(x), 5) if isinstance(x, (float, np.floating)) else x) for k, x in mis.items()}), esito, note])


def corsa(O, versione="V0", quota=1.0, attesa=5, iniziale=10_000.0, spesa=M.SPESA, senza=()):
    pos = [M.posizione(o, versione, attesa) for o in O if o["nome"] not in senza]
    out = {}
    for per in (1, 2):
        r, fatte = M.simula([p for p in pos if p["o"]["periodo"] == per], per, quota, iniziale, spesa)
        vault.controlla_serie(r)
        out[per] = (r, fatte, [M.per_offerta(p, spesa) for p in fatte])
    return out


def sintesi(k):
    d = {}
    for per, (r, fatte, pa) in k.items():
        s = spy_r(per)
        d.update({f"annuo_{per}": annuo(r), f"spy_{per}": annuo(s), f"discesa_{per}": discesa(r), f"discesa_spy_{per}": discesa(s)})
    pa = [x for per in (1, 2) for x in k[per][2]]
    ex = np.array([x["oltre_spy"] for x in pa])
    d.update(operazioni=len(pa), giorni=len(k[1][0]) + len(k[2][0]), resa_media=float(np.mean([x["resa"] for x in pa])), oltre_spy_medio=float(ex.mean()),
             t_offerte=float(ex.mean() / (ex.std(ddof=1) / np.sqrt(len(ex)))), sopra_spy=int((ex > 0).sum()))
    d["c1"] = bool(d["annuo_1"] > d["spy_1"] and d["annuo_2"] > d["spy_2"])
    d["c2"] = bool(d["discesa_1"] >= d["discesa_spy_1"] - 1e-9 and d["discesa_2"] >= d["discesa_spy_2"] - 1e-9)
    return d


def probabilita(serie):
    """serie = {versione: rendimenti dei due periodi in fila}; come prova_190."""
    s = pd.concat([spy_r(1), spy_r(2)])
    cont = contanti_giornalieri(s.index)
    sh = [E.sharpe(x - cont) for x in serie.values()]
    diff = {v: x - s for v, x in serie.items()}
    sh_d = [E.sharpe(d) for d in diff.values()]
    out = {}
    for v, x in serie.items():
        ex = E.esame(x, s, contanti=cont, sharpe_versioni=sh, n_versioni=N_VERSIONI)
        ed = E.esame(diff[v], sharpe_versioni=sh_d, n_versioni=N_VERSIONI)
        m, iv = ex["misure"], ex["in_vigore"]
        dentro = [z for z in sh if abs(z * np.sqrt(len(x) / 252)) <= 3]
        dentro = dentro if len(dentro) >= 2 else sh
        sh_spy = ex["confronto_spy"]["misure"]["sharpe"]
        out[v] = dict(prob_sharpe=E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh_spy + C.soglia_sharpe(dentro, N_VERSIONI)),
                      prob_sharpe_senza_sconto=ex["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza=ed["esame"]["sconto"]["probabilita"],
                      sharpe=m["sharpe"], sharpe_spy=sh_spy, t_robusto=iv["t_robusto"], t_differenza=ed["in_vigore"]["t_robusto"],
                      esame_passa=ex["esame"]["passa_esame_e_confronto"], motivi="; ".join(ex["esame"]["motivi"]), anni=ex["per_anno_composto"])
    return out


def caso(O):
    """200 giri: stesse madri e durate in date a caso dello stesso anno senza l'offerta (condizione 6)."""
    cal = M.calendario()
    base = [M.posizione(o, "V0") for o in O]
    finestre = [(p["o"]["madre"], p["o"]["modulo"], p["x"]) for p in base]
    scelte = {}
    for per in (1, 2):
        _, fatte = M.simula([p for p in base if p["o"]["periodo"] == per], per)
        for p in fatte:
            o = p["o"]
            n = cal.get_loc(p["x"]) - cal.get_loc(p["e"])
            cand = []
            for d in cal[(cal.year == p["e"].year) & (cal >= M.INIZIO[per])]:
                i = cal.get_loc(d)
                if i + n >= len(cal) or cal[i + n] > M.FINE[per]:
                    continue
                u = cal[i + n]
                if any(m == o["madre"] and d <= b and u >= a for m, a, b in finestre):
                    continue
                if np.isnan(o["raw"].loc[d]) or np.isnan(o["tot"].loc[d]) or np.isnan(o["tot"].loc[u]):
                    continue
                cand.append((d, u))
            scelte[o["nome"]] = (per, o, cand)
    rng = np.random.default_rng(SEME)
    righe = []
    for g in range(1, GIRI + 1):
        pos = {1: [], 2: []}
        for nome, (per, o, cand) in scelte.items():
            d, u = cand[rng.integers(len(cand))]
            pos[per].append(dict(o=o, tipo="caso", e=d, x=u, fin=u, ok=True))
        for per in (1, 2):
            r, _ = M.simula(sorted(pos[per], key=lambda p: p["e"]), per)
            righe.append(dict(giro=g, periodo=per, annuo=annuo(r), discesa=discesa(r)))
    return pd.DataFrame(righe), {n: len(c) for n, (_, _, c) in scelte.items()}


def corri():
    RIS.mkdir(exist_ok=True)
    try:
        O = M.offerte()
        corse = {v: corsa(O, p["entrata"], p["quota"]) for v, p in VERSIONI.items()}
        serie = {v: pd.concat([k[1][0], k[2][0]]) for v, k in corse.items()}
        S = {v: sintesi(k) for v, k in corse.items()}
        PR = probabilita(serie)
        v0 = S["V0"]
        cas, n_cand = caso(O)
        q95 = cas.groupby("periodo").annuo.quantile(0.95)
        # condizione 5: senza le 2 migliori di ogni periodo; accanto, senza le 2 migliori in tutto
        pa = {per: sorted(corse["V0"][per][2], key=lambda x: -x["oltre_spy"]) for per in (1, 2)}
        via = [x["nome"] for per in (1, 2) for x in pa[per][:2]]
        via_tot = [x["nome"] for x in sorted(pa[1] + pa[2], key=lambda x: -x["oltre_spy"])[:2]]
        s5 = sintesi(corsa(O, senza=via))
        s5t = sintesi(corsa(O, senza=via_tot))
        s3, s10 = sintesi(corsa(O, attesa=3)), sintesi(corsa(O, attesa=10))
        cond = {
            "1_rende_piu": v0["c1"], "2_discesa": v0["c2"],
            "3_offerte": bool(v0["t_offerte"] >= 2.5 and v0["sopra_spy"] >= 2 / 3 * v0["operazioni"]),
            "4_probabilita": bool(min(PR["V0"]["prob_sharpe"], PR["V0"]["prob_differenza"]) >= 0.80),
            "5_senza_2": s5["c1"], "6_non_la_societa": bool(v0["annuo_1"] > q95[1] and v0["annuo_2"] > q95[2]),
            "7_consegna": bool(s3["c1"] and s3["c2"] and s10["c1"] and s10["c2"])}
        esito = "passa" if all(cond.values()) else "non passa"
    except Exception:
        for v, p in VERSIONI.items():
            registra(v, p, {}, "FALLITA", traceback.format_exc(limit=4).replace("\n", " | ")[:600])
        raise
    for v, p in VERSIONI.items():
        registra(v, p, {**S[v], **{k: x for k, x in PR[v].items() if k not in ("anni", "motivi")}},
                 esito if v == "V0" else "solo riportata", ("condizioni " + "".join(str(int(x)) for x in cond.values())) if v == "V0" else "")
    info = {"senza_2_per_periodo": (s5, {"senza": via}), "senza_2_in_tutto": (s5t, {"senza": via_tot}), "consegna_3": (s3, {"attesa": 3}),
            "consegna_10": (s10, {"attesa": 10})}
    for nome, kw in (("senza_100", dict(spesa=0.0)), ("conto_30000", dict(iniziale=30_000.0)), ("senza_classe_B", dict(senza=("MCD",)))):
        info[nome] = (sintesi(corsa(O, **kw)), {k: (list(x) if isinstance(x, tuple) else x) for k, x in kw.items()})
    cbs = [dict(o, finale=5.7466) if o["nome"] == "CBS17" else o for o in O]
    info["CBS_con_5.7466_come_143"] = (sintesi(corsa(cbs)), {"finale_CBS": 5.7466})
    for nome, (s, par) in info.items():
        registra(f"V0_{nome}", par, dict(s), "solo informazione", "non è una versione")
    registra("V0_date_a_caso", {"giri": GIRI, "seme": SEME}, dict(q95_1=q95[1], q95_2=q95[2], mediana_1=cas[cas.periodo == 1].annuo.median(),
             mediana_2=cas[cas.periodo == 2].annuo.median()), "controllo", "condizione 6")
    # offerte: dettaglio
    righe = []
    for o in O:
        p = M.posizione(o, "V0")
        fin = p["fin"]
        d = dict(nome=o["nome"], periodo=o["periodo"], madre=o["madre"], ricevuta=o["ric"], primo_modulo=str(o["modulo"].date()), scadenza=str(fin.date()),
                 entrata=str(p["e"].date()), uscita=str(p["x"].date()), presa=p["ok"], premio_all_entrata=round(p["premio"], 4),
                 sconto_scritto=o["sconto"], rapporto_finale=o["finale"], tetto=o["tetto"][-1][1],
                 tetto_toccato=abs(o["finale"] - o["tetto"][-1][1]) < 1e-6,
                 premio_rimasto=round(o["finale"] * M.valore_ric(o, fin) / p["prezzo_madre"] - 1, 4))
        fatta = [x for x in pa[o["periodo"]] if x["nome"] == o["nome"]]
        d.update({k: (round(x, 4) if isinstance(x, float) else x) for k, x in fatta[0].items() if k in ("azioni", "quota_del_conto", "resa", "spy", "oltre_spy", "guadagno_netto", "impegnato", "dividendi", "sedute")} if fatta else {})
        righe.append(d)
    pd.DataFrame(righe).to_csv(RIS / "offerte_V0.csv", index=False)
    for v, k in corse.items():
        pd.DataFrame([x for per in (1, 2) for x in k[per][2]]).to_csv(RIS / f"operazioni_{v}.csv", index=False, float_format="%.6f")
    spy = pd.concat([spy_r(1), spy_r(2)])
    ser = pd.DataFrame(serie | {"SPY": spy, "contanti": contanti_giornalieri(spy.index)})
    vault.controlla_serie(ser)
    ser.to_csv(RIS / "serie.csv.gz", float_format="%.10f")
    cas.to_csv(RIS / "date_a_caso.csv", index=False)
    per_periodo = {}
    for per in (1, 2):
        s, c = spy_r(per), contanti_giornalieri(spy_r(per).index)
        per_periodo[per] = E.esame(corse["V0"][per][0], s, contanti=c, sharpe_versioni=[E.sharpe(corse[v][per][0] - c) for v in VERSIONI], n_versioni=N_VERSIONI)
    anni = ser[["V0", "V1", "V2", "V3", "SPY"]].groupby(ser.index.year).apply(lambda x: (1 + x).prod() - 1)
    anni.to_csv(RIS / "anni.csv", float_format="%.5f")
    json.dump(dict(condizioni=cond, esito=esito, versioni=S, probabilita=PR, accanto={n: s for n, (s, _) in info.items()}, senza_2=via, senza_2_in_tutto=via_tot,
                   q95={int(k): float(x) for k, x in q95.items()}, date_possibili=n_cand,
                   centile_V0={per: float((cas[cas.periodo == per].annuo < v0[f"annuo_{per}"]).mean()) for per in (1, 2)}, esame_per_periodo=per_periodo),
              open(RIS / "misure.json", "w"), indent=1, default=float)
    print(esito, cond)
    for v, s in S.items():
        print(v, f"n={s['operazioni']} P1 {s['annuo_1']:.2%}/{s['spy_1']:.2%} d {s['discesa_1']:.1%}/{s['discesa_spy_1']:.1%} | P2 {s['annuo_2']:.2%}/{s['spy_2']:.2%} d {s['discesa_2']:.1%}/{s['discesa_spy_2']:.1%} | media {s['oltre_spy_medio']:.2%} t {s['t_offerte']:.2f} sopra {s['sopra_spy']} | p {PR[v]['prob_sharpe']:.3f} {PR[v]['prob_differenza']:.3f}")
    print("caso q95", {int(k): round(float(x), 4) for k, x in q95.items()}, "senza2", via, round(s5["annuo_1"], 4), round(s5["annuo_2"], 4))
    print("3sed", s3["c1"], s3["c2"], "10sed", s10["c1"], s10["c2"])


if __name__ == "__main__":
    {"corri": corri}[sys.argv[1]]()
