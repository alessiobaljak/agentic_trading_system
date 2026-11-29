"""Prova 55 — il mese del dividendo nell'S&P 500: comprate le aziende che un anno prima hanno staccato un dividendo nel mese che viene,
vendute allo scoperto le altre che pagano il dividendo, ogni fine mese (idea I69; Hartzmark e Solomon 2013).

    python -m stock.prove.p055            # servono le chiavi di Alpaca: gira su GitHub (azioni-ricerca)
    python -m stock.prove.p055 --finta    # prova del programma in locale, con il segnale mescolato a caso (non è il risultato)

Regole: `P055_mese_del_dividendo.md` (scritte e committate prima del calcolo). Le date di stacco: l'archivio delle azioni societarie di
Alpaca (`azioni_allora`, rinnovato il 27 novembre 2026 da `stock/dati/rinnova_azioni.py`), solo le date e nessun importo; la composizione
dell'indice: `dati/P028_membri.csv.gz`. La forma è quella delle prove 39 e 41.
"""
from __future__ import annotations

import sys
from collections.abc import Iterable, Mapping
from dataclasses import replace
from datetime import UTC, date, datetime

import numpy as np
import pandas as pd

from stock.dati import archivio, controlli
from stock.prove.p001 import CAPITALE, QUI, carica_serie, comprare_e_tenere, salva_serie
from stock.prove.p003 import prepara_titolo, rendimenti, scarti_misurati
from stock.prove.p011 import costi_per
from stock.prove.p027 import scarica
from stock.prove.p028 import decisioni as fine_mese
from stock.prove.p028 import ritorno
from stock.prove.p031 import LEVA_PER_IL_CAMBIO, LIQUIDA_DOPO, PRESTITO, strategia
from stock.prove.p032 import campionamento, t_di
from stock.prove.p035 import dd, sr, tot
from stock.simulatore import asticella
from stock.simulatore.costi import Costi
from stock.simulatore.finestre import finestre
from stock.simulatore.portafoglio import simula_conto

FINO = date(2024, 12, 31)
PRIMA_DECISIONE = date(2016, 12, 1)       # la prima decisione è la fine di dicembre 2016: si tiene da gennaio 2017
MINIMO = 20                               # meno di 20 titoli in una delle due parti: quel mese niente
QUOTA_INVESTITA = 0.98                    # la parte del valore che `verso_pesi` investe (per il controllo dell'arrotondamento)
TIPI = {"raw": "1Day_allora", "az": "azioni_allora", "asof": "-"}
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
RISULTATI = QUI / "P055_risultati.md"
AMBIGUITA = [
    "* **«Nei 12 mesi prima della decisione»**: uno stacco con data dopo la stessa data dell'anno prima (il 29 febbraio diventa il 28) e "
    "fino al giorno della decisione compreso: lo stacco di quel giorno è già avvenuto all'apertura e alla chiusura si sa. Le date dopo il "
    "giorno della decisione non si guardano mai (l'archivio arriva al gennaio 2025).",
    "* **«Nel mese»**: almeno uno stacco nel mese di calendario che viene, un anno prima (decisione di fine gennaio 2018: febbraio 2017; "
    "di fine dicembre 2017: gennaio 2017). Quel mese sta sempre dentro i 12 mesi, quindi chi è «nel mese» paga.",
    "* **Le date di stacco** sono tutte le righe «dividendo» dell'archivio delle azioni societarie di allora (`azioni_allora`), anche i "
    "dividendi straordinari (l'archivio non li separa), senza guardare l'importo; nessun dividendo aggiunto a mano (quelli a mano ci sono "
    "solo per SPY e QQQ, che non sono membri). Uno stacco in un giorno senza borsa conta con la sua data.",
    "* **I membri senza il prezzo** del giorno della decisione restano fuori dalle due parti, come nelle prove 39 e 41, e si contano; la "
    "parte dei membri che pagano si misura sui membri con il prezzo.",
    "* **«Quel mese niente»**: alla decisione si chiude tutto e il mese si passa in contanti, come gli elenchi vuoti delle prove 31-41.",
    "* **L'esecuzione**: la decisione alla chiusura, gli ordini all'apertura del giorno di borsa dopo (il simulatore delle prove 31-41); "
    "«comprati meno venduti» si misura da chiusura a chiusura, come nelle prove 39 e 41.",
    "* **I trimestri**: si contano i 32 trimestri dal gennaio 2017 al dicembre 2024 (la strategia c'è dal primo giorno di borsa del 2017; "
    "la condizione delle prove prima, inizio del trimestre non prima del primo giorno della serie, avrebbe tolto il primo per il 1° e il "
    "2 gennaio senza borsa).",
    "* **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza (`METODO.md`, sezione 1); "
    "accanto il valore con tutti i gruppi nella varianza.",
]


