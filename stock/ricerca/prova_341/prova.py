"""Prova 341. Uso: python3 -m stock.ricerca.prova_341.prova casi   (regole 1-5 sulle barre al minuto)
                  python3 -m stock.ricerca.prova_341.prova conto  (dopo le aste: versioni, esame, rimescolamento). Lettura delle regole: AMBIGUITA.md."""
import json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, misure, prob_non_fortuna
from stock.ricerca.rettifiche import correggi

D = Path(__file__).resolve().parents[1] / "dati"; P = D / "p341"; QUI = Path(__file__).parent; SEME = 341
BASE, QUOTA, POSTI = 10000.0, 0.25, 4
UN = pd.Timedelta("1min")


# ------------------------------------------------------------------ i casi
def giornaliere(cols):
    b = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"], filters=[("col", "in", sorted(cols))])
    return b[b.data <= vault.FINE_SVILUPPO].sort_values(["col", "data"])


def corretta(b):
    """Tavola sedute x serie della chiusura corretta, con le rettifiche degli scorpori (per simbolo: le serie con lo stesso simbolo a strati)."""
    C, O = (b.pivot(index="data", columns="col", values=k).astype("float64") for k in ("c_a", "o_a"))
    nome = b.groupby("col").simbolo.first(); strato = nome.groupby(nome).cumcount(); fuori = []
    for k in sorted(strato.unique()):
        cols = strato.index[strato == k]; m = {c: nome[c] for c in cols}
        c = correggi(C[cols].rename(columns=m), O[cols].rename(columns=m))[0]; c.columns = cols; fuori.append(c)
    return pd.concat(fuori, axis=1)


