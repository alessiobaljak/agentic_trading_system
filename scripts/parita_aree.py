"""Le tre sessioni (crypto, azioni e, dal 1° gennaio 2027, forex) lavorano allo stesso modo? (il proprietario, 31 dicembre 2026: «le due sessioni crypto e stock devono seguire stessi processi, protocollo, agenti
e modi di lavorare»; `REGOLE_COMUNI.md`, sezioni 5 e 5b). Guarda i fatti nella storia di git, non le intenzioni, e scrive `docs/parita_aree.md`.

Uso: `python3 -m scripts.parita_aree` (ogni lunedì, dopo il confronto e il capitale). Uscita 1 se un'area è fuori regola."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
USCITA = RADICE / "docs" / "parita_aree.md"
GIORNI = 14                                                          # quanto indietro si guardano le prove
GIORNO = 86400

AREE = {
    "crypto": {"incarichi": "research/INCARICHI.md", "domande": "domande/crypto.json", "vault": "research/VAULT.md",
               "blocco_paper": "tests/test_paper_dopo_il_periodo_chiuso.py", "ordini": ["bot"], "revisioni_ordini": ["reviews/reports"]},
    "azioni": {"incarichi": "stock/INCARICHI.md", "domande": "domande/azioni.json", "vault": "stock/VAULT.md",
               "blocco_paper": "stock/paper/ordine.py", "ordini": ["stock/servizio", "stock/demo2", "stock/demo_notte"],
               "revisioni_ordini": ["stock/revisioni/*demo*", "stock/revisioni/*servizio*", "stock/revisioni/*ordine*", "stock/revisioni/*leva*"]},
    "forex": {"incarichi": "forex/INCARICHI.md", "domande": "domande/forex.json", "vault": "forex/VAULT.md",
              "blocco_paper": "forex/ricerca/vault.py", "ordini": ["forex/servizio"], "revisioni_ordini": ["forex/revisioni/*servizio*", "forex/revisioni/*ordini*"]},
}
# finché nel forex non c'è una strategia nel paper, chi lavora su quelle accese non ha niente da fare: si dice, e non è un guaio
SENZA_STRATEGIE = {"forex"} - {a for a in ("forex",) if any((RADICE / a / "paper").glob("*.csv")) or any((RADICE / a / "paper").glob("*.json"))}
ASPETTANO = {"strategy-improver", "strategy-combiner", "gate2-reconciler", "portfolio-allocator"}
# agente -> (ogni quanti giorni al massimo, percorsi delle sue tracce per area); None = si chiama quando serve, si riporta e basta
AGENTI = {
    "chi cerca": (2, {"crypto": ["research/scout"], "azioni": ["stock/ricerca/*/REGOLE.md"], "forex": ["forex/ricerca/*/REGOLE.md"]}),
    "chi calcola": (3, {"crypto": ["research/programma7/RISULTATI_*.md"], "azioni": ["stock/ricerca/*/RISULTATI*.md"], "forex": ["forex/ricerca/*/RISULTATI*.md"]}),
    "backtest-auditor": (None, {"crypto": ["audits/reports"], "azioni": ["stock/revisioni/*prova*.md"], "forex": ["forex/revisioni"]}),
    "strategy-improver": (2, {"crypto": ["research/miglioramenti/LOG.md"], "azioni": ["stock/miglioramenti"], "forex": ["forex/miglioramenti"]}),
    "strategy-combiner": (9, {"crypto": ["research/insieme"], "azioni": ["stock/insieme"], "forex": ["forex/insieme"]}),
    "gate2-reconciler": (9, {"crypto": ["gate2/reports"], "azioni": ["stock/revisioni/*confronto*"], "forex": ["forex/revisioni/*confronto*"]}),
    "portfolio-allocator": (9, {"crypto": ["allocazione/reports"], "azioni": ["stock/revisioni/*capitale*"], "forex": ["forex/revisioni/*capitale*"]}),
    "live-path-reviewer": (None, {"crypto": ["reviews/reports"], "azioni": ["stock/revisioni/*demo*", "stock/revisioni/*servizio*"], "forex": ["forex/revisioni/*ordini*", "forex/revisioni/*servizio*"]}),
}


def git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=RADICE, capture_output=True, text=True, check=True).stdout


def ultimo(percorsi: list, solo_py: bool = False) -> float | None:
    """L'ora dell'ultimo salvataggio che tocca quei percorsi (merge esclusi)."""
    p = [f":(glob){x}/**/*.py" for x in percorsi] + [f":(glob){x}/*.py" for x in percorsi] + [":(exclude,glob)**/test_*.py"] if solo_py else [f":(glob){x}" if "*" in x else x for x in percorsi]
    r = git("log", "-1", "--no-merges", "--format=%ct", "--", *p).strip()
    return float(r) if r else None


def prime_volte(adesso: float) -> dict:
    """Per ogni file aggiunto negli ultimi giorni, l'ora e l'ordine del salvataggio che lo ha portato."""
    out: dict = {}
    ora = n = 0
    for r in git("log", "--reverse", "--no-merges", f"--since={int(adesso - GIORNI * GIORNO)}", "--diff-filter=A", "--name-only", "--format=@%ct", "--",
                 "research/programma7", "stock/ricerca", "stock/insieme", "forex/ricerca").splitlines():
        if r.startswith("@"):
            ora, n = float(r[1:]), n + 1
        elif r:
            out.setdefault(r, (n, ora))
    return out


def regole_prima(file: dict) -> dict:
    """{area: (prove controllate, prove con il risultato salvato prima o insieme alle regole)}."""
    out = {a: ([], []) for a in AREE}
    for f, (n, _) in file.items():
        if (m := re.fullmatch(r"research/programma7/RISULTATI_([A-Z_0-9]+)\.md", f)):
            area, regole, nome = "crypto", f"research/programma7/{m[1]}.md", m[1].lower()
        elif (m := re.fullmatch(r"(stock|forex)/ricerca/prova_(\d+)/RISULTATI\.md", f)):
            area, regole, nome = {"stock": "azioni", "forex": "forex"}[m[1]], f"{m[1]}/ricerca/prova_{m[2]}/REGOLE.md", m[2]
        else:
            continue
        if not (RADICE / regole).exists():
            continue
        out[area][0].append(nome)
        if regole in file and file[regole][0] >= n:                    # regole più vecchie della finestra: salvate prima di sicuro
            out[area][1].append(nome)
    return out


# {strategia: perché resta}: solo quelle che il proprietario ha deciso di tenere, con le sue parole, e quelle su cui ha una domanda aperta
TENUTE_DA_LUI = {"paper_eventi": "2021 −1,2%; «No, Eventi resta accesa», 31 dicembre 2026, 12:30 UTC, dalla dashboard",
                 "224-insieme": "2022 −10,3%; «Ok solo queste 4», 31 dicembre 2026, 13:02 UTC, chat delle azioni (stock/STATO.md)"}
IN_DOMANDA: dict = {}


def anni(serie: dict) -> dict:
    """{anno: guadagno} dai mesi e dai giorni delle due pagine «Mese per mese»."""
    mesi = dict(serie.get("mesi") or {})
    for g, r in (serie.get("giorni") or {}).items():
        mesi[g[:7]] = (1 + mesi.get(g[:7], 0.0)) * (1 + r) - 1
    out: dict = {}
    for m, r in mesi.items():
        out[m[:4]] = out.get(m[:4], 1.0) * (1 + r)
    return {a: v - 1 for a, v in sorted(out.items())}


def accese() -> dict:
    """{area: {strategia in dashboard: i suoi anni}}: quelle dei due elenchi senza le tolte. I demo delle azioni sono solo la prova degli ordini."""
    dati, lib = RADICE / "dashboard" / "app" / "data", RADICE / "dashboard" / "app"
    c, a = (json.loads((dati / f).read_text(encoding="utf-8"))["strategie"] for f in ("storico_mesi.json", "azioni_mesi.json"))
    testo = (lib / "lib" / "strategie.ts").read_text(encoding="utf-8")
    voci = re.split(r"\n  \{\n", testo[testo.index("const DI_PARTENZA"):testo.index("\n];", testo.index("const DI_PARTENZA"))])[1:]
    crypto = {m[1] for v in voci if "tolta: {" not in v and (m := re.search(r"ramo: '([\w/]+)'", v))}
    el = (lib / "components" / "stock" / "elenco.ts").read_text(encoding="utf-8")
    tolte = set(re.findall(r"'([\w-]+)'", re.search(r"const TOLTE = \[(.*?)\]", el, re.S)[1]))
    linee = {p: n for p, n in re.findall(r"paper\('([\w-]+)', '([^']+)'", el)}
    return {"crypto": {n: anni(c[n]) for n in sorted(crypto) if n in c}, "azioni": {n: anni(a[n]) for p, n in linee.items() if p not in tolte and n in a}}


def con_anni_in_perdita() -> dict:
    """{area: {strategia: {anno: perdita}}} delle accese, senza quelle in domanda e quelle tenute da lui."""
    return {a: {n: persi for n, x in s.items() if n not in IN_DOMANDA and n not in TENUTE_DA_LUI and (persi := {k: v for k, v in x.items() if v < 0})} for a, s in accese().items()}


def controlla(adesso: float | None = None) -> tuple[list, list]:
    adesso = adesso or time.time()
    righe, guai = [], []

    def riga(nome: str, esiti: dict) -> None:
        righe.append((nome, *(esiti[a][1] for a in AREE)))
        guai.extend(f"{a}: {nome}: {esiti[a][1]}" for a in AREE if not esiti[a][0])

    prove = regole_prima(prime_volte(adesso))
    riga(f"Regole salvate prima del risultato (ultimi {GIORNI} giorni)",
         {a: (not prove[a][1], f"{len(prove[a][0]) - len(prove[a][1])} prove su {len(prove[a][0])}" + (f"; da guardare: {', '.join(prove[a][1])}" if prove[a][1] else "")) for a in AREE})

    def incarico(a: str) -> tuple:
        f = RADICE / AREE[a]["incarichi"]
        numeri = re.findall(r"[+−-]\s?\d+(?:[.,]\d+)?\s*%", f.read_text(encoding="utf-8")) if f.exists() else []
        return (f.exists() and not numeri, "c'è, senza risultati" if f.exists() and not numeri else "manca" if not f.exists() else f"contiene numeri: {numeri[:3]}")
    riga("Incarichi fissi per chi cerca e chi calcola", {a: incarico(a) for a in AREE})
    riga("Regola di pietra e periodo chiuso scritti", {a: ((x := "OGNI STRATEGIA È INDIPENDENTE" in (RADICE / AREE[a]["vault"]).read_text(encoding="utf-8")), "sì" if x else "no") for a in AREE})
    riga("Il codice ferma il paper prima del periodo chiuso", {a: ((x := (RADICE / AREE[a]["blocco_paper"]).exists()), "sì" if x else "no") for a in AREE})

    esame = (RADICE / "research/programma6/asticella.py").read_text(encoding="utf-8"), (RADICE / "stock/ricerca/giudizio.py").read_text(encoding="utf-8")
    ammessi = {"crypto": 0 if "ogni_anno_positivo" in esame[0] else None, "azioni": int(m[1]) if (m := re.search(r"^ANNI_AMMESSI = (\d+)", esame[1], re.M)) else None}
    ammessi["forex"] = 0 if "if neg: motivi.append(" in (RADICE / "forex/ricerca/esame.py").read_text(encoding="utf-8") else None
    riga("Anni in perdita ammessi nell'esame (il proprietario, 31 dicembre 2026: nessuno)", {a: (ammessi[a] == 0, "nessuno" if ammessi[a] == 0 else f"{ammessi[a]}") for a in AREE})

    persi = {"forex": {}} | con_anni_in_perdita()
    riga("Strategie accese con un anno in perdita (in dashboard, dal 2021)",
         {a: (not persi[a], "nessuna strategia accesa" if a in SENZA_STRATEGIE else "nessuna, oltre a quelle tenute dal proprietario" if not persi[a] else "; ".join(f"{n} ({', '.join(f'{k} {v:+.1%}' for k, v in x.items())})" for n, x in persi[a].items())) for a in AREE})

    def domande(a: str) -> tuple:
        d = json.loads((RADICE / AREE[a]["domande"]).read_text(encoding="utf-8"))
        return (len(d["domande"]) <= 8, f"{len(d['domande'])} aperte, aggiornate il {d['aggiornato'][:10]}")
    riga("Domande per il proprietario in dashboard", {a: domande(a) for a in AREE})

    def ordini(a: str) -> tuple:
        codice, rev = ultimo(AREE[a]["ordini"], solo_py=True), ultimo(AREE[a]["revisioni_ordini"])
        bene = codice is None or (rev is not None and codice <= rev + 6 * 3600)
        return (bene, "nessun codice degli ordini" if codice is None else "ultimo cambio già rivisto" if bene else f"codice cambiato {(codice - (rev or 0)) / GIORNO:.0f} giorni dopo l'ultima revisione")
    riga("Codice degli ordini passato dal revisore", {a: ordini(a) for a in AREE})

    for nome, (massimo, dove) in AGENTI.items():
        esiti = {}
        for a in AREE:
            if a in SENZA_STRATEGIE and nome in ASPETTANO:
                esiti[a] = (True, "non serve ancora")
                continue
            u = ultimo(dove[a])
            g = None if u is None else (adesso - u) / GIORNO
            esiti[a] = (massimo is None or (g is not None and g <= massimo), "mai" if g is None else "oggi" if g < 1 else f"{g:.0f} giorni fa")
        riga(f"{nome}, ultimo lavoro" + (f" (al massimo {massimo} giorni)" if massimo else " (quando serve)"), esiti)
    return righe, guai


def main() -> int:
    righe, guai = controlla()
    t = [f"# Le tre sessioni lavorano allo stesso modo?\n\nGenerato il {time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC da `scripts/parita_aree.py`, ogni lunedì. Regole: `REGOLE_COMUNI.md`, sezioni 5 e 5b.\n",
         "**Tutto in regola.**\n" if not guai else "**Da sistemare:**\n" + "\n".join(f"* {g}" for g in guai) + "\n", "| Punto | Crypto | Azioni | Forex |\n|---|---|---|---|"]
    USCITA.write_text("\n".join(t) + "\n" + "\n".join(f"| {' | '.join(r)} |" for r in righe) + "\n", encoding="utf-8")
    print("\n".join(f"{r[0]}: {' | '.join(r[1:])}" for r in righe))
    print("tutto in regola" if not guai else f"{len(guai)} da sistemare")
    return 1 if guai else 0


if __name__ == "__main__":
    sys.exit(main())
