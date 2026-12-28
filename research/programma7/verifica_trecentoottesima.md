# Prova 308: modalità verifica (28 dicembre 2026)

Regole: `TRECENTOOTTESIMA.md` (commit 7e489df). **Nessun rendimento calcolato né guardato; non ho contato le protezioni scattate. Nessuna variante eseguita, nessun commit.**

## Esito
La prova è eseguibile quando la sessione principale avrà chiuso le scelte qui sotto. Due cose non sono nelle regole e servono prima del calcolo: le candele orarie mancano del tutto per 58 monete, e il funding vero manca per 15 eseguiti.

## Cosa ho fatto
* Contati gli eseguiti su `vault.pannello_sviluppo()` (tagliato al 31 dicembre 2024).
* Scaricati dall'archivio pubblico i minuti dei giorni con un possibile eseguito e dei tre dopo: previsti 3.123 file e circa 220 MB; arrivati 3.123, 175 MB, nessuno mancante, tutti con 1.440 minuti. Cartella temporanea fuori dal repository, 32 richieste insieme.
* Letti i filtri di oggi di Binance (elenco pubblico dei contratti).
* Un mio comando è stato bloccato dal controllo automatico: conteneva una ricerca di testo ricorsiva che avrebbe compreso anche la cartella dei dati. Non è stato eseguito; poi ho cercato solo nei file di codice tracciati.

## Conteggi (solo eseguiti)
Monete nate 2021-2024: 310 (le regole dicono 312; la differenza torna con le parti dopo il rilancio di BNX e TLM, che le regole escludono).

| Variante e conto | 2021 | 2022 | 2023 | 2024 | Totale |
|---|---|---|---|---|---|
| A, giorni che toccano il livello | 113 | 28 | 103 | 148 | 392 (scout 393) |
| A, giorni che lo superano di 0,02% | 113 | 28 | 103 | 147 | 391 |
| A, operazioni al minimo (ogni posizione dura 72 ore) | 84 | 20 | 73 | 118 | 295 |
| A, operazioni al massimo (ogni eseguito diventa operazione) | 113 | 28 | 103 | 144 | 388 |
| B, giorni che toccano il livello | 287 | 86 | 266 | 421 | 1.060 (scout 1.062) |
| B, giorni che lo superano di 0,02% | 287 | 84 | 266 | 420 | 1.057 |
| B, operazioni al minimo | 178 | 57 | 180 | 265 | 680 |
| B, operazioni al massimo | 287 | 84 | 266 | 411 | 1.048 |

Minimo e massimo escludono gli ordini che uscirebbero dopo il 31 dicembre 2024 (3 per A, 9 per B). Il numero vero sta in mezzo (le protezioni liberano prima la moneta). A: 182 monete con eseguiti; B: 264. Posizioni insieme: fino a 10; al minimo il tetto salta 0 eseguiti per A e 11 per B.

## Controlli sui dati
* Minuti: copertura 100%. Nel minuto 00:00 il livello è superato in 2 casi (A) e 2 (B); il minuto apre già sopra il livello in 0 e 3 casi.
* Candele orarie: **mancano del tutto per 58 monete** (60 eseguiti di A, 188 di B). Nella finestra dal 3° al 34° giorno ci sono 153.816 ore-moneta su 195.120.
* Funding: regolamenti ogni 8, 4 e 2 ore, senza buchi dove l'archivio c'è. **Manca il dato vero** per la prima vita di ICPUSDT e per le vecchie parti di BNXUSDT e TLMUSDT: 11 eseguiti di A, 15 di B (nel pannello sono stimati).
* Candele giornaliere: buco d'archivio su alcune monete (per esempio GMTUSDT ai primi di aprile 2022), mentre i minuti ci sono.
* Monete con un nome nuovo ma già quotate (ricerca per nome, non completa): DODOXUSDT (A 1, B 2), LUNA2USDT (A 2, B 3), RENDERUSDT (A 0, B 2), POLUSDT (0).
* Contratti che non sono monete: il pannello ne toglie 84; nessun nome sospetto fra i rimasti. Per i simboli spariti dal listino il tipo ufficiale non c'è.
* Ordini minimi (filtri di oggi, 50 USDT a operazione): sotto il minimo di 5 USDT per colpa del passo 3 casi (A) e 4 (B); il passo toglie oltre il 5% della taglia in 23 e 42 casi; senza filtri (moneta tolta) 20 e 67.

## Limite di prezzo di Binance
Il filtro limita gli acquisti **sopra** il prezzo mark (acquisto al massimo mark × 1,15 per la maggior parte delle monete) e le vendite **sotto** (mark × 0,85). Una vendita limite a +25% o +15% sopra è quindi **accettata**. Fonte: `bot/portafoglio/borsa_finta.py` (righe 358-362) e i filtri di oggi. La pagina di documentazione di Binance non si è caricata, e il filtro storico non si conosce: resta da confermare sul conto demo prima di usarla. Non propongo di cambiare la prova.

