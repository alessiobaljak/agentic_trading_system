"""Solo coperture delle voci di bilancio (nessun prezzo, nessun rendimento). Approssimazione: le 1.200 società con più attivo fra i bilanci EDGAR."""
import json
import time
import urllib.error
import urllib.request

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
VOCI = ["LongTermDebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent",
        "LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths", "DebtCurrent", "ConvertibleNotesPayableCurrent",
        "SeniorNotesCurrent", "NotesPayableCurrent", "LoansPayableCurrent", "SecuredDebtCurrent"]


def frame(voce, periodo):
    u = f"https://data.sec.gov/api/xbrl/frames/us-gaap/{voce}/USD/{periodo}.json"
    for giro in range(4):
        time.sleep(2.0 + 90 * giro)
        try:
            dati = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))["data"]
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {}
            if e.code != 429 or giro == 3:
                raise
    return {r["cik"]: r["val"] for r in dati}


if __name__ == "__main__":
    for anno in (2016, 2019, 2023):
        periodi = [f"CY{anno}Q{q}I" for q in (1, 2, 3, 4)]
        attivo = {}
        for p in periodi:
            attivo.update(frame("Assets", p))
        grandi = set(sorted(attivo, key=attivo.get, reverse=True)[:1200])
        unione, riga = set(), []
        for voce in VOCI:
            trovate = set()
            for p in periodi:
                trovate |= set(frame(voce, p))
            trovate &= grandi
            nuove = len(trovate - unione)
            unione |= trovate
            riga.append(f"{len(trovate)}(+{nuove})")
        print(anno, len(grandi), " ".join(riga), "unione", len(unione), flush=True)
