"""Il giudizio dell'esame intero per le prove nuove delle azioni. Il proprietario, 31 dicembre 2026: «per quanto riguarda gli anni metti per ora nessuno in perdita»; supera, per ora, l'anno accettato il
29 dicembre («1 anno in perdita lo possiamo accettare»), con cui sono state giudicate le prove dalla 217 alla 285, tranne quelle ancora in calcolo il 31 dicembre (257, 268, 282, 284).
`prova_001/esame.py` resta com'è (lo usano le prove vecchie e il demo): qui si legge il suo risultato. Gli anni si contano oltre gli interessi sui contanti."""
ANNI_AMMESSI = 0


def giudizio(risultato: dict, anni_ammessi: int = ANNI_AMMESSI) -> dict:
    """risultato = quello che rende esame(..., contanti=..., sharpe_versioni=..., n_versioni=...). Rende {"passa", "motivi", "anni_in_perdita", "scritta"}; `scritta` va nel registro così com'è."""
    e = risultato["esame"]
    if not e.get("oltre_i_contanti"): raise ValueError("l'esame va chiamato con contanti=: gli anni si contano oltre gli interessi")
    anni = list(e["anni_non_positivi"]); motivi = [m for m in e["motivi"] if not m.startswith("anni non positivi")]
    if len(anni) > anni_ammessi: motivi.append(f"{len(anni)} anni in perdita ({', '.join(map(str, anni))}), al massimo {anni_ammessi}")
    return {"passa": not motivi, "motivi": motivi, "anni_in_perdita": anni, "scritta": "esame intero: passa" if not motivi else "esame intero: no (" + "; ".join(motivi) + ")"}
