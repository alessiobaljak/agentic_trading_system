"""Controlli, senza rendimenti: i punteggi qui sono FINTI (a caso, legati al nome e al giorno) o di una rete appena avviata.
Uso: python3 controllo.py avanti AAAA-MM-GG   (dopo immagini.py vero e alterato)   |   python3 controllo.py conto"""
import comune as K
import sys, zlib
import numpy as np, pandas as pd
import conto as CT


def finti(B):
    return np.array([zlib.crc32(f"{B['colonne'][s]}|{d}".encode()) / 2**32 for s, d in zip(B["serie"], B["data"])], np.float32)


def avanti(T):
    import torch, rete as R
    t = np.datetime64(T); anno = int(T[:4])
    A, Z = (dict(np.load(K.P + c + "S.npz")) for c in ("vero/", "tmp/alterato/"))
    na, nz = (np.load(K.P + c + "tavole.npz")["colonne"] for c in ("vero/", "tmp/alterato/"))
    ia, iz = A["data"] < t, Z["data"] < t
    uguali = int(ia.sum()) == int(iz.sum())
    diverse = {k: int((A[k][ia] != Z[k][iz]).sum()) for k in ("img", "data", "med", "rango")} if uguali else {}
    diverse["serie"] = int((na[A["serie"][ia]] != nz[Z["serie"][iz]]).sum()) if uguali else -1
    ch = int((A["y"][A["chiude"] < t] != Z["y"][Z["chiude"] < t]).sum())
    dopo = int((A["img"][~ia][:len(Z["img"][~iz])] != Z["img"][~iz][:len(A["img"][~ia])]).sum())
    print(f"taglio {T}: immagini di prima {int(ia.sum())}/{int(iz.sum())}, differenze {diverse}; etichette chiuse prima diverse {ch}; byte diversi dopo {dopo}")
    X1, y1 = R.insieme(anno); X2, y2 = R.insieme(anno, "tmp/alterato/")
    stesso = X1.shape == X2.shape and bool((X1 == X2).all()) and bool((y1 == y2).all())
    pesi = []
    for X, y in ((X1, y1), (X2, y2)):                      # 5 gruppi veri di addestramento: stessi pesi al bit?
        tr, va = R.divisione(len(y), anno, 1); media, scarto = R.costanti(X, tr)
        r = R.rete(1); ott = torch.optim.Adam(r.parameters(), lr=R.PASSO); R.giro(r, ott, X, y, tr, media, scarto, anno, 1, 1, fino=5)
        pesi.append((r, media, scarto))
    uguali_pesi = all(torch.equal(a, b) for a, b in zip(pesi[0][0].state_dict().values(), pesi[1][0].state_dict().values()))
    print(f"modello {anno}: insieme di addestramento identico {stesso} ({len(y1)} immagini), pesi dopo 5 gruppi identici {uguali_pesi}")
    # punteggi della stessa rete sulle decisioni di prima del taglio (anno del taglio e anno prima)
    for a in (anno - 1, anno):
        p1 = R.punteggi(pesi[0][0], a, pesi[0][1], pesi[0][2])[ia]; p2 = R.punteggi(pesi[0][0], a, pesi[0][1], pesi[0][2], "tmp/alterato/")[iz]
        m = np.isfinite(p1) | np.isfinite(p2)
        if m.any():
            print(f"punteggi {a} prima del taglio: {int(m.sum())}, differenza massima {np.nanmax(np.abs(p1[m] - p2[m])):.1e}")
    # pesi del conto (posizioni tenute) con punteggi finti
    out = []
    for c in ("vero/", "tmp/alterato/"):
        B = CT.carica(c)
        if c != "vero/":
            s = B["spy_storia"]; m = s.index >= pd.Timestamp(T); g = np.random.default_rng(11)
            for k in ("c", "o", "grezzo_o", "grezzo_c", "min"):
                s.loc[m, k] *= np.exp(g.normal(0, .15, int(m.sum())))
            s.loc[m, "su"] = ~s.loc[m, "su"]
        dec = CT.ordini(B, finti(B))
        for v in "ABC":
            tr = []; CT.simula(B, dec, v, traccia=tr)
            out.append([(x[1], x[3], {B["colonne"][s]: u for s, (u, _) in x[5].items()}) for x in tr if x[0] == "SERA" and x[1] < pd.Timestamp(T)])
    for n, v in enumerate("ABC"):
        a, z = out[n], out[n + 3]
        diff = sum(x != y for x, y in zip(a, z))
        print(f"conto {v}: sere prima del taglio {len(a)}/{len(z)}, sere con posizioni diverse {diff}")


