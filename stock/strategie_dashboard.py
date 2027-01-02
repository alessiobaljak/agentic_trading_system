"""Scrive i dati della pagina «Strategie» dell'area Azioni della dashboard.

Legge `stock/ELENCO_PROVE.md` (l'elenco delle prove e la tabella dei numeri 2016-2024) e, dove ci sono, i file
`stock/ricerca/prova_NNN/risultati/chiuso_2025_2026.csv` (il periodo chiuso 2025-2026, aperto prova per prova), e scrive
`dashboard/app/components/stock/strategie.json`, che la pagina `Strategie.tsx` mostra.

Il «capitale» è un'ipotesi di calcolo: 10.000 $ messi dal primo anno coperto dalla prova (al più presto il 1° gennaio 2016) e fatti
crescere componendo i guadagni anno per anno che ci sono. Non è un conto vero.

Si rilancia ogni volta che la tabella cambia:  python3 stock/strategie_dashboard.py
"""
from __future__ import annotations

import csv
import json
import re
from datetime import date
from pathlib import Path

RADICE = Path(__file__).resolve().parent
ELENCO = RADICE / "ELENCO_PROVE.md"
RICERCA = RADICE / "ricerca"
USCITA = RADICE.parent / "dashboard" / "app" / "components" / "stock" / "strategie.json"

ANNI_TABELLA = [str(a) for a in range(2016, 2025)]
CAPITALE = 10_000.0
# Prove con il periodo chiuso calcolato ma bocciato dal revisore: i numeri non si mostrano (109: conto senza margine, poteva andare sotto
# zero; stock/revisioni/2026-12-19-prova-109.md).
NON_CREDIBILI = {109}

# Dove sono i soldi oggi. Costanti scritte a mano, con la fonte: cambiano solo con una decisione del proprietario. Il 18 dicembre 2026 il
# proprietario: «fai in modo che ognuno usi 10k al massimo e se serve 13, 88 e 96 rimettili nella demo» (la 13 resta solo nel paper).
DOVE_SONO_I_SOLDI = [
    {"posto": "Conto demo 1 (Alpaca)", "tipo": "demo",
     "cosa": "La regola sul VIX, con una cassa partita da 10.000 $: nello SPY oppure fuori.",
     "prove": [34], "capitale": 10_000, "parti": 1,
     "fonte": "stock/STATO.md, «La regola sul VIX sul conto demo» (13 dicembre 2026); tetto di 10.000 $ del 18 dicembre 2026"},
    {"posto": "Conto demo 2 (Alpaca)", "tipo": "demo",
     "cosa": "Nessuna strategia accesa. Le cinque di prima le ha tolte il proprietario: la 56 il 23 dicembre, la 50, la 88 e la 96 il 31, le feste (20) il 2 gennaio 2027. Il posto è libero per una strategia nuova.",
     "prove": [], "capitale": 0, "parti": 0,
     "fonte": "stock/demo2/README.md e stock/STATO.md (17, 18, 23 e 31 dicembre 2026, 2 gennaio 2027)"},
    {"posto": "Paper a tavolino", "tipo": "paper",
     "cosa": "Solo calcoli, nessun soldo: si segue giorno per giorno. Le altre le ha tolte il proprietario il 31 dicembre 2026 e il 2 gennaio 2027.",
     "prove": [176, 350], "capitale": None, "parti": None,
     "fonte": "stock/paper/README.md"},
]
# Tolte dal paper dal proprietario il 31 dicembre 2026 («Togli dal paper quelle che non battono SPY»; le linee in stock/paper/ordine.py, FERMATE):
# il loro nome in stock/paper/confronto_spy.csv, da cui la dashboard prende il passato contro lo SPY.
TOLTE = {13: "La notte fra azioni", 20: "Le feste di borsa", 35: "Il rimbalzo del Nasdaq", 50: "La paura a breve", 56: "L'incertezza dai giornali",
         60: "Più borsa quando è calma", 61: "Borsa più tendenza", 88: "Titoli di Stato a fine mese", 96: "Fuori quando la borsa è agitata", 116: "Gli acquisti nascosti",
         153: "SPY più titoli di Stato a fine mese"}       # la 153 per gli anni in perdita (2018 e 2022), non per lo SPY
