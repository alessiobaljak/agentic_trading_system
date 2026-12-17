# Prova 90: dopo un grande balzo con notizia continua, senza notizia torna indietro (8-K veri come filtro) (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
Chan 2003, «Stock price reaction to news and no-news: drift and reversal after headlines» (Journal of Financial Economics 70, 223-260): dopo grandi movimenti **con** notizia i prezzi **continuano** (reazione lenta, soprattutto dopo notizie cattive); dopo grandi movimenti **senza** notizia **tornano indietro** (chi ha mosso il prezzo era un bisogno di liquidità, non informazione); l'effetto è soprattutto nelle azioni piccole e poco liquide. Savor 2012, «Stock returns after major price shocks: the impact of information» (JFE 106, 635-659): dopo grandi balzi con rapporti degli analisti c'è continuazione, senza c'è inversione. Nagel 2012 (RFS): il ritorno indietro è il compenso di chi fornisce liquidità. Chi perde dall'altra parte: chi compra in fretta (o vende in fretta) un titolo senza ragione, e chi si aggrappa a una notizia vecchia.
**Cercato nel registro** («Chan», «Savor», «notizie», «8-K», «inversione», 4, 18, 20, 21, 27, 35): la 4 (comprare le azioni scese di più in settimana) e la 18 hanno l'inversione **senza filtro** e perdono per i costi (A); la 20 usa i «giorni di notizia» ricostruiti dal **volume** (la regola dice proprio che erano rumorosi); la 27 usa gli 8-K di allarme come evento, non come filtro del balzo. **Nessuna prova ha usato gli 8-K veri per separare balzi con e senza notizia.** Famiglia nuova: «balzi con e senza notizia».
**Guadagna anche quando la borsa scende?** Sì: in pari (lungo i balzi in giù senza notizia, corto i balzi in su senza notizia, più la parte con notizia nel senso del balzo), coperto con lo SPY sulla differenza; beta da misurare (deve stare fra −0,2 e +0,2).
Stima nostra, non misura: 2-5 punti l'anno in pari se la parte senza notizia regge sulle 500 azioni più scambiate (l'effetto è dichiarato soprattutto nelle piccole, che qui non ci sono: dichiarato), probabilità 0,07; **guadagno atteso circa 0,25, terzo in ordine** (rischio principale: i costi, come per la 4).

## Dati (verificati, nessun rendimento)
`stock/ricerca/dati/p27_sec/sub_*.json.gz` (1.292 società; righe `[modulo, voci, data di deposito, ora di accettazione in UTC, numero]`; esempio controllato: 300 file, 31.162 righe 8-K con tutte le voci, non solo 2.02, dal 2014); `dati/sec_sic.csv`; simboli per CIK `dati/p22_sec/simboli_cik.json`; prezzi `dati_comuni.giornalieri_universo(500)` e `universo_mensile(500)`; SPY `dati/SPY.csv`; contanti `contanti_giornalieri(indice)`. Nessun dato nuovo da scaricare. **Limite scritto (come nella 22)**: solo società quotate oggi, quindi le azioni uscite dalla borsa mancano; il rapporto scrive la quota di azioni-giorno dell'universo con CIK (se sotto il 70% lo scrive in cima) e le azioni senza CIK **non** entrano nei balzi (né con né senza notizia: non si sa).
Tempi: l'ora di accettazione si converte in ora di New York (ora legale compresa). Un deposito conta come notizia del giorno `t` se accettato fra le 16:00 del giorno di borsa prima e le 16:00 del giorno `t` (il segnale si legge alla chiusura di `t`: i depositi dopo le 16:00 non si conoscono ancora e contano per il giorno dopo).
Periodo 2016-2024; nessun dato dal 2025 (`VAULT.md`).

