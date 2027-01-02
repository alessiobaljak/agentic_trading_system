"""Il giudizio dell'esame intero per le prove nuove delle azioni. Il proprietario, 31 dicembre 2026: «per quanto riguarda gli anni metti per ora nessuno in perdita»; supera, per ora, l'anno accettato il
29 dicembre («1 anno in perdita lo possiamo accettare»), con cui sono state giudicate le prove dalla 217 alla 285, tranne quelle ancora in calcolo il 31 dicembre (257, 268, 282, 284).
**Dal 2 gennaio 2027 contano gli anni dal 2021** (il proprietario, in chat: «ti ho detto di non perdere negli ultimi 6 anni meglio ancora se dal 2018 , per cui se dal 2021 ad oggi zero anni in rosso di porta in paper demo che mi sembra già un buon campione ... questa è la base di partenza»):
un anno in perdita prima del 2021 si scrive accanto e non boccia. Le prove già giudicate con la regola di prima si rileggono con `ANNI_DAL`.
`prova_001/esame.py` resta com'è (lo usano le prove vecchie e il demo): qui si legge il suo risultato. Gli anni si contano oltre gli interessi sui contanti."""
ANNI_AMMESSI = 0
ANNI_DAL = 2021


def giudizio(risultato: dict, anni_ammessi: int = ANNI_AMMESSI, anni_dal: int = ANNI_DAL) -> dict:
    """risultato = quello che rende esame(..., contanti=..., sharpe_versioni=..., n_versioni=...). Rende {"passa", "motivi", "anni_in_perdita" (dal `anni_dal`), "anni_prima" (in perdita prima: informano), "scritta"}; `scritta` va nel registro così com'è."""
    e = risultato["esame"]
    if not e.get("oltre_i_contanti"): raise ValueError("l'esame va chiamato con contanti=: gli anni si contano oltre gli interessi")
    tutti = list(e["anni_non_positivi"]); anni = [a for a in tutti if int(a) >= anni_dal]; prima = [a for a in tutti if int(a) < anni_dal]; motivi = [m for m in e["motivi"] if not m.startswith("anni non positivi")]
    if len(anni) > anni_ammessi: motivi.append(f"{len(anni)} anni in perdita ({', '.join(map(str, anni))}), al massimo {anni_ammessi}")
    accanto = f" [in perdita prima del {anni_dal}: {', '.join(map(str, prima))}]" if prima else ""
    return {"passa": not motivi, "motivi": motivi, "anni_in_perdita": anni, "anni_prima": prima, "scritta": ("esame intero: passa" if not motivi else "esame intero: no (" + "; ".join(motivi) + ")") + accanto}
