"""Prova 066, controlli prima del calcolo intero. Uso:
  controlli.py caso N          N prezzi finti a caso senza spese né interessi (versioni A e B)
  controlli.py doppio          il motore contro una seconda scrittura in Python semplice su EURUSD e USDJPY, 2015 - giugno 2016
  controlli.py mano            tre pezzi a caso rifatti dai dati grezzi, e una notte di interessi"""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from numba import njit
from forex.ricerca import dati, spese
import corri as C
import dati066 as D
import motore as M


def un_conto(d, versioni, coppie, operare, cal, fine, rL, mg, notti):
    cfg, per_coppia = C.configurazione(versioni, coppie)
    st = M.stato(len(versioni), len(coppie), len(coppie), ncur=len(D.VALUTE))
    usc = C.nuove_uscite(len(versioni), len(coppie), len(coppie), len(cal))
    ultimo = np.zeros(len(d["tm"]), np.bool_)
    ultimo[-1] = True
    log = C.corri_blocco(st, usc, d, fine, rL, mg, notti, cfg, per_coppia, operare, ultimo)
    return st, usc, log


@njit
def cammino(seme, n, passi, sigma):
    np.random.seed(seme)
    o, h, l, c = np.empty(n), np.empty(n), np.empty(n), np.empty(n)
    x = 1.0
    s = sigma / math.sqrt(passi)
    for i in range(n):
        o[i] = x
        a = b = x
        for _ in range(passi):
            x *= 1 + s * np.random.standard_normal()
            a = max(a, x)
            b = min(b, x)
        h[i], l[i], c[i] = a, b, x
    return o, h, l, c