def casi():
    x = pd.read_parquet(P / "candidati.parquet"); b = giornaliere(set(x.col)); A = corretta(b)
    b["o_r"] = b.o_a * b.c_r / b.c_a
    giorno = {(r.col, r.data): (r.o_r, r.c_r, r.dollari) for r in b.itertuples()}
    cr = b.pivot(index="data", columns="col", values="c_r"); sedute = A.index
    R = []; scarti = {"senza barre": 0, "non tornano": 0, "prima del primo minuto": 0, "senza minuto di entrata": 0, "senza SPY": 0}
    for g, gruppo in x.groupby("giorno"):
        m = pd.read_parquet(P / "barre" / f"{g:%Y-%m-%d}.parquet")
        T = {s: (d.t.to_numpy(), d.o.to_numpy(), d.l.to_numpy(), d.c.to_numpy(), float((d.v * d.vw).sum())) for s, d in m.sort_values("t").groupby("sim")}
        for r in gruppo.itertuples():
            tipo = r.tipo
            if "SPY" not in T: scarti["senza SPY"] += 1; continue
            if r.simbolo not in T or (r.col, g) not in giorno: scarti["senza barre"] += 1; continue
            t, o, l, c, dol = T[r.simbolo]; o_r, c_r, d_r = giorno[(r.col, g)]
            if not (abs(o[0] / o_r - 1) <= 0.02 and abs(c[-1] / c_r - 1) <= 0.02 and 0.5 <= dol / d_r <= 1.6): scarti["non tornano"] += 1; continue
            ora = np.datetime64(r.ora); m1 = np.timedelta64(1, "m"); apre = np.datetime64(g + pd.Timedelta("9h30min"))

            def ultimo(serie, quando):
                k = np.searchsorted(serie[0], quando - m1, side="right") - 1
                return k
            S = T["SPY"]; k0, k15 = ultimo(T[r.simbolo], ora), ultimo(T[r.simbolo], ora + 15 * m1)
            s0, s15 = ultimo(S, ora), ultimo(S, ora + 15 * m1)
            if k0 < 0 or s0 < 0: scarti["prima del primo minuto"] += 1; continue
            ke = int(np.searchsorted(t, ora + 15 * m1, side="left"))
            if ke >= len(t): scarti["senza minuto di entrata"] += 1; continue
            p0, p15 = c[k0], c[k15]; q0, q15 = S[3][s0], S[3][s15]
            reaz = (p15 / p0 - 1) - (q15 / q0 - 1)
            rif = t[k0] - 59 * m1
            if rif <= apre: a, sa = o[0], S[1][0]
            else:
                ka, ks = ultimo(T[r.simbolo], rif), ultimo(S, rif)
                a, sa = (c[ka] if ka >= 0 else o[0]), (S[3][ks] if ks >= 0 else S[1][0])
            prima = (p0 / a - 1) - (q0 / sa - 1)
            # regola 201: minimo di oggi fino all'entrata e chiusura di ieri (e di ieri l'altro), riportate ai prezzi di oggi
            i = sedute.get_loc(g); ieri = A[r.col].iloc[max(0, i - 2):i].to_numpy(); oggi_a = A[r.col].iloc[i]
            chius_ieri = c_r * ieri[-1] / oggi_a if len(ieri) and oggi_a > 0 else np.nan
            minimo = min(l[:ke].min() if ke else o[ke], o[ke])
            sr201 = bool(minimo <= 0.9 * chius_ieri) or bool(len(ieri) == 2 and ieri[1] / ieri[0] - 1 <= -0.10)
            R.append((tipo, r.cik, r.acc, r.ora, g, r.col, r.simbolo, r.posto, reaz, prima, pd.Timestamp(t[ke]), float(o[ke]), float(c[-1]), sr201))
    d = pd.DataFrame(R, columns=["tipo", "cik", "acc", "ora", "giorno", "col", "simbolo", "posto", "reazione", "gia_mosso", "entra", "prezzo", "ultimo", "r201"])
    n = {k: int((d.tipo == k).sum()) for k in ("caso", "caso_a_sorte")}
    forte = d[d.reazione.abs() >= 0.03]; buoni = forte[forte.gia_mosso.abs() < 0.01]
    e = buoni.sort_values(["ora", "acc"]).drop_duplicates(["tipo", "cik", "giorno"]).sort_values(["entra", "ora"]).reset_index(drop=True)
    e.to_parquet(P / "eventi.parquet", index=False)
    (P / "tmp" / "simboli_aste.txt").write_text("\n".join(sorted(set(e.simbolo))))
    conta = dict(scarti=scarti, candidati=x.tipo.value_counts().to_dict(), letti=n, reazione_forte=forte.tipo.value_counts().to_dict(), non_gia_mossi=buoni.tipo.value_counts().to_dict(),
                 casi=e.tipo.value_counts().to_dict(), per_anno=e[e.tipo == "caso"].giorno.dt.year.value_counts().sort_index().to_dict(), in_su=float((e[e.tipo == "caso"].reazione > 0).mean()), simboli=int(e.simbolo.nunique()))
    (QUI / "conteggi.json").write_text(json.dumps(conta, indent=1, default=int)); print(json.dumps(conta, default=int))


# ------------------------------------------------------------------ il conto
def prepara():
    e = pd.read_parquet(P / "eventi.parquet"); b = giornaliere(set(e.col)); A = corretta(b)
    cr = b.pivot(index="data", columns="col", values="c_r").astype("float64"); sedute = A.index
    aste = pd.concat([pd.read_parquet(f) for f in (P / "aste").glob("*.parquet")]).drop_duplicates(["sim", "g"]).set_index(["sim", "g"]).ch.to_dict()
    facili = pd.read_csv(D / "alpaca_titoli_2026-12-24.csv", keep_default_na=False); facili = set(facili.symbol[facili.easy_to_borrow.astype(str) == "True"])
    U, N, F, senza = [], [], [], 0
    for r in e.itertuples():
        i = sedute.get_loc(r.giorno); u = aste.get((r.simbolo, r.giorno))
        if u is None or abs(u / r.ultimo - 1) > 0.1: u, senza = r.ultimo, senza + 1
        dopo, g1 = u, None
        if i + 1 < len(sedute) and cr[r.col].iloc[i + 1] > 0:
            g1 = sedute[i + 1]; u1 = aste.get((r.simbolo, g1)); c1 = cr[r.col].iloc[i + 1]
            if u1 is None or abs(u1 / c1 - 1) > 0.1: u1 = c1
            dopo = u1 * (A[r.col].iloc[i + 1] / A[r.col].iloc[i]) * (cr[r.col].iloc[i] / c1)
        U.append(u); N.append(dopo); F.append(g1 is not None)
    e["uscita"], e["uscita_dopo"], e["ha_dopo"], e["facile"] = U, N, F, e.simbolo.isin(facili)
    print("uscite senza asta (si usa l'ultimo minuto):", senza, "su", len(e))
    return e, sedute


