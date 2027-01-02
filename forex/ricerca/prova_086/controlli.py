"""I controlli della sezione 11, prima di guardare qualunque rendimento: stampa solo conteggi, differenze e gli ordini rifatti a mano.
  python3 -m forex.ricerca.prova_086.controlli taglio|orologio|mano|conteggi"""
import sys, time
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_086 import motore as m
from forex.ricerca.prova_086.prezzi import D, griglia

G = griglia()


def scrivi(testo):
    print(testo, flush=True)
    with open(D + "controlli.log", "a") as f: f.write(time.strftime("%H:%M UTC ", time.gmtime()) + testo + "\n")


def base():
    r = m.carica(); s = m.prepara(r); _, st = m.versione(s, r, "A"); m.versione(s, r, "C"); return r, s, st


def taglio():
    r, s, st = base()
    for giorno in ("2017-03-15", "2020-06-01", "2023-09-04"):
        d = pd.Timestamp(giorno); i = G.get_loc(d); r2 = m.sposta_dati(r, d); s2 = m.prepara(r2); _, st2 = m.versione(s2, r2, "A")
        _, stc = m.versione(s2, r2, "C")
        _, stc1 = m.versione(s, r, "C")
        j = st["giorni"].get_loc(d)
        scrivi(f"taglio {giorno}: posizioni dei temi diverse {np.abs(s['X'][:i+1]-s2['X'][:i+1]).max():.1e}, voti diversi {np.nanmax(np.abs(s['V'][:i+1]-s2['V'][:i+1])):.1e}, "
               f"scelte diverse {int((s['A'][:i+1] != s2['A'][:i+1]).sum())}, posizioni del conto A {np.abs(st['u'][:j+1]-st2['u'][:j+1]).max():.1e}; "
               f"C: canali {np.abs(s['XC'][:i+1]-s2['XC'][:i+1]).max():.1e}, scelte {int((s['AC'][:i+1] != s2['AC'][:i+1]).sum())}, conto {np.abs(stc1['u'][:j+1]-stc['u'][:j+1]).max():.1e}")


def orologio():
    r = m.carica(); s = m.prepara(r); cal = (G >= "2016-01-01")
    for mi, nome in ((1, "petrolio"), (10, "rendimenti_2a"), (11, "soldi_fondi")):
        s2 = m.prepara(r, anticipa=nome)
        t = np.arange(mi * 6, mi * 6 + 6)
        diversi = (np.nan_to_num(np.abs(s["V"][cal][:, t] - s2["V"][cal][:, t])) > 1e-6).mean()
        altri = np.delete(np.arange(72), t)
        scrivi(f"orologio {nome} avanti di un giorno: voti dei suoi 6 temi cambiati nel {100*diversi:.0f}% dei giorni (altri temi: differenza massima {np.nanmax(np.abs(s['V'][:, altri]-s2['V'][:, altri])):.1e}); "
               f"giorni-tema con scelta diversa {int((s['A'][cal] != s2['A'][cal]).sum())}")


def conteggi():
    r = m.carica(); s = m.prepara(r); cal = G >= "2016-01-01"
    viv = s["vivo"][cal][:, m.G28].reshape(cal.sum(), 28, 12, 6).any(axis=3).sum(axis=1).mean(axis=0)
    scrivi("canali vivi medi su 28 per motore: " + ", ".join(f"{n} {v:.1f}" for n, v in zip(m.MOTORI, viv)))
    scrivi(f"giorni dal 2016: {int(cal.sum())}; primo giorno con un voto {G[np.isfinite(s['V']).any(axis=1)][0].date()}; temi accesi medi {s['A'][cal].sum(axis=1).mean():.1f}, minimi {s['A'][cal].sum(axis=1).min()}")
    # riunioni delle banche centrali vicine all'ora degli ordini
    b = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
    fusi = {"BCE": "Europe/Berlin", "Fed": "America/New_York", "BoE": "Europe/London", "BoJ": "Asia/Tokyo", "RBA": "Australia/Sydney", "SNB": "Europe/Zurich", "Riksbank": "Europe/Stockholm", "Norges": "Europe/Oslo"}
    scrivi("banche nel file: " + " ".join(sorted(b.banca.unique())))
    col = list(b.columns[:3]); vicine = 0
    for _, x in b.iterrows():
        fuso = next((v for k, v in fusi.items() if k.lower()[:3] in str(x[col[0]]).lower()), None)
        if fuso is None: scrivi("fuso ignoto per " + str(x[col[0]])); break
        t = pd.Timestamp(f"{x[col[1]]} {x[col[2]]}").tz_localize(fuso).tz_convert("Europe/London")
        vicine += int(t.hour == 8 and t.minute <= 15)
    scrivi(f"riunioni fra le 8:00 e le 8:15 di Londra: {vicine}")


