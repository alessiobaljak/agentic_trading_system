# Prova 161: vendere la sera le opzioni che scadono domani (regole scritte prima del calcolo, 24/12/2026)

**Perché dovrebbe rendere**: gli studi trovano che le opzioni perdono valore di notte e nei fine settimana molto più che di giorno (Muravyev e Ni 2020; Jones e Shemesh
2018): chi le vende la sera incassa il premio per il rischio che non si può coprire a mercato chiuso. **Mai provata qui.**
**Dati, prezzi, spese, capitale**: come la 160. Vendita alle 15:55 della seduta prima (parte B dei dati), riacquisto la mattina dopo (parte A). Uno strike fuori dai
dati della mattina vale l'intrinseco più 0,02 $.
**Struttura**: M = call più put allo strike più vicino alle 15:55, scadenza la seduta dopo. Strike venduti a k×M, k: 0 (tutti e due allo strike centrale), 0,5, 1,0,
1,5; ali a 5 o 10 $; lati: put, call, tutti e due. Uscita: 9:35, 10:00, 11:00, 15:50. Niente stop di notte (non si può). Griglia: 4 × 2 × 3 × 4 = 96 versioni.
**V0 fissata prima**: tutti e due i lati, k = 1,0, ali 10 $, uscita 10:00. **V1 scelta**: come nella 160. Contratti: perdita massima al più 10% del capitale, minimo 1.
Si riporta a parte la notte del fine settimana. **Periodo chiuso e lettura**: come la 160.