def tasse_vendita(q, prezzo):
    return q * prezzo * 20.60 / 1e6 + min(8.30, q * 0.000166)


def conto(e, sedute, c, versi=None, solo_su=False, dopo=False, prestito=0.03, scarto=None, solo_facili=False):
    """Una riga per seduta: rendimento del conto. versi = +1/-1 per ogni caso (di serie: il verso della reazione)."""
    v = np.sign(e.reazione.to_numpy()) if versi is None else versi
    per_giorno = {}
    for k, g in enumerate(e.giorno): per_giorno.setdefault(g, []).append(k)
    col = {n: e[n].to_numpy() for n in ("prezzo", "posto", "r201", "uscita", "uscita_dopo", "ha_dopo", "facile")}
    E, aperte, rend, st = BASE, [], [], dict(operazioni=0, corte=0, saltate_posti=0, saltate_201=0, saltate_quota=0, spese=0.0, prestito=0.0, venduto_sul_voluto=[], forzate=0, esposizione_max=0.0)
    gp = sedute[0]
    for g in sedute:
        giorni = max(1, (g - gp).days); gp = g
        lunghi = sum(p["q"] * p["segno_a"] for p in aperte if p["verso"] > 0)
        nuovo = E + c.get(g, 0.0) * max(0.0, E - lunghi)
        if lunghi > E: costo = 0.0675 * giorni / 360 * (lunghi - E); nuovo -= costo; st["spese"] += costo
        restano = []
        for p in aperte:                                       # V3: escono all'asta di oggi le posizioni di ieri
            q, vs, u = p["q"], p["verso"], p["fine"]
            spese = 0.0043 * q + (tasse_vendita(q, u) if vs > 0 else 0.0)
            pr = prestito * q * p["segno_a"] * giorni / 360 if vs < 0 else 0.0
            nuovo += vs * q * (u - p["segno_a"]) - spese - pr; st["spese"] += spese + pr; st["prestito"] += pr
        occupati, voce = len(aperte), 0
        for k in per_giorno.get(g, []):
            vs = v[k]
            if solo_su and vs < 0: continue
            if occupati >= POSTI: st["saltate_posti"] += 1; continue
            if vs < 0 and (col["r201"][k] or (solo_facili and not col["facile"][k])): st["saltate_201"] += 1; continue
            p0 = col["prezzo"][k]; sp = scarto if scarto is not None else (0.0002 if col["posto"][k] <= 100 else 0.0005)
            q = QUOTA * E / p0
            if vs < 0:
                voluto = q; q = np.floor(q); st["venduto_sul_voluto"].append(q / voluto)
                if q < 1: st["saltate_quota"] += 1; continue
            occupati += 1; st["operazioni"] += 1; st["corte"] += vs < 0
            pieno = p0 * (1 + vs * sp); u = col["uscita"][k]
            spese = q * p0 * sp + (tasse_vendita(q, pieno) if vs < 0 else 0.0); pnl = vs * q * (u - p0) - (tasse_vendita(q, pieno) if vs < 0 else 0.0) - q * p0 * sp
            if dopo and col["ha_dopo"][k]:
                restano.append(dict(q=q, verso=vs, segno_a=u, fine=col["uscita_dopo"][k]))
            else:
                x = 0.0043 * q + (tasse_vendita(q, u) if vs > 0 else 0.0); spese += x; pnl -= x
            if vs < 0 and not (dopo and col["ha_dopo"][k]):
                pr = prestito * q * u / 360; pnl -= pr; spese += pr; st["prestito"] += pr
            nuovo += pnl; st["spese"] += spese
        if restano:                                            # margine di notte: sotto il minimo si chiude alla chiusura del giorno
            richiesto = sum(max(5 * p["q"] if p["segno_a"] >= 5 else 2.5 * p["q"], (0.3 if p["segno_a"] >= 5 else 1.0) * p["q"] * p["segno_a"]) if p["verso"] < 0 else 0.25 * p["q"] * p["segno_a"] for p in restano)
            st["esposizione_max"] = max(st["esposizione_max"], sum(p["q"] * p["segno_a"] for p in restano) / nuovo)
            if nuovo < richiesto:
                for p in restano: p["fine"] = p["segno_a"]
                st["forzate"] += 1
        nuovo = max(nuovo, 0.0); rend.append(nuovo / E - 1 if E > 0 else 0.0); E = nuovo; aperte = restano
    st["venduto_sul_voluto"] = float(np.mean(st["venduto_sul_voluto"])) if st["venduto_sul_voluto"] else None
    st["finale"] = E
    return pd.Series(rend, index=sedute), st


