"""Prova 17: prima della riunione della Fed (regole: REGOLE.md, verifica: VERIFICA.md). Seme: nessuno (calcolo deterministico).
Lanciare dalla radice del repo: python3 -m stock.ricerca.prova_017.prova"""
import json, datetime, subprocess, math
from pathlib import Path
import numpy as np
import pandas as pd
from stock.ricerca.dati_comuni import barre_alpaca
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001.esame import esame, misure, GIORNI

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
LATO, FIN_ANNUO = 0.0002, 0.05


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception:
        return "?"


def minuti(s, a, b):
    d = barre_alpaca(s, "1Min", (a - pd.Timedelta(days=6)).strftime("%Y-%m-%d"), (b + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
    return d


def barra(g, giorno, ora, dopo=True, tol=5):
    """prima barra a partire da ora (dopo=True) o ultima barra fino a ora (dopo=False), entro tol minuti; None se manca."""
    t = pd.Timestamp(f"{giorno.date()} {ora}", tz="America/New_York")
    if dopo:
        x = g[(g.index >= t) & (g.index <= t + pd.Timedelta(minutes=tol))]
        return x.iloc[0] if len(x) else None
    x = g[(g.index <= t) & (g.index >= t - pd.Timedelta(minutes=tol))]
    return x.iloc[-1] if len(x) else None


def ultima_del_giorno(g, giorno):
    x = g[(g.index.normalize().tz_localize(None) == giorno) & (g.index.time >= datetime.time(9, 30)) & (g.index.time <= datetime.time(16, 0))]
    return x.iloc[-1] if len(x) else None


def finestre(simbolo, eventi, giorni_borsa, variante):
    """una riga per riunione: rendimento lordo della finestra (Open entrata -> Close uscita)."""
    righe, problemi = [], []
    for D in eventi:
        i = giorni_borsa.get_indexer([D])[0]
        if i <= 0:
            problemi.append((str(D.date()), "giorno non in borsa o primo giorno")); continue
        P = giorni_borsa[i - 1]
        m = minuti(simbolo, P, D)
        m = m[~m.index.duplicated()]
        if variante == 2:
            e = barra(m, P, "15:59", dopo=False, tol=0) if False else None
            x = m[(m.index.normalize().tz_localize(None) == P) & (m.index.time == datetime.time(15, 59))]
            e = x.iloc[0] if len(x) else ultima_del_giorno(m, P)
        else:
            e = barra(m, P, "14:00", dopo=True)
        u = barra(m, D, "13:59", dopo=False)
        if e is None or u is None:
            problemi.append((str(D.date()), "barra mancante")); continue
        vol = None
        gD = m[(m.index.normalize().tz_localize(None) == D) & (m.index.time >= datetime.time(9, 30)) & (m.index.time < datetime.time(16, 0))]
        b14 = gD[gD.index.time == datetime.time(14, 0)]
        mediana = float(gD["Volume"][gD["Volume"] > 0].median()) if len(gD) else float("nan")
        vol = float(b14["Volume"].iloc[0]) if len(b14) else float("nan")
        ent = e.name if hasattr(e, "name") else None
        righe.append({"annuncio": D, "entrata_ora": ent, "uscita_ora": u.name, "prezzo_entrata": float(e["Open"]), "prezzo_uscita": float(u["Close"]),
                      "lordo": float(u["Close"] / e["Open"] - 1), "giorni_calendario": (D - P).days + (0 if variante == 1 else 0),
                      "volume_14": vol, "mediana_barre": mediana, "volume_ok": bool(vol >= 2 * mediana) if vol == vol and mediana == mediana else False})
    return pd.DataFrame(righe).set_index("annuncio"), problemi


def netto(f, peso, leva):
    cost = LATO * 2 * peso
    fin = FIN_ANNUO * (peso - 1) * f["giorni_calendario"] / 365 if leva else 0
    return peso * f["lordo"] - cost - fin


def main():
    ev = pd.read_csv(QUI / "riunioni_fed_2016_2024.csv", parse_dates=["giorno_annuncio"])
    ev = ev[ev["tipo"] == "programmata"]
    eventi = pd.DatetimeIndex(ev["giorno_annuncio"])
    spyd = barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    qqqd = barre_alpaca("QQQ", "1Day", "2016-01-01", "2024-12-31")
    spyd.index = spyd.index.tz_localize(None).normalize(); qqqd.index = qqqd.index.tz_localize(None).normalize()
    controlla_serie(spyd, prova=17)
    gb = spyd.index
    ritorno_spy = spyd["Close"].pct_change().iloc[1:]
    pd.DataFrame({"annuncio": eventi, "tipo": "programmata"}).assign(fonte="federalreserve.gov, stock/ricerca/prova_017/FONTE_RIUNIONI_FED.md").to_csv(QUI / "date_fomc.csv", index=False)
    schema = [(1, "SPY", "prima della Fed 1: entrata 14:00 giorno prima, uscita 13:59"),
              (2, "SPY", "prima della Fed 2: entrata 15:59 giorno prima, uscita 13:59"),
              (3, "QQQ", "prima della Fed 3: come 1 su QQQ")]
    out, righe = {}, []
    sha = commit()
    for v, simbolo, nome in schema:
        ora = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        try:
            f, problemi = finestre(simbolo, eventi, gb, 2 if v == 2 else 1)
            f.to_csv(RIS / f"finestre_v{v}.csv")
            fallite_vol = [str(d.date()) for d in f.index[~f["volume_ok"]]]
            for peso, leva, tag in ((2, True, "peso2_con_leva"), (1, False, "peso1_senza_leva")):
                net = netto(f, peso, leva)
                lordo = peso * f["lordo"]
                giorni = ritorno_spy.index
                serie = pd.Series(0.0, index=giorni); serie.loc[net.index.intersection(giorni)] = net.reindex(net.index.intersection(giorni))
                controlla_serie(serie, prova=17)
                serie.to_csv(RIS / f"serie_v{v}_{tag}.csv")
                ref = ritorno_spy if simbolo == "SPY" else qqqd["Close"].pct_change().iloc[1:]
                ref = ref.reindex(giorni).fillna(0.0)
                r = esame(serie, ref)
                # t sulle riunioni (una osservazione ciascuna, scarto con correzione per varianze diverse HC1)
                x = net.to_numpy(float); n = len(x)
                se = math.sqrt(((x - x.mean()) ** 2).sum() / (n - 1) ** 2 * n / (n - 1)) if n > 2 else float("nan")
                t_ev = float(x.mean() / (x.std(ddof=1) / math.sqrt(n)))
                t_hc = float(x.mean() / (math.sqrt(((x - x.mean()) ** 2).sum()) / n))
                anni = {int(a): float(s.mean() * GIORNI) for a, s in serie.groupby(serie.index.year)}
                nega = [a for a, vv in sorted(anni.items()) if not vv > 0]
                anno_ev = {int(a): float(s.mean()) for a, s in net.groupby(net.index.year)}
                lord_spy = float(f["lordo"].mean())
                fuori = ref[~ref.index.isin(net.index)]
                motivi = list(r["esame"]["motivi"])
                if t_ev < 3: motivi.append(f"t sulle riunioni {t_ev:.2f} sotto 3")
                if t_hc < 3 and t_ev >= 3: motivi.append(f"t robusto sulle riunioni {t_hc:.2f} sotto 3")
                passa = not motivi and r["confronto_spy"]["sharpe_piu_alto"]
                res = {"riunioni": n, "problemi": problemi, "volume_non_ok": fallite_vol,
                       "media_per_riunione": float(x.mean()), "quota_positive": float((x > 0).mean()),
                       "t_riunioni": t_ev, "t_riunioni_robusto_HC": t_hc,
                       "lordo_medio_per_riunione_peso1": lord_spy, "annuo_composto": r["misure"]["annuo_composto"],
                       "peggiori5": [(str(d.date()), round(float(vv), 4)) for d, vv in net.nsmallest(5).items()],
                       "media_per_riunione_per_anno": anno_ev, "anni_non_positivi": nega,
                       "dal_2020": {"riunioni": int((net.index.year >= 2020).sum()), "media": float(net[net.index.year >= 2020].mean()),
                                    "t": float(net[net.index.year >= 2020].mean() / (net[net.index.year >= 2020].std(ddof=1) / math.sqrt((net.index.year >= 2020).sum())))},
                       "spy_tenuto_media_giorno_fuori_finestra": float(fuori.mean()),
                       "spy_tenuto_media_giorno_di_finestra": float(f["lordo"].mean()),
                       "esame": r, "motivi": motivi, "passa": bool(passa)}
                out[f"v{v} {tag}"] = res
                righe.append({"ora_utc": ora, "prova": 17, "variante": f"v{v} {nome} | {tag}", "parametri": json.dumps({"simbolo": simbolo, "peso": peso, "lato": LATO, "fin": FIN_ANNUO if leva else 0}),
                              "scala_di_tempo": "finestra 24 ore, barre al minuto", "commit": sha, "seme": "nessuno", "riunioni": n,
                              "sharpe": round(r["misure"]["sharpe"], 3), "annuo_composto": round(r["misure"]["annuo_composto"], 4),
                              "t_riunioni": round(t_ev, 2), "probabilita": round(r["in_vigore"]["probabilita"], 3),
                              "esito": "passa" if passa else "; ".join(motivi), "note": f"problemi {len(problemi)}; volume non ok {len(fallite_vol)}"})
        except Exception as e:
            righe.append({"ora_utc": ora, "prova": 17, "variante": f"v{v} {nome}", "commit": sha, "esito": "ERRORE " + repr(e)[:200], "note": "fallita"})
            print("ERRORE", v, repr(e))
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    for k, r in out.items():
        print(k, "n", r["riunioni"], "media %.4f%%" % (r["media_per_riunione"] * 100), "pos %.2f" % r["quota_positive"], "t %.2f" % r["t_riunioni"],
              "sharpe %.2f" % r["esame"]["misure"]["sharpe"], "prob %.2f" % r["esame"]["in_vigore"]["probabilita"], "anni_neg", r["anni_non_positivi"],
              "|", "PASSA" if r["passa"] else "no")


if __name__ == "__main__":
    main()