# --- il segnale (senza rete) -------------------------------------------------------------------------------------------------------
def un_anno_prima(g: date) -> date:
    """La stessa data un anno prima; il 29 febbraio diventa il 28."""
    try:
        return g.replace(year=g.year - 1)
    except ValueError:
        return g.replace(year=g.year - 1, day=28)


def mese_dopo(g: date) -> tuple[int, int]:
    """(anno, mese) del mese di calendario dopo quello di `g`."""
    return (g.year + 1, 1) if g.month == 12 else (g.year, g.month + 1)


def nel_e_fuori(stacchi: Mapping[str, Iterable[date]], membri: Iterable[str], giorno: date) -> tuple[list[str], list[str]]:
    """Fra i `membri` che pagano (almeno uno stacco dopo la stessa data dell'anno prima e fino al `giorno` compreso), «nel mese» quelli
    con uno stacco nello stesso mese di calendario, un anno prima, del mese dopo il `giorno`; gli altri che pagano sono «fuori mese».
    Chi non paga non è in nessuna delle due. Le date dopo il `giorno` non si guardano. Elenchi in ordine alfabetico."""
    anno, mese = mese_dopo(giorno)
    da = un_anno_prima(giorno)
    nel, fuori = [], []
    for s in sorted(set(membri)):
        passate = [d for d in stacchi.get(s, ()) if da < d <= giorno]
        if not passate:
            continue
        (nel if any(d.year == anno - 1 and d.month == mese for d in passate) else fuori).append(s)
    return nel, fuori


def scelta(nel: list[str], fuori: list[str], minimo: int = MINIMO) -> tuple[list[str], list[str]]:
    """Comprati tutti quelli «nel mese», venduti tutti quelli «fuori mese»; se una parte ha meno di `minimo` titoli, niente."""
    if len(nel) < minimo or len(fuori) < minimo:
        return [], []
    return sorted(nel), sorted(fuori)


def pesi_voluti(alti: list[str], bassi: list[str]) -> dict[str, float]:
    """Metà del conto nei comprati e metà nei venduti, a pesi uguali dentro ogni parte (come `p031.strategia`)."""
    w = {s: 0.5 / len(alti) for s in alti} if alti else {}
    w.update({s: -0.5 / len(bassi) for s in bassi} if bassi else {})
    return w


def giro(prima: Mapping[str, float], dopo: Mapping[str, float]) -> float:
    """La parte del conto che passa di mano: la somma dei cambi di peso, in valore assoluto."""
    return float(sum(abs(dopo.get(s, 0.0) - prima.get(s, 0.0)) for s in set(prima) | set(dopo)))


# --- i dati --------------------------------------------------------------------------------------------------------------------------
def carica_stacchi(simboli: Iterable[str], tipo: str) -> dict[str, list[date]]:
    """Simbolo → le date di stacco dei dividendi in contanti nell'archivio delle azioni societarie (nessun importo)."""
    out = {}
    for s in simboli:
        az = archivio.carica(s, tipo)
        out[s] = sorted(set(az.loc[az["tipo"] == "dividendo", "data"])) if az is not None and not az.empty else []
    return out