def criterio(x, spy):
    a, b = misure(x), misure(spy)
    return bool(a["annuo_composto"] > b["annuo_composto"] and a["discesa_max"] >= b["discesa_max"])


def riassunto(x, st, spy, c):
    m, s, z = misure(x), misure(spy), misure(x - c)
    return dict(operazioni=st["operazioni"], corte=int(st["corte"]), annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"], sharpe_oltre_contanti=z["sharpe"],
                spese=st["spese"], prestito=st["prestito"], finale=st["finale"], spy_annuo=s["annuo_composto"], spy_discesa=s["discesa_max"], spy_sharpe=s["sharpe"], criterio=criterio(x, spy))


def registra(nome, cosa):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    chiavi = ["operazioni", "corte", "annuo", "discesa", "sharpe", "spese", "finale", "spy_annuo", "spy_discesa", "criterio"]
    with open(f, "a") as h:
        if nuovo: h.write("ora_universale,versione,seme," + ",".join(chiavi) + ",nota\n")
        h.write(",".join([time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), nome, str(SEME)] + [str(cosa.get(k, "")) for k in chiavi] + [cosa.get("nota", "")]) + "\n")


def corri():
    e, sedute = prepara(); eventi, sorte = (e[e.tipo == k].reset_index(drop=True) for k in ("caso", "caso_a_sorte"))
    c = contanti_giornalieri(sedute)
    y = pd.read_csv(D / "SPY.csv", index_col=0, parse_dates=True); spy = vault.taglia(y)["Adj Close"].pct_change().reindex(sedute)
    assert spy.notna().all()
    V = {"V1": {}, "V2": {"solo_su": True}, "V3": {"dopo": True}}; X, ST, out = {}, {}, {"versioni": {}}
    for n, kw in V.items():
        try:
            X[n], ST[n] = conto(eventi, sedute, c, **kw); vault.controlla_serie(X[n], prova=341)
        except Exception as err:
            registra(n, {"nota": "interrotta: " + type(err).__name__}); raise
        out["versioni"][n] = dict(riassunto(X[n], ST[n], spy, c), **{k: ST[n][k] for k in ("saltate_posti", "saltate_201", "saltate_quota", "venduto_sul_voluto", "forzate", "esposizione_max")})
        registra(n, out["versioni"][n])
    sh = [misure(X[n] - c)["sharpe"] for n in V]; diff = {n: X[n] - spy for n in V}; shd = [misure(diff[n])["sharpe"] for n in V]
    for n in V:
        r = esame(X[n], confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3); r2 = esame(diff[n], sharpe_versioni=shd, n_versioni=3); G = giudizio(r)
        iv = r["in_vigore"]; ne = min(iv["giorni_efficaci"], len(sedute)); m = r["misure"]
        anni_c = {int(a): float((1 + X[n][X[n].index.year == a]).prod() - (1 + c[c.index.year == a]).prod()) for a in sorted(set(sedute.year))}
        out["versioni"][n].update(
            prob_sharpe_sopra_spy=r["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza=r2["esame"]["sconto"]["probabilita"],
            t=iv["t_robusto"], prob=r["esame"]["sconto"]["probabilita"], giorni_efficaci=iv["giorni_efficaci"], giorni=len(sedute),
            t_tetto=m["sharpe"] * np.sqrt(ne / 252), prob_sharpe_sopra_spy_tetto=prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=r["confronto_spy"]["misure"]["sharpe"]),
            esame=G["scritta"], anni_in_perdita=G["anni_in_perdita"], anni_in_perdita_composto=[a for a, val in anni_c.items() if not val > 0],
            per_anno={int(a): [float((1 + X[n][X[n].index.year == a]).prod() - 1), float((1 + spy[spy.index.year == a]).prod() - 1), r["per_anno"][a], anni_c[a], int((eventi.giorno.dt.year == a).sum())] for a in sorted(set(sedute.year))})
    accanto = {"prestito zero": {"prestito": 0.0}, "prestito 15%": {"prestito": 0.15}, "senza i non facili": {"solo_facili": True}, "entrata 0,10%": {"scarto": 0.001}, "senza spese": {"scarto": 0.0, "prestito": 0.0}}
    out["accanto"] = {}
    for nome, kw in accanto.items():
        if nome == "senza spese": continue
        for n, base in V.items():
            x, st = conto(eventi, sedute, c, **base, **kw); q = riassunto(x, st, spy, c); q["esame_passa"] = giudizio(esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3))["passa"]
            out["accanto"][f"{n} {nome}"] = q; registra(f"{n} accanto", dict(q, nota=nome + " (solo informazione)"))
    # mossa media dopo l'entrata, nel verso della reazione, lorda
    mossa = np.sign(eventi.reazione) * (eventi.uscita / eventi.prezzo - 1); su = eventi.reazione > 0
    out["mossa"] = {"tutti": float(mossa.mean()), "in_su": float(mossa[su].mean()), "in_giu": float(mossa[~su].mean()), "mediana": float(mossa.median()), "in_guadagno": float((mossa > 0).mean()),
                    "dopo": float((np.sign(eventi.reazione) * (eventi.uscita_dopo / eventi.prezzo - 1)).mean()), "per_anno": {int(a): float(s.mean()) for a, s in mossa.groupby(eventi.giorno.dt.year)}}
    # segnale rimescolato
    rng = np.random.default_rng(SEME); base = np.sign(eventi.reazione.to_numpy()); G = []
    for _ in range(100):
        x, st = conto(eventi, sedute, c, versi=rng.permutation(base)); m = misure(x); G.append((criterio(x, spy), m["annuo_composto"], m["discesa_max"]))
    G = pd.DataFrame(G, columns=["passa", "annuo", "discesa"])
    out["rimescolato"] = dict(passa=int(G.passa.sum()), annuo_mediano=float(G.annuo.median()), annuo_massimo=float(G.annuo.max()), discesa_mediana=float(G.discesa.median()), quanti_sotto_V1=int((G.annuo < out["versioni"]["V1"]["annuo"]).sum()))
    x, st = conto(sorte, sedute, c); out["giorno_a_caso"] = dict(riassunto(x, st, spy, c), casi=len(sorte), mossa=float((np.sign(sorte.reazione) * (sorte.uscita / sorte.prezzo - 1)).mean()))
    registra("giorno a caso", dict(out["giorno_a_caso"], nota="solo informazione"))
    X = pd.DataFrame(X).assign(spy=spy, contanti=c); X.to_csv(QUI / "serie.csv.gz")
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    for n in V:
        q = out["versioni"][n]
        print(n, f"op {q['operazioni']} annuo {q['annuo']:.4f} disc {q['discesa']:.4f} sh {q['sharpe']:.2f} spese {q['spese']:.0f} P {q['prob_sharpe_sopra_spy']:.3f}/{q['prob_differenza']:.3f} t {q['t']:.2f} prob {q['prob']:.3f} anni- {q['anni_in_perdita']} comp {q['anni_in_perdita_composto']}")
    s = out["versioni"]["V1"]; print("SPY", round(s["spy_annuo"], 4), round(s["spy_discesa"], 4), "| rimescolato", out["rimescolato"], "| a caso", round(out["giorno_a_caso"]["annuo"], 4), "| mossa", round(out["mossa"]["tutti"], 5))


if __name__ == "__main__":
    casi() if sys.argv[1] == "casi" else corri()
