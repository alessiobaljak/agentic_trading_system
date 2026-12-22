# Prova 131: le società veicolo («SPAC») comprate sotto il valore del deposito, regole scritte prima del calcolo, 22 dicembre 2026

## Perché
Gahng, Ritter e Zhang 2023 (*RFS*, «SPACs»): chi compra nel collocamento e ritira o vende prima della fusione ha reso in media il 23,9% l'anno nel 2010-2020 (una versione precedente diceva 15,9%; gli autori avvertono che dopo renderà meno). Chi compra ha il diritto di riavere i soldi del deposito (circa 10 $ più interessi): un pavimento, con un premio se l'affare piace. Guadagna o non perde quando la borsa scende (2018, 2022). Chi paga: chi vende per liberare capitale e, nei casi buoni, chi compra l'entusiasmo dell'annuncio. Scartata il 19 dicembre per «nessun elenco affidabile»: ora c'è una via (nomi dei titoli di Alpaca, anche inattivi, e tabella `symbol` di DoltHub con i titoli usciti). Dichiarato: si sa a posteriori del boom 2020-2021.

## Dati
* Elenco: `/v2/assets` di Alpaca (attivi e inattivi) e `post-no-preference/stocks`, tabella `symbol`: nomi con «Acquisition», «Capital Corp», «Merger», «Holdings Corp» di classe A. Poi filtro meccanico, solo con il passato: nei primi 60 giorni di quotazione ogni chiusura fra 9,50 e 11,00 $ (entra dal giorno 61; si guadagna solo da lì). Niente unità né diritti.
* Prezzi Alpaca giornalieri grezzi (`asof=-`), cambi di nome e simbolo dalle operazioni societarie di Alpaca.
* **Controllo di copertura, prima di ogni rendimento**: quante SPAC quotate per anno si trovano contro il numero noto (Ritter, «SPAC statistics»); sotto il 60% in un anno fra 2019 e 2023 la prova si ferma «elenco insufficiente». La tabella `symbol` sembra partire dal 2020: per il 2016-2019 conta Alpaca.
* Valore del deposito stimato (la SEC è bloccata): 10,00 $ + interessi dei buoni a 3 mesi dal primo giorno di quotazione. Liquidazione: ultimo prezzo del titolo.
* Uscita prima del voto: 10 giorni di borsa prima del cambio di simbolo (la data del voto è pubblica almeno 20 giorni prima: **ipotesi dichiarata**, controllo con 20 giorni e con l'uscita il giorno del cambio).

## Segnale e varianti (6), decisione ogni venerdì, al massimo 25 titoli di peso 1/25, i più sotto il valore per primi
| V | Regola |
|---|---|
| V1 | compra se prezzo sotto il valore stimato; vende a 11,50 $ o alle uscite; resto contanti |
| V2 | compra se prezzo al massimo 10,20 $; vende a 12,00 $ o alle uscite; resto contanti |
| V3 | V2 al 150% |
| V4 | SPY 100% se sopra la media a 200 giorni, altrimenti V2 |
| V5 | 50% SPY + 50% V2 |
| V6 | V2 con vendita a 11,00 $ |

Costi: 0,15% per lato (titoli sottili), controllo 0,40%; ordine solo se non supera il 2% del controvalore medio a 20 giorni con un conto di 25.000 $.

## Controlli
I contanti; la stessa regola con il pavimento tolto (compra qualunque SPAC del filtro, a caso, 200 volte); il conto senza i 10 guadagni più grandi (quanto viene dalle code).

## Periodo, esame, consegne (uguali per le prove 128-133)
* Sviluppo: 1/1/2016 - 31/12/2024 (`stock/VAULT.md`, controllo di `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti il giorno prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)` (sempre oltre i contanti): t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016. Niente sconto per il numero delle prove (decisione dell'11 dicembre).
* Accanto, sempre: **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra quello dello SPY negli stessi giorni E discesa massima non peggiore di quella dello SPY. Si scrivono anche anni, beta, rendimento nel 2018, 2020 e 2022 e nei giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): debito oltre il 100% del conto 6,75% l'anno su 360 giorni; corti: prestito 3% l'anno, dividendi pagati, nessun interesse sul ricavato; margine controllato ogni giorno con chiusura forzata (regole del 19 dicembre), il conto non va sotto zero; somma di lunghi e corti mai oltre 2 volte il conto alla decisione; niente corti di frazioni; tassa SEC 0,00206% sulle vendite.
* Versione **fissata ora** per il periodo chiuso (2/1/2025-11/12/2026): **V2**. Si apre solo se la prova passa esame (o il criterio del proprietario, se il proprietario lo chiede) e revisione, con lo stesso codice.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, test sui conti. Serie controllate (buchi, frazionamenti, simboli riusati, società sparite) prima di entrare.

## Chiarimenti del 22 dicembre 2026 (sessione principale, prima di ogni rendimento; domande in `AMBIGUITA.md`)
1. **Controllo di copertura: elenco PRIMA del filtro del prezzo, anno del collocamento** (prima barra dell'unità), come conta Ritter. È un
   controllo della fonte dei dati, non della strategia: il filtro del prezzo è una regola della strategia e non entra. Nota onesta: il ricercatore
   ha mostrato tutte le letture insieme, quindi si sa che questa passa e altre no; la scelta resta questa perché è l'unica che confronta cose
   uguali (collocamenti contati per anno di collocamento da tutte e due le parti). Il limite (manca il 25-30% delle società del 2019-2021) va in
   «Cosa può sbagliare».
2. **Titoli molto sotto il deposito (chiusura sotto 8 $ dopo il giorno 60): la regola resta com'è scritta.** Prima dei rendimenti si controllano a
   mano 10 dei 111 titoli (seme 131): si escludono solo gli errori di dati provati (simbolo riusato, unità scambiata per azione, prezzo di
   un'altra società), scritti uno per uno con il motivo; i titoli veri restano.
3. **Giudizio dal 2019.** Alpaca registra i cambi di simbolo solo dal 2019 (2 nel 2017, 2 nel 2018, 53 nel 2019): nel 2016-2018 l'uscita
   «10 giorni prima del cambio di simbolo» non si può calcolare, quindi quegli anni non entrano nell'esame né nel criterio (il dato non esiste
   in forma usabile). Si scrive quanti anni restano e lo Sharpe che servirebbe per il t da 3.
4. **Letture minori** della sezione delle ambiguità: valgono le proposte del ricercatore.
