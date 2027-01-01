# Prova 351 — la differenza di prezzo dei contratti a tre mesi come segnale di troppa leva (idea 382)

Scritta da strategy-scout il 1° gennaio 2027, giro delle 20:20, prima di ogni calcolo di rendimento. Dove tace vale `METODO_PROVE.md`.

## Fonte e perché
Schmeling, Schrimpf e Todorov, «Crypto carry», BIS Working Paper 1087, 2023: quando il contratto a scadenza costa molto più del prezzo di oggi è perché molti vogliono comprare a debito e pochi possono stare dall'altra parte; dopo seguono più spesso crolli con chiusure forzate. Chi paga: chi è comprato a leva e viene chiuso.

## Parenti (solo nomi) e domanda diversa
Prova 159 (la stessa differenza incassata come rendimento fisso), prova 139 (posizioni dei gestori sul Bitcoin di Chicago), prove 185 e 197 (folla del funding fra le monete), prova 157 (funding coperto). Qui la differenza del contratto a tre mesi serve a **decidere quando stare venduti su Bitcoin ed Ether**.

## Dati e disponibilità
`lettori.trimestrali(nome, "1h", mercato="cm")` per `BTCUSD_…` ed `ETHUSD_…` (dalla metà del 2020; manca il 28-31 agosto 2023), `lettori.ore` e `lettori.funding` di `BTCUSDT` ed `ETHUSDT`. Niente da scaricare.
Il contratto in moneta è quotato in dollari e il perpetuo in USDT: la piccola differenza fra i due entra nel segnale, si dichiara.

## Universo
BTCUSDT ed ETHUSDT, ognuno con il suo segnale.

## Segnale
1. Ogni giorno d: il contratto a scadenza più vicina con almeno 30 giorni mancanti alle 00:00 di d+1. Differenza annua = (chiusura della candela delle 23:00 del contratto / chiusura della stessa candela del perpetuo − 1) × 365 / giorni mancanti (con i decimali, dalle 00:00 di d+1 alle 08:00 della scadenza).
2. M(d) = media degli ultimi 7 giorni (almeno 5 validi).
3. La domenica: **alta** se M sta sopra il suo 80° percentile degli ultimi 90 giorni (quel giorno compreso, almeno 60 validi); **bassa** se sta sotto il 20°.
Novanta giorni perché conta quanta leva si è accumulata rispetto all'ultimo trimestre, non il livello assoluto, che cambia molto fra un'epoca e l'altra.

## Ordini: entrata, uscita, tipo di ordine, spese
Lunedì all'apertura delle 00:00, a mercato; resta fino al lunedì in cui il segnale cambia. Spese del metodo, funding vero.

## Quote, posti, copertura
50% del conto per Bitcoin e 50% per Ether, pesi rifatti ogni lunedì. Senza segnale la quota resta in contanti.

## Versioni
* **A (principale)**: venduto quando alta, altrimenti contanti.
* **B**: venduto quando alta, comprato quando bassa, altrimenti contanti.
* **C**: comprato quando non è alta, contanti quando alta (il segnale usato solo come freno).

## Casi contati (solo conteggi, 2021-2024)
| settimane | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| Bitcoin alta | 17 | 6 | 25 | 16 |
| Bitcoin bassa | 11 | 20 | 7 | 11 |
| Ether alta | 17 | 2 | 20 | 16 |
| Ether bassa | 13 | 23 | 10 | 8 |

Entrate nello stato «alta» (le operazioni di A): Bitcoin 5, 2, 4, 2; Ether 5, 1, 5, 2. **Pochi casi in tutti gli anni.**

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Bitcoin ed Ether da soli; 200 estrazioni spostando il segnale nel tempo (seme 351); C contro il comprato sempre (metodo, punto 58); netto senza i cinque giorni migliori; entrata un'ora più tardi.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, parte 1, punto 12.

## Che cosa la farebbe fallire
La differenza alta dura mesi mentre il prezzo continua a salire; dopo il 2021 l'ha compressa chi la incassa coprendosi; poche entrate, quindi risultato fatto da due o tre episodi.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio. 
## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Domenica senza segnale** (3 settembre 2023, per il buco del 28-31 agosto): si tiene la posizione della settimana prima; all'inizio, senza un segnale precedente, in contanti. La settimana si conta.
2. **Percentili**: valori di M dei 90 giorni di calendario da d−89 a d, almeno 60 validi, interpolazione lineare, 12 decimali. Alta se strettamente sopra l'80°, bassa se strettamente sotto il 20°.
3. **Giorno non valido**: se manca la candela che apre alle 23:00 del contratto scelto o del perpetuo; non si passa a un altro contratto. M(d) usa d−6…d e vale con almeno 5 validi, anche se manca d. Contratti diversi si mescolano nella media e nel percentile.
4. **Primo ordine**: lunedì 4 gennaio 2021; dall'1 al 3 in contanti.
5. **200 estrazioni**: gli stati delle domeniche spostati in cerchio di un numero intero di settimane, lo stesso per Bitcoin ed Ether, 200 valori diversi fra 1 e N−1 (seme 351), per ogni versione; si riporta quante fanno almeno altrettanto, per conto composto e per Sharpe.
6. **Comprato sempre** (confronto con C): 50% e 50% dal 4 gennaio 2021, pesi rifatti ogni lunedì, stesse spese e funding.
7. **Bitcoin ed Ether da soli**: ognuno con il suo 50%, il resto in contanti.
8. **Entrata un'ora più tardi**: un'ora dopo entrate, uscite e ritocchi; il segnale non cambia.
9. 2018-2020: non si fa (candele a 1 ora di contratti che partono da metà 2020).
