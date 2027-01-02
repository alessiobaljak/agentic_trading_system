"""Prova 066: un anno alla volta, tutte le versioni insieme. Uso: python3 forex/ricerca/prova_066/corri.py ANNO [ANNO...]
Lo stato passa da un anno all'altro in forex/ricerca/dati/p066/tmp/stato.pkl."""
import pickle
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from forex.ricerca import spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.dati import calendario
import dati066 as D
import motore as M

COPPIE = list(TUTTE)
#           nome,       coppie, soglie,        storte, indicatore, differenza, registro pezzi, ognuna da sola
VERSIONI = [("A",       D.G23,  (1, 1, 1, 1), True,  True,  1.0, True,  False),
            ("B",       D.G23,  (1, 1, 1, 1), False, False, 1.0, False, False),
            ("C",       D.G23,  (0, 0, 1, 1), True,  True,  1.0, False, False),
            ("A_doppie", D.G23, (1, 1, 1, 1), True,  True,  2.0, False, False),
            ("A_48",    COPPIE, (1, 1, 1, 1), True,  True,  1.0, False, False),
            ("A_sole",  COPPIE, (1, 1, 1, 1), True,  True,  1.0, False, True)]


def configurazione(versioni, coppie):
    soglie = np.array([v[2] for v in versioni], np.bool_)
    storto = np.array([v[3] for v in versioni], np.bool_)
    ind = np.array([v[4] for v in versioni], np.bool_)
    molt = np.array([v[5] for v in versioni])
    reg = np.array([v[6] for v in versioni], np.bool_)
    gruppo = np.array([[(p if v[7] else 0) if c in v[1] else -1 for p, c in enumerate(coppie)] for v in versioni], np.int64)
    base = np.array([D.VALUTE.index(c[:3]) for c in coppie], np.int64)
    quota = np.array([D.VALUTE.index(c[3:]) for c in coppie], np.int64)
    lira = np.array(["TRY" in c for c in coppie], np.bool_)
    sc = np.array([spese.scarto(c) for c in coppie])
    return (soglie, storto, ind, molt, reg), (gruppo, base, quota, lira, sc)


STATI = ("modo est rif inv testa pP pq pQ pt pdop libero nL nS K tot val seg pv G expo G0 peggio levamax npz npzmax valmax valnet "
         "ultc ults ultu Lm Le Lr Lbuf Ln Lf").split()


def corri_blocco(st, uscite, d, fine, rL, mg, notti, cfg, per_coppia, operare, ultimo, posti_log=1_200_000):
    log = np.zeros((posti_log, 10))
    nlog = np.zeros(1, np.int64)
    M.motore(d["o"], d["h"], d["l"], d["c"], d["s"], d["uq"], d["comprabile"], operare, fine, ultimo, rL, mg, notti, d["tm"],
             *cfg, *per_coppia, *[st[k] for k in STATI], uscite["diag"], uscite["conto"], uscite["coppia"], uscite["peggio"], log, nlog,
             M.S_CAMBIO, M.S_OLTRE, M.H1, M.H2, M.SOGLIE, M.OMEGA)
    return log[:nlog[0]]


def nuove_uscite(nc, ng, ng_coppie, giorni):
    return dict(diag=np.zeros((nc, 6)), conto=np.full((nc, giorni, ng), np.nan), coppia=np.full((nc, giorni, ng_coppie), np.nan), peggio=np.zeros((nc, giorni, ng)))


def main(anni):
    cal = calendario()
    cfg, per_coppia = configurazione(VERSIONI, COPPIE)
    for anno in anni:
        t = time.time()
        f = D.TMP / "stato.pkl"
        if anno == 2015:
            S = dict(st=M.stato(len(VERSIONI), len(COPPIE), len(COPPIE), ncur=len(D.VALUTE)), cambi={}, fatti=[],
                     uscite=nuove_uscite(len(VERSIONI), len(COPPIE), len(COPPIE), len(cal)))
        else:
            S = pickle.loads(f.read_bytes())
            assert S["fatti"][-1] == anno - 1, S["fatti"]
        d = D.carica(COPPIE, anno, S["cambi"])
        fine, rL, mg, notti = D.giorni_e_tassi(d["giorno"], cal, COPPIE)
        operare = np.asarray(d["giorno"] >= np.datetime64("2016-01-01"))
        ultimo = np.zeros(len(d["tm"]), np.bool_)
        ultimo[-1] = anno == 2024
        tc = time.time() - t
        log = corri_blocco(S["st"], S["uscite"], d, fine, rL, mg, notti, cfg, per_coppia, operare, ultimo)
        if anno >= 2016:
            np.save(D.TMP / f"log_{anno}.npy", log)
        S["fatti"].append(anno)
        f.write_bytes(pickle.dumps(S, protocol=5))
        print(anno, f"minuti {len(d['tm'])}, pezzi chiusi nel registro {len(log)}, carico {tc:.0f} s, totale {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