# Le altre versioni che giravano, con le stesse spese (commissione per azione, debito al tasso vero), calcolate il 31 dicembre 2026 prima di toglierle:
# stock/STATO.md, 31/12. La 60 fino a 2 volte pareggia lo SPY; la 13 a leva 2 è senza interessi, come nel paper.
# La 224 (spenta il 2/1/2027): maggio 2016 - novembre 2026, serie di `insieme/risultati_224/`.
TOLTE_VERSIONI = {"224": (0.202, 0.1453, -0.1819, -0.3372), "13x2": (0.0711, 0.1404, -0.350, -0.3372), "60x2": (0.145, 0.145, -0.291, -0.3372), "61veloce": (0.116, 0.1383, -0.257, -0.3372)}

# Le promosse in parole semplici (fonte: sezione «Promosse al paper» di ELENCO_PROVE.md e la tabella delle linee di stock/paper/README.md).
PROMOSSE_SEMPLICI = {
    13: ("La notte fra azioni",
         "Ogni sera 50 azioni comprate e 50 vendute in pari all'asta di chiusura, chiuse all'apertura del giorno dopo."),
    20: ("Le feste di borsa",
         "Tiene lo SPY dai 5 giorni di borsa prima di una festa ai 5 dopo; contanti il resto del tempo."),
    50: ("La paura a breve (VIX a 9 giorni)",
         "Tiene lo SPY, ma esce quando il VIX a 9 giorni supera il VIX normale."),
    56: ("L'incertezza dai giornali",
         "Ogni venerdì esce dallo SPY per una settimana se l'incertezza nei giornali è salita molto in 4 settimane."),
    88: ("Titoli di Stato a fine mese",
         "Tiene i titoli di Stato a 7-10 anni (IEF) negli ultimi 3 giorni di borsa del mese; contanti il resto."),
    96: ("Fuori quando la borsa è agitata",
         "Tiene lo SPY, ma passa ai contanti quando la volatilità dello SPY supera la sua soglia."),
    116: ("Gli acquisti nascosti e le opzioni (DIX e GEX)",
          "Tiene lo SPY fra il 50% e il 125%: meno quando i grandi operatori di opzioni amplificano le mosse, di più quando gli acquisti "
          "nascosti sono alti."),
    153: ("SPY più titoli di Stato a fine mese",
          "Tiene sempre lo SPY intero; negli ultimi 3 giorni di borsa del mese aggiunge titoli di Stato a 7-10 anni (IEF) comprati a debito."),
    176: ("La notte fra azioni con il modello",
          "Ogni sera un modello sceglie 25 azioni da comprare e 25 da vendere allo scoperto fra le 1.500 più scambiate, all'asta di chiusura; tutto chiuso all'asta d'apertura."),
    350: ("La notte con il modello, con più soldi quando c'è paura",
          "Gli stessi 25 titoli comprati e 25 venduti ogni sera della notte con il modello, ma con più soldi quando il VIX è sopra il suo valore tipico: da una volta a 1,9 volte."),
    224: ("Le strategie del paper in un conto solo",
          "Undici strategie della borsa sullo stesso conto: otto sempre, con un ottavo ciascuna, e tre di pochi giorni aggiunte con un terzo solo nei loro giorni."),
}
# «Da sapere»: il primo avviso di ogni voce in «Da guardare prima di fidarsi» (ELENCO_PROVE.md), riscritto senza sigle. Per la 13 il primo
# punto è una correzione del revisore, non un avviso: si prende quello sugli anni negativi.
DA_SAPERE = {
    350: "In perdita nel 2018 (−2,9%). È soprattutto più leva: una somma fissa di 1,44 volte avrebbe reso uguale scendendo meno, e senza il 2020 e il 2021 rende poco più della borsa. Con 0,01% di spesa in più per ordine il 2025-2026 scende da 18,1% a 12,4% l'anno. Con soldi veri le aste chiedono 30.000 $.",
    224: "Nel 2016-2024 ha passato 7 condizioni su 8: il 2025-2026 è stato aperto per decisione del proprietario. Il vantaggio sullo SPY non si distingue ancora dal caso, e nel 2008 la stessa costruzione sarebbe scesa del 48%.",
    176: "In perdita nel 2018 (−5,8%) con le commissioni vere. Vale solo con le aste di borsa, che in Alpaca chiedono 30.000 $ e 0,4 centesimi per azione: con queste spese il 2025-2026 fa 12,4% l'anno contro 11,9% dello SPY, e senza il 2020 e il 2021 rende meno dello SPY.",
    13: "Tolti gli interessi dei contanti, il 2019 e il 2023 sono negativi; i costi sono quelli misurati fino al 2024.",
    20: "I numeri sono veri, ma è la migliore di 556 versioni e prima del 2016 l'effetto non c'era: può essere fortuna.",
    50: "Batte la borsa di un soffio nel 2016-2024 (0,742 contro 0,734); il 2026 è solo +0,4%.",
    56: "Bocciata dal revisore il 23/12/2026: usava dati corretti dopo; con quelli di allora rende meno della borsa per lo stesso rischio.",
    88: "Rende poco (+4,4% l'anno) e nel 2025-2026 è stata in posizione solo 69 giorni: risultato fragile.",
    96: "Nel 2022 −19,3%; fa quasi come la regola sul VIX e la 56: aggiunge poco.",
    153: "Il guadagno in più è piccolo: circa 1,2 punti l'anno nel 2016-2024 con i costi veri, quasi zero nel 2025-2026. Usa quasi tutta la leva permessa.",
    116: "Batte la borsa di poco nel 2016-2024 (0,79 contro 0,75) e solo grazie al 2016-2019; nel 2022 −27,8% contro −18,2% della borsa.",
}