def caso(quanti):
    n = 1_000_000
    coppie = ["EURUSD"]
    versioni = [("A", coppie, (1, 1, 1, 1), True, True, 0.0, True, False), ("B", coppie, (1, 1, 1, 1), False, False, 0.0, False, False)]
    cal = pd.bdate_range("2000-01-01", periods=n // 1440 + 1)
    righe = []
    for k in range(quanti):
        o, h, l, c = cammino(1000 + k, n, 20, 0.0004)
        d = dict(o=o[:, None], h=h[:, None], l=l[:, None], c=c[:, None], s=np.zeros((n, 1)), uq=np.ones((n, 1)),
                 comprabile=np.ones(n, np.bool_), tm=np.arange(n))
        fine = np.full(n, -1)
        fine[-1] = 0
        z = np.zeros((len(cal), 1))
        st, _, log = un_conto(d, versioni, coppie, np.ones(n, np.bool_), cal, fine, z, z, z)
        chiusi = log[log[:, 1] < n - 1]
        righe.append((st["tot"][0, 0, M.REAL] / 1e4, st["tot"][1, 0, M.REAL] / 1e4, chiusi[:, 6].sum(), len(log)))
    x = np.array(righe)
    pd.DataFrame(x, columns=["A", "B", "A_solo_chiusi", "pezzi_A"]).to_csv(D.TMP / "caso.csv", index=False)
    for i, nome in enumerate(["A valutato", "B valutato", "A solo operazioni chiuse prima della fine"]):
        m, e = x[:, i].mean(), x[:, i].std(ddof=1) / math.sqrt(len(x))
        print(f"{nome}: media {m:+.5f} del conto, errore {e:.5f}, media/errore {m / e:+.2f}")
    print(f"serie {len(x)}, pezzi A in media {x[:, 3].mean():.0f}")


def semplice(coppia, d, p, primo_ordine):
    """La regola A riscritta senza riguardare il motore: un pezzo = dizionario. d = blocco di dati066, p = colonna."""
    o, h, l, c, s = (d[k][:, p].tolist() for k in ("o", "h", "l", "c", "s"))
    uq = d["uq"][:, p].tolist()
    comp = d["comprabile"].tolist()
    oper = primo_ordine.tolist()
    op, ind, chiusi = {}, {}, []
    avviato = False
    for i in range(len(c)):
        if c[i] != c[i]:
            continue
        if not avviato:
            avviato = True
            for soglia in (0.0025, 0.005, 0.01, 0.015):
                for chi in ("compra", "vende"):
                    op[soglia, chi] = dict(su=True, est=c[i], rif=c[i], pezzi=[])
                ind[soglia] = dict(su=True, est=c[i], rif=c[i], sorprese=[])
        gambe = ("giu", "su") if c[i] >= o[i] else ("su", "giu")
        for (soglia, chi), a in op.items():
            inventario = sum(x["q"] for x in a["pezzi"])
            d_su = d_giu = soglia
            quota = 1.0
            if inventario >= 15 - 1e-9:
                vicino, lontano, quota = (0.75, 1.5, 0.5) if inventario < 30 - 1e-9 else (0.5, 2.0, 0.25)
                d_su, d_giu = (soglia * lontano, soglia * vicino) if chi == "compra" else (soglia * vicino, soglia * lontano)
            alto = (a["rif"] if a["su"] else a["est"]) * (1 + d_su)
            basso = (a["est"] if a["su"] else a["rif"]) * (1 - d_giu)
            acquisto = oper[i] and comp[i] and l[i] * (1 + s[i]) <= basso * (1 - s[i])
            vendita = oper[i] and h[i] >= alto * (1 + s[i])
            apre, chiude = (acquisto, vendita) if chi == "compra" else (vendita, acquisto)
            prezzo_uscita = alto if chi == "compra" else basso
            if chiude:
                restano = []
                for x in a["pezzi"]:
                    buono = x["P"] * (1 + d_su) <= alto * (1 + 1e-9) if chi == "compra" else x["P"] * (1 - d_giu) >= basso * (1 - 1e-9)
                    if buono:
                        chiusi.append((x["t"], int(d["tm"][i]), 0 if chi == "compra" else 1, x["P"], prezzo_uscita, x["q"]))
                    else:
                        restano.append(x)
                a["pezzi"] = restano
            if apre:
                s_ = ind[soglia]["sorprese"]
                L = 1.0
                if len(s_) >= 50:
                    delta = (sum(s_[-50:]) - 50 * M.H1) / math.sqrt(50 * M.H2)
                    L = 0.5 * math.erfc(delta / math.sqrt(2))
                q = quota * (0.1 if L < 0.1 else 0.5 if L < 0.5 else 1.0)
                prezzo = basso if chi == "compra" else alto
                a["pezzi"].append(dict(t=int(d["tm"][i]), P=prezzo, q=q))
            fatto = set()
            for g in gambe:
                if g == "giu":
                    liv = (a["est"] if a["su"] else a["rif"]) * (1 - d_giu)
                    if l[i] <= liv and g not in fatto:
                        a["est"] = l[i] if a["su"] else min(a["est"], l[i])
                        a["su"], a["rif"] = False, liv
                    elif not a["su"]:
                        a["est"] = min(a["est"], l[i])
                else:
                    liv = (a["rif"] if a["su"] else a["est"]) * (1 + d_su)
                    if h[i] >= liv and g not in fatto:
                        a["est"] = h[i] if not a["su"] else max(a["est"], h[i])
                        a["su"], a["rif"] = True, liv
                    elif a["su"]:
                        a["est"] = max(a["est"], h[i])
                fatto.add(g)
        for soglia, a in ind.items():
            for g in gambe:
                if g == "giu":
                    liv = a["est"] * (1 - soglia) if a["su"] else a["rif"] * (1 - M.OMEGA * soglia)
                    if l[i] <= liv:
                        a["sorprese"].append(M.S_CAMBIO if a["su"] else M.S_OLTRE)
                        a["est"] = l[i] if a["su"] else min(a["est"], l[i])
                        a["su"], a["rif"] = False, liv
                    elif not a["su"]:
                        a["est"] = min(a["est"], l[i])
                else:
                    liv = a["rif"] * (1 + M.OMEGA * soglia) if a["su"] else a["est"] * (1 + soglia)
                    if h[i] >= liv:
                        a["sorprese"].append(M.S_OLTRE if a["su"] else M.S_CAMBIO)
                        a["est"] = h[i] if not a["su"] else max(a["est"], h[i])
                        a["su"], a["rif"] = True, liv
                    elif a["su"]:
                        a["est"] = max(a["est"], h[i])
    return chiusi


def prova_dati():
    """EURUSD e USDJPY, 2015 di avvio e primo semestre 2016, ognuna col suo conto."""
    coppie = ["EURUSD", "USDJPY"]
    blocchi, cambi = [], {}
    for anno in (2015, 2016):
        blocchi.append(D.carica(coppie, anno, cambi))
    d = {k: np.concatenate([b[k] for b in blocchi]) for k in ("o", "h", "l", "c", "s", "uq", "comprabile", "tm")}
    d["giorno"] = blocchi[0]["giorno"].append(blocchi[1]["giorno"])
    tieni = np.asarray(d["giorno"] <= pd.Timestamp("2016-06-30"))
    d = {k: v[tieni] for k, v in d.items()}
    cal = pd.bdate_range("2016-01-04", "2016-06-30")
    fine, rL, mg, notti = D.giorni_e_tassi(d["giorno"], cal, coppie)
    operare = np.asarray(d["giorno"] >= pd.Timestamp("2016-01-01"))
    versioni = [("A", coppie, (1, 1, 1, 1), True, True, 1.0, True, True)]
    st, usc, log = un_conto(d, versioni, coppie, operare, cal, fine, rL, mg, notti)
    return coppie, d, operare, cal, fine, st, usc, log


def doppio():
    coppie, d, operare, cal, fine, st, usc, log = prova_dati()
    ultimo = int(d["tm"][-1])
    for p, coppia in enumerate(coppie):
        mio = semplice(coppia, d, p, operare)
        x = log[(log[:, 2] == p) & (log[:, 1] < ultimo)]
        a = sorted((int(r[0]), int(r[1]), int(r[3]), round(r[7], 5), round(r[8], 5), round(r[5], 6)) for r in x)
        b = sorted((t, u, z, round(P, 5), round(Q, 5), round(q, 6)) for t, u, z, P, Q, q in mio if u < ultimo)
        print(f"{coppia}: pezzi chiusi motore {len(a)}, seconda scrittura {len(b)}, uguali {len(set(a) & set(b))}, "
              f"identici {a == b}; quote ridotte {sum(1 for r in a if r[5] < 1)}")
    print("salti di leva", int(st["tot"][0, :, M.SALTATI].sum()), "leva massima", round(float(st["levamax"].max()), 2))


def mano():
    coppie, d, operare, cal, fine, st, usc, log = prova_dati()
    rng = np.random.default_rng(66)
    scelti = rng.choice(np.flatnonzero(log[:, 1] < d["tm"][-1]), 3, replace=False)
    righe = []
    for n, r in enumerate(log[scelti], 1):
        tin, tout = (pd.Timestamp(int(x), unit="m") for x in r[:2])
        coppia, lato, soglia = coppie[int(r[2])], int(r[3]), M.SOGLIE[int(r[4])]
        q, gua, Pin, Pout = r[5], r[6], r[7], r[8]
        grezzi = pd.concat([dati.minuti(coppia, [a]) for a in sorted({tin.year, tout.year})])
        testo = []
        for t, P, compra in ((tin, Pin, lato == 0), (tout, Pout, lato == 1)):
            m = grezzi.loc[t]
            s = spese.differenza(coppia, [t])[0]
            s3 = spese.differenza(coppia, [t], [True])[0]
            ny = t.tz_localize("UTC").tz_convert("America/New_York")
            forte = bool(D.ore_fisse(pd.DatetimeIndex([t]))[0]) or any(t in D.riunioni().get(v, []) for v in (coppia[:3], coppia[3:]))
            u = s3 if forte else s
            ok = m["l"] * (1 + u) <= P * (1 - u) if compra else m["h"] >= P * (1 + u)
            margine = (P * (1 - u) / (m["l"] * (1 + u)) - 1) * 1e4 if compra else (m["h"] / (P * (1 + u)) - 1) * 1e4
            fascia = compra and (ny.hour * 60 + ny.minute) >= 16 * 60 + 55 and ny.hour < 18
            testo.append(f"{'acquisto' if compra else 'vendita'} {t:%Y-%m-%d %H:%M} (New York {ny:%H:%M}): differenza {u * 1e4:.2f} punti base"
                         f"{' (per 3)' if forte else ''}, livello superato di altri {margine:.2f} punti base, riempito {bool(ok)}, fascia vietata {fascia}")
        # guadagno e spese: 20 dollari per la quota, al cambio della seconda valuta
        cambio = lambda t: 1.0 if coppia.endswith("USD") else 1 / grezzi.loc[:t, "c"].iloc[-1]
        atteso = 20 * q * (Pout / Pin - 1) * cambio(tout) / cambio(tin) / 10000 * (1 if lato == 0 else -1)
        tc, Pc = (tin, Pin) if lato == 0 else (tout, Pout)
        s = spese.differenza(coppia, [tc])[0]
        notti = cal[(cal >= (tin.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize())
                    & (cal < (tout.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize())]
        inter = float(spese.notte(coppia, notti, 1 if lato == 0 else -1).sum()) if len(notti) else 0.0
        righe.append(f"Pezzo {n}: {coppia}, {'comprato' if lato == 0 else 'venduto'}, soglia {soglia:.2%}, quota {q:g}")
        righe += ["  " + x for x in testo]
        righe.append(f"  movimento fra i due livelli {(Pout / Pin - 1) * 1e4 * (1 if lato == 0 else -1):.2f} punti base; guadagno a mano {atteso:.9f}, "
                     f"motore {gua:.9f}; differenza pagata circa {s * 1e4:.2f} punti base; notti {len(notti)}, interessi del solo pezzo circa {inter * 1e4:+.3f} punti base")
    # una notte di interessi sul netto della coppia, rifatta da tassi.csv
    tassi = pd.read_csv(D.QUI.parent / "tassi.csv", index_col=0, parse_dates=True)
    for coppia in coppie:
        g = pd.Timestamp("2016-03-09")
        t = tassi.loc[:g - pd.Timedelta(days=1)].iloc[-1]
        diff = (t[coppia[:3]] - t[coppia[3:]]) / 100
        for lato in (1, -1):
            a = (lato * diff - 0.0075) / 360 * 3
            b = spese.notte(coppia, [g], lato)[0]
            righe.append(f"Notte di mercoledì 9 marzo 2016 (tripla), {coppia} {'comprata' if lato == 1 else 'venduta'}: a mano {a * 1e4:+.4f} punti base, "
                         f"strumento {b * 1e4:+.4f}")
    (D.TMP / "mano.txt").write_text("\n".join(righe), encoding="utf-8")
    print("\n".join(righe))


if __name__ == "__main__":
    if sys.argv[1] == "caso":
        caso(int(sys.argv[2]))
    elif sys.argv[1] == "doppio":
        doppio()
    else:
        mano()