# --- tre ordini rifatti a mano, con un programma separato, un giorno e un canale alla volta
def serie_motore(r, nome, coppia):
    g = r["grezzi"]
    def gr(x): return x.reindex(G.union(x.index)).ffill().reindex(G)
    if nome in m.GLOBALI: x = gr(g["y" + m.GLOBALI[nome]]); x = x if nome == "tasso_usa_10" else np.log(x)
    elif nome == "crisi_euro": x = np.log(gr(g["fEWI"]["nav"])) - np.log(gr(g["fEWG"]["nav"]))
    else:
        a, b = coppia[:3], coppia[3:]
        if nome == "borse_di_casa": x = np.log(gr(g["y" + m.BORSE[a]])) - np.log(gr(g["y" + m.BORSE[b]]))
        elif nome == "rendimenti_2a":
            if "NZD" in (a, b): return None
            x = gr(g["r" + a]) - gr(g["r" + b])
        else:
            def fl(v):
                tot = pd.Series(0.0, G)
                for t in m.FONDI.get(v, "").split():
                    f, q = gr(g["f" + t]["nav"].dropna()), gr(g["f" + t]["quote"].dropna())
                    tot += ((q - q.shift(1)) * f / (q.shift(1) * f.shift(1))).fillna(0)
                return tot.cumsum()
            x = fl(a) - fl(b)
    v = x.to_numpy(); d = np.diff(v, prepend=np.nan); out = np.full(len(v), np.nan); somma = 0.0
    for i in range(len(v)):
        if np.isnan(v[i]): continue
        passo = 0.0 if np.isnan(d[i]) else d[i]
        prima = d[max(0, i - 250):i]; prima = prima[~np.isnan(prima)]
        if len(prima) >= 60: passo = float(np.clip(passo, -5 * prima.std(ddof=1), 5 * prima.std(ddof=1)))
        somma += passo; out[i] = somma
    return out


def z_mano(r, i, coppia, tema, cache):
    nome, lettura, h = tema
    if (nome, coppia) not in cache:
        y = serie_motore(r, nome, coppia); cache[(nome, coppia)] = y
    y = cache[(nome, coppia)]
    if y is None: return None
    p = np.log(r["chiusa"][coppia].reindex(G).ffill().to_numpy()); L = m.RITARDO[nome]; fine = i - L
    dp = p[fine-249:fine+1] - p[fine-254:fine-4]; dm = y[fine-249:fine+1] - y[fine-254:fine-4]
    if np.isnan(dp).any() or np.isnan(dm).any() or dm.std() < 1e-12: return None
    cor = np.corrcoef(dp, dm)[0, 1]
    if abs(cor) < 0.2: return None
    b = cor * dp.std(ddof=1) / dm.std(ddof=1)
    X = np.array([y[k - L] - y[k - L - h] for k in range(i - 249, i + 1)]); R = np.array([p[k - 1] - p[k - 1 - h] for k in range(i - 249, i + 1)])
    D_ = X if lettura == "segui" else b * X - R
    z = (np.sign(cor) * X[-1] if lettura == "segui" else D_[-1]) / D_.std(ddof=1)
    return float(np.clip(z, -2, 2) / 2)


def mano():
    r = m.carica(); s = m.prepara(r); _, st = m.versione(s, r, "A")
    ordini = st["ordini"]; rng = np.random.default_rng(86)
    scelti = [ordini[i] for i in sorted(rng.choice(len(ordini), 3, replace=False))]
    tassi = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/tassi.csv", index_col=0, parse_dates=True)
    P = np.log(r["chiusa"].reindex(G).ffill())
    for k, i_coppia, dw, cur, nuovo, cd, cs in scelti:
        g = st["giorni"][k]; i = G.get_loc(g); coppia = m.USD7[i_coppia]; accesi = [m.TEMI[t] for t in np.flatnonzero(s["A"][i])]
        # rendimenti di ieri e covarianza delle sette valute
        Rv = np.column_stack([(P[c].diff() * sg).to_numpy()[i-60:i] for c, sg in zip(m.USD7, m.SEGNO7)]); C = np.cov(Rv, rowvar=False) * 260
        cache, media = {}, np.zeros(7)
        for tema in accesi:
            e = np.zeros(7); n = 0
            for c in m.GRUPPO:
                z = z_mano(r, i, c, tema, cache)
                vol = P[c].diff().to_numpy()[i-60:i].std(ddof=1)
                if z is None or not vol > 0: continue
                n += 1
                for v, sg in ((c[:3], 1), (c[3:], -1)):
                    if v != "USD": e[m.CCY.index(v)] += sg * z / vol
            if n < 3: continue
            e /= n
            if e @ C @ e > 1e-18: media += e * 0.10 / np.sqrt(e @ C @ e) / len(accesi)
        T = media * 0.14 * len(accesi) / 18 / np.sqrt(media @ C @ media); T *= min(1, 5 / np.abs(T).sum())
        tp = T[i_coppia] * m.SEGNO7[i_coppia]
        # prezzo, quote tenute, costo e interessi dai file
        minuti = pd.read_parquet(D + "minuti7.parquet")[coppia].dropna()
        ora = pd.Timestamp(g.date().isoformat() + " 08:05", tz="Europe/London").tz_convert("UTC").tz_localize(None)
        primo = minuti[ora:ora + pd.Timedelta(minutes=5)]
        diff = float(spese.differenza(coppia, [primo.index[0]])[0])
        a, b = coppia[:3], coppia[3:]; giorno_tassi = tassi[tassi.index < g].iloc[-1]
        lato = np.sign(st["u"][k][i_coppia]); notti = 3 if g.dayofweek == (3 if coppia == "USDCAD" else 2) else 1
        interesse = (lato * (giorno_tassi[a] - giorno_tassi[b]) / 100 - 0.0075) / 360 * notti
        scrivi(f"mano {g.date()} {coppia}: temi accesi {len(accesi)}; voluta a mano {tp:+.5f}; attuale {cur:+.5f}; ordine a mano {0.25*(tp-cur):+.5f} contro {dw:+.5f} del programma "
               f"(leva voluta {np.abs(T).sum():.2f}); minuto {primo.index[0].strftime('%H:%M')} UTC; differenza {diff*1e4:.2f} punti base, costo a mano {diff*max(dw,0):.2e}+{spese.scarto(coppia)*abs(dw):.2e} contro {cd:.2e}+{cs:.2e}; "
               f"notte a mano {interesse:+.3e} per unità contro {spese.notte(coppia, [g], int(lato))[0]:+.3e}")


if __name__ == "__main__":
    for passo in sys.argv[1:]: globals()[passo]()
