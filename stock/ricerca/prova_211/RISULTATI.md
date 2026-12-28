# Misura 211: esito (28/12/2026, corretto lo stesso giorno dopo il revisore)
`python3 -W ignore -m stock.ricerca.prova_211.misura`, tabella in `risultati/tabella.csv`. 2016-2024, 12 offerte, 168 giorni in tutto (prima era scritto 140: errore).

| Conto da 10.000 $ | l'anno | discesa peggiore |
|---|---|---|
| SPY | 14,4% | −33,7% |
| gruppo del secondo demo (20, 50, 88, 96, leva 2) | 16,6% | −24,0% |
| SPY + scambi (210, V0) | 23,6% | −40,7% |
| **gruppo + scambi** | **24,4%** | **−32,3%** |
| gruppo + scambi, senza McKesson | 27,9% | −26,5% |
| gruppo + scambi, senza Ecolab e Lockheed (le due migliori) | 17,8% | −32,3% |

**Cosa dice, corretto.** Il rendimento batte lo SPY in tutti i casi; la **discesa non peggiore c'è solo se le azioni ricevute si vendono esattamente alla quinta seduta**, cioè il giorno in cui arrivano (`revisioni/2026-12-28-prova-210.md`, conto rifatto esatto):

| Vendita alla | l'anno | discesa (SPY −33,7%) |
|---|---|---|
| 3ª seduta | 26,1% | −26,5% |
| 5ª seduta | 24,1% | −30,4% |
| 6ª seduta | 22,9% | −34,3% |
| 7ª seduta | 22,2% | −37,5% |
| 10ª seduta | 23,0% | −36,8% |

Senza Ecolab e Lockheed la discesa è −33,9% già alla quinta. Quindi l'obiettivo del proprietario **non** si può dire rispettato. Sopra lo SPY in 7 anni su 9 (non nel 2021, 28,4% contro 28,7%, e nel 2022, −20,9% contro −18,2%).
**Cosa non dice.** Non è una prova passata: la 210 non passa la sua lettura, il gruppo è scelto dopo averlo visto, le quote sono quelle del conto della 210. Due offerte (Ecolab e Lockheed) fanno il 66% del vantaggio sullo SPY e l'85% di quello sul gruppo; nel 2006-2015 lo stesso metodo aggiunge solo 1,7 punti l'anno (6 offerte). Il guadagno in dollari è fermo a 99 azioni: con 30.000 $ la 210 scende da 23,6% a 19,2% l'anno.
