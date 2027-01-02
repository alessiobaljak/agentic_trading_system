"""La regola di pietra nel paper (il proprietario, 29 dicembre 2026; `stock/VAULT.md`): una linea nuova entra solo se la sua prova ha passato il 2016-2024, poi il 2025-2026.
Le linee 197 e 208 le ha tolte il proprietario il 29 dicembre, le FERMATE il 31. Le altre di prima della regola sono elencate qui una per una e restano finche' il proprietario non decide. Una linea nuova si aggiunge in PROVA con il numero della sua prova (dalla 212)."""
import json, re
from pathlib import Path

STOCK = Path(__file__).resolve().parents[1]
PRIMA = {"60-V1", "60-V5", "61-V1", "61-V2", "35-IBS-QQQ", "20-vigilia", "50-VIX9D", "56-incertezza", "13-notte", "13-notte+1pb", "13-notte+2pb", "13-notte-L2", "88-IEF-fine-mese", "96-volatilità", "116-DIX-GEX", "153-SPY-IEF",
         "175-T5", "176-T5-medie", "175-176-meta", "176-notte", "176-notte-1pb", "176-notte-spese"}
TOLTE = {"197-dieci", "197-dieci-spese", "197-dieci-netta", "197-dieci-netta-spese", "197-dieci-gratis", "208-soli-comprati"}           # tolte dal proprietario il 29/12/2026 («Si rimuovile»): entrate senza il percorso; restano solo nello storico
# «Togli dal paper quelle che non battono SPY» (il proprietario, 31/12/2026; i numeri in stock/STATO.md): nessuna riga dopo il 30/12/2026, quelle scritte restano nello storico.
# La 153 lo stesso giorno («Spegni tu [...] come da regole»): bocciata dalla regola «nessun anno in perdita» (2018 e 2022), non dallo SPY.
# Il QQQ serviva solo da confronto alla 35. Il conto insieme (224) le ricalcola da solo e il secondo demo non cambia.
FERMATE = {"60-V1", "60-V5", "61-V1", "61-V2", "35-IBS-QQQ", "QQQ", "20-vigilia", "50-VIX9D", "56-incertezza", "13-notte", "13-notte+1pb", "13-notte+2pb", "13-notte-L2", "88-IEF-fine-mese", "96-volatilità", "116-DIX-GEX", "153-SPY-IEF"}
ULTIMA_RIGA = "2026-12-30"
# Linee spente prima della loro prima riga. Vuoto: il conto insieme 224 e' rimasto spento un'ora il 31/12/2026, poi «Ok solo queste 4» (il proprietario): 176, 224, le feste e il VIX.
# 2/1/2027, «Perché chiedi ancora di spegnerle se ti ho già detto la regola! Fallo se queste perdono dal 2021 a oggi» (il proprietario, chat, 2/1/2027): il conto insieme (2022 −10,3%) si spegne prima del suo primo rendimento (era atteso il 4/1).
MAI_PARTITE: set[str] = {"224-insieme"}
CONFRONTI = {"SPY", "SPY-apertura", "QQQ", "SPY-insieme", "224-parti-uguali"}      # le parti uguali della 224 sono un termine di paragone, non una strategia
PROVA: dict[str, int] = {"224-insieme": 224, "350-notte-paura": 350}                                # linea nuova -> numero della prova


class FuoriOrdine(Exception):
    """Una linea vuole entrare nel paper senza aver passato il 2016-2024 e poi il 2025-2026."""


def passata(prova: int, registro: Path | None = None, aperture: Path | None = None) -> bool:
    """Vero se il 2025-2026 della prova e' stato aperto e la sua riga nel registro dice «passa il 2025-2026»."""
    a, g = aperture or STOCK / "ricerca" / "aperture.json", registro or STOCK / "REGISTRO.md"
    if not a.exists() or str(prova) not in json.loads(a.read_text(encoding="utf-8")): return False
    riga = " ".join(r for r in g.read_text(encoding="utf-8").splitlines() if r.startswith(f"| {prova} |"))
    return bool(re.search(r"(?<!non )passa il 2025-2026", riga, re.I)) and not re.search(r"non passa il 2025-2026", riga, re.I)


def controlla(linee, prova=None, **k) -> None:
    prova = PROVA if prova is None else prova
    for l in sorted(set(linee) - PRIMA - CONFRONTI):
        if l not in prova: raise FuoriOrdine(f"la linea {l} non ha una prova in stock/paper/ordine.py (regola di pietra, stock/VAULT.md)")
        if not passata(prova[l], **k): raise FuoriOrdine(f"la linea {l} (prova {prova[l]}) non ha passato il 2025-2026: prima quello, poi il paper (stock/VAULT.md)")