def calcola(finta: bool = False) -> dict:
    fini, membri = fine_mese()
    decisioni = [k for k, g in enumerate(fini) if PRIMA_DECISIONE <= g and k + 1 < len(fini)]
    simboli = sorted(set().union(*[membri[fini[k]] for k in decisioni]))
    if finta:
        TIPI.update(raw="1Day_raw", az="azioni", asof=None)
    else:
        scarica(["SPY", "QQQ"])
        scarica(simboli + ["SPY"], TIPI["raw"], TIPI["az"], TIPI["asof"])
    barre, rett, senza = {}, {}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, FINO, TIPI["raw"], TIPI["az"])
        except Exception as e:  # noqa: BLE001 — titolo senza prezzi: si conta
            senza.append(f"{s} ({type(e).__name__})")
    stacchi = carica_stacchi(sorted(rett), TIPI["az"])
    rng = np.random.default_rng(55)
    elenchi, mesi, cambi, giri, conteggi, pagano, saltati = {}, [], [], [], [], [], []
    prima, pesi_prima = (set(), set()), {}
    senza_prezzo = 0
    for k in decisioni:
        g, g_dopo = fini[k], fini[k + 1]
        con_prezzo = [s for s in sorted(membri[g]) if s in rett and g in rett[s].index]
        senza_prezzo += len(membri[g]) - len(con_prezzo)
        nel, fuori = nel_e_fuori(stacchi, con_prezzo, g)
        if finta and nel and fuori:
            x = [str(s) for s in rng.permutation(nel + fuori)]
            nel, fuori = sorted(x[:len(nel)]), sorted(x[len(nel):])
        conteggi.append((g_dopo, len(nel), len(fuori)))
        pagano.append((g.year, (len(nel) + len(fuori)) / len(con_prezzo) if con_prezzo else float("nan")))
        alti, bassi = scelta(nel, fuori)
        elenchi[g] = (alti, bassi)
        pesi = pesi_voluti(alti, bassi)
        giri.append((g_dopo, giro(pesi_prima, pesi)))
        pesi_prima = pesi
        if not alti:
            saltati.append(g_dopo)
            continue
        ra = [ritorno(rett[s], g, g_dopo) for s in alti]
        rb = [ritorno(rett[s], g, g_dopo) for s in bassi]
        mesi.append((g_dopo, float(np.mean(ra) - np.mean(rb))))
        if prima[0]:
            cambi.append((len(set(alti) - prima[0]) / len(alti), len(set(bassi) - prima[1]) / len(bassi)))
        prima = (set(alti), set(bassi))
    usati = set().union(*[set(a) | set(b) for a, b in elenchi.values()])
    b = {s: barre[s] for s in usati}
    base = costi_per(sorted(b), scarti_misurati(ESITO_SCARTI), 1)
    base = {s: replace(cc, prestito_annuo=PRESTITO) for s, cc in base.items()}
    varianti = (("costi", lambda x: x), ("costi doppi", lambda x: x.raddoppiati()), ("senza costi", lambda x: Costi()))
    out = {nome: simula_conto(b, strategia(elenchi), {s: f(base[s]) for s in b}, capitale=CAPITALE, liquida_dopo=LIQUIDA_DOPO,
                              leva_massima=LEVA_PER_IL_CAMBIO) for nome, f in varianti}
    primo = out["costi"].esecuzioni["giorno"].min()
    gg = {kk: rendimenti(vv.valore[vv.valore.index >= primo]) for kk, vv in out.items()}
    return dict(g=gg, out=out, mesi=mesi, cambi=cambi, giri=giri, conteggi=conteggi, pagano=pagano, saltati=saltati,
                senza_prezzo=senza_prezzo, senza=senza, simboli=len(simboli), decisioni=len(decisioni),
                arrotondamento=arrotondamento(elenchi, b, out["costi"].valore))


