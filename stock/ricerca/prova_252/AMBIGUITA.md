# Prova 252: ambiguità chiuse prima di ogni rendimento

## Scritte il 30 dicembre 2026, 19:48 UTC (nessun rendimento calcolato, nessun prezzo degli eventi letto)

1. Regole salvate in git: controllato solo con lo stato del file (nessuna modifica in sospeso). La storia di git non è stata letta, come chiede l'incarico.
2. Moduli: 8-K e le correzioni 8-K/A che la ricerca restituisce con il filtro «8-K»; i doppi li toglie la regola dei 90 giorni.
3. Testi letti: i documenti che la ricerca a testo trova. Se un deposito con un avviso di rimborso non ha prezzo di conversione o data, si leggono anche gli altri allegati 99 e il documento principale dello stesso deposito.
4. «Entrata alla seconda seduta dopo il deposito»: si contano le sedute la cui apertura (9:30 di New York) viene dopo l'ora di accettazione, e si entra alla seconda (accettato il giorno G prima delle 9:30: G+1; durante o dopo la seduta di G: G+2).
5. «Chiusura del giorno prima del deposito»: chiusura non corretta dell'ultima seduta prima del giorno di accettazione (ora di New York). Si confronta con il prezzo di conversione scritto nel deposito. Alla stessa seduta si misurano i 5 $ e lo scambio medio di 20 giorni.
6. «Data di rimborso fra 10 e 90 giorni»: giorni di calendario dal giorno di accettazione. Se il rimborso cade prima del giorno di entrata, l'evento si scarta.
7. «Azioni ordinarie americane»: fuori fondi quotati, certificati di deposito di società estere (ADR), privilegiate (riconosciuti dal nome nell'elenco di Alpaca).
8. «Un evento per società ogni 90 giorni»: 90 giorni di calendario dal deposito dell'ultimo evento tenuto.
9. Massimo 5 eventi: si tengono in ordine di arrivo (ora di accettazione); chi trova i posti pieni si scarta, non si mette in coda. Un posto liberato alla chiusura di un giorno si riusa dall'apertura del giorno dopo.
10. Il 10% è il 10% del valore del conto all'apertura del giorno di entrata; poi la posizione non si ribilancia; all'uscita il ricavato torna in SPY.
11. V1: chiusura della seduta della data di rimborso; se quel giorno la borsa è chiusa, la prima seduta dopo. Il giorno di entrata è la seduta numero 1; al massimo si esce alla chiusura della numero 40. V2: chiusura della seduta numero 20.
12. Titolo che smette di scambiare prima dell'uscita: si esce all'ultima chiusura disponibile.
13. Entrano i depositi dal 1° gennaio 2016 al 31 dicembre 2024; le posizioni ancora aperte si chiudono alla chiusura del 31 dicembre 2024. Il conto parte in SPY alla chiusura della prima seduta del 2016.
14. SPY: rendimento totale da Yahoo (chiusura corretta); l'apertura corretta è Open × AdjClose / Close. Confronto: SPY comprato e tenuto negli stessi giorni.
15. Frazioni di azione ammesse (Alpaca non accetta frazioni negli ordini d'asta: con 10.000 $ le quote intere cambierebbero poco la parte comprata; non calcolato).
16. Le «due probabilità»: (a) che lo Sharpe del conto sia sopra quello dello SPY (`confronto_spy`), (b) la serie differenza conto meno SPY con lo sconto per le 2 versioni. Tutte e due almeno 0,80.
17. «Coperte»: la serie conto meno SPY (10% sull'azione e 10% tolto allo SPY, per ogni evento). Solo informazione.
18. Rimescolato: universo = azioni con chiusura almeno 5 $ e scambio medio di 20 giorni almeno 2 milioni di $ alla stessa seduta del punto 5, con la tavola `dati/p176d_barre.parquet` (barre corrette, anche di società uscite). «Salto dei 6 mesi»: rendimento delle 126 sedute fino a quella seduta; quinti calcolati ogni volta sull'universo di quel giorno. Azione estratta dallo stesso quinto, con le stesse date di entrata e uscita; seme fisso 252. Se l'azione dell'evento ha meno di 60 sedute di storia, si estrae da tutto l'universo.

## Dove stanno i costi di `stock/README.md`

| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca 0 | nessuna |
| Tassa SEC sulle vendite 20,60 $ per milione | `prova.py`, su ogni vendita (azioni e SPY), per tutto il periodo |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `prova.py`, su ogni vendita |
| Scarto e slittamento | tutti gli ordini sono in asta: 0; il caso senza prezzo d'asta usa la barra e paga 0,02% (le 100 più scambiate e SPY) o 0,05% |
| 0,0043 $ per azione per lato (regole, misura 193) | `prova.py`, su ogni acquisto e vendita, sul numero di azioni ai prezzi non corretti |
| Scoperto, prestito, margine dei corti | non servono: nessun corto |
| Debito 6,75% | non serve: nessun debito (l'azione si compra vendendo SPY) |
| Dividendi | dentro i prezzi corretti (azioni) e nella chiusura corretta di Yahoo (SPY) |
| Interessi sui contanti | il conto non tiene contanti; nell'esame `contanti=` toglie il buono del Tesoro a 3 mesi |

## Scelte e correzioni scritte dopo

### Sul lettore dei testi, prima di ogni rendimento (30 dicembre 2026, fra le 19:50 e le 20:40 UTC)

19. Controllo a mano, primo campione (seme 252, 40 depositi su 1404): 1 classificato male (Hologic, 14/11/2017, avviso perso). Soglia 4: passato. Il lettore è stato comunque migliorato (finestra più larga per la parola «convertible», mesi abbreviati, punti dentro i numeri, «shall serve», tasso di conversione senza «per 1.000 $») e ricontrollato su un secondo campione (seme 253, 40 depositi): 0 classificati male.
20. I due campioni contengono quasi solo depositi senza avviso (3 avvisi su 80). Gli avvisi riconosciuti sono stati scorsi nell'elenco (date, prezzi, inizio del testo), non riletti tutti per intero.
21. La ricerca a testo è quella scritta nelle regole: un avviso che non contiene quelle frasi esatte non si vede.

### Dopo il primo calcolo dei rendimenti (30 dicembre 2026, 20:48 UTC)

22. «Discesa non superiore»: il conto, senza eventi aperti nel marzo 2020, ha la stessa discesa dello SPY e il confronto dipendeva dall'arrotondamento del computer (differenza di 0,0000000000000001). Messa una tolleranza di un miliardesimo. Visto DOPO i risultati: V1 non cambia (passava il punto 1 prima e dopo), il rimescolato passa da 28 a 29 giri su 100 (il punto 3 non passa in tutti e due i casi). Per questo `varianti.csv` ha quattro righe: le due versioni, due volte.
23. Prezzo d'asta usato solo se entro il 5% dalla barra del giorno, altrimenti la barra con lo scarto (mai successo nelle versioni V1 e V2; circa 2% delle operazioni estratte a caso).
24. SPY all'apertura: prezzo di apertura di Yahoo, non l'asta di Alpaca.
