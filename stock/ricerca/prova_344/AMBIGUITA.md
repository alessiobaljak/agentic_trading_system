# Prova 344: letture scelte prima di ogni rendimento

Scritto il 1° gennaio 2027 alle 12:52 UTC, prima di calcolare qualunque rendimento della variante (visti: regole, scheda del mercato, codice e intestazioni delle prove 34 e 265; chi ha scritto le regole, che è lo stesso che calcola, conosceva gli anni dell'originale: è detto nelle regole).
La storia di git non è stata letta: la sessione ha detto che le regole sono salvate.

1. **Controllo dell'originale.** Con le spese e le quote intere di questa prova la serie della 34 non può tornare uguale. Il motore di questa prova si fa girare «alla maniera della 34» (quote frazionarie, quota 1 presa al valore del conto del momento, 0,01% per lato più tassa SEC, niente commissione, niente interessi né debito, 2008-2024) e si confronta con la colonna `B premio|R=10|positivo|lungo_o_fuori` di `prova_034/risultati/serie_nette.csv.gz`. Passa se la differenza massima di un giorno è sotto 0,00001 (primo e ultimo giorno esclusi: la 34 non paga l'ingresso e non esegue l'ultimo ordine). Se non passa ci si ferma.
2. **Decisione ed esecuzione.** Alla chiusura di t si decide (q(t), quota in mano e numero di quote col conto e il `Close` di t); l'ordine va alla chiusura di t+1. La banda di 0,10 si guarda alla chiusura di t.
3. **Valore della posizione.** Segue `Adj Close` (i dividendi restano dentro la posizione); le quote comprate o vendute si contano come valore scambiato diviso `Close`.
4. **Tetto del 200%.** All'esecuzione di un ordine il valore dopo l'ordine non supera 2 volte il conto (vale per tutte le versioni; morde solo la V2). Il margine del 30% si controlla ogni chiusura.
5. **Quota intera e conto.** Se il prezzo sale fra t e t+1 la posizione può superare di poco i soldi: la parte in più paga il debito del 6,75%. Nessun margine del 2% (le regole non lo scrivono; il servizio del demo lo usa).
6. **Soldi non investiti.** Rendono il tasso dei contanti del giorno (`contanti.py`), anche la parte non usata quando q è sotto 1.
7. **Partenza.** 10.000 $ alla chiusura del 31/12/2015, con l'ordine deciso il 30/12; le spese d'ingresso cadono sul primo giorno. Lo stesso per 2008-2015 (informazione).
8. **O e Ok** ordinano solo quando il segnale passa da spento ad acceso o viceversa. k = media su tutti i giorni 2016-2024 della quota in mano alla chiusura di V1, divisa la stessa media di O. Nel 2008-2015 si usa lo stesso k.
9. **SPY di confronto**: rendimento totale da `Adj Close`, senza spese (come le prove 34 e 265).
10. **Anni in perdita**: due conti, quello di `esame.py` (media giornaliera oltre i contanti) e quello composto (conto dell'anno meno interessi composti dell'anno). Per il punto 3(d) si guardano tutti e due.
11. **Rimescolato del segnale (punto 4).** Si sposta in cerchio tutta la serie delle decisioni q (dal 30/12/2015) di k giorni, k estratto fra 63 e n−63; il punto 1 si rifà con le spese vere.
12. **Rimescolata la dose (punto 5).** Fra i soli giorni di decisione con q > 0 le quote si spostano in cerchio di k posti, k fra 63 e (giorni accesi − 63); «supera» vuol dire Sharpe oltre i contanti di V1 strettamente più alto.
13. **Probabilità contro lo SPY.** Come la prova 265: la prima è la probabilità che lo Sharpe di V1 superi quello dello SPY, la seconda lo sconto per 3 versioni sulla serie V1 − SPY.
14. **Spese**: 0,0043 $ per azione per lato, SEC 20,60 $ per milione venduto, FINRA 0,000166 $ per azione venduta (al massimo 8,30 $ per ordine). Nessun'altra voce.

## Aggiunta dopo il primo controllo (1° gennaio 2027, 12:53 UTC, ancora prima di ogni rendimento della variante)
**Il controllo del punto 1, com'era scritto, è fallito**: differenza massima di un giorno 0,0000149 contro la soglia 0,00001 (annuo rifatto 13,717% contro 13,715% salvato). La soglia era mia ed era sbagliata: il conto toglie le spese dal capitale e il giorno dopo le fa rendere insieme al resto,
la 34 le sottrae dal rendimento; la differenza è rendimento × spesa (il 13/10/2008: 14,5% × 0,012%). Il controllo diventa in due parti, come nella prova 265: (a) la formula delle spese della 34 (`simula`) sulle posizioni tenute da questo programma deve ridare la colonna salvata a meno di 1e-12
(misurato: 1e-16); (b) la differenza del conto si riporta. Le posizioni sono quindi identiche. Nessuna regola della prova cambia.
