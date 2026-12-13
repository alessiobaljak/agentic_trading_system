"""Prova 15: il premio del mese del dividendo (regole: REGOLE.md; scelte: VERIFICA.md). Tre varianti. Uso: python3 -m stock.ricerca.prova_015.prova"""
import csv, datetime, json, subprocess
from pathlib import Path
import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001.esame import esame, misure, GIORNI
from stock.ricerca.prova_005.prova import newey_west_alfa, n10

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
VARIANTI = [("1", "tutti (costo d'entrata sul primo giorno tenuto)"), ("2", "solo pagatori regolari (2 anni) (id.)"),
            ("3", "finestra ritardata di un mese (id.)")]
SEC, PRESTITO = 0.0000206, 0.03
TIPO = lambda top: 0.0002 if top else 0.0005
SEME = 0
PRIMO_STACCO = 2016 * 12            # indice del gennaio 2016: Alpaca non ha stacchi prima


def mi(ts):
    return ts.year * 12 + ts.month - 1


def prepara():
    d = dc.giornalieri_universo(500)
    controlla_serie(d["ora"], prova=15)
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    spy.index = spy.index.tz_localize(None).normalize(); controlla_serie(spy, prova=15)
    cal = spy.index
    d = d[d.ora.isin(cal)]
    C = d.pivot(index="ora", columns="simbolo", values="Close").reindex(cal)
    u = dc.universo_mensile(500)
    div = pd.read_csv(dc.DATI / "p15_dividendi_alpaca.csv.gz", parse_dates=["ex_date"])
    controlla_serie(div["ex_date"], prova=15)
    return C, spy, cal, u, div


