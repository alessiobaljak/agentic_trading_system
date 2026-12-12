"""Prova 28: la griglia fra paesi e classi. Elenco esatto delle varianti (scritto prima di ogni calcolo, 12 dicembre 2026). Non legge dati.

Lati: "pari" = comprati i Q migliori e venduti i Q peggiori (metà capitale per lato, lordo 100%);
      "lungo" = comprati i Q migliori, tutto il capitale, nessuna vendita allo scoperto.
Ribilancio mensile (primo giorno di borsa del mese, segnale con la chiusura del giorno prima, ordine alla chiusura del giorno dopo il segnale).
"""
from __future__ import annotations

PAESI = ["EWA", "EWC", "EWD", "EWG", "EWH", "EWI", "EWJ", "EWK", "EWL", "EWM", "EWN", "EWO", "EWP", "EWQ", "EWS", "EWU", "EWW"]  # nati il 18 marzo 1996
ASIA = ["EWJ", "EWH", "EWS", "EWM"]
EUROPA = ["EWG", "EWU", "EWQ", "EWI", "EWP", "EWD", "EWL", "EWO", "EWK", "EWN"]
CLASSI = ["SPY", "TLT", "IEF", "GLD"]
COSTO_LATO = {**{s: 0.0005 for s in PAESI}, **{s: 0.0001 for s in CLASSI}}   # scarto per lato
PRESTITO_ANNUO = 0.03
TASSA_SEC = 0.0000206  # sulle vendite


def griglia() -> list[dict]:
    g: list[dict] = []

    def aggiungi(fam: str, segnale: str, **par):
        nome = f"{fam}|{segnale}|" + "|".join(f"{k}={v}" for k, v in par.items())
        g.append({"famiglia": fam, "nome": nome, "segnale": segnale, **par})

    # A. Tendenza fra paesi (Asness-Moskowitz-Pedersen 2013; Faber 2007): rendimento su K giorni saltando gli ultimi S
    for K, S in [(63, 0), (126, 0), (252, 0), (252, 21)]:
        for Q in (3, 5):
            for lato in ("pari", "lungo"):
                aggiungi("A tendenza fra paesi", f"rend_{K}_{S}", Q=Q, lato=lato)
    # B. Tendenza nel tempo di ogni fondo (Moskowitz-Ooi-Pedersen 2012; Faber 2007): dentro se il segnale è positivo, altrimenti fuori (lungo) o corto (pari)
    for regola in ("sopra_media_126", "sopra_media_210", "rend_126_positivo", "rend_252_positivo"):
        for lato in ("lungo", "pari"):   # "pari" qui = lungo se positivo, corto se negativo, ogni fondo con peso uguale
            for cosa in ("cesto_paesi", "SPY"):
                aggiungi("B tendenza nel tempo", regola, lato=lato, cosa=cosa)
    # C. Rimbalzo fra paesi: −rendimento su K giorni, tenuta H giorni (ribilancio ogni H giorni, non mensile)
    for K in (5, 21):
        for H in (5, 21):
            for Q in (3, 5):
                aggiungi("C rimbalzo fra paesi", f"meno_rend_{K}", H=H, Q=Q, lato="pari")
    # D. Paesi a bassa volatilità (Ang e altri 2006; Frazzini-Pedersen 2014): −deviazione standard dei rendimenti su K giorni
    for K in (63, 126, 252):
        for Q in (3, 5):
            for lato in ("pari", "lungo"):
                aggiungi("D bassa volatilita", f"meno_dev_{K}", Q=Q, lato=lato)
    # E. Stagione (Heston-Sadka 2008; Bouman-Jacobsen 2002)
    for Q in (3, 5):
        for lato in ("pari", "lungo"):
            aggiungi("E stagione", "stesso_mese_anni_prima", Q=Q, lato=lato)   # media di r nello stesso mese di calendario degli anni prima, almeno 5 anni
    for cosa in ("SPY", "cesto_paesi"):
        aggiungi("E stagione", "novembre_aprile", cosa=cosa, lato="lungo")      # dentro da novembre ad aprile, fuori da maggio a ottobre
    # F. Effetto della notte americana sui paesi con borsa chiusa (Hamao-Masulis-Ng 1990; Becker-Finnerty-Friedman 1995)
    #    entrata alla chiusura del giorno t, uscita all'apertura del giorno t+1 (solo la notte), ogni giorno
    for universo, lista in (("EWJ", ["EWJ"]), ("asia4", ASIA), ("europa10", EUROPA)):
        for seg in ("rend_spy", "rend_spy_meno_fondo"):   # rendimento di SPY nel giorno t; oppure meno il rendimento del fondo (quota non ancora incorporata)
            for soglia in (0.0, 0.01):
                for lato in ("lungo", "pari"):            # "lungo" = compra se segnale > soglia, altrimenti fuori; "pari" = compra se > soglia, vende se < −soglia
                    aggiungi("F notte americana", seg, universo=universo, soglia=soglia, lato=lato)
    # G. Miscele con obbligazioni e oro (Faber 2007; Antonacci 2014; inverso della volatilità), da 2004-11-19 (nascita di GLD)
    for L in (126, 210):
        aggiungi("G miscele classi", f"faber_5_classi_media_{L}", classi="SPY,cesto_paesi,TLT,IEF,GLD")
    for K in (1, 2):
        for filtro in ("si", "no"):
            aggiungi("G miscele classi", f"migliori_{K}_su_5_rend_252", filtro_positivo=filtro, classi="SPY,cesto_paesi,TLT,IEF,GLD")
    for L in (126, 252):
        aggiungi("G miscele classi", f"doppio_slancio_{L}", classi="SPY,cesto_paesi,IEF")   # SPY o cesto per rendimento relativo; se il migliore è negativo, IEF
    for L in (63, 252):
        aggiungi("G miscele classi", f"inverso_volatilita_{L}", classi="SPY,TLT,GLD")
    # H. Perdenti di lungo periodo (De Bondt-Thaler 1985; Richards 1997): −rendimento su K giorni, K = 3 e 5 anni; da 2001 e 2003
    for K in (756, 1260):
        for Q in (3, 5):
            aggiungi("H inversione lunga", f"meno_rend_{K}", Q=Q, lato="pari")
    # I. Vicinanza al massimo (George-Hwang 2004): chiusura / massimo su 252 giorni
    for Q in (3, 5):
        for lato in ("pari", "lungo"):
            aggiungi("I vicino al massimo", "chiusura_su_max_252", Q=Q, lato=lato)
    # K. Volatilità gestita (Moreira-Muir 2017) su SPY: esposizione = 10% / volatilità su K giorni, tra 0 e 1
    for K in (21, 63):
        aggiungi("K volatilita gestita", f"spy_target10_{K}", cosa="SPY")
    return g


if __name__ == "__main__":
    from collections import Counter

    g = griglia()
    for f, n in sorted(Counter(v["famiglia"] for v in g).items()):
        print(f"{f:28s} {n}")
    print("TOTALE", len(g), "nomi distinti", len({v["nome"] for v in g}), "famiglie", len({v["famiglia"] for v in g}))
