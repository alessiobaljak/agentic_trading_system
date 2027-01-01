"""Prova 026: portafoglio dei gruppi, coppie da sole, esame, file di uscita. Seme non necessario: nessun caso."""
from __future__ import annotations
import heapq
import subprocess
import sys
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_026 import motore, segnale as s

QUI = Path(__file__).parent
GRUPPO = [c for c in TUTTE if c in PRINCIPALI + INCROCI]
ALTRE = [c for c in TUTTE if c not in GRUPPO]
QUOTA, MASSIMO = 0.2, 25
COLONNE = ("quando commit_regole versione gruppo tipo candela_ore k tenuta_ore operazioni rendimento_anno sharpe "
           "t_robusto probabilita discesa anni_in_perdita esame").split()


def registra(righe: list):
    f = QUI / "varianti.csv"
    pd.DataFrame(righe, columns=COLONNE).to_csv(f, mode="a", index=False, header=not f.exists())


def scegli(schede: pd.DataFrame, massimo: int | None):
    """In ordine di tempo: una posizione per coppia, al massimo `massimo` aperte, allo stesso minuto prima il multiplo più alto."""
    q = schede.sort_values(["entrata", "multiplo", "coppia"], ascending=[True, False, True])
    libera, aperte, prese, saltate, piu, valute, esposte = {}, [], [], 0, 0, {}, {}
    for r in q.itertuples():
        chiave = (r.entrata, 0)
        while aperte and aperte[0][0] <= chiave:
            _, _, coppia, lato = heapq.heappop(aperte)
            valute[coppia[:3]] -= lato
            valute[coppia[3:]] += lato
        # un'uscita all'apertura libera il minuto stesso, una dentro il minuto solo dal successivo
        if r.coppia in libera and libera[r.coppia] > chiave:
            continue
        if massimo is not None and len(aperte) >= massimo:
            saltate += 1
            continue
        fino = (r.uscita, 0 if r.aperto else 1)
        libera[r.coppia] = fino
        heapq.heappush(aperte, (fino, r.Index, r.coppia, r.lato))
        prese.append(r.Index)
        piu = max(piu, len(aperte))
        for v, segno in ((r.coppia[:3], r.lato), (r.coppia[3:], -r.lato)):
            valute[v] = valute.get(v, 0) + segno
            esposte[v] = max(esposte.get(v, 0), abs(valute[v]))
    return prese, saltate, piu, esposte


def serie(prese, valori, peso: float, cal: pd.DatetimeIndex) -> pd.Series:
    x = np.zeros(len(cal))
    c = cal.to_numpy().astype("datetime64[D]")
    for i in prese:
        for g, v in valori[i]:
            x[min(int(np.searchsorted(c, g)), len(c) - 1)] += peso * v
    return pd.Series(x, index=cal)