def mano():
    """Una giornata rifatta a mano: sera prima + ordini + spese = sera dopo, al centesimo, con formule scritte di nuovo qui."""
    B = CT.carica(); dec = CT.ordini(B, finti(B))
    for v in "ABC":
        tr = []; _, D = CT.simula(B, dec, v, traccia=tr)
        sere = [k for k, x in enumerate(tr) if x[0] == "SERA"]
        scelte = [(a, b) for a, b in zip(sere, sere[1:]) if b - a > 5]
        scarti = []
        for a, b in (scelte[10], scelte[len(scelte) // 2], scelte[-5]):
            _, g0, cassa, q, sc0, pos0, eq0, *_ = tr[a]
            _, g1, cassa1, q1, sc1, pos1, eq1, *_ = tr[b]
            gg = (g1 - g0).days
            t3 = pd.read_csv(K.D + "p61_fred_DTB3.csv" if not __import__("os").path.exists(K.D + "fred_DTB3.csv") else K.D + "fred_DTB3.csv")
            t3.columns = ["d", "t"]; t3["d"] = pd.to_datetime(t3.d); t3["t"] = pd.to_numeric(t3.t, errors="coerce"); t3 = t3.dropna()
            tasso = t3[t3.d < g1].t.iloc[-1] / 100 / 252
            corti = -sum(u * p for u, p in pos0.values() if u < 0); lunghi = sum(u * p for u, p in pos0.values() if u > 0)
            corti += max(0, -q * sc0)
            c = cassa + max(0, cassa - corti) * tasso - corti * 0.03 * gg / 360 - max(0, lunghi - eq0) * 0.0675 * gg / 360
            unita = {s: u for s, (u, _) in pos0.items()}; qq = q
            for _, s, u, prezzo, grezzo, scarto in tr[a + 1:b]:
                val = u * prezzo; az = abs(val) / grezzo
                spese = abs(val) * scarto + az * 0.000003 + (abs(val) * 20.6e-6 + min(az * 0.000166, 8.3) if val < 0 else 0)
                c -= val + spese
                if s == "SPY":
                    qq += u
                else:
                    unita[s] = unita.get(s, 0) + u
            chiusure = {s: p for s, (_, p) in pos1.items()}
            assert all(abs(u) < 1e-6 or s in chiusure for s, u in unita.items()), "posizione persa"
            mio = c + sum(u * chiusure[s] for s, u in unita.items() if s in chiusure) + qq * sc1
            # le chiusure usate, rilette dalle barre
            for s, p in list(chiusure.items())[:3]:
                riga = B["C"][B["giorni"].get_loc(g1), s]; assert abs(riga - p) < 1e-9
            scarti.append((str(g1.date()), len(tr[a + 1:b]), round(float(mio - eq1), 8)))
        print(f"conto {v}: (giorno, ordini, differenza in dollari) {scarti}")
        print(f"   controlli: massimo esposto {D['massimo_lordo']:.2f}, chiusure forzate {D['chiusure_forzate']}, saltati per prezzo {D['saltati_prezzo']}, per la regola 201 {D['saltati_201']}, uscite senza barra {D['senza_barra']}, "
              f"gamba comprata media {np.mean(D['gamba_comprata']):.3f}, venduta media {np.mean(D['gamba_venduta'] or [0]):.3f}, copertura media {np.mean(D['copertura'] or [0]):.3f}")


if __name__ == "__main__":
    if sys.argv[1] == "avanti":
        avanti(sys.argv[2])
    else:
        mano()
