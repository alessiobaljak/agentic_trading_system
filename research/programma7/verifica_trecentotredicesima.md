# Prova 313: verifica prima del calcolo (30 dicembre 2026)

Regole: `TRECENTOTREDICESIMA.md`, committate nel commit 0a7198f. Nessun rendimento calcolato né guardato, niente dopo il 31 dicembre 2024 nei dati di prezzo usati, nessuna variante registrata, nessun commit.

## Esito
Le regole si eseguono. Restano le scelte elencate sotto, da scrivere in fondo al file di regole («Chiuso prima del calcolo»).
**Cancello:** la variante B ha **29 entrate nel 2022** (sotto 30), quindi per la regola scritta è «non giudicabile»: si calcola e si riporta senza verdetto. La A passa il cancello (minimo 33, nel 2022).

## Candele orarie
* Scaricati dall'archivio pubblico 691 mesi-moneta e 12 giorni (file da 1 ora, impronta di controllo verificata, nessun file mancante), più i mesi di TUSDT, in `research/data/p313/` (fuori da git). Il caricatore ufficiale non è cambiato.
* Monete nate nel 2021-2024 senza nessuna ora in casa: 66 nel pannello (le regole dicono 62, fra quelle ammesse). Dopo lo scarico: **nessuna senza ore**. Mancava del tutto anche una moneta del 2020 (LENDUSDT), ora presente.
* Restano **178 ore mancanti** su 12 monete (2021: 35, 2022: 117, 2023: 26), assenti anche nell'archivio giornaliero.
* 10.909 giorni-moneta a volume zero nel 2021-2024 (contratto fermo, 46 monete).

