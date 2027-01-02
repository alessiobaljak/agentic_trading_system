"""Domande 2, 3, 5, 8: la versione B sugli scambi veri (HistData tutti gli anni, Dukascopy 2016 - novembre 2022), con l'ordine che arriva da 0 a 60 secondi dopo l'ora.
Ogni ordine è eseguito al prezzo in vigore quando arriva.  python3 -m forex.revisioni.repro.p001_scambi CARTELLA_HISTDATA [CARTELLA_DUKASCOPY] (con la seconda, solo Dukascopy)"""
import sys
from forex.revisioni.repro.p001_base import *
from forex.revisioni.repro.p001_conti import giornata
S = scadenze(); ORE = ("08:00", "09:55", "11:00"); RIT = (0., .25, .5, 1., 2., 5., 10., 30., 60.); F = fxcm(); ALTRI = [g for g in pd.date_range("2016-01-01", "2024-12-31") if banca_aperta(g) and g not in S]


def grezza(t):                                                                  # da Greenwich all'ora scritta da HistData
    u = t.tz_localize("UTC"); return u.tz_convert("America/New_York").tz_localize(None) if t.year <= 2018 else u.tz_convert("Europe/London").tz_localize(None) - pd.Timedelta(hours=5)


@lru_cache(3)
def mese_h(a, m):
    f = Path(sys.argv[1]) / f"{a}{m:02d}.parquet"
    if not f.exists(): return None
    d = pd.read_parquet(f); return d.grezza.to_numpy("datetime64[ms]").astype("int64"), d.bid.to_numpy(float), d.ask.to_numpy(float)


@lru_cache(1)
def tutto_d():
    d = pd.concat([pd.read_parquet(f, columns=["timestamp", "bidPrice", "askPrice"]) for f in sorted(Path(sys.argv[2]).glob("20*.parquet"))]).sort_values("timestamp"); return d.timestamp.to_numpy("int64"), d.bidPrice.to_numpy(float), d.askPrice.to_numpy(float)


