"""La misura della voce 14 di G1 (le notizie delle monete vendute), secondo `VOCE14_REGOLE.md`, sezione «La misura» (punti 6-9).

Si lancia con: python3 -m research.programma7.misure_g1.voce14_misura
Scrive `voce14_letture/MISURA.md` e `voce14_letture/misura.json`; a schermo al massimo 20 righe.

Non è una prova del registro: applica le regole, non le cambia. Riusa dall'altro script della misura (fatti gravi) solo lo scarico
dei prezzi mark giornalieri di data.binance.vision (con CHECKSUM e impronte), la storia dei commit e le statistiche.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List

from research.notizie.fatti_gravi_misura import (
    CARTELLA_DATI, REPO, leggi_cache_commit, num, ora_primo_commit_con, pct, prepara_dati,
    prezzo_apertura, prima_ora_intera_dopo, salva_cache_commit, soglia_t_anticipata, statistiche,
)

RADICE = Path(__file__).resolve().parents[3]
CARTELLA = RADICE / "research" / "programma7" / "misure_g1" / "voce14_letture"
UTC = timezone.utc
SEME = 0
MATTINE_PIENE = 20
SI_PIENI = 20
MATTINE_ANTICIPATO = 10
SI_ANTICIPATO = 10
SOGLIA_PUNTI = 1.0  # +1 punto
FIAMMATA = 0.10


def leggi_foglio(testo: str) -> List[dict]:
    """Le righe della tabella: moneta, peso (in % del conto, negativo), articoli, giudizio."""
    righe = []
    for riga in testo.splitlines():
        c = [x.strip() for x in riga.split("|")]
        if len(c) > 5 and c[1].endswith("USDT") and c[2].endswith("%"):
            righe.append({"moneta": c[1], "peso": float(c[2].rstrip("%")), "si": c[4].lower().startswith("sì")})
    return righe


def main() -> int:
    cache = leggi_cache_commit()
    mattine: List[dict] = []
    for f in sorted(CARTELLA.glob("2026-*.md")):
        giorno = date.fromisoformat(f.stem)
        righe = leggi_foglio(f.read_text())
        percorso_repo = f"research/programma7/misure_g1/voce14_letture/{f.name}"
        ora, sha = ora_primo_commit_con(percorso_repo, lambda t: True, cache)
        # se il foglio ha più commit, vale quello della lettura (il primo): le correzioni di voce 14 non cambiano i giudizi
        partenza = prima_ora_intera_dopo(ora)
        mattine.append({"giorno": giorno.isoformat(), "commit": sha, "ora_commit": ora.isoformat(),
                        "partenza": partenza, "fine": datetime(giorno.year, giorno.month, giorno.day, tzinfo=UTC) + timedelta(days=1),
                        "righe": righe, "si": sum(1 for r in righe if r["si"])})
    salva_cache_commit(cache)

    # scarico dei prezzi: solo le mattine con almeno un «sì» entrano nel confronto (punto 7)
    richieste = set()
    for m in mattine:
        if m["si"] == 0:
            continue
        for r in m["righe"]:
            for t in (m["partenza"], m["fine"], m["partenza"] + timedelta(hours=24)):
                richieste.add((r["moneta"], t.date()))
    impronte = prepara_dati(richieste)

    risultati: List[dict] = []
    si_tutti: List[dict] = []
    mancanti: List[str] = []
    for m in mattine:
        if m["si"] == 0:
            continue
        monete = []
        for r in m["righe"]:
            p0 = prezzo_apertura(r["moneta"], m["partenza"])
            p1 = prezzo_apertura(r["moneta"], m["fine"])
            p24 = prezzo_apertura(r["moneta"], m["partenza"] + timedelta(hours=24))
            monete.append({**r, "r": (p1 / p0 - 1) if (p0 and p1) else None, "r24": (p24 / p0 - 1) if (p0 and p24) else None})
            if p0 is None:
                mancanti.append(f"{m['giorno']} {r['moneta']}: manca la partenza")
        si = [x for x in monete if x["si"] and x["r"] is not None]
        no = [x for x in monete if not x["si"] and x["r"] is not None]
        completa = bool(si) and bool(no) and all(x["r"] is not None for x in monete if x["si"])
        mattina = {"giorno": m["giorno"], "commit": m["commit"], "partenza": m["partenza"].isoformat(), "fine": m["fine"].isoformat(),
                   "si_scritti": m["si"], "si_con_prezzi": len(si), "no_con_prezzi": len(no), "completa": completa}
        if not si:
            mattina["nota"] = "orizzonte non finito o prezzi mancanti: non conta"
        else:
            media_si = sum(x["r"] for x in si) / len(si)
            media_no = sum(x["r"] for x in no) / len(no)
            mattina.update({
                "media_si": media_si, "media_no": media_no, "differenza": media_si - media_no,
                "si_sopra_10": sum(1 for x in si if x["r"] > FIAMMATA),
                "fiammate_mancate_no": [x["moneta"] for x in no if x["r"] > FIAMMATA],
                "costo_g1_punti": sum(x["peso"] * x["r"] for x in si),
                "monete_si": [{"moneta": x["moneta"], "peso": x["peso"], "r": x["r"], "r24": x["r24"]} for x in si],
                "differenza_24h": (sum(x["r24"] for x in si if x["r24"] is not None) / max(1, sum(1 for x in si if x["r24"] is not None))
                                   - sum(x["r24"] for x in no if x["r24"] is not None) / max(1, sum(1 for x in no if x["r24"] is not None)))
                if all(x["r24"] is not None for x in si) else None,
            })
        risultati.append(mattina)
        si_tutti.extend(mattina.get("monete_si", []))

    valide = [x for x in risultati if x["si_con_prezzi"] > 0]
    diff_punti = [x["differenza"] * 100 for x in valide]
    s = statistiche(diff_punti)
    n_si = sum(x["si_con_prezzi"] for x in valide)
    lette = len(mattine)
    f = min(lette / MATTINE_PIENE, n_si / SI_PIENI, 1.0)
    soglia = soglia_t_anticipata(f, False)
    ok_media = s["media"] is not None and s["media"] >= SOGLIA_PUNTI
    if lette >= MATTINE_PIENE and n_si >= SI_PIENI:
        if ok_media and s["t"] is not None and s["t"] >= 2:
            es = "serve"
        else:
            es = "non serve"
        soglia = 2.0
    elif s["n"] >= MATTINE_ANTICIPATO and n_si >= SI_ANTICIPATO:
        es = "serve subito" if ok_media and s["t"] is not None and s["t"] >= soglia else "in corso"
    else:
        es = "in corso"
    costo_tot = sum(x["costo_g1_punti"] for x in valide)
    fi_si = sum(x["si_sopra_10"] for x in valide)
    fi_no = sum(len(x["fiammate_mancate_no"]) for x in valide)
    esclusi = [x["giorno"] for x in risultati if x["si_con_prezzi"] == 0]
    d24 = [x["differenza_24h"] * 100 for x in valide if x.get("differenza_24h") is not None]
    s24 = statistiche(d24)

    uscita = {
        "regole": "research/programma7/misure_g1/VOCE14_REGOLE.md, punti 6-9 (e la regola del 12 dicembre nel punto 8)",
        "seme": SEME, "generato": datetime.now(UTC).isoformat(timespec="seconds"),
        "mattine_lette": lette, "mattine_con_si_scritto": len([m for m in mattine if m["si"]]),
        "mattine_valide": s["n"], "si_con_prezzi": n_si, "differenza_media_punti": s["media"], "t": s["t"],
        "f": f, "soglia_t_oggi": soglia, "esito": es, "costo_g1_totale_punti": costo_tot,
        "si_sopra_10": fi_si, "fiammate_mancate_fra_le_no": fi_no, "mattine_non_misurabili": esclusi,
        "secondo_orizzonte_24h": s24, "mattine": risultati,
        "impronte_file_usati": impronte,
    }
    (CARTELLA / "misura.json").write_text(json.dumps(uscita, indent=1, ensure_ascii=False, default=str))

    L: List[str] = []
    L.append("# La misura della voce 14 di G1\n")
    L.append(f"Regole: `VOCE14_REGOLE.md`, punti 6-9. Script: `research/programma7/misure_g1/voce14_misura.py`. Generato il {uscita['generato']} UTC. "
             "Prezzi mark a un'ora da data.binance.vision (impronte dei file in `misura.json`).\n")
    L.append(f"**Esito: {es.upper()}.** Mattine lette {lette}; mattine con almeno un «sì» e misura completa {s['n']}; «sì» con la misura completa {n_si}. "
             f"Media delle differenze (sì meno le altre) {num(s['media'])} punti, t {num(s['t'])}, soglia del t di oggi {num(soglia)} "
             f"(f = {num(f)}; da {MATTINE_ANTICIPATO} mattine con un «sì» e {SI_ANTICIPATO} «sì»). Prima di {MATTINE_PIENE} mattine e {SI_PIENI} «sì» non si dice mai «non serve».\n")
    L.append(f"«Sì» salite più del 10%: {fi_si} su {n_si}. Fiammate sopra il 10% fra le «no» delle stesse mattine (mancate): {fi_no}. "
             f"Effetto sul conto di G1 delle monete «sì» (somma peso × rendimento, in punti del conto; negativo = perdita per G1): {costo_tot:+.2f} punti.\n")
    L.append(f"Secondo orizzonte, solo descrittivo (24 ore dalla stessa ora): media delle differenze {num(s24['media'])} punti su {s24['n']} mattine.\n")
    if esclusi:
        L.append(f"Mattine con un «sì» scritto ma non misurabili (orizzonte non finito): {', '.join(esclusi)}.\n")
    L.append("## Ogni mattina con almeno un «sì»\n")
    L.append("Rendimenti dalla partenza (prima ora intera dopo il commit) all'apertura delle 00:00 UTC del giorno dopo. Peso in % del conto.\n")
    L.append("| mattina | «sì» (peso, rendimento) | media «sì» | media altre | differenza (punti) | «sì» sopra +10% | fiammate fra le «no» | effetto su G1 (punti) | differenza a 24 ore |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for x in risultati:
        if x["si_con_prezzi"] == 0:
            L.append(f"| {x['giorno']} | n/c | | | | | | | |")
            continue
        sis = "; ".join(f"{y['moneta'][:-4]} ({y['peso']:.2f}%, {pct(y['r'])})" for y in x["monete_si"])
        fm = ", ".join(m[:-4] for m in x["fiammate_mancate_no"]) or "-"
        d24x = "n/d" if x.get("differenza_24h") is None else f"{x['differenza_24h'] * 100:+.2f}"
        L.append(f"| {x['giorno']} | {sis} | {pct(x['media_si'])} | {pct(x['media_no'])} | {x['differenza'] * 100:+.2f} | "
                 f"{x['si_sopra_10']} | {fm} | {x['costo_g1_punti']:+.2f} | {d24x} |")
    L.append("\n## Come ho letto le regole (scelte da controllare)\n")
    for riga in [
        "Ora di partenza dalla storia vera del repository (`gh api`); la copia locale di git è troncata al 7 dicembre (vedi la misura dei fatti gravi). Per tutte le mattine la partenza è 05:00 UTC.",
        "Rendimento semplice dalla apertura delle 05:00 all'apertura delle 00:00 del giorno dopo; nessuna spesa e nessun Bitcoin tolto (il punto 6 non li prevede). «Le altre monete vendute» = tutte le altre righe del foglio di quella mattina con i prezzi disponibili.",
        "Una mattina conta solo se la fine (apertura delle 00:00 del giorno dopo) esiste nell'archivio: per la lettura dell'11 dicembre serve il file del 12 dicembre, che l'archivio non ha ancora.",
        "Punto 8: «mattine lette» per la soglia anticipata = tutti i fogli letti (19, anche quelli senza «sì» e quello non ancora misurabile); «sì» = coppie moneta-mattina con la misura completa. f = il più piccolo fra mattine lette / 20 e «sì» / 20 (al massimo 1). La condizione di partenza (10 mattine con un «sì» e 10 «sì») si conta sulle mattine misurabili.",
        "t sulle differenze delle mattine (media / (dev standard / radice del numero di mattine)), confrontato con la soglia come numero normale, come scritto.",
        "Effetto su G1 = somma di peso (in % del conto, negativo perché venduta) × rendimento: una moneta venduta che sale dà un numero negativo.",
        "Le mattine del 9 e 10 dicembre non hanno foglio (saltate, non recuperate).",
    ]:
        L.append(f"* {riga}")
    (CARTELLA / "MISURA.md").write_text("\n".join(L) + "\n")

    print(f"voce 14: mattine lette {lette}, mattine misurabili con un sì {s['n']}, «sì» misurati {n_si}")
    print(f"differenza media {num(s['media'])} punti; t {num(s['t'])}; soglia oggi {num(soglia)} (f {num(f)}); esito: {es}")
    print(f"«sì» sopra +10%: {fi_si}; fiammate mancate fra le «no»: {fi_no}; effetto su G1 {costo_tot:+.2f} punti")
    if esclusi:
        print(f"non misurabili: {', '.join(esclusi)}")
    print("scritti: voce14_letture/MISURA.md e misura.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
