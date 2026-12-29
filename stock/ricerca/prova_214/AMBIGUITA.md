# Prova 214: ambiguità chiuse (lettura più ovvia)

Scritte il 2026-12-29 06:58 UTC, prima di ogni calcolo di rendimento.

1. **Azioni ordinarie americane**: simboli di forma normale; fuori i fondi quotati riconosciuti dal nome (stesso filtro di `dati_comuni.universo_mensile`), warrant, unità, diritti, privilegiate, certificati di deposito; serve una società (`legame.attacca()` all'ultima seduta del mese) con un 10-K o 10-Q la cui sede è negli Stati Uniti (`countryba` = US e codice postale di almeno 3 cifre). Una società con più classi conta una volta: la più scambiata.
2. **Ultimo 10-K o 10-Q prima della fine del mese**: moduli 10-K e 10-Q (non le correzioni /A) con `filed` fino all'ultimo giorno del mese, senza limite di età.
3. **Scambio dei 12 mesi prima**: somma dei dollari scambiati nei 12 mesi che finiscono con il mese del segnale (quelli disponibili dal gennaio 2016); il titolo deve avere scambi nel mese del segnale. Prezzo almeno 5 $: chiusura grezza dell'ultima seduta del mese.
4. **Vicini**: società dello stesso universo del mese, stessa zona, gruppo di Fama e French diverso, con il rendimento del mese (chiusura corretta su chiusura corretta del mese prima); almeno 5. La media dell'universo è la media semplice dei rendimenti del mese dell'universo (una costante: non cambia l'ordine).
5. **Quinti**: un quinto (parte intera) dei titoli con segnale; parità risolte dal numero della società.
6. **Calendario**: prima entrata alla chiusura della prima seduta di febbraio 2016; ultima a dicembre 2024, valutata al 31/12/2024. La serie parte dal giorno dopo la prima entrata. Fra un'entrata e l'altra le quote si muovono con i prezzi; SPY torna al 70% a ogni entrata.
7. **Confronto**: SPY comprato e tenuto, barre Alpaca corrette (dividendi dentro), stessi giorni, senza spese.
8. **Spese**: per lato sul controvalore scambiato, 0,02% su SPY e sui titoli fra i 100 primi dell'universo del mese, 0,05% sugli altri; tassa SEC 20,60 $ per milione venduto e FINRA 0,000166 $ per azione venduta (prezzo grezzo), ai valori di `stock/README.md` per tutto il periodo; prestito 3% l'anno sul valore dei corti, su 360 giorni di calendario; il denaro dei corti non rende.
9. **Corti non facili da prestare**: la prestabilità del giorno non è nei dati storici (il segno di Alpaca è quello di oggi e marcherebbe le società uscite): non si esclude nessuno.
10. **Titoli usciti o sospesi**: barre a volume zero buttate; un buco di oltre 10 sedute chiude la serie; la posizione resta all'ultimo prezzo fino all'entrata dopo. Entra solo chi ha una barra il giorno di entrata.
11. **Margine**: controllo ogni giorno con il limite più severo (25% dei lunghi più 100% dei corti, oppure 5 $ a quota se più alto); se si scende sotto lo si scrive e ci si ferma.
12. **Condizione 2**: come nel codice comune delle prove: probabilità che lo Sharpe oltre i contanti superi quello dello SPY più la soglia dello sconto per 2 versioni (`prova_018/conto.soglia_sharpe`). **Condizione 3**: `esame` sulla differenza V1 meno SPY con gli Sharpe delle due differenze.
13. **Segnale rimescolato**: in ogni giro e in ogni mese le zone dell'universo si permutano fra le società (numero per zona e settori identici); seme 214. Si rifanno V1 e V2 con le stesse spese.
14. **Gruppi di Fama e French**: le 12 classi della libreria di French dal codice SIC del deposito usato per la sede.

## Aggiunte del 2026-12-29 07:06 UTC, dopo il controllo dei dati e prima di ogni rendimento

15. **Fonte dei prezzi**: l'elenco di Alpaca e le barre mensili comuni non hanno molte società uscite (per esempio TWTR, ATVI, VMW): con quelle l'universo avrebbe i soli sopravvissuti. Si usa il pannello giornaliero già scaricato che le contiene (`p176d_barre.parquet`: corretto e grezzo, 2016-2024, una colonna per serie), senza le barre a volume zero; i dollari scambiati sono quelli grezzi giorno per giorno. Restano validi i punti 1-14.
16. **Legame**: con le stesse funzioni di `legame.py` (`impronte`, `scegli`, `attacca`) rifatte sulle serie di questo pannello, con i soli moduli degli amministratori fino al 31/12/2024 (i simboli del pannello sono quelli di allora, il legame salvato usa quelli di oggi).
17. **Gennaio 2016**: non c'è la chiusura di dicembre 2015; il rendimento del primo mese del segnale parte dalla prima chiusura disponibile.