def finestra(fonte, t, sposta=0):
    """Secondi dall'ora, vendita, acquisto: da 5 minuti prima a 11 dopo."""
    if fonte == "duka": x, g = tutto_d(), t + sposta * MIN
    else: g = grezza(t) + sposta * MIN; x = mese_h(g.year, g.month)
    if x is None: return None
    z = int(g.value // 10**6); i, j = np.searchsorted(x[0], [z - 300_000, z + 660_000])
    return ((x[0][i:j] - z) / 1000, x[1][i:j], x[2][i:j]) if j > i else None


def raccogli(fonte, giorni):
    out = []
    for g in giorni:
        r = {"giorno": g}
        for o in ORE:
            w = finestra(fonte, utc(g, o))
            if w is None: continue
            s, b, a = w
            for q in RIT:
                k = np.searchsorted(s, q, side="right") - 1                     # il prezzo in vigore al secondo q
                if k >= 0 and q - s[k] <= 120: r[f"b{o}_{q}"], r[f"a{o}_{q}"] = b[k], a[k]
            k = np.searchsorted(s, 0)
            if k < len(s) and s[k] <= 300: r[f"b{o}_primo"], r[f"a{o}_primo"], r[f"s{o}"] = b[k], a[k], s[k]
        out.append(r)
    return pd.DataFrame(out).set_index("giorno")


def conto(d, suf, **k):
    z = d[[f"a08:00_{suf}", f"b09:55_{suf}", f"a11:00_{suf}"]].dropna(); u = pd.DataFrame([giornata(None, None, *p, g.is_month_end, **k) for g, p in zip(z.index, z.to_numpy())], index=z.index, columns=["uno", "due"]); u["conto"] = (1 + 5 * u.uno) * (1 + 5 * u.due) - 1; return u


def anni(c):                                                                    # esame solo sugli anni coperti
    x = serie(c); x = x[(x.index >= T(c.index[0].year, 1, 1)) & (x.index <= (c.index[-1] if c.index[-1] < T("2024-12-01") else T("2024-12-31")))]; return breve(voto(x))


if __name__ == "__main__":
    nomi = [("hist", "HistData")] if len(sys.argv) < 3 else [("duka", "Dukascopy")]
    for fonte, nome in nomi:
        oro = []
        for g in S:
            for o in ORE:
                f = F.BidClose.reindex([utc(g, o) + n * MIN for n in range(-4, 8)]).to_numpy()
                if not np.isfinite(f).any(): continue
                for sp in (-60, 0, 60):
                    w = finestra(fonte, utc(g, o), sp)
                    if w is None or sp and fonte == "duka": continue
                    h = [w[1][np.searchsorted(w[0], (n + 1) * 60) - 1] if np.searchsorted(w[0], (n + 1) * 60) else np.nan for n in range(-4, 8)]; oro.append((g.year, sp, np.nanmedian(np.abs(np.array(h) / f - 1)) * 1e4))
        oro = pd.DataFrame(oro, columns=["anno", "sposta", "pb"]); print(f"\n== {nome}: distanza mediana (pb) da FXCM, orologio spostato di minuti:"); print(oro.groupby(["sposta", "anno"]).pb.median().unstack().round(2).to_string())
        d = raccogli(fonte, list(S)); ok = d[[f"b{o}_0.0" for o in ORE]].notna().all(axis=1); print("giorni con i tre prezzi:", int(ok.sum()), "su", len(d), "| mancano per anno", (~ok).groupby(d.index.year).sum().to_dict())
        for o in ORE:
            s = (d[f"a{o}_0.0"] / d[f"b{o}_0.0"] - 1) * 1e4; x = ((F.AskOpen / F.BidOpen - 1).reindex([utc(g, o) for g in d.index]) * 1e4).to_numpy(); k = s.notna().to_numpy() & np.isfinite(x)
            print(o, "differenza vera pb: media %.2f mediana %.2f 95° %.2f max %.2f (%s), nulla o rovesciata %d | FXCM negli stessi giorni %.2f" % (s.mean(), s.median(), s.quantile(.95), s.max(), s.idxmax().date(), (s <= 0).sum(), x[k].mean()), "| per anno", s.groupby(s.index.year).mean().round(2).to_dict(), "| primo scambio dopo l'ora, secondi: mediana %.2f 95° %.1f" % (d[f"s{o}"].median(), d[f"s{o}"].quantile(.95)))
        for suf in [str(q) for q in RIT[:1]] + ["primo"] + [str(q) for q in RIT[1:]]:
            u = conto(d, suf, scarto=0.); v = conto(d, suf); print(f"  arrivo {suf:>5} s: giorni {len(u)}, lordo di commissione e senza scarto {u.uno.mean()*1e4:+.2f} {u.due.mean()*1e4:+.2f} pb | senza scarto {anni(u.conto)}"); 
            if suf in ("0.0", "0.5", "1.0", "primo"): print(f"         con lo scarto 0,2 {anni(v.conto)}")
        n = d[ok]; print("  costo del ritardo contro il prezzo delle ore esatte, pb a ordine (positivo = costa):")
        for q in RIT[1:]: print(f"   {q:>5} s:", {k: (round(float(x.mean() * 1e4), 2), "±", round(float(x.std() / len(x) ** .5 * 1e4), 2)) for k, x in (("compra 8:00", n[f"a08:00_{q}"] / n["a08:00_0.0"] - 1), ("vende 9:55", 1 - n[f"b09:55_{q}"] / n["b09:55_0.0"]), ("compra 11:00", n[f"a11:00_{q}"] / n["a11:00_0.0"] - 1))})
        solo = n.copy()                                                          # solo l'ordine delle 9:55 in ritardo
        for q in (1., 5., 10., 30., 60.): z = n[["a08:00_0.0", f"b09:55_{q}", "a11:00_0.0"]].copy(); z.columns = ["a08:00_x", "b09:55_x", "a11:00_x"]; print(f"   solo le 9:55 in ritardo di {q:.0f} s, scarto 0,2:", anni(conto(z, "x").conto))
        m = F.AskOpen.reindex([utc(g, "08:00") for g in n.index]).to_numpy(), F.BidOpen.reindex([utc(g, "09:55") for g in n.index]).to_numpy(), F.AskOpen.reindex([utc(g, "11:00") for g in n.index]).to_numpy(); z = pd.DataFrame({"a08:00_x": m[0], "b09:55_x": m[1], "a11:00_x": m[2]}, index=n.index).dropna(); k = z.index; print("  stessi giorni, FXCM come nella prova, scarto 0,2:", len(k), anni(conto(z, "x").conto)); print(f"  stessi giorni, {nome} all'ora esatta, scarto 0,2:  ", anni(conto(n.loc[k], "0.0").conto))