def numero_it(testo: str) -> float | None:
    """«+2,4%» → 2.4; «-0,0» → -0.0; vuoto o «—» → None."""
    t = testo.strip().replace("%", "").replace("+", "").replace("−", "-").replace(".", "").replace(",", ".")
    if not t or t in {"—", "-"}:
        return None
    try:
        return float(t)
    except ValueError:
        return None


def primo_numero(testo: str) -> float | None:
    """Il primo numero della cella («0,30 (borsa 0,44)» → 0.30; «+12,0 (al 30/11)» → 12.0; «non rifatta» → None)."""
    m = re.match(r"\s*([+\-−]?\d[\d.]*(?:,\d+)?)", testo)
    return numero_it(m.group(1)) if m else None


def righe_tabella(testo: str) -> list[list[str]]:
    righe = []
    for riga in testo.splitlines():
        if not riga.startswith("|") or riga.startswith("|---"):
            continue
        righe.append([c.strip() for c in riga.strip().strip("|").split("|")])
    return righe


def leggi_elenco() -> tuple[dict[str, str], dict[int, dict], dict[str, dict], str, list[int]]:
    testo = ELENCO.read_text(encoding="utf-8")
    m = re.search(r"aggiornato al ([^)]+)\)", testo)
    aggiornato_md = m.group(1) if m else ""

    motivi = {}
    for lettera, frase in re.findall(r"^- \*\*([A-F])\. (.+?)\*\*", testo, flags=re.M):
        motivi[lettera] = frase.rstrip(".")

    parte_numeri = testo.split("## I numeri", 1)
    elenco_txt, numeri_txt = parte_numeri[0], (parte_numeri[1] if len(parte_numeri) > 1 else "")

    elenco: dict[int, dict] = {}
    for c in righe_tabella(elenco_txt):
        if len(c) < 4 or not c[0].isdigit():
            continue
        perche = c[3]
        testa = re.split(r"[(;]", perche, maxsplit=1)[0]
        lettere = re.findall(r"\b([A-F])\b", testa)
        elenco[int(c[0])] = {"nome": c[1], "esito": c[2], "perche": perche, "lettere": lettere,
                             "parola_2025_26": c[4] if len(c) > 4 and c[4] not in {"", "—"} else None}

    numeri: dict[str, dict] = {}
    parte_promosse = numeri_txt.split("## Promosse al paper", 1)
    promosse: list[int] = []
    if len(parte_promosse) > 1:
        for c in righe_tabella(parte_promosse[1].split("\n## ", 1)[0]):
            if c and c[0].isdigit():
                promosse.append(int(c[0]))
    for c in righe_tabella(parte_promosse[0]):
        # solo la tabella grande (15 colonne fino al 2024, poi ┃ e le tre degli anni chiusi): le tabelle piccole delle note non sono righe di numeri
        if len(c) < 15 or c[0] in {"#"}:
            continue
        chiave = c[0]
        if chiave.startswith("SPY"):
            chiave = "SPY"
        else:
            m = re.match(r"0*(\d+)", chiave)
            if not m:
                continue
            chiave = str(int(m.group(1)))
        giorni_txt = c[5]
        m_pct = re.match(r"\s*([+\-]?[\d,]+)%", giorni_txt)
        m_n = re.search(r"\((\d[\d.]*) giorni\)", giorni_txt)
        anni = {}
        for i, anno in enumerate(ANNI_TABELLA):
            v = numero_it(c[6 + i]) if len(c) > 6 + i else None
            anni[anno] = v
        numeri[chiave] = {
            "etichetta": c[0],
            "versione": c[1],
            "sharpe": numero_it(c[2]),
            "annuo": numero_it(c[3]),
            "discesa": numero_it(c[4]),
            "giorni_guadagno": numero_it(m_pct.group(1)) if m_pct else None,
            "giorni_n": int(m_n.group(1).replace(".", "")) if m_n else None,
            "giorni_nota": (re.search(r"\(([^)]*)\)", giorni_txt).group(1) if not m_n and "(" in giorni_txt else None),
            "anni": anni,
            # gli anni chiusi, visti dopo: dopo la colonna ┃ (2025, 2026, Sharpe 2025-26 oltre i contanti); testo com'è scritto in tabella
            "chiuso_2025": primo_numero(c[16]) if len(c) > 16 else None,
            "chiuso_2026": primo_numero(c[17]) if len(c) > 17 else None,
            "chiuso_sharpe": primo_numero(c[18]) if len(c) > 18 else None,
            "chiuso_testo": c[18] if len(c) > 18 else None,
        }
    return motivi, elenco, numeri, aggiornato_md, promosse


