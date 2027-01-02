"""Domande 3, 4, 5: la versione B rifatta da zero con i prezzi di FXCM (vendita e acquisto) e con quelli di HistData, anno per anno, contro i numeri della prova.
python3 -m forex.revisioni.repro.p001_conti"""
from forex.revisioni.repro.p001_base import *
COMM, LEVA = 0.35e-4, 5                                                         # 35 dollari per milione a ogni ordine


def giornata(ba, bd, a8, b955, a11, fine, scarto=0.2e-4, per3=3.0, comm=COMM):
    """Yen guadagnati per dollaro in ogni tratto, riportati in dollari al cambio dell'uscita. a8, a11 = prezzi di acquisto; b955 = prezzo di vendita."""
    m = per3 if fine else 1.0; s, s9 = scarto, scarto * m
    uno = (b955 * (1 - s9) - a8 * (1 + s)) / b955 - comm * (1 + a8 / b955)
    due = (b955 * (1 - s9) - a11 * (1 + s)) / a11 - comm * (1 + b955 / a11)
    return uno, due


def tabella():                                                                  # la tabella delle differenze riletta: mai sotto la mediana degli anni, senza commissione
    d = pd.read_csv(R / "differenze.csv"); d = d[d.coppia == "USDJPY"]; p = d.pivot_table(index=["giorno", "ora"], columns=["anno", "mese"], values="media"); med = p.median(axis=1)
    def f(t):
        ny = t.tz_localize("UTC").tz_convert("America/New_York"); a, k = ny.year, (ny.dayofweek, ny.hour); c = (2020, 3 if ny.month in (3, 4) else 8) if a == 2020 else next(q for q in p.columns if q[0] == max(a, 2016))
        return max(p.loc[k, c], med[k]) if p.loc[k, c] == p.loc[k, c] else med[k]
    return f


def calcola(giorni, fonte, ripiego=True, **k):
    """fonte 'fxcm': prezzi veri dove ci sono; ripiego su HistData con la tabella. fonte 'hist': sempre HistData con la tabella."""
    F, H, tab = fxcm(), hist(k.pop("riempiti", False)), tabella(); Fi, Hi = F.index, H.index; fb, fa, ho = F.BidOpen.to_numpy(), F.AskOpen.to_numpy(), H.o.to_numpy(); out = []
    for g in giorni:
        t = [utc(g, o) for o in ("08:00", "09:55", "11:00")]; i = [primo(Fi, t[0], 5), primo(Fi, t[1], 5), primo(Fi, t[2], 5)] if fonte == "fxcm" else [-1] * 3; da = "fxcm"
        if min(i) >= 0: p = fa[i[0]], fb[i[1]], fa[i[2]]; rit = max((Fi[j] - q) / MIN for j, q in zip(i, t))
        else:
            if fonte == "fxcm" and not ripiego: continue
            j = [primo(Hi, t[0], 5), primo(Hi, t[1], 5), primo(Hi, t[2])]; da = "hist"
            if min(j) < 0: continue
            m = 3.0 if g.is_month_end else 1.0; p = ho[j[0]] * (1 + m * tab(Hi[j[0]])), ho[j[1]], ho[j[2]] * (1 + m * tab(Hi[j[2]])); rit = max((Hi[z] - q) / MIN for z, q in zip(j, t))
        uno, due = giornata(None, None, *p, g.is_month_end, **k); out.append((g, da, rit, uno, due))
    d = pd.DataFrame(out, columns=["giorno", "fonte", "ritardo", "uno", "due"]).set_index("giorno"); d["conto"] = (1 + LEVA * d.uno) * (1 + LEVA * d.due) - 1; return d


if __name__ == "__main__":
    o = pd.read_csv(R / "prova_001/operazioni_B.csv", parse_dates=["giorno"]); loro = sorted(set(o.giorno)); tutte = list(scadenze())
    print("loro, HistData con la tabella (Dukascopy 0,7, scarto 0,2): 8,45 l'anno, t 2,80, perdita 2018"); print("loro, FXCM scarto 0,2: 8,80 l'anno, discesa -7,6, t 2,98, p 0,998 | 2016:+7.6 2017:+15.7 2018:-3.0 2019:+8.0 2020:+16.0 2021:+5.6 2022:+11.7 2023:+7.9 2024:+10.8")
    for nome, gg, f, kw in (("HistData, stesse 624 giornate", loro, "hist", {}), ("FXCM, stesse 624, scarto 0,2", loro, "fxcm", {}), ("FXCM, stesse 624, scarto 0,1", loro, "fxcm", dict(scarto=.1e-4)), ("FXCM, stesse 624, scarto 0", loro, "fxcm", dict(scarto=0.)),
                            ("FXCM, tutte le 645 con prezzo, scarto 0,2", tutte, "fxcm", {}), ("FXCM, tutte, scarto 0,1", tutte, "fxcm", dict(scarto=.1e-4)), ("FXCM, tutte, scarto 0,4", tutte, "fxcm", dict(scarto=.4e-4)), ("FXCM, tutte, scarto 1,0", tutte, "fxcm", dict(scarto=1e-4)),
                            ("solo FXCM, senza ripiego", tutte, "fxcm", dict(ripiego=False)), ("HistData con il 2023 riempito, tutte", tutte, "hist", dict(riempiti=True)), ("FXCM, tutte, nessuna maggiorazione a fine mese", tutte, "fxcm", dict(per3=1.))):
        d = calcola(gg, f, **kw); r = voto(serie(d.conto)); print(f"{nome}: giorni {len(d)} (di ripiego {int((d.fonte == 'hist').sum()) if f == 'fxcm' else '-'}, in ritardo {int((d.ritardo > 0).sum())}) primo tratto {d.uno.mean()*1e4:+.2f} pb, secondo {d.due.mean()*1e4:+.2f} pb | {breve(r)}")
        if nome == "FXCM, tutte le 645 con prezzo, scarto 0,2":
            print("   di ripiego:", [str(g.date()) for g in d.index[d.fonte == "hist"]], "| mancano del tutto:", [str(g.date()) for g in tutte if g not in d.index], "| in ritardo:", {str(g.date()): int(x) for g, x in d.ritardo[d.ritardo > 0].items()})
            n = d[~d.index.isin(loro)]; print("   i giorni aggiunti:", len(n), pd.Series(n.index.year).value_counts().to_dict(), "media del conto %", round(n.conto.mean() * 100, 3), "somma %", round(n.conto.sum() * 100, 2))
