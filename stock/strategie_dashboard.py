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
ULTIMA_PROVA = 85


def numero_it(testo: str) -> float | None:
    """«+2,4%» → 2.4; «-0,0» → -0.0; vuoto o «—» → None."""
    t = testo.strip().replace("%", "").replace("+", "").replace("−", "-").replace(".", "").replace(",", ".")
    if not t or t in {"—", "-"}:
        return None
    try:
        return float(t)
    except ValueError:
        return None


def righe_tabella(testo: str) -> list[list[str]]:
    righe = []
    for riga in testo.splitlines():
        if not riga.startswith("|") or riga.startswith("|---"):
            continue
        righe.append([c.strip() for c in riga.strip().strip("|").split("|")])
    return righe


def leggi_elenco() -> tuple[dict[str, str], dict[int, dict], dict[str, dict], str]:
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
        elenco[int(c[0])] = {"nome": c[1], "esito": c[2], "perche": perche, "lettere": lettere}

    numeri: dict[str, dict] = {}
    for c in righe_tabella(numeri_txt):
        if len(c) < 6 or c[0] in {"#"}:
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
        }
    return motivi, elenco, numeri, aggiornato_md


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
                    "fine": (r.get("fine") or "").strip() or None,
                    "file": str(f.relative_to(RADICE.parent)),
                }
                if not spy:
                    spy = {
                        "sharpe": f_("spy_sharpe_oltre_contanti") if r.get("spy_sharpe_oltre_contanti") else f_("spy_sharpe"),
                        "anno_2025": f_("spy_anno_2025") if r.get("spy_anno_2025") else f_("spy_2025"),
                        "anno_2026": f_("spy_anno_2026") if r.get("spy_anno_2026") else f_("spy_2026"),
                        "fine": (r.get("fine") or "").strip() or None,
                    }
    return chiusi, spy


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
         num: dict | None, chiuso: dict | None) -> dict:
    anni: dict[str, float | None] = {a: (num["anni"].get(a) if num else None) for a in ANNI_TABELLA}
    anni["2025"] = arrotonda(chiuso["anno_2025"] * 100, 1) if chiuso and chiuso.get("anno_2025") is not None else None
    anni["2026"] = arrotonda(chiuso["anno_2026"] * 100, 1) if chiuso and chiuso.get("anno_2026") is not None else None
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
        "chiuso": None if not chiuso else {
            "versione": chiuso["versione"],
            "sharpe": arrotonda(chiuso["sharpe"]),
            "annuo": arrotonda(chiuso["annuo"] * 100, 1) if chiuso["annuo"] is not None else None,
            "discesa": arrotonda(chiuso["discesa"] * 100, 1) if chiuso["discesa"] is not None else None,
            "giorni_guadagno": arrotonda(chiuso["giorni_guadagno"] * 100, 1) if chiuso["giorni_guadagno"] is not None else None,
            "fine": chiuso["fine"],
            "file": chiuso["file"],
        },
        "capitale": capitale(anni),
    }


def main() -> None:
    motivi, elenco, numeri, aggiornato_md = leggi_elenco()
    chiusi, spy_chiuso = leggi_chiusi()

    prove = []
    for n in range(1, ULTIMA_PROVA + 1):
        e = elenco.get(n, {"nome": "(non nell'elenco)", "esito": "—", "perche": "", "lettere": []})
        prove.append(voce(n, e["nome"], e["esito"], e["perche"], e["lettere"], motivi, numeri.get(str(n)), chiusi.get(n)))

    spy_num = numeri.get("SPY")
    spy_c = None
    if spy_chiuso:
        spy_c = {"versione": "SPY tenuto", "sharpe": spy_chiuso.get("sharpe"), "anno_2025": spy_chiuso.get("anno_2025"),
                 "anno_2026": spy_chiuso.get("anno_2026"), "annuo": None, "discesa": None, "giorni_guadagno": None,
                 "fine": spy_chiuso.get("fine"), "file": "(dai file chiuso_2025_2026.csv)"}
    spy = voce("SPY", "La borsa tenuta (SPY, l'indice S&P 500)", "confronto", "", [], motivi, spy_num, spy_c)

    fine_2026 = next((c["fine"] for c in chiusi.values() if c.get("fine")), None) or (spy_chiuso or {}).get("fine")
    dati = {
        "aggiornato": date.today().isoformat(),
        "aggiornato_elenco": aggiornato_md,
        "fonte": "stock/ELENCO_PROVE.md e stock/ricerca/prova_NNN/risultati/chiuso_2025_2026.csv",
        "capitale_ipotesi": CAPITALE,
        "fine_2026": fine_2026,
        "motivi": [{"lettera": k, "frase": v} for k, v in sorted(motivi.items())],
        "spy": spy,
        "prove": prove,
    }
    USCITA.write_text(json.dumps(dati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    con = sum(p["con_numeri"] for p in prove)
    con_chiuso = sum(p["chiuso"] is not None for p in prove)
    print(f"scritto {USCITA}: {len(prove)} prove, {con} con numeri, {con_chiuso} con il 2025-2026")


if __name__ == "__main__":
    main()
