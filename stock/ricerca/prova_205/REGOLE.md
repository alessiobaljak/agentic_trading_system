# Misura 205: nel demo la leva col debito o con un fondo già a leva? (scritta il 27/12/2026, prima di guardare il 2025-2026)
**Che cos'è**: nessun segnale nuovo. Le tre parti del secondo demo che comprano lo SPY (20, 50, 96) girano a leva 2 col debito al 6,75%. Lo stesso si ottiene tenendo il 100% in SSO, un fondo che rende due volte lo SPY ogni giorno e paga la leva ai tassi all'ingrosso. La misura dice quale costa meno.
**Già visto**: la 121 ha i numeri del 2016-2024 (20: 20,7%/−26% con SSO contro 18,6%/−27% col debito; 50: 18,1/−32 contro 14,5/−34; 96: 21,3/−37 contro 18,0/−38). Il 2025-2026 con SSO è stato visto solo per la regola sul VIX. Il confronto non è mai stato portato sul demo.

## Conto
Serie nette giornaliere già salvate delle tre strategie nel 2025-2026 (`prova_118/riportato.py` dice quali file). Nei giorni dentro:
* **debito**: 2 × rendimento netto − 6,75% l'anno sui giorni di calendario;
* **SSO**: rendimento di SSO (Yahoo, con le distribuzioni; file già scaricato per l'apertura registrata della 121), con 0,02% per lato all'entrata e all'uscita e la tassa SEC in vendita.
Fuori: zero in tutti e due. Si riporta anche il costo implicito di SSO (2 × SPY − SSO) in percentuale l'anno, il tasso dei buoni a 3 mesi, e quanto costerebbe oggi.

## Lettura
Si propone al proprietario di cambiare la leva del demo se, su tutte e tre le parti e nei due periodi, SSO rende di più del debito con discesa non peggiore di 0,5 punti. Non riguarda la 88 e la 153 (titoli di Stato a 7-10 anni: il fondo a leva doppia UST scambia poco) né i conti da soli contro lo SPY.