def leggi_chiusi() -> tuple[dict[int, dict], dict]:
    chiusi: dict[int, dict] = {}
    spy: dict = {}
    for f in sorted(RICERCA.glob("prova_*/risultati/chiuso_2025_2026.csv")):
        with f.open(encoding="utf-8", newline="") as h:
            for r in csv.DictReader(h):
                m = re.match(r"0*(\d+)", (r.get("prova") or "").strip())
                if not m:
                    m = re.search(r"prova_0*(\d+)", str(f))
                n = int(m.group(1))

                def f_(k: str) -> float | None:
                    v = (r.get(k) or "").strip()
                    try:
                        return float(v)
                    except ValueError:
                        return None

                chiusi[n] = {
                    "versione": (r.get("versione") or "").strip(),
                    "sharpe": f_("sharpe_oltre_contanti"),
                    "annuo": f_("annuo_conto"),
                    "discesa": f_("discesa_max"),
                    "giorni_guadagno": f_("giorni_in_guadagno"),
                    "anno_2025": f_("anno_2025"),
                    "anno_2026": f_("anno_2026"),
                    "spy_sharpe": f_("spy_sharpe_oltre_contanti") if r.get("spy_sharpe_oltre_contanti") else f_("spy_sharpe"),
                    "tipo": (r.get("tipo") or "").strip() or None,
                    "giorni_con_posizione": f_("giorni_con_posizione") if r.get("giorni_con_posizione") else f_("giorni_in_posizione"),
                    "fine": (r.get("fine") or "").strip() or None,
                    "file": str(f.relative_to(RADICE.parent)),
                }
                if n in NON_CREDIBILI:               # numeri del periodo chiuso bocciati dal revisore: non si mostrano
                    for k in ("sharpe", "annuo", "discesa", "giorni_guadagno", "anno_2025", "anno_2026"):
                        chiusi[n][k] = None
                if not spy:
                    spy = {
                        "sharpe": f_("spy_sharpe_oltre_contanti") if r.get("spy_sharpe_oltre_contanti") else f_("spy_sharpe"),
                        "anno_2025": f_("spy_anno_2025") if r.get("spy_anno_2025") else f_("spy_2025"),
                        "anno_2026": f_("spy_anno_2026") if r.get("spy_anno_2026") else f_("spy_2026"),
                        "fine": (r.get("fine") or "").strip() or None,
                    }
    return chiusi, spy


