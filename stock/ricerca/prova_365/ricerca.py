"""Prova 365: la ricerca delle formule. Riceve solo dati tagliati (fondi al 31/12/2015; azioni alla fine del tratto che impara).
`python3 ricerca.py <giro>` (0 = vero, 1..20 = rendimenti spostati nel tempo). Riprendibile a ogni generazione.
Non legge e non calcola niente sul periodo del giudizio."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys
import json
import time
import pickle
import shutil
import hashlib
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motore as m
import dati

PROCESSI = 3
GEN_FONDI, GEN_AZIONI = 25, 8
TRATTI_AZ = {"az1": (2017, 2018, 2020), "az2": (2020, 2021, 2023), "az3": (2023, 2024, 2024)}
D = {}            # i dati, riempiti prima di far partire i processi
_V = {"nome": None, "val": None, "R": {}}


def scarti(giro, cal=None):
    """gli scarti del giro, nell'ordine scritto in AMBIGUITA.md punto 21."""
    cal = dati.calendario() if cal is None else cal
    y = cal.year
    lung = {"fondi_cerca": int((cal <= "2015-12-31").sum()), "fondi_esame": int((y >= 2016).sum())}
    for k, (f, a, z) in TRATTI_AZ.items():
        lung[k + "_impara"] = int(((cal >= "2016-07-01") & (y <= f)).sum())
    for k, (f, a, z) in TRATTI_AZ.items():
        lung[k + "_applica"] = int(((y >= a) & (y <= z)).sum())
    rng = np.random.Generator(np.random.PCG64(365100 + giro))
    out = {}
    for k, L in lung.items():
        marg = 252 if L > 504 else L // 4
        out[k] = int(rng.integers(marg, L - marg + 1))
    return out


def sposta(R, righe, scarto):
    out = R.copy()
    out[righe] = np.roll(R[righe], scarto, axis=0)
    return out


def carica(nome):
    if nome == "fondi":
        d = dati.fondi("2015-12-31")
        d["blocchi"], d["conf"] = dati.blocchi_fondi(d)
        assert d["cal"][-1].year == 2015
    else:
        fine = TRATTI_AZ[nome][0]
        d = dati.azioni(fine=f"{fine}-12-31")
        d["blocchi"], d["conf"] = dati.blocchi_azioni(d)
        assert d["cal"][-1].year == fine
    d["sel"] = np.concatenate([np.arange(a, b) for a, b in d["blocchi"]])
    d["nome"] = nome
    return d


def R_del_giro(nome, giro):
    d = D[nome]
    if giro == 0:
        return d["R"]
    if (nome, giro) not in _V["R"]:
        s = scarti(giro)
        if nome == "fondi":
            _V["R"] = {(nome, giro): sposta(d["R"], slice(None), s["fondi_cerca"])}
        else:
            _V["R"] = {(nome, giro): sposta(d["R"], np.flatnonzero(d["cal"] >= "2016-07-01"), s[nome + "_impara"])}
    return _V["R"][(nome, giro)]


def valutatore(nome):
    if _V["nome"] != nome:
        _V["nome"], _V["val"] = nome, None
        _V["val"] = m.Valuta(D[nome], memoria=(500_000_000 if nome == "fondi" else 700_000_000))
    return _V["val"]


def valuta_una(albero, d, val, R):
    p = m.posizione(val(albero), d)
    g = m.guadagno(p, d["M"], R, d["q"], d["spesa"], d["azioni"])
    sel = d["sel"]
    quota = float(((p[sel] != 0) & d["M"][sel]).sum() / max(d["M"][sel].sum(), 1))
    F, S = m.fitness(g, d["blocchi"], m.nodi(albero), quota)
    a, b = d["conf"]
    x = g[a:b]
    sd = x.std(ddof=1)
    conf = float(x.mean() / sd * np.sqrt(252)) if sd > 0 else 0.0
    return F, S, m.nodi(albero), quota, conf, (g[sel].astype(np.float32) if F > 0 else None)


def _lavoro(compito):
    nome, giro, alberi = compito
    val = valutatore(nome)
    R = R_del_giro(nome, giro)
    return [valuta_una(a, D[nome], val, R) for a in alberi]


def valuta_molte(pool, nome, giro, alberi, passo=None):
    passo = passo or (32 if nome == "fondi" else 8)
    pezzi = [(nome, giro, alberi[i:i + passo]) for i in range(0, len(alberi), passo)]
    out = list(pool.map(_lavoro, pezzi)) if pool else [_lavoro(x) for x in pezzi]
    return [r for gruppo in out for r in gruppo]


def nuovo_pool():
    """se un processo viene ucciso (memoria) il programma si ferma con un errore invece di aspettare per sempre, e si riprende."""
    return ProcessPoolExecutor(PROCESSI, mp_context=mp.get_context("fork"))