def dentro_il_giorno(schede, prese, vie) -> tuple:
    """Perdita peggiore dentro il giorno di scambio, minuto per minuto, contro la chiusura del giorno prima (chiusure dei minuti)."""
    n = int((np.datetime64("2025-01-05T00:00", "m") - motore.ZERO) // motore.MIN)
    somma = np.zeros(n)
    fine_giorno = {}

    def posizione_fine(g):
        if g not in fine_giorno:
            t = (pd.Timestamp(g) + pd.Timedelta(hours=17)).tz_localize(s.NY).tz_convert("UTC").tz_localize(None)
            fine_giorno[g] = int((t.to_datetime64().astype("datetime64[m]") - motore.ZERO) // motore.MIN)
        return fine_giorno[g]

    for i in prese:
        pos, v, segni = vie[i]
        inizio, ultimo = pos[0], pos[-1]
        pieno = np.repeat(v[:-1], np.diff(pos))                       # dal minuto di entrata a quello prima dell'uscita
        finale = v[-1]
        for k, (g, base) in enumerate(segni):
            a = inizio if k == 0 else max(inizio, posizione_fine(segni[k - 1][0]))
            b = posizione_fine(g)
            u = min(ultimo, b)
            if u > a:
                somma[a:u] += QUOTA * (pieno[a - inizio:u - inizio] - base)
            if k == len(segni) - 1 and b > ultimo:
                somma[ultimo:b] += QUOTA * (finale - base)
    j = int(np.argmin(somma))
    quando = motore.ZERO + j * motore.MIN
    return float(somma[j]), str(quando)


def misure(x: pd.Series, q: pd.DataFrame) -> dict:
    anni = x.index.year
    return dict(operazioni=len(q), operazioni_anno=len(q) / 9, lordo_medio=q["lordo"].mean(), netto_medio=q["netto"].mean(),
                obiettivo=(q["motivo"] == "obiettivo").mean(), protezione=(q["motivo"] == "protezione").mean(), tempo=(q["motivo"] == "tempo").mean(),
                guadagnano=(q["netto"] > 0).mean())


def main():
    commit = subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    with Pool(2) as p:
        tutto = dict(zip(TUTTE, p.map(motore.coppia_intera, TUTTE, chunksize=1)))
    cal = dati.calendario()
    righe_varianti, riassunto = [], []
    saltati_tutti = []
    per_coppia_sh = {}
    serie_coppie_a = {}
    righe_coppie = []

    for v in ("A", "B", "C"):
        for doppio in (1, 2):
            # operazioni di tutte le coppie in un'unica tabella
            schede, valori, vie = [], [], []
            casi = {}
            for c in TUTTE:
                sch, val, via, salt, n = tutto[c][(v, doppio)]
                schede += sch
                valori += val
                vie += via
                casi[c] = n
                if doppio == 1:
                    saltati_tutti += [(v, c, m, a) for m, a in salt]
            q = pd.DataFrame(schede)
            # coppie da sole: 1 volta il conto
            sole = set()
            for c in TUTTE:
                prese, _, _, _ = scegli(q[q["coppia"] == c], None)
                sole.update(prese)
                x = serie(prese, valori, 1.0, cal)
                if doppio == 1:
                    per_coppia_sh[(v, c)] = esame.sharpe(x)
                    if v == "A":
                        serie_coppie_a[c] = x
                    w = q.loc[prese]
                    comp = float(np.prod(1 + x.to_numpy()))
                    an = (1 + x).groupby(x.index.year).prod() - 1
                    righe_coppie.append(dict(versione=v, coppia=c, gruppo="28" if c in GRUPPO else "20", casi=casi[c], operazioni=len(w),
                                             rendimento_anno=comp ** (260 / len(x)) - 1 if comp > 0 else -1, sharpe=per_coppia_sh[(v, c)],
                                             anni_in_guadagno=int((an > 0).sum()), lordo_medio=w["lordo"].mean(), netto_medio=w["netto"].mean()))
                else:
                    for r in righe_coppie:
                        if r["versione"] == v and r["coppia"] == c:
                            comp = float(np.prod(1 + x.to_numpy()))
                            r["rendimento_anno_differenza_doppia"] = comp ** (260 / len(x)) - 1 if comp > 0 else -1
            # gruppi
            esiti = {}
            presi_di = {}
            for nome, coppie in (("28", GRUPPO), ("20", ALTRE)):
                sub = q[q["coppia"].isin(coppie)]
                prese, saltate, piu, esposte = scegli(sub, MASSIMO)
                presi_di[nome] = set(prese)
                x = serie(prese, valori, QUOTA, cal)
                esiti[nome] = (x, q.loc[prese], saltate, piu, esposte, prese)
                if doppio == 1:
                    pd.DataFrame({"giorno": cal.date, "netto": x.to_numpy()}).to_csv(QUI / (f"serie_{v}.csv" if nome == "28" else f"serie_altre_{v}.csv"), index=False, float_format="%.10g")
            if doppio == 1:
                o = q[["coppia", "lato", "entrata", "uscita", "motivo", "lordo", "differenza", "scarto", "interessi", "netto"]].copy()
                o["da_sola"] = o.index.isin(sole).astype(int)
                o["nel_gruppo"] = o.index.isin(presi_di["28"] | presi_di["20"]).astype(int)
                o.sort_values(["entrata", "coppia"]).to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8g", compression={"method": "gzip", "mtime": 0})
            for nome, (x, w, saltate, piu, esposte, prese) in esiti.items():
                riassunto.append(dict(versione=v, gruppo=nome, doppio=doppio, x=x, w=w, saltate=saltate, piu=piu, esposte=esposte,
                                      dentro=dentro_il_giorno(q, prese, vie) if doppio == 1 else None))

    # esame: gli Sharpe delle tre versioni di ogni gruppo
    sh = {(r["gruppo"], r["versione"], r["doppio"]): esame.sharpe(r["x"]) for r in riassunto}
    testo = []
    for r in riassunto:
        g, v, d, x, w = r["gruppo"], r["versione"], r["doppio"], r["x"], r["w"]
        e = esame.esame(x, [sh[(g, k, d)] for k in "ABC"])
        m = misure(x, w)
        tipo = "versione" if d == 1 else "accanto: differenza doppia"
        righe_varianti.append(dict(quando=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), commit_regole=commit, versione=v, gruppo=g, tipo=tipo,
                                   candela_ore=s.VERSIONI[v]["ore"], k=s.VERSIONI[v]["k"], tenuta_ore=s.VERSIONI[v]["tenuta"], operazioni=len(w),
                                   rendimento_anno=e["rendimento_annuo"], sharpe=e["sharpe"], t_robusto=e["t_robusto"], probabilita=e["probabilita"],
                                   discesa=e["discesa_max"], anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])), esame=e["scritta"]))
        testo.append(f"== versione {v} gruppo {g} differenza x{d}")
        testo.append(e["scritta"])
        testo.append(f"rendimento/anno {e['rendimento_annuo']:.4%} sharpe {e['sharpe']:.3f} t {e['t_robusto']:.3f} p {e['probabilita']:.3f} discesa {e['discesa_max']:.3%} mesi {e['mesi_in_guadagno']:.1f} somma {x.sum():.4%}")
        testo.append("anni " + " ".join(f"{a}:{z:.3%}" for a, z in e["per_anno"].items()))
        testo.append(" ".join(f"{k}={z:.6g}" for k, z in m.items()))
        testo.append("medie per operazione: " + " ".join(f"{k}={w[k].mean():.5%}" for k in ("lordo", "differenza", "scarto", "interessi", "netto"))
                     + f" scarto_obiettivi={w['sc_obiettivo'].mean():.5%}")
        testo.append(f"saltate per il limite {r['saltate']} posizioni massime {r['piu']} esposizione massima (volte il conto) "
                     + " ".join(f"{k}:{QUOTA * z:.1f}" for k, z in sorted(r["esposte"].items(), key=lambda a: -a[1])))
        inte = w["interessi"]
        testo.append(f"conto: differenza {QUOTA * w['differenza'].sum():.3%} scarto {QUOTA * w['scarto'].sum():.3%} interessi pagati {QUOTA * inte[inte < 0].sum():.4%} incassati {QUOTA * inte[inte > 0].sum():.4%} lordo {QUOTA * w['lordo'].sum():.3%} operazioni con notte {(w['notti'] > 0).sum()}")
        testo.append("giorni: " + " ".join(f"{k}:{x.loc[k]:.4%}" for k in ("2015-01-15",) if pd.Timestamp(k) in x.index)
                     + " ".join(f"{k}:{x.loc[k]:.4%}" for k in ("2016-10-07", "2019-01-03", "2024-08-05")) + f" peggiore {x.min():.4%} il {x.idxmin().date()}")
        if r["dentro"]:
            testo.append(f"peggiore dentro il giorno {r['dentro'][0]:.4%} il {r['dentro'][1]}")
        venduta = w[w["coppia"].isin(["USDTRY", "EURTRY"]) & (w["lato"] == 1)]
        if len(venduta):
            extra = 0.0
            x2 = x.copy()
            for t in venduta[venduta["notti"] > 0].itertuples():
                piu_caro = QUOTA * 0.20 / 360 * t.notti
                extra += piu_caro
                k = min(x2.index.searchsorted(pd.Timestamp(t.giorno)), len(x2) - 1)
                x2.iloc[k] -= piu_caro
            e2 = esame.esame(x2, [sh[(g, k, d)] for k in "ABC"])
            testo.append(f"lira venduta +20 punti: operazioni {len(venduta)} con notte {(venduta['notti'] > 0).sum()} costo {extra:.4%} rendimento/anno {e2['rendimento_annuo']:.4%} {e2['scritta']}")
        if d == 1:
            per_valuta = {}
            for t in w.itertuples():
                for val in (t.coppia[:3], t.coppia[3:]):
                    per_valuta[val] = per_valuta.get(val, 0) + QUOTA * t.netto
            testo.append("per valuta (somma): " + " ".join(f"{k}:{z:.3%}" for k, z in sorted(per_valuta.items(), key=lambda a: -a[1])))
            per_cop = (QUOTA * w.groupby("coppia")["netto"].sum()).sort_values(ascending=False)
            testo.append("per coppia (somma): " + " ".join(f"{k}:{z:.3%}" for k, z in per_cop.items()))
            testo.append("netto per lato: " + " ".join(f"{k}:{QUOTA * z:.3%}" for k, z in w.groupby("lato")["netto"].sum().items()))
    registra(righe_varianti)

    # coppie da sole: 48 x 3 Sharpe
    tutti_sh = list(per_coppia_sh.values())
    for r in righe_coppie:
        x_sh = None
        if r["versione"] == "A":
            e = esame.esame(serie_coppie_a[r["coppia"]], tutti_sh)
            r.update(t_robusto=e["t_robusto"], probabilita=e["probabilita"], discesa=e["discesa_max"], mesi_in_guadagno=e["mesi_in_guadagno"],
                     anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])), esame=e["scritta"])
    pc = pd.DataFrame(righe_coppie)
    pc.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6g")
    registra([dict(quando=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), commit_regole=commit, versione=v, gruppo="48 coppie da sole", tipo="versione",
                   candela_ore=s.VERSIONI[v]["ore"], k=s.VERSIONI[v]["k"], tenuta_ore=s.VERSIONI[v]["tenuta"], operazioni=int(pc[pc.versione == v]["operazioni"].sum()),
                   esame=f"coppie in guadagno {(pc[pc.versione == v]['rendimento_anno'] > 0).sum()}/48; passano {(pc[pc.versione == v].get('esame') == 'esame intero: passa').sum() if v == 'A' else 'non letto'}") for v in "ABC"])
    pd.DataFrame(serie_coppie_a, index=pd.Index(cal.date, name="giorno")).to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8g", compression={"method": "gzip", "mtime": 0})

    sal = pd.DataFrame(saltati_tutti, columns=["versione", "coppia", "motivo", "anno"])
    testo.append("== segnali non entrati (versione, motivo, anno)")
    testo.append(sal.groupby(["versione", "motivo", "anno"]).size().unstack(fill_value=0).to_string())
    (s.PASSAGGIO / "riassunto.txt").write_text("\n".join(testo) + "\n", encoding="utf-8")
    print("finito")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        registra([dict(quando=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), versione="A B C", tipo="errore", esame=f"interrotta: {type(e).__name__}")])
        raise