def arrotondamento(elenchi: dict, barre: dict[str, pd.DataFrame], valore: pd.Series) -> np.ndarray:
    """Da leggere: con azioni intere, per ogni mese con le posizioni, quanti comprati e venduti restano a zero azioni e il peso vero di
    ogni parte (voluto 49%), rifatti come `verso_pesi` con il valore del conto e la chiusura del giorno della decisione."""
    chiusure = {s: pd.Series(df["close"].to_numpy(float), index=controlli.date_ny(df.index)) for s, df in barre.items()}
    righe = []
    for g, (alti, bassi) in elenchi.items():
        if not alti or g not in valore.index:
            continue
        v = float(valore.loc[g])
        riga = []
        for lato in (alti, bassi):
            p = [float(chiusure[s].get(g, np.nan)) for s in lato]
            n = [int(QUOTA_INVESTITA * v * 0.5 / len(lato) / x) if x > 0 else 0 for x in p]      # NaN > 0 è falso
            riga += [sum(q == 0 for q in n), sum(q * x for q, x in zip(n, p) if q) / v]
        righe.append(riga)
    return np.array(righe) if righe else np.full((1, 4), np.nan)


def main(finta: bool = False):
    c = calcola(finta)
    g, r = c["g"], c["out"]["costi"]
    gc = g["costi"]
    a, b = gc.index.min(), gc.index.max()
    ls = np.array([x for _, x in c["mesi"]])
    cambi = np.array(c["cambi"]) if c["cambi"] else np.zeros((1, 2))
    cont = pd.DataFrame(c["conteggi"], columns=["mese", "nel", "fuori"])
    arr = c["arrotondamento"]
    if finta:
        print(f"PROVA LOCALE con il segnale mescolato (non è il risultato): Sharpe {sr(gc):.2f}, senza costi {sr(g['senza costi']):.2f}, "
              f"ordini {len(r.esecuzioni)}, rifiutati {r.rifiutati}, liquidati {len(r.liquidati)}, commissioni {r.commissioni:,.0f}; "
              f"mesi {len(ls)}, saltati {len(c['saltati'])}; nel mese {cont['nel'].median():.0f}, fuori {cont['fuori'].median():.0f} "
              f"(mediane); senza prezzi {len(c['senza'])}")
        return
    spy = comprare_e_tenere("SPY", a, b)
    miscela = carica_serie()["P025_miscela"]
    salva_serie("P055_mese_del_dividendo", gc)
    comuni = miscela.index.intersection(gc.index)
    salva_serie("P055_miscela", 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni])
    tutte = carica_serie()
    nuova = tutte["P055_miscela"]
    ast = asticella.sharpe_corretto(gc, tutte)
    dal_trimestre = date(a.year, a.month, 1)
    q = [float((1 + gc[(gc.index >= x) & (gc.index < y)]).prod() - 1)
         for x, y in (f["prova"] for f in finestre(date(2016, 1, 1), date(2025, 1, 1), chiuso_dal=date(2025, 1, 1))) if x >= dal_trimestre]
    quota = sum(x > 0 for x in q) / len(q)
    sr_c, sr_2 = sr(gc), sr(g["costi doppi"])
    da_sola = sr_c > sr(spy) and ast["sharpe_corretto"] >= asticella.SOGLIA and sr_2 > 0 and quota >= 0.6
    corr = float(np.corrcoef(miscela.loc[comuni], gc.loc[comuni])[0, 1])
    spy_c = comprare_e_tenere("SPY", comuni.min(), comuni.max())
    t_parte = t_di(gc.to_numpy())
    t_senza = t_di(gc[[not (x.year == 2020 and x.month == 3) for x in gc.index]].to_numpy())
    vinte = campionamento(miscela.loc[comuni], gc.loc[comuni])
    entra = sr(gc.loc[comuni]) > 0 and sr(g["costi doppi"].reindex(comuni).dropna()) > 0 and corr < 0.3 \
        and sr(nuova) > sr(miscela.loc[comuni]) and sr(nuova) > sr(spy_c) and t_parte >= 1.3 and t_senza >= 1.3 and vinte >= 0.8
    anni = (1 + gc).groupby(pd.Index([x.year for x in gc.index])).prod() - 1
    ls_anni = pd.Series(ls, index=[d.year for d, _ in c["mesi"]]).groupby(level=0).mean() if len(ls) else pd.Series(dtype=float)
    prima20 = np.array([x for d, x in c["mesi"] if d.year < 2020])
    dopo20 = np.array([x for d, x in c["mesi"] if d.year >= 2020])
    per_mese = cont.assign(m=cont["mese"].map(lambda d: d.month)).groupby("m")[["nel", "fuori"]].mean()
    pagano = pd.DataFrame(c["pagano"], columns=["anno", "quota"]).groupby("anno")["quota"].mean()
    giri = np.array([x for _, x in c["giri"]])
    costo_tutto = float(out_valore(c, "senza costi") - out_valore(c, "costi"))
    testo = ["# Prova 55 — risultati", "",
             f"Calcolato da `python -m stock.prove.p055` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
             f"`P055_mese_del_dividendo.md` (committate prima). Dal {a} al {b}. Nel conto dell'asticella: {len(tutte)} serie.", "",
             "**Le ambiguità chiuse così** (la lettura più letterale delle regole, scritta prima di vedere il risultato):", "",
             *AMBIGUITA, "",
             f"* Decisioni {c['decisioni']} (fine dicembre 2016 → fine novembre 2024); membri dell'indice nelle decisioni {c['simboli']}, "
             f"senza prezzi {len(c['senza'])}; membri senza il prezzo del giorno, sommati sui mesi, {c['senza_prezzo']}. Mesi senza "
             f"posizioni (una parte sotto i {MINIMO} titoli): {len(c['saltati'])}"
             + (f" ({', '.join(f'{d:%Y-%m}' for d in c['saltati'][:12])})" if c["saltati"] else "") + ".",
             f"* **Quanti titoli**: «nel mese» mediana {cont['nel'].median():.0f} (da {cont['nel'].min()} a {cont['nel'].max()}), «fuori "
             f"mese» mediana {cont['fuori'].median():.0f} (da {cont['fuori'].min()} a {cont['fuori'].max()}). Per mese tenuto, in media "
             "nel/fuori: " + "; ".join(f"{m}: {x.nel:.0f}/{x.fuori:.0f}" for m, x in per_mese.iterrows()) + ".",
             "* **La parte dei membri che pagano** (almeno uno stacco nei 12 mesi prima, per anno della decisione; per vedere i buchi di "
             "Alpaca): " + " ".join(f"{y}: {x:.0%}" for y, x in pagano.items()) + ".",
             f"* **Comprati meno venduti, il mese dopo, prima dei costi: {ls.mean():+.2%} al mese (t {t_di(ls):.2f})**, mesi positivi "
             f"{(ls > 0).mean():.0%} su {len(ls)}; prima del 2020 {prima20.mean():+.2%} (t {t_di(prima20):.2f}), dal 2020 "
             f"{dopo20.mean():+.2%} (t {t_di(dopo20):.2f}). Per anno (media al mese): "
             + " ".join(f"{y}: {x:+.2%}" for y, x in ls_anni.items()) + ".",
             f"* **Quanto cambia il portafoglio**: ogni mese cambia il {cambi[:, 0].mean():.0%} dei comprati e il {cambi[:, 1].mean():.0%} "
             f"dei venduti; la parte del conto che passa di mano (somma dei cambi di peso) {giri.mean():.0%} al mese in media.",
             f"* **I costi pagati**: ordini {len(r.esecuzioni)}, liquidati {len(r.liquidati)}, rifiutati {r.rifiutati}; commissioni "
             f"{r.commissioni:,.0f} dollari, scarto e slittamento {r.costo_scarto:,.0f}; in tutto, con il prestito dei venduti, il conto "
             f"finisce {costo_tutto:,.0f} dollari sotto quello senza costi (capitale {CAPITALE:,.0f}).",
             f"* **Le azioni intere** (da leggere): ogni mese restano a zero azioni in mediana {np.nanmedian(arr[:, 0]):.0f} comprati e "
             f"{np.nanmedian(arr[:, 2]):.0f} venduti (al massimo {np.nanmax(arr[:, 0]):.0f} e {np.nanmax(arr[:, 2]):.0f}); il peso vero "
             f"mediano è {np.nanmedian(arr[:, 1]):.1%} nei comprati e {np.nanmedian(arr[:, 3]):.1%} nei venduti (voluto 49%).", "",
             "| | La strategia | Tenere lo SPY |", "|---|---|---|",
             f"| Guadagno totale senza costi / con i costi / costi doppi | {tot(g['senza costi']):+.1%} / {tot(gc):+.1%} / "
             f"{tot(g['costi doppi']):+.1%} | {tot(spy):+.1%} |",
             f"| **1.** Sharpe annuo con i costi | **{sr_c:.2f}** (senza costi {sr(g['senza costi']):.2f}) | {sr(spy):.2f} |",
             f"| **2.** Sharpe corretto (soglia {asticella.SOGLIA:.2f}) | {ast['sharpe_corretto']:.2f} (lo Sharpe annuo del migliore fra "
             f"prove senza vantaggio {ast['soglia_giornaliera'] * np.sqrt(252):.2f}; gruppi {ast['gruppi']}, di cui "
             f"{ast['gruppi_perdenti']} perdenti fuori dalla varianza; con tutti i gruppi nella varianza {ast['sharpe_corretto_tutti']:.2f}; "
             f"t dello Sharpe {ast['t_sharpe']:.2f}) | — |",
             f"| **3.** Sharpe con i costi doppi (> 0) | {sr_2:.2f} | — |",
             f"| **4.** Trimestri in guadagno (60%) | {sum(x > 0 for x in q)} su {len(q)} ({quota:.0%}) | — |",
             f"| Perdita massima dal picco | {dd(gc):.1%} | {dd(spy):.1%} |",
             f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | — |",
             f"| **Esito da sola** | **{'passa la ricerca' if da_sola else 'bocciata'}** | |", "",
             f"**Per entrare nella miscela** (giorni in comune dal {comuni.min()} al {comuni.max()}): Sharpe della parte "
             f"{sr(gc.loc[comuni]):.2f}, con i costi doppi {sr(g['costi doppi'].reindex(comuni).dropna()):.2f}; correlazione con la "
             f"miscela {corr:.2f} (soglia 0,3); miscela nuova {sr(nuova):.2f} contro {sr(miscela.loc[comuni]):.2f} della miscela e "
             f"{sr(spy_c):.2f} del tenere lo SPY; **t dello Sharpe della parte {t_parte:.2f}, senza marzo 2020 {t_senza:.2f} (soglia 1,3 "
             f"tutti e due)**; **miscela nuova più alta nel {vinte:.0%} dei campionamenti (soglia 80%)**. **Esito: "
             f"{'entra nella miscela (prima il revisore)' if entra else 'non entra'}**", "",
             "Se passa uno dei due esami: revisore separato, poi il periodo chiuso una volta (prima si controlla nel registro la famiglia "
             "«dividendi», prova 40). Nel conto: 2 prove (la strategia e la miscela)."]
    RISULTATI.write_text("\n".join(testo) + "\n")
    print("\n".join(testo[-14:]))


def out_valore(c: dict, nome: str) -> float:
    """Il valore finale del conto di una variante."""
    return float(c["out"][nome].valore.iloc[-1])


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