## Segnale e tempi
- Universo: le 500 azioni più scambiate in dollari del mese prima, prezzo minimo 5 dollari (come la 87).
- Rendimento anomalo del giorno `t`: `a_t` = rendimento chiusura-chiusura (aggiustato) meno quello dello SPY. `σ20` = deviazione standard di `a` dei 20 giorni prima.
- **Balzo**: `|a_t| ≥ 4%` **e** `|a_t| ≥ 2,5 × σ20`. **Con notizia**: almeno un 8-K di qualunque voce (esclusa la sola 9.01 e la sola 5.07 «voto degli azionisti»; le voci 2.02 «risultati» contano) accettato nella finestra sopra. **Senza notizia**: nessun 8-K, nessun NT 10-Q o NT 10-K nella finestra.
- Si entra **all'apertura di `t+1`** (nessuno sguardo avanti) e si tiene fino alla chiusura del giorno scritto nella variante. **Senza notizia**: contro il balzo (lungo dopo un balzo in giù, corto dopo uno in su). **Con notizia**: nel verso del balzo.
- Capitale: ogni posizione `min(2,5%, 100%/n_aperte_lato)` del capitale per lato (somma di un lato al massimo 100%); la differenza fra il valore lungo e il corto è coperta con lo SPY all'apertura di ogni giorno.
- Un titolo con un nuovo balzo mentre è già in posizione: la posizione in corso non si cambia e il nuovo segnale non si somma.

## Costi
0,01% per lato a mercato all'apertura + 0,02% di scarto sui titoli (0,01% su SPY) come le prove 4, 31 e 87, più la tassa SEC; prestito del corto 2% l'anno sui titoli e 1% sullo SPY (accanto 0%/3%; nei balzi il prestito vero può costare di più: dichiarato). Accanto, senza giudicare, le celle di scarto misurate dalla prova 30 per le 09:30.

## Varianti (6, tutte e sole queste)
1. **Senza notizia, contro il balzo**, tenuta 5 giorni (dall'apertura di `t+1` alla chiusura di `t+5`).
2. **Con notizia, nel verso del balzo**, tenuta 5 giorni.
3. **Tutte e due insieme** (1 e 2), in pari, quota divisa a metà fra le due.
4. **Senza notizia, solo i balzi in giù** (solo lungo, coperto con lo SPY), tenuta 5 giorni (la gamba che Chan dice più forte).
5. **Senza notizia**, tenuta **2 giorni** (apertura `t+1` - chiusura `t+2`).
6. **Controllo del filtro**: come la 3 ma con la notizia dello **stesso titolo 30 giorni di borsa prima** (stesse regole, finestra spostata): se il filtro conta, questa non deve guadagnare quanto la 3.
Perché 6: senza notizia (1), con notizia (2), insieme (3), solo il lato forte (4), tenuta corta (5), controllo del filtro (6). Soglie (4%, 2,5σ) e tenuta (5) fissate ora dagli studi, nessuna scansione.

## L'esame (2016-2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**. Tipo di serie: **in pari, già oltre i contanti, tipo E**, come la 87. Sharpe, t robusto da 3, probabilità con sconto **N = 9** (6 + le famiglie vicine 4, 20 e 27; accanto, senza giudicare, N = 6 e N = tutte fino alla 88) almeno 0,80; **ogni anno solare positivo**; la 3 sopra la 6 (e la 1 sopra la 2 invertita: il lato senza notizia deve contare); batte lo SPY tenuto con probabilità almeno 0,80 **oppure** la base 20/80 accanto (lettura accanto, la decide la sessione principale).
Accanto, senza giudicare: balzi per anno, con e senza notizia, per lato; guadagno lordo medio per operazione contro i costi; anni 2018, 2020, 2022; beta e correlazione con lo SPY (e nei giorni sotto −2%); rendimento medio a 1, 2, 5, 10 giorni dopo il balzo per le due classi (misura dell'effetto, senza costi); solo il 2016-2019 contro il 2020-2024.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md` (quota di azioni-giorno con CIK, balzi per anno e classe, depositi per ora), test: nessun deposito dopo le 16:00 di `t` nel filtro; entrata all'apertura di `t+1`; conversione dell'ora legale; voci 9.01 sola e 5.07 sola escluse; la copertura SPY pareggia le due gambe; il controllo 6 sposta la finestra di 30 giorni di borsa; nessun dato dal 2025.
