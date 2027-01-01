# Prova 002: ambiguità chiuse prima di ogni rendimento

Chiuse il 2027-01-01 10:42 UTC. Nessuna cambia la domanda della prova.

## Letture scelte
1. p = chiusura dell'ultimo minuto presente fra le 10:50 e le 10:59 di New York.
2. Media e deviazione standard (campionaria, divisore n-1) sugli ultimi 20 (60 in B) giorni di `calendario()` che hanno p, oggi escluso. Finché non ce ne sono abbastanza (inizio 2016) non c'è segnale.
3. Entrata: apertura del primo minuto fra 11:01 e 11:10; solo se oggi c'è p e la coppia è senza posizione. Se oggi si esce, si può rientrare nel verso opposto lo stesso giorno.
4. Uscita per ritorno: si controlla solo nei giorni con p. Uscita per durata: al 20° (40° in B) giorno di `calendario()` dopo quello dell'entrata, anche senza p. Si esegue all'apertura del primo minuto dalle 11:01 in poi, anche in un giorno successivo.
5. Il blocco dopo un'uscita per durata cade al primo giorno (quello dell'uscita compreso) con |z| sotto 1. Se ritorno e durata coincidono, vale il ritorno.
6. Valore della posizione = conto alla chiusura del giorno prima dell'entrata. Nessun ritaglio se le perdite portano la leva oltre 5: si scrive la leva davvero raggiunta.
7. Valutazione ogni giorno alla chiusura delle 17:00 di New York della coppia (se il giorno manca, l'ultima). Conversione in dollari con `in_dollari` (chiusura del giorno dell'entrata, del giorno valutato e dell'uscita).
8. Interessi: tutte le notti dei giorni da lunedì a venerdì fra entrata (compresa) e uscita (esclusa), Natale e Capodanno compresi (registrati nel giorno di calendario seguente), sul valore corrente della posizione.
9. Posizioni ancora aperte il 31/12/2024: valutate alla chiusura, con la spesa di uscita addebitata.
10. Calendario dei dati forti: non esiste negli strumenti. Alle 11:01-11:10 di New York non ci sono di norma dati forti o riunioni (dati americani alle 8:30 e alle 10:00, banche centrali d'Europa prima delle 10). Quindi moltiplicatore 1 nel conto giudicato; accanto il conto con differenza e scarto **per 3 su tutti gli ordini** (il caso peggiore). Se cambia l'esito si scrive in cima.

## Dove sta ogni spesa di forex/README.md
| Voce | Dove |
|---|---|
| Differenza fra acquisto e vendita (tabella per coppia, anno, giorno, ora) | `spese.differenza`, metà all'entrata e metà all'uscita, in `prova.py` funzione `conto` |
| Ricarico 0,01% per giro | già dentro `spese.differenza` |
| Scarto 0,002% per ordine | `spese.scarto`, a ogni entrata e uscita, funzione `conto` |
| Notizie forti (per 3) | punto 10 |
| Interessi della notte, margine 0,75%, notte tripla di mercoledì | `spese.notte`, funzione `conto` (nessuna delle cinque coppie ha la tripla di giovedì) |
| Prezzo di vendita | compreso nel conto: una differenza intera per giro, metà per lato |
| Lira turca, Singapore | non riguardano queste coppie |
| Interessi sui contanti fermi | non contati |
| Ordini in attesa | la prova non ne usa |