def scrivi(f, oggetto):
    tmp = f.with_suffix(".tmp")
    tmp.write_bytes(pickle.dumps(oggetto, protocol=4))
    tmp.replace(f)


def evolvi(pool, nome, giro, isole, pop, gens, semi, stato, diario=None):
    """la crescita delle formule, esattamente come lo pseudocodice di MATTONI.md. Restituisce (risultati, g)."""
    gr = m.Grammatica(D[nome]["azioni"])
    rng = [np.random.Generator(np.random.PCG64(s)) for s in semi]
    ris, G = {}, {}
    viste = [set() for _ in range(isole)]
    P = [[] for _ in range(isole)]
    inizio = 1
    stato.mkdir(parents=True, exist_ok=True)
    while (stato / f"gen_{inizio:02d}.pkl").exists():
        z = pickle.loads((stato / f"gen_{inizio:02d}.pkl").read_bytes())
        ris.update(z["ris"])
        G.update(z["G"])
        for i in range(isole):
            P[i] = z["P"][i]
            viste[i].update(z["nuove_viste"][i])
            rng[i].bit_generator.state = z["rng"][i]
        inizio += 1
    nuove_viste = [[] for _ in range(isole)]
    if inizio == 1:
        for i in range(isole):
            while len(P[i]) < pop:
                a = gr.nuova(rng[i], pieno=len(P[i]) % 2 == 0)
                t = m.testo(a)
                if t not in viste[i]:
                    viste[i].add(t)
                    nuove_viste[i].append(t)
                    P[i].append(a)
    for gen in range(inizio, gens + 1):
        t0 = time.time()
        da_fare = {}
        for i in range(isole):
            for a in P[i]:
                t = m.testo(a)
                if t not in ris and t not in da_fare:
                    da_fare[t] = (a, i)
        testi = sorted(da_fare)
        out = valuta_molte(pool, nome, giro, [da_fare[t][0] for t in testi])
        nuovi, nuovi_g = {}, {}
        for t, (F, S, n, quota, conf, g) in zip(testi, out):
            nuovi[t] = dict(albero=da_fare[t][0], F=F, S=S, nodi=n, quota=quota, conferma=conf, isola=da_fare[t][1] + 1, gen=gen, vicina=False)
            if g is not None:
                nuovi_g[t] = g
        ris.update(nuovi)
        G.update(nuovi_g)
        if gen < gens:
            for i in range(isole):
                P[i] = figlia(gr, rng[i], P[i], ris, viste[i], nuove_viste[i], pop)
        scrivi(stato / f"gen_{gen:02d}.pkl", dict(ris=nuovi, G=nuovi_g, P=P, nuove_viste=nuove_viste, rng=[r.bit_generator.state for r in rng]))
        nuove_viste = [[] for _ in range(isole)]
        if diario:
            diario(f"giro {giro} {nome} generazione {gen}/{gens}: {len(testi)} formule nuove in {time.time() - t0:.0f} s, totale {len(ris)}")
    return ris, G


def figlia(gr, rng, P, ris, viste, nuove_viste, pop):
    testi = [m.testo(a) for a in P]
    chiave = [(-ris[t]["F"], ris[t]["nodi"], t) for t in testi]
    ordine = sorted(range(len(P)), key=chiave.__getitem__)
    elite = [P[j] for j in ordine[:20]]

    def genitore():
        return P[min((int(j) for j in rng.integers(len(P), size=5)), key=chiave.__getitem__)]

    nuove = []
    while len(elite) + len(nuove) < pop:
        figlio = None
        for _ in range(100):
            u = rng.random()
            if u < 0.50:
                c = m.scambia(gr, rng, genitore(), genitore())
            elif u < 0.80:
                c = m.ramo_nuovo(gr, rng, genitore())
            elif u < 0.95:
                c = m.cambia(gr, rng, genitore())
            else:
                c = gr.nuova(rng)
            if c is not None and m.profondita(c) <= m.MAX_PROF and m.nodi(c) <= m.MAX_NODI and m.testo(c) not in viste:
                figlio = c
                break
        while figlio is None:
            c = gr.nuova(rng)
            if m.testo(c) not in viste:
                figlio = c
        t = m.testo(figlio)
        viste.add(t)
        nuove_viste.append(t)
        nuove.append(figlio)
    return elite + nuove