def leggi_tolte() -> list[dict]:
    with (RADICE / "paper" / "confronto_spy.csv").open(encoding="utf-8", newline="") as h:
        righe = {r["strategia"]: r for r in csv.DictReader(h) if r["posto"] == "tolta dal paper"}
    campi = ("annuo", "spy_annuo", "discesa", "spy_discesa")
    return ([{"pagina": str(n), **{k: float(righe[nome][k]) for k in campi}} for n, nome in TOLTE.items()]
            + [{"pagina": p, **dict(zip(campi, v))} for p, v in TOLTE_VERSIONI.items()])


def arrotonda(x: float | None, cifre: int = 2) -> float | None:
    return None if x is None else round(x, cifre)


def capitale(anni: dict[str, float | None]) -> dict:
    """Compone gli anni che ci sono, dal primo coperto; un buco in mezzo ferma il calcolo (non si inventa un anno)."""
    valore, primo, ultimo = CAPITALE, None, None
    for anno in sorted(anni):
        v = anni[anno]
        if v is None:
            if primo is not None:
                break
            continue
        primo = primo or anno
        ultimo = anno
        valore *= 1 + v / 100
    if primo is None:
        return {"iniziale": CAPITALE, "finale": None, "profitto": None, "dal": None, "al": None}
    return {"iniziale": CAPITALE, "finale": round(valore, 2), "profitto": round(valore - CAPITALE, 2), "dal": primo, "al": ultimo}


def voce(n: int | str, nome: str, esito: str, perche: str, lettere: list[str], motivi: dict[str, str],
         num: dict | None, chiuso: dict | None, parola: str | None = None, promossa: bool = False) -> dict:
    """Il 2025-2026 viene dalla tabella di ELENCO_PROVE.md (dove i tipi sono controllati); il csv dà il resto (annuo, discesa, giorni, file)."""
    anni: dict[str, float | None] = {a: (num["anni"].get(a) if num else None) for a in ANNI_TABELLA}
    in_tabella = bool(num and num.get("chiuso_testo") is not None)
    for a in ("2025", "2026"):
        if in_tabella:
            anni[a] = num[f"chiuso_{a}"]
        else:
            anni[a] = arrotonda(chiuso[f"anno_{a}"] * 100, 1) if chiuso and chiuso.get(f"anno_{a}") is not None else None
    sharpe_chiuso = (num["chiuso_sharpe"] if in_tabella else (chiuso or {}).get("sharpe"))
    nota_chiuso = num["chiuso_testo"] if in_tabella and num["chiuso_sharpe"] is None else None
    con_numeri = bool(num and num.get("sharpe") is not None)
    return {
        "numero": n,
        "nome": nome,
        "esito": esito,
        "perche": perche,
        "motivi": [{"lettera": l, "frase": motivi.get(l, "")} for l in lettere],
        "con_numeri": con_numeri,
        "riga_tabella": num["etichetta"] if num else None,
        "versione": num["versione"] if num else None,
        "sharpe": num["sharpe"] if num else None,
        "annuo": num["annuo"] if num else None,
        "discesa": num["discesa"] if num else None,
        "giorni_guadagno": num["giorni_guadagno"] if num else None,
        "giorni_n": num["giorni_n"] if num else None,
        "giorni_nota": num["giorni_nota"] if num else None,
        "anni": anni,
        "parola_2025_26": parola,
        "promossa": promossa,
        "chiuso": None if not chiuso else {
            "versione": chiuso["versione"],
            "sharpe": arrotonda(sharpe_chiuso),
            "spy_sharpe": arrotonda(chiuso.get("spy_sharpe")),
            "tipo": chiuso.get("tipo"),
            "giorni_con_posizione": int(chiuso["giorni_con_posizione"]) if chiuso.get("giorni_con_posizione") is not None else None,
            "nota": nota_chiuso,
            "annuo": arrotonda(chiuso["annuo"] * 100, 1) if chiuso["annuo"] is not None else None,
            "discesa": arrotonda(chiuso["discesa"] * 100, 1) if chiuso["discesa"] is not None else None,
            "giorni_guadagno": arrotonda(chiuso["giorni_guadagno"] * 100, 1) if chiuso["giorni_guadagno"] is not None else None,
            "fine": chiuso["fine"],
            "file": chiuso["file"],
        },
        "capitale": capitale(anni),
    }