def costruisci(variante, C, cal, u, div):
    """pesi: {indice del giorno di decisione: (pesi, primi100)}; la finestra è il mese F (varianti 1, 2) o F con etichetta di F-1 (variante 3)."""
    primo = {s: C[s].first_valid_index() for s in C.columns}
    stacchi = {s: set(mi(t) for t in g["ex_date"]) for s, g in div.groupby("symbol")}
    membri = {m: list(g.simbolo) for m, g in u.groupby("mese")}      # ordine = scambi decrescenti: i primi 100 sono i più scambiati
    ultimo = pd.Series(cal, index=cal).groupby([cal.year, cal.month]).max()
    ultimo = {mi(pd.Timestamp(a, m, 1)): t for (a, m), t in ultimo.items()}
    ci = {t: i for i, t in enumerate(cal)}
    pesi, st = {}, {"mesi": 0, "mesi_vuoti": 0, "mesi_senza_dati_stacchi": 0, "lunghi": [], "corti": []}
    for F in range(mi(pd.Timestamp("2017-01-01")), mi(pd.Timestamp("2024-12-01")) + 1):
        etich = F - 1 if variante == "3" else F
        indietro = 24 if variante == "2" else 12
        if etich - indietro < PRIMO_STACCO:
            st["mesi_senza_dati_stacchi"] += 1; continue
        t_dec = ultimo[F - 1]
        mese_f = pd.Timestamp(F // 12, F % 12 + 1, 1)
        if mese_f not in membri:
            continue
        lim = t_dec - pd.DateOffset(months=25 if variante == "2" else 13)
        lun, cor = [], []
        for s in membri[mese_f]:
            pf = primo.get(s)
            if pf is None or pd.isna(pf) or pd.isna(C[s].iloc[ci[t_dec]]):
                continue
            if not (pf <= cal[0] or pf <= lim):
                continue
            sd = stacchi.get(s, set())
            e1 = (etich - 12) in sd
            if variante == "2":
                e2 = (etich - 24) in sd
                if e1 and e2: lun.append(s)
                elif not e1 and not e2: cor.append(s)
            else:
                (lun if e1 else cor).append(s)
        st["mesi"] += 1
        if not lun or not cor:
            st["mesi_vuoti"] += 1; pesi[ci[t_dec]] = ({}, {}); continue
        st["lunghi"].append(len(lun)); st["corti"].append(len(cor))
        w = {s: 0.5 / len(lun) for s in lun}; w.update({s: -0.5 / len(cor) for s in cor})
        pesi[ci[t_dec]] = (w, {s: (i < 100) for i, s in enumerate(membri[mese_f])})
    return pesi, st


def simula(pesi, C, cal, costi_attivi=True):
    n = len(cal)
    cols = list(C.columns); ci = {s: j for j, s in enumerate(cols)}
    Cv = C.to_numpy(float)
    ultima = np.array([np.flatnonzero(~np.isnan(Cv[:, j])).max() if (~np.isnan(Cv[:, j])).any() else -1 for j in range(len(cols))])
    prev = np.vstack([np.full((1, Cv.shape[1]), np.nan), pd.DataFrame(Cv).ffill().to_numpy()[:-1]])
    with np.errstate(all="ignore"):
        R = np.where(~np.isnan(Cv) & ~np.isnan(prev), Cv / prev - 1, 0.0)
    gg = np.concatenate([[1.0], np.diff(cal.values).astype("timedelta64[D]").astype(float)])
    ret = np.zeros(n); costo = np.zeros(n); lordo = np.zeros(n)
    dec = sorted(pesi)
    corrente, L = {}, 1.0
    for k, t0 in enumerate(dec):
        w_new, top = pesi[t0]
        x_old = {s: v / L for s, v in corrente.items()}
        c = venduto = 0.0
        for s in set(x_old) | set(w_new):
            d = w_new.get(s, 0.0) - x_old.get(s, 0.0)
            c += abs(d) * TIPO(top.get(s, False)); venduto += max(-d, 0.0)
        c = (c + venduto * SEC) if costi_attivi else 0.0
        costo[t0] += c; ret[t0] -= c
        L, corrente = 1.0, dict(w_new)
        fine = dec[k + 1] if k + 1 < len(dec) else n - 1
        for t in range(t0 + 1, fine + 1):
            pnl = corti = 0.0
            for s in corrente:
                j = ci[s]; v = corrente[s]
                r = R[t, j] if t <= ultima[j] else 0.0
                pnl += v * r; corrente[s] = v * (1 + r)
                if v < 0: corti -= v
            borrow = corti * PRESTITO * gg[t] / 365.0 if costi_attivi else 0.0
            lordo[t] += pnl / L; ret[t] += (pnl - borrow) / L; costo[t] += borrow / L
            L += pnl - borrow
    p = dec[0]
    # il costo d'entrata (chiusura del giorno p) si sposta sul primo giorno tenuto (p+1): senza, il 2016 sarebbe un anno di un giorno col solo costo
    for a in (ret, costo):
        a[p + 1] += a[p]
    p += 1
    ser = lambda a: pd.Series(a[p:], index=cal[p:])
    return ser(ret), ser(lordo), ser(costo)


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        return "?"


def main():
    C, spy, cal, u, div = prepara()
    spy_r = spy["Close"].pct_change().dropna()
    tutto = {}
    nuovo = not (QUI / "varianti.csv").exists()
    f = open(QUI / "varianti.csv", "a", newline="", encoding="utf-8"); w = csv.writer(f)
    if nuovo:
        w.writerow(["ora_utc", "prova", "variante", "descrizione", "commit", "seme", "mesi_tenuti", "giorni", "sharpe", "annuo", "t_robusto",
                    "probabilita", "beta", "esito"])
    ora = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    for nome, desc in VARIANTI:
        try:
            pesi, stw = costruisci(nome, C, cal, u, div)
            x, lordo, costi = simula(pesi, C, cal)
            xs, _, _ = simula(pesi, C, cal, costi_attivi=False)
            controlla_serie(x, prova=15)
            conf = spy_r.reindex(x.index).fillna(0.0)
            es = esame(x, conf)
            alfa, beta, ta, tb = newey_west_alfa(x.to_numpy(float), conf.to_numpy(float))
            iv = es["in_vigore"]; m = es["misure"]
            p10 = n10(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"])
            an = es["per_anno"]
            mot = list(es["esame"]["motivi"])
            if not -0.3 <= beta <= 0.3: mot.append(f"beta {beta:.2f} fuori da -0,3..+0,3")
            if not es["confronto_spy"]["sharpe_piu_alto"]: mot.append("Sharpe non sopra lo SPY")
            if es["confronto_spy"]["probabilita_di_battere_lo_spy"] < 0.80: mot.append("probabilita' di battere lo SPY sotto 0,80")
            st = {"mesi_decisi": stw["mesi"], "mesi_vuoti": stw["mesi_vuoti"], "mesi_senza_dati_stacchi": stw["mesi_senza_dati_stacchi"],
                  "lunghi_mediana": float(np.median(stw["lunghi"])) if stw["lunghi"] else 0,
                  "corti_mediana": float(np.median(stw["corti"])) if stw["corti"] else 0,
                  "lunghi_min": min(stw["lunghi"], default=0), "corti_min": min(stw["corti"], default=0)}
            es.update({"beta": beta, "alfa_annuo": alfa * GIORNI, "t_alfa": ta, "t_beta": tb, "probabilita_10_famiglie": p10,
                       "peggiori_5_anni": sorted(an.items(), key=lambda kv: kv[1])[:5], "ultimi_5_anni": misure(x[x.index.year >= 2020]),
                       "senza_costi": misure(xs), "costo_medio_giornaliero": float(costi.mean()), "costo_annuo": float(costi.mean() * GIORNI),
                       "lordo_annuo": float(lordo.mean() * GIORNI), "stat": st, "motivi": mot, "passa": not mot, "inizio": str(x.index[0].date())})
            x.to_csv(RIS / f"rendimenti_variante_{nome}.csv", header=["netto"])
            tutto[nome] = es
            w.writerow([ora(), 15, nome, desc, commit(), SEME, stw["mesi"] - stw["mesi_vuoti"], m["giorni"], round(m["sharpe"], 3),
                        round(m["annuo_somma"], 4), round(iv["t_robusto"], 2), round(iv["probabilita"], 3), round(beta, 3),
                        "; ".join(mot) if mot else "passa"])
        except Exception as ex:
            import traceback; traceback.print_exc()
            w.writerow([ora(), 15, nome, desc, commit(), SEME, "", "", "", "", "", "", "", f"ERRORE {type(ex).__name__}: {ex}"])
            tutto[nome] = {"errore": str(ex)}
        f.flush()
    f.close()
    (RIS / "esami.json").write_text(json.dumps(tutto, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
    for nome, es in tutto.items():
        if "errore" in es:
            print(nome, "ERRORE", es["errore"]); continue
        m, iv = es["misure"], es["in_vigore"]
        print(f"V{nome} mesi {es['stat']['mesi_decisi']} gg {m['giorni']} annuo {m['annuo_somma']:.3f} sh {m['sharpe']:.2f} dsc {m['discesa_max']:.3f} "
              f"t {iv['t_robusto']:.2f} p {iv['probabilita']:.2f} beta {es['beta']:.2f} vsSPY {es['confronto_spy']['probabilita_di_battere_lo_spy']:.2f} passa {es['passa']}")


if __name__ == "__main__":
    main()