## Prima candela
* La prima candela del pannello coincide con il primo mese dell'archivio per tutte le 379 monete nate dopo il 1° gennaio 2020 (rilanci esclusi): l'età è quella vera, non l'inizio dei nostri dati.
* Controllo con l'interfaccia pubblica di Binance (solo l'ora della prima candela): 371 uguali, 5 diverse, 3 senza risposta. Le diverse sono ANT, MDT, NU (oggi quel nome è un'azione), ICP (contratto rimesso nel 2022) e ARK (2 ore).
* La data di quotazione di `tipi_contratto.json` non va usata per l'età (diversa di oltre 3 giorni per 13 monete).
* Il pannello parte dal 1° gennaio 2020: le monete nate nel 2019 hanno età troncata, senza effetto (hanno comunque più di 180 giorni nel 2021).

## Conteggi (2021 / 2022 / 2023 / 2024)
| | A | B |
|---|---|---|
| Ordini (ore-moneta), con tetto | 29.467 / 13.295 / 46.610 / 66.382 | 31.122 / 13.376 / 48.572 / 68.122 |
| **Entrate con tetto** | **153 / 33 / 148 / 160** | **80 / 29 / 58 / 81** |
| Entrate senza tetto | uguali | uguali |
| Controllo 1 (oltre 180 giorni, senza tetto) | 1.307 / 581 / 1.083 / 1.943 | 836 / 528 / 224 / 1.003 |
| Controllo 2 (oltre il livello di 0,10%) | 149 / 32 / 145 / 159 | 78 / 29 / 56 / 81 |
| Monete distinte con entrate | 47 / 12 / 71 / 74 | 42 / 14 / 42 / 58 |
| Giorni distinti con entrate | 61 / 26 / 71 / 80 | 34 / 21 / 33 / 37 |
| Ore in cui il tetto ha tolto ordini (ordini tolti) | solo 2024: 271 (621) | solo 2024: 295 (694) |
| Ore con tutti i 20 posti occupati | 0 | 0 |
| Massimo di posizioni insieme | 16 | 16 |
| Ordini non messi perché la chiusura è già sotto il livello | 0 | 11 / 11 / 30 / 0 |

* Ore mancanti con un ordine: 3 (2022). Ordini non messi per candela precedente mancante: 69 (2022). Ore mancanti con posizione aperta: 0.
* Monete sparite con posizione aperta: 0 per A e B; 1 nel controllo 1 di A. Posizioni aperte il 31 dicembre 2024: 0 per A e B; 1 nel controllo 1 di A.
* Entrate senza funding in archivio attorno all'entrata: A 5, B 3 (tutte nel 2021).
* Entrate nell'ora in cui l'apertura è già sotto lo stop: 0 in tutti i casi.
* Monete ammesse per ora: media 4,8, 95° centile 14, massimo 27 (come nelle regole).
* Rilanci: 20 colonne escluse, 10 con dati entro il 2024 (BNX e TLM due ciascuna; le parti vecchie di CTK, CVC, CVX, LIT, MAVIA, SLP).
* Il conteggio di partenza delle regole (A 158 / 37 / 140 / 135; B 83 / 33 / 53 / 70) non coincide: era per moneta-giorno e senza gli scarichi.
* I conteggi dipendono dalle scelte sotto; il calcolo li deve riprodurre.

## Cancello di B nelle letture alternative
B nel 2022 resta 29 con TUSDT, con le parti vecchie dei rilanci dal 2025, e con entrambi. Le scelte non vanno cambiate per arrivare a 30.

## Possibile errore nei dati (da segnalare alla sessione principale)
**TUSDT** (moneta Threshold, contratto nell'archivio dal febbraio 2023) non è nel pannello ufficiale né nella sua cartella dei dati. Non è la stablecoin TUSD. Gli altri simboli dell'archivio assenti dal pannello sono esclusioni volute (BTCDOM, DEFI, FOOTBALL, BLUEBIRD, USDC). Con TUSDT dentro: A nel 2023 149 invece di 148, B invariata.

## Ambiguità e scelta proposta
1. **Rilanci avvenuti dopo il 2024**: escluderli dal 2021-2024 usa un fatto futuro. Proposta: escludere solo i rilanci fino al 31 dicembre 2024 (BNX, TLM) e trattare le parti vecchie degli altri come monete normali (A +3 nel 2021 e nel 2024, B +2). È una deroga alla lettera («tutte e due le colonne»): va scritta. Alla lettera: restano fuori.
2. **TUSDT**: proposta di lasciarla fuori (il volume deve venire dal pannello) e dichiararlo.
3. **«Fuori le non monete»**: il pannello toglie ANT, MDT, NU solo dal giorno in cui sono diventate azioni. Proposta: tenere la parte di prima (A 4 entrate, B 3).
4. **Contratto rimesso (ICP, giugno-settembre 2022)**: l'età conta dalla primissima candela, non riparte.
5. **Gettoni rinominati** (POL, RENDER, LUNA2): contano come contratti nuovi, alla lettera (A 3 entrate, B 2).
6. **Fonte delle ore**: prima il caricatore ufficiale, lo scarico riempie solo ciò che manca. I giorni a volume zero valgono come senza dati; «moneta senza più dati» si chiude all'ultima chiusura dell'ultimo giorno con volume.
7. **Riferimenti a inizio 2021**: si usano dicembre 2020 e prima per R, età e volume; il primo ordine è alle 00:00 del 1° gennaio 2021.
8. **Età**: ora corrente meno ora della prima candela; ammessa da 72 a 719. Nel controllo 1 «più di 180 giorni» è età oltre 4.320 ore.
9. **Scelta dei posti**: fra le monete con un ordine valido (senza posizione, fuori dalle 24 ore, chiusura sopra il livello); volume del giorno prima dal pannello, a parità il nome. Non si guarda se la candela dell'ora in corso esiste.
10. **Ordine dentro l'ora**: prima le uscite all'apertura (liberano il posto, e alla 24ª ora si può rimettere l'ordine), poi gli ordini, poi le uscite dentro l'ora (il posto si libera dall'ora dopo).
11. **Apertura sotto lo stop nell'ora d'entrata**: nessun caso; proposta per completezza, uscita al peggiore fra stop e apertura.
12. **Serie giornaliera**: valore del conto alla chiusura dell'ora 23, posizioni aperte segnate al mercato, costi quando si pagano, funding al regolamento. Lo stesso valore dà la quota del 5% del giorno dopo; la quantità resta fissa dal riempimento.
13. **Funding**: regolamenti dall'ora successiva a quella d'entrata (compresa) fino all'uscita; con uscita all'apertura conta quello di quell'ora, con uscita dentro l'ora quello d'inizio ora. Valore = quantità per apertura dell'ora. Solo archivio, simbolo di base.
14. **Controllo 1**: netto (commissioni, scarto, funding) diviso il valore d'entrata; media su tutte le entrate dei quattro anni; «fa meglio» = strettamente più alta; A contro il controllo di A, B contro quello di B, con la variante senza tetto.
15. **Controllo 2**: minimo sotto P × 0,999 per entrare, massimo sopra G × 1,001 per l'obiettivo; stop e apertura oltre l'obiettivo invariati; «netto non positivo» = totale dei quattro anni.
16. **Controllo 3**: Bitcoin con minimo/apertura − 1 sotto −3% nell'ora d'entrata; «senza i 5 giorni migliori» = quei 5 giorni della serie messi a zero.
17. **Discesa ai prezzi peggiori**: valore con tutte le posizioni al minimo dell'ora (chi esce, al prezzo d'uscita), confrontato con il massimo precedente del valore alle chiusure orarie.
18. **31 dicembre 2024**: chiusura all'ultima candela delle 23; 1-3 gennaio 2021 e 30-31 dicembre 2024 fuori dalle settimane dell'esame.

## Nota di procedura
Un mio comando conteneva un elenco della cartella `research/data/p313` ed è stato bloccato dal divieto su `research/data`. L'ho tolto e non l'ho sostituito; non serviva ai conteggi.
