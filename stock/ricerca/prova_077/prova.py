"""Prova 77: accordi per contanti con i simboli trovati per nome. Regole: REGOLE.md (commit 99409d5).
Prima di ogni calcolo misura la copertura (simboli.py): sotto il 60% degli eventi, o con le due strade d'accordo sotto il 90%, scrive «NON MISURABILE»
e registra le 6 varianti come tali, senza nessun rendimento. Il conto delle 6 varianti (peso min(tetto, L/n), esame con contanti=) NON e' implementato qui:
si scrive solo se la copertura lo permette (non e' successo, vedi RISULTATI.md).
Lancio: python3 -I /home/user/agentic_trading_system/stock/ricerca/prova_077/prova.py"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.prova_077 import simboli as S  # noqa: E402

QUI = Path(__file__).resolve().parent
REGISTRO = S.RIS / "varianti.csv"
COMMIT_REGOLE = "99409d5"
SCALA = "eventi: decisione alla chiusura di D+5, ordine all'apertura di D+6, tenuta massima 180 giorni di borsa; conto sui giorni di borsa (252)"
VARIANTI = {
    1: {"nome": "V1_base_tetto25_L1", "L": 1.0, "tetto": 0.25, "stop": False, "filtro": True},
    2: {"nome": "V2_tetto50_L1", "L": 1.0, "tetto": 0.50, "stop": False, "filtro": True},
    3: {"nome": "V3_tetto15_L1", "L": 1.0, "tetto": 0.15, "stop": False, "filtro": True},
    4: {"nome": "V4_leva2_tetto25", "L": 2.0, "tetto": 0.25, "stop": False, "filtro": True},
    5: {"nome": "V5_stop15", "L": 1.0, "tetto": 0.25, "stop": True, "filtro": True},
    6: {"nome": "V6_controllo_senza_filtro", "L": 1.0, "tetto": 0.25, "stop": False, "filtro": False},
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "accordi",
           "sharpe_oltre_contanti", "annuo_conto_composto", "annuo_oltre_contanti", "discesa_max_conto", "t_robusto", "prob_sconto_N21", "prob_senza_sconto",
           "prob_battere_v6_stessi_pesi", "prob_battere_spy", "anni_non_positivi", "esposizione_media", "esposizione_max", "falliti", "costo_medio_per_accordo", "esito", "note"]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=str(QUI)).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def main() -> None:
    cal = S.P70.calendario()
    ev = S.prepara(cal)
    S.RIS.mkdir(exist_ok=True)
    S.tabella(ev, cal).to_csv(S.RIS / "simboli_eventi.csv", index=False)
    mis, m = S.copertura(ev, cal)
    if mis:
        print("MISURABILE ma il conto delle varianti non e' ancora scritto: fermarsi e segnalare.")
        return
    nota = f"copertura {m['quota']*100:.1f}% (soglia 60%), accordo A/B {m['accordo']*100:.1f}% (soglia 90%): nessun rendimento calcolato"
    for v, p in VARIANTI.items():
        registra({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 77, "variante": p["nome"], "parametri": json.dumps(p, ensure_ascii=False),
                  "impronta_parametri": hashlib.sha1(json.dumps(p, sort_keys=True).encode()).hexdigest()[:10], "scala_di_tempo": SCALA, "commit": commit(),
                  "commit_regole": COMMIT_REGOLE, "seme": "nessuno", "esito": "NON MISURABILE", "note": nota})
    print("NON MISURABILE:", nota)


if __name__ == "__main__":
    main()