## Domande aperte, con la scelta proposta
1. **Controllo delle ore a caso: che cosa si confronta?** Proposta: per ogni operazione 200 estrazioni (seme 308) sulla stessa moneta, giorno uniforme fra indice 2 e 30, ora uniforme 0-23, vendita all'apertura dell'ora. L'estrazione numero k di tutte le operazioni fa un campione; si hanno 200 medie nette per operazione; la media vera deve superare il 95° percentile. Costi d'entrata uguali al vero (0,02%, senza scarto): è la scelta severa. Stesse uscite, protezione a 1,30 × prezzo d'entrata, funding vero. Nessun limite di sovrapposizione né di 10 posizioni.
2. **Le ore mancanti di 58 monete: posso scaricare i minuti dal 3° al 34° giorno di tutte le monete con eseguiti?** Proposta: sì, circa 8.700 file e 490 MB, e calcolare sui minuti sia le operazioni vere sia le ore a caso.
3. **Funding mancante (ICP, BNX e TLM vecchie, 15 casi).** Proposta: cercarlo nell'archivio o nell'interfaccia pubblica di Binance (fino al 2024, in cartella temporanea). Se non c'è, funding zero, e accanto la media senza quei casi.
4. **Quando è attivo l'ordine?** Proposta (severa): dal minuto 00:01 alle 23:59. Se il minuto 1 apre già sopra il livello si esegue comunque al livello. Il livello viene dall'apertura della candela giornaliera; senza candela giornaliera non c'è ordine. Nessun arrotondamento al passo di prezzo.
5. **«Supera di almeno 0,02%».** Proposta: massimo del minuto ≥ livello × 1,0002.
6. **Protezione.** Proposta: livello 1,30 × prezzo di vendita, basta toccarlo (massimo del minuto ≥ protezione), prezzo degli scambi e non mark. Nel minuto dell'esecuzione: presa, al livello più 0,04%. Nei minuti dopo: se l'apertura è oltre, apertura più 0,04%. Commissione 0,05%.
7. **Uscita a 72 ore.** Proposta: all'apertura del minuto «minuto d'esecuzione + 4.320». Se manca, ultima chiusura disponibile. Contratto chiuso: ultima chiusura di un minuto con volume.
8. **Nuovo ordine.** Proposta: alle prime 00:00 dopo l'uscita, se l'indice del giorno è ancora fra 2 e 30. Un eseguito saltato per il tetto di 10 è perso; il posto resta occupato fino al minuto d'uscita compreso; a parità di minuto, ordine alfabetico.
9. **Giorni di vita.** Proposta: giorni di calendario dalla prima candela giornaliera, anche se quel giorno è parziale.
10. **Universo.** Proposta: la regola alla lettera (dentro i nomi nuovi di monete vecchie e le vecchie parti dei rilanci, fuori le parti dopo il rilancio), e accanto il risultato senza DODOX, LUNA2, RENDER.
11. **Conto, settimane, esame.** Proposta: settimane lunedì-domenica dal 4 gennaio 2021 al 29 dicembre 2024 (208); ordini solo dal 4 gennaio 2021 al 26 dicembre 2024, così tutto si chiude dentro l'ultima settimana. Conto composto valutato al mercato ogni lunedì alle 00:00, settimane senza posizioni a zero; 5% del valore al minuto dell'esecuzione (posizioni aperte valutate). Esame `asticella.esame` sulle 2 serie settimanali, parte `in_vigore`.
12. **Funding e rendimento per operazione.** Proposta: regolamenti con esecuzione < ora ≤ uscita, sul valore della posizione a quel minuto; netto per operazione in percentuale del valore di vendita.
13. **Liquidazione e taglie minime.** Proposta: margine comune, al massimo 10 posizioni al 5%; si riporta il minimo del conto. Taglie in percentuale senza passo né minimo; i casi sotto il minimo si contano.
14. **Compagna di F5 e «rialzo delle monete piccole».** Le regole non chiedono il giudizio come compagna: proposta, solo descrittivo. Correlazione con `risultati_duecentocinquantasettesima/base_F5.csv.gz` sugli stessi lunedì. Settimane di rialzo: media semplice dei rendimenti settimanali dell'universo di F5 senza Bitcoin ed Ether sopra +5%.

## Cancello proposto (scritto prima dei rendimenti)
* A: almeno 200 operazioni in tutto e almeno 15 in ognuno dei quattro anni.
* B: almeno 400 in tutto e almeno 40 in ognuno dei quattro anni.
* Minuti presenti per almeno il 95% degli eseguiti.
* Altrimenti «inconcludente». I minimi qui sopra stanno sotto i conteggi al minimo della tabella, quindi il cancello dovrebbe passare.

## Tempo
Mio, dopo il via: circa 30-45 minuti (scarico, codice, calcolo, rapporto). Niente lavoro pesante fra le 23:45 e le 01:45 UTC.
