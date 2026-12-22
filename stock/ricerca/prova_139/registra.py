"""Prova 139: scrive in varianti.csv (in sola aggiunta) le 6 varianti, non calcolate perché il controllo dell'archivio è fallito.
Lancio: python3 /home/user/agentic_trading_system/stock/ricerca/prova_139/registra.py"""
from __future__ import annotations
import csv, hashlib, json
from datetime import datetime, timezone
from pathlib import Path

QUI = Path(__file__).resolve().parent
COLONNE = ("ora_utc,prova,variante,parametri,impronta_parametri,scala_di_tempo,commit,seme,giorni,cambi_anno,costi_anno,annuo_conto,"
           "discesa,annuo_spy,discesa_spy,sharpe_oltre_contanti,t_robusto,anni_non_positivi,prob_batte_spy,criterio_proprietario,esame,"
           "esito,note").split(",")
VARIANTI = {"V1": "notizie vecchie: si va contro il movimento", "V2": "notizie nuove: si segue il movimento", "V3": "V1 e V2 insieme",
            "V4": "movimento senza notizia: si va contro", "V5": "SPY 100% più V3", "V6": "SPY 100% più il lato lungo di V1"}


def main():
    f = QUI / "varianti.csv"
    gia = set()
    if f.exists():
        gia = {r["variante"] for r in csv.DictReader(f.open(encoding="utf-8"))}
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, COLONNE)
        if not gia:
            w.writeheader()
        for v, regola in VARIANTI.items():
            if v in gia:
                continue
            p = json.dumps({"variante": v, "regola": regola}, ensure_ascii=False)
            w.writerow({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 139, "variante": v,
                        "parametri": p, "impronta_parametri": hashlib.sha256(p.encode()).hexdigest()[:10],
                        "scala_di_tempo": "giorni di borsa; ordine alla chiusura di d+1; tenuta 5 giorni",
                        "commit": "codice non committato", "seme": 139,
                        "esito": "non eseguita (solo controllo dell'archivio)",
                        "note": "non misurabile: date dei risultati 41 su 100 (servono 90); nessun rendimento calcolato"})


if __name__ == "__main__":
    main()