def main() -> None:
    motivi, elenco, numeri, aggiornato_md, promosse = leggi_elenco()
    chiusi, spy_chiuso = leggi_chiusi()

    prove = []
    for n in range(1, max(elenco) + 1):
        e = elenco.get(n, {"nome": "(non nell'elenco)", "esito": "—", "perche": "", "lettere": []})
        prove.append(voce(n, e["nome"], e["esito"], e["perche"], e["lettere"], motivi, numeri.get(str(n)), chiusi.get(n),
                          e.get("parola_2025_26"), n in promosse))

    spy_num = numeri.get("SPY")
    spy_c = None
    if spy_chiuso:
        spy_c = {"versione": "SPY tenuto", "sharpe": spy_chiuso.get("sharpe"), "anno_2025": spy_chiuso.get("anno_2025"),
                 "anno_2026": spy_chiuso.get("anno_2026"), "annuo": None, "discesa": None, "giorni_guadagno": None,
                 "fine": spy_chiuso.get("fine"), "file": "(dai file chiuso_2025_2026.csv)"}
    spy = voce("SPY", "La borsa tenuta (SPY, l'indice S&P 500)", "confronto", "", [], motivi, spy_num, spy_c)

    nomi = {p["numero"]: p["nome"] for p in prove}
    promosse_semplici = [
        {"numero": n, "nome": PROMOSSE_SEMPLICI.get(n, (nomi.get(n, ""), ""))[0],
         "cosa": PROMOSSE_SEMPLICI.get(n, ("", ""))[1], "da_sapere": DA_SAPERE.get(n),
         "dove": [d["tipo"] if d["tipo"] == "paper" else "demo 2" for d in DOVE_SONO_I_SOLDI if n in d["prove"]]
         + (["tolta dal paper il 31/12/2026"] if n in TOLTE else [])}
        for n in promosse
    ]
    dove = [dict(d, nomi={str(n): PROMOSSE_SEMPLICI.get(n, (nomi.get(n, ""),))[0] for n in d["prove"]}) for d in DOVE_SONO_I_SOLDI]

    fine_2026 = next((c["fine"] for c in chiusi.values() if c.get("fine")), None) or (spy_chiuso or {}).get("fine")
    dati = {
        "aggiornato": date.today().isoformat(),
        "aggiornato_elenco": aggiornato_md,
        "fonte": "stock/ELENCO_PROVE.md e stock/ricerca/prova_NNN/risultati/chiuso_2025_2026.csv",
        "capitale_ipotesi": CAPITALE,
        "fine_2026": fine_2026,
        "motivi": [{"lettera": k, "frase": v} for k, v in sorted(motivi.items())],
        "promosse": promosse,
        "promosse_semplici": promosse_semplici,
        "dove_sono_i_soldi": dove,
        "tolte": leggi_tolte(),
        "spy": spy,
        "prove": prove,
    }
    USCITA.write_text(json.dumps(dati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    con = sum(p["con_numeri"] for p in prove)
    con_chiuso = sum(p["chiuso"] is not None for p in prove)
    print(f"scritto {USCITA}: {len(prove)} prove, {con} con numeri, {con_chiuso} con il 2025-2026, promosse {promosse}")


if __name__ == "__main__":
    main()