def scegli(pool, nome, giro, ris, G):
    """scelta (legame <= 0,5, fino a 200), conferma, stabilita', prime 100."""
    cand = sorted((t for t in ris if ris[t]["F"] > 0), key=lambda t: (-ris[t]["F"], ris[t]["nodi"], t))
    Z = None
    scelte = []
    for t in cand:
        g = G[t].astype(float)
        g = g - g.mean()
        g /= np.linalg.norm(g)
        if Z is None:
            Z = np.zeros((200, len(g)))
        if not scelte or np.abs(Z[:len(scelte)] @ g).max() <= 0.5:
            Z[len(scelte)] = g
            scelte.append(t)
            if len(scelte) == 200:
                break
    confermate = [t for t in scelte if ris[t]["conferma"] > 0]
    vicine = {t: [m.scala(ris[t]["albero"], 1.25), m.scala(ris[t]["albero"], 0.8)] for t in confermate}
    da_fare = {}
    for coppia in vicine.values():
        for a in coppia:
            if m.testo(a) not in ris:
                da_fare[m.testo(a)] = a
    testi = sorted(da_fare)
    for t, (F, S, n, quota, conf, g) in zip(testi, valuta_molte(pool, nome, giro, [da_fare[t] for t in testi])):
        ris[t] = dict(albero=da_fare[t], F=F, S=S, nodi=n, quota=quota, conferma=conf, isola=0, gen=0, vicina=True)
    stabili = [t for t in confermate if all(ris[m.testo(a)]["F"] >= ris[t]["F"] / 2 for a in vicine[t])]
    finali = stabili[:100]
    conti = dict(con_F_positivo=len(cand), scelte=len(scelte), confermate=len(confermate), stabili=len(stabili), K=len(finali), valutate=len(ris))
    return [dict(testo=t, albero=ris[t]["albero"], F=ris[t]["F"], nodi=ris[t]["nodi"]) for t in finali], conti


def tabella(ris, nome):
    return pd.DataFrame([dict(tratto=nome, testo=t, albero=json.dumps(r["albero"]), F=r["F"], S1=r["S"][0], S2=r["S"][1], S3=r["S"][2], nodi=r["nodi"],
                              quota=r["quota"], conferma=r["conferma"], isola=r["isola"], gen=r["gen"], vicina=r["vicina"]) for t, r in ris.items()])


def percorso_elenco(giro):
    return (dati.QUI if giro == 0 else dati.DP / "giri") / f"elenco_{giro}.json"


def diario_file(riga):
    with open(dati.QUI / "SCARICO.md", "a") as f:
        f.write(f"- {time.strftime('%H:%M:%S', time.gmtime())} {riga}\n")


def main(giro):
    (dati.DP / "giri").mkdir(parents=True, exist_ok=True)
    nomi = ["fondi"] + (list(TRATTI_AZ) if giro <= 10 else [])
    for n in nomi:
        D[n] = carica(n)
    scalda()
    pool = nuovo_pool()
    elenco, pezzi = {}, []
    for n in nomi:
        fatto = dati.TMP / f"parte_{giro}_{n}.pkl"
        if not fatto.exists():
            stato = dati.TMP / f"stato_{giro}_{n}"
            if n == "fondi":
                ris, G = evolvi(pool, n, giro, 4, 800, GEN_FONDI, [365000 + i for i in range(1, 5)], stato, diario_file)
            else:
                k = int(n[2])
                ris, G = evolvi(pool, n, giro, 4, 300, GEN_AZIONI, [365000 + 10 * k + i for i in range(1, 5)], stato, diario_file)
            scelte, conti = scegli(pool, n, giro, ris, G)
            scrivi(fatto, dict(scelte=scelte, conti=conti, tab=tabella(ris, n)))
            shutil.rmtree(stato)
        z = pickle.loads(fatto.read_bytes())
        elenco[n] = dict(formule=z["scelte"], conti=z["conti"])
        pezzi.append(z["tab"])
        diario_file(f"giro {giro} {n}: formule valutate {z['conti']['valutate']}, rimaste {z['conti']['K']}")
    pool.shutdown()
    dove = dati.DP if giro == 0 else dati.DP / "giri"
    pd.concat(pezzi).to_parquet(dove / f"formule_{giro}.parquet", index=False, compression="zstd")
    f = percorso_elenco(giro)
    f.write_text(json.dumps(elenco, indent=1))
    f.with_suffix(".sha256").write_text(hashlib.sha256(f.read_bytes()).hexdigest() + "\n")
    for n in nomi:
        (dati.TMP / f"parte_{giro}_{n}.pkl").unlink()
    diario_file(f"giro {giro}: elenco scritto, impronta {f.with_suffix('.sha256').read_text().strip()[:16]}")


def scalda():
    """compila le funzioni una volta, prima di sdoppiare il processo."""
    x = np.random.default_rng(0).standard_normal((300, 3)).astype(np.float32)
    M = np.ones((300, 3), bool)
    m.mobile(x, x, 10, m.Z, 8, 1e-7)
    m.estremo(x, 10, 1.0, 8)
    m.rango_t(x, 10, 8)
    m.media_esp(x, 10, 8)
    for k in (0, 1, 2):
        m.fra_titoli(x, M, k)
    p = m.posizione_fondi(x, M)
    m.posizione_azioni(x, M)
    Rz = np.zeros((300, 3))
    m.guadagno(p, M, Rz, Rz, Rz, False)


if __name__ == "__main__":
    main(int(sys.argv[1]))
