# Prove 199 e 199 bis: uscire dalla notte con un ordine limite al mattino (26/12/2026). **Non passano, strada chiusa**
Regole: `REGOLE.md` (a98ba5ff, prima dello scarico) e `REGOLE_BIS.md` (33e2eefb, dopo i risultati della 199 e prima del nuovo calcolo). 10.000 $, 10 titoli per lato (la V0 della 197), 2.244 notti, 44.880 posizioni, 17 senza barre. Codice `prova.py`, `scarica.py`, `diagnosi.py`; 5 test.

| Rendimento l'anno (discesa) | 2018-2024 | 2025-2026 |
|---|---|---|
| SPY | 13,5% (−33,8%) | 11,9% (−18,8%) |
| Uscita al prezzo ufficiale d'apertura | 47,2% (−11,1%) | 29,0% (−14,9%) |
| **199 bis, V0** (limite al prezzo d'apertura, fino alle 10:30) | **−11,9%** (−61,0%) | **−23,1%** (−44,9%) |
| 199 bis, V1 (fino alle 15:58) | −14,9% | −24,5% |
| 199 bis, V2 (si accontenta dello 0,10% in meno) | −12,7% | −24,5% |
| 199 bis, V3 (chiede lo 0,10% in più) | −9,1% | −23,4% |
| 199, V0 (regola d'esecuzione sbagliata) | −44,6% | −60,7% |

**Lettura della 199 bis, V0**: 1 no; 2 no (−22,4% contro 9,9% senza il 2020 e il 2021); 3 no (1 anno su 7); 4 no (0,000 e 0,002); 5 no; 6 no; 7 sì (0 su 200). Una su sette. Le altre versioni: nessuna delle prime sei. La 199: stessa cosa, 0 anni su 7.

## L'errore della 199
«Prezzo ricevuto: `L`, mai meglio» non è come funziona la borsa: un ordine già eseguibile prende il prezzo di mercato, migliore del limite. Corretto nella 199 bis: la perdita si riduce molto ma resta.

## Perché non funziona
* L'87% degli ordini si esegue, quasi sempre nel primo minuto. Il 13% che resta perde in media il 3,1% (3,7% nel 2025-2026): sono i titoli che scappano. In tutto l'uscita costa 0,21-0,22% a posizione; la notte ne guadagna 0,197% e 0,146%.
* **Il guadagno sta proprio nel prezzo dell'asta d'apertura e si consuma in fretta** (`diagnosi.py`): in media il prezzo va contro di noi dello 0,03% alle 9:32, 0,08% alle 9:45, 0,12% alle 10:30 (2018-2024). Chi esce dopo, comunque esca, trova metà del guadagno.

## Cosa vuol dire
Senza il prezzo ufficiale d'apertura questa strategia non esiste: né a mercato (198), né con ordini limite (199 bis), né tenendo fino a sera (188). Restano il piano con le aste (30.000 $) o la conferma che il piano gratuito esegue a quel prezzo gli ordini in coda.

## Limiti
Denaro e lettera all'invio stimati con una mezza forbice uguale per tutti (0,294%); con le quotazioni vere titolo per titolo i numeri cambierebbero, non l'esito (servirebbe più che dimezzare il costo). Le barre del mattino sono state cancellate dopo il calcolo (si riscaricano in circa 40 minuti).
