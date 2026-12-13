# Audit della prova 205: una quota di Bitcoin accanto a F5, miscela 80/20 ribilanciata il lunedì (12 dicembre 2026)

Auditor: backtest-auditor. Repository locale a `e01ffe8` (durante l'audit la sessione principale ha committato le prove 206 e 207; dei file
usati è cambiato solo `research/programma6/asticella.py`, che mette 206 e 207 nel mazzo dell'esame: `git diff 878ae5a HEAD`). Solo periodo
di sviluppo: pannello da `vault.pannello_sviluppo`, ore da `vault.ore_sviluppo`, serie del mazzo tagliate al 2024 subito dopo la lettura
(come fa la prova); nessun dato dopo il 31 dicembre 2024 usato o stampato; il periodo chiuso non è stato aperto. Script:
`audits/repro/prova205_2026-12-12.py` (parti `rifai dati tempi costi sensi esame deriva concentrazione margine`), esiti in
`audits/repro/prova205_2026-12-12_esito_<parte>.json`, più `_esito_trecento.json` (F5 al 300%) e `_esito_mercato.json` (F5 tutta a
mercato), fatti con comandi in linea che importano lo stesso script. Nessun `main` della prova eseguito (scrive risultati e registro),
nessun file fuori da `audits/` toccato, nessun commit. I file della prova 204 (revisione in parallelo) non sono stati toccati.

Indipendenza: il brief conteneva oggetto, file, vincoli e cosa controllare, senza giudizi. Il messaggio del commit dei risultati («A e B
promettenti (Sharpe 2,25 e 2,29 contro 2,10 …)») e la riga del registro dicono l'esito: non evitabile. Il rapporto della 204 (stessa
famiglia, altro auditor) e quelli di F5 li ho letti solo dopo aver fissato il verdetto.

## Riepilogo e verdetto

**A: PASS tecnico. B: PASS tecnico.** Nessun problema Bloccante. I numeri pubblicati si rifanno esatti (differenza 1e-16) con una seconda
implementazione indipendente della quota; l'esame si rifà identico (0,6636 e 0,6852) con il mazzo del commit della prova. Niente sguardo
nel futuro (l'interruttore usa solo le chiusure fino alla domenica: prova del taglio con tutto il futuro rovinato a caso, 0 decisioni
diverse su 208), i periodi sono quelli dichiarati (208 lunedì, dal 4 gennaio 2021 al 23 dicembre 2024), dati di Bitcoin puliti (nessun
giorno mancante, funding vero, 3 regolamenti al giorno alle 00, 08 e 16 UTC, nessun giorno stimato), costi e funding giusti nel segno,
ribilanciamento fra le due parti che costa 0,05-0,12 punti l'anno, liquidazione lontana.

PASS vuol dire «i numeri sono credibili», non «da promuovere». Due problemi Alti cambiano la lettura:
1. **L'esame in vigore la boccia**, A e B: probabilità che non sia fortuna 0,66 e 0,69 (serve 0,80); 0,63 e 0,66 con la famiglia di F5
   dentro la dispersione; nell'intorno ±10-20% dei due numeri scelti sempre fra 0,64 e 0,70. La «condizione di promettente» della prova
   non contiene l'esame, e commit, registro e file delle varianti scrivono «promettente». Per `research/VAULT.md` (righe 9-10 e 21) il
   periodo chiuso si apre solo dopo l'esame **e** la revisione: con l'esame di oggi la 205 non può aprirlo.
2. **Il miglioramento sopra F5 viene dal guadagno medio di Bitcoin nel 2021-2024, che chi ha scritto le regole conosceva**: con la quota
   di Bitcoin portata a media zero (stessa volatilità) A scende a Sharpe 2,02 (sotto F5, 2,10) e B a 2,14 (+0,05, sotto il +0,10
   richiesto). Nel ricampionamento a blocchi di 4 settimane lo Sharpe della miscela non supera quello di F5 nel 29% dei casi (A) e nel 18%
   (B). Nel 2022 la miscela è peggiore di F5 (Sharpe −1,23 per A, −0,47 per B). Le regole citano a memoria i rendimenti di Bitcoin di
   ogni anno del periodo di prova (`DUECENTOCINQUESIMA.md:12,17`).

## Oggetto

* Strategia: miscela settimanale 0,8 × F5 + 0,2 × quota di Bitcoin (BTCUSDT perpetuo, lunga, senza leva, dal lunedì 00:00 al lunedì
  dopo); A sempre lunga, B lunga solo se la chiusura della domenica è sopra la media delle ultime 100 chiusure giornaliere.
* Regole: `research/programma7/DUECENTOCINQUESIMA.md`, commit `06d5b5b` (12 dic 19:38:23) e `f4caa14` (19:38:50, solo titolo).
* Codice e risultati: `research/programma7/duecentocinquesima.py`, `RISULTATI_DUECENTOCINQUESIMA.md`, `risultati_duecentocinquesima/`,
  `research/trials/duecentocinquesima.csv` (righe alle 19:40:26), commit `878ae5a` (19:41:57). Ordine: regole prima del calcolo.
* F5: `research/programma7/risultati_centottantaseiesima/settimane_riferimento.csv.gz` (colonna `netto`, F5 al 200%, ordini a limite,
  motore della 174 su `vault.pannello_sviluppo`, commit `3194e21` dell'11 dic 05:05, dopo il periodo chiuso `f78610e` 04:54; nessuna
  modifica al motore dopo).
* Periodo: 208 settimane, lunedì 4 gennaio 2021 – lunedì 23 dicembre 2024 (ultimo prezzo usato: apertura del 30 dicembre 2024). Media
  dei 100 giorni dal 25 settembre 2020. Scala: settimana per la miscela, giorno per Bitcoin.
* Costi della quota: 0,05% a mercato + 0,01% di scarto a ogni apertura e chiusura (`motore5.TAKER` 0,0005, `scarto("BTCUSDT")` 0,0001).

## Checklist A-F

### A. Dati
* **Buchi, duplicati, ordine, orari, valori anomali di Bitcoin — OK.** `python3 -I audits/repro/prova205_2026-12-12.py dati`: dal 25
  settembre 2020 al 30 dicembre 2024 (1.558 giorni) 0 valori mancanti in apertura, massimo, minimo, chiusura, volume e funding, 0 giorni a
  volume zero, 0 candele incoerenti, archivio con indice unico e in ordine, 0 giorni mancanti, pannello uguale all'archivio; salto fra
  chiusura e apertura dopo al massimo 0,057%; rendimento giornaliero fra −15,4% e +19,6%.
* **Funding presente e allineato agli orari veri — OK.** 4.674 regolamenti letti dai dati, tutti alle 00:00, 08:00 e 16:00 UTC, 3 per ogni
  giorno di tenuta, 0 giorni senza; pannello meno funding vero = 0; `funding_stimato` = 0 nel periodo. Convenzione di `seconda.py:5-7`:
  il giorno d somma 08:00 e 16:00 di d e 00:00 di d+1, quindi i giorni d..d+6 sono esattamente i regolamenti tenuti dal lunedì 00:00 al
  lunedì dopo 00:00 (`duecentocinquesima.py:44`). Funding pagato dalla quota A: 31,2% nel 2021, 4,2% nel 2022, 8,0% nel 2023, 12,2% nel
  2024 (del valore della quota).
* **Periodi uguali a quelli dichiarati — OK.** `duecentocinquesima.py:65` taglia F5 a `GIORNO_FINE − 6`; 208 lunedì, tutti di lunedì,
  passo 7, nessun mancante; `vault.controlla_serie` su F5 e sulle due miscele (`:66,77`). Il file della 186 finisce già nel 2024.
* **F5 (ingrediente) — ereditato, Basso.** Nel pannello di sviluppo restano i buchi del 2022 (26 febbraio: 48 monete, 1° aprile: 49) e
  i dati ricostruiti dell'8 dicembre (catalogo, voci 1 e 57): pesano su F5 e sulla miscela allo stesso modo.

### B. Sguardo nel futuro e tempi
* **Segnale dopo la chiusura, esecuzione all'apertura dopo — OK con nota.** `duecentocinquesima.py:35`: `C[i-1] > C[i-100:i].mean()`, la
  domenica e le 99 chiusure prima; ogni giorno di decisione è una domenica (parte `tempi`). L'ordine è all'apertura del lunedì 00:00, lo
  stesso istante della chiusura della domenica (catalogo, voce 14). Misurato: entrata e uscita della quota all'01:00 A 2,24 / B 2,27, alle
  04:00 A 2,26 / B 2,26 (contro 2,25 / 2,29); decisione presa il sabato o il venerdì (entrata sempre il lunedì) B 2,32 / 2,31.
* **Indicatori senza dati futuri — OK.** Prova del taglio: per ogni lunedì le chiusure dal lunedì in poi moltiplicate per un numero a
  caso fra 0,5 e 1,5: 0 decisioni diverse su 208. La media ha sempre 100 valori veri (nessun mancante dal 25 settembre 2020).
* **Più scale di tempo — OK.** F5 e quota hanno lo stesso indice (lunedì) e la stessa tenuta (apertura del lunedì → apertura del lunedì
  dopo); il movimento di Bitcoin per i gruppi ±5% è chiusura della domenica → chiusura della domenica dopo (`:79`), solo descrittivo.
* **Stop e obiettivo nella stessa candela — non si applica** (la prova non ha stop; vedi F per lo stop del conto di F5).
* **Solo candele chiuse — OK nella prova.** Per il bot: vedi le segnalazioni.

### C. Esecuzione e costi
* **Commissioni — OK** (0,05% a mercato + 0,01% di scarto, valori del 7 novembre; «da verificare» sulla tabella di Binance del conto).
  Costi doppi sulla quota: A 2,25 (uguale), B 2,29.
* **Ordini a limite — non si applica alla quota** (a mercato). F5 conta i limiti al tocco (catalogo, voce 26): con F5 tutta a mercato
  (colonna `netto_mercato` della 186) F5 2,03, A 2,19, B 2,22; probabilità 0,515 / 0,622 / 0,642 (`_esito_mercato.json`).
* **Funding sul comprato col segno giusto — OK** (`:49`, `lordo − fund`: il comprato paga il funding positivo).
* **Riporto ai pesi fra le due parti (non contato, limite scritto) — OK, trascurabile.** Parte `costi`: Bitcoin cambia in media l'1,14%
  del capitale a settimana (A) e lo 0,57% (B), F5 il 2,3% e l'1,7% di giro in più: 0,08-0,12 punti l'anno (A, limite o mercato), 0,05-0,08
  (B); Sharpe 2,25 → 2,25 e 2,29 → 2,29. Se la quota si chiudesse e riaprisse ogni lunedì: A 2,20 (69,9% l'anno), B 2,27 (67,6%).
* **Leva, garanzia e liquidazione — OK nella sostanza; la prova non lo mostra (Medio).** Lordo della miscela 1,8 (F5 al 200%) e 2,6 (al
  300% sull'80% del capitale). Parte `margine`, limite prudente (ogni moneta al suo peggio dello stesso giorno, tutte insieme, rispetto
  all'apertura del lunedì): F5 al 200% −57,9%, al 300% −86,9%; quota di Bitcoin −38,2%; miscela −54,0% (200%) e −77,1% (300%), tutte nella
  settimana del 17 maggio 2021. La miscela è meno esposta di F5 da sola (il peggio di una somma non è peggio della somma dei peggi:
  0,8 × F5 + 0,2 × Bitcoin). F5 al 300% era senza liquidazioni anche con il caso peggiore dell'ora e un mantenimento del 10% (audit dell'8
  dicembre, `audits/reports/2026-12-08-F5_300_CONTO_VERO.md:118-119`).
* **Passi, minimi e capitale — NON VERIFICABILE nella prova (serie senza capitale), Medio per la produzione.** BTCUSDT: passo 0,001 BTC,
  valore minimo 50 USDT (`bot/portafoglio/filtri_conto_vero.json`). A 1.000 USDT la quota vale 200 USDT; il riporto ai pesi medio (1,1%
  del capitale, circa 11 USDT) è sotto il minimo: sul conto vero la quota deriva invece di tornare al 20%.
* **Dimensionamento — dichiarato come serie composta**; nessun limite fisso del codice superato in sé (lordo 2,6 sotto la somma dei pesi
  3,0 del conto vero), ma vedi le segnalazioni per la somma con la posizione di F5 su BTCUSDT.

### D. Misure
* **Annualizzazione su 52 settimane — OK** (`terza.py:341`; composto l'anno con 52/208, `duecentocinquesima.py:58`).
* **Misure riportate — parzialmente (Basso).** La prova dà settimane, composto, Sharpe, discesa, anni. Aggiunte qui (parte `rifai`):
  Sortino F5 3,90, A 4,66, B 4,81; durata della discesa più lunga F5 37 settimane, A 36, B 32; esposizione: A 208 settimane lunghe, B 118
  (12 aperture, 22 cambi).
* **Concentrazione — OK.** Le 5 settimane migliori fanno il 27,7% della somma per F5, il 25,9% per A, il 26,0% per B; i 3 mesi migliori il
  34,2% / 33,6% / 33,6% (marzo-aprile 2021 e novembre o dicembre 2024). La somma dei rendimenti settimanali della miscela è **più bassa**
  di quella di F5 (A −27 punti, B −37 in quattro anni): il guadagno è solo nella volatilità più bassa.
* **Per anno e per clima — OK.** Anni composti F5 +217/+37/+33/+88%, A +173/+7/+53/+96%, B +168/+19/+38/+84%. Clima (movimento di Bitcoin
  della settimana, chiusura su chiusura): rialzo oltre +5% (52 settimane) F5 +0,89%, A +2,94%, B +2,02%; ribasso oltre −5% (40) F5 +2,90%,
  A +0,11%, B +1,11%; laterale (116) F5 +0,83%, A +0,64%, B +0,62%.

### E. Eccesso di adattamento e conto delle prove
* **Varianti contate — OK.** Registro riga 205 e `research/trials/duecentocinquesima.csv`: 2 varianti più il riferimento. Nell'esame
  «205 A» e «205 B» finiscono nella famiglia di F5 (74 serie): famiglie 215 con o senza di loro.
* **Esame in vigore — rifatto, NON PROMETTENTE (Alto 1).** Parte `esame` e controllo con il mazzo del commit: 0,6636 (A) e 0,6852 (B),
  t robusto 3,67 e 3,62, identici; con il mazzo di oggi (206 e 207 dentro) 0,6628 e 0,6844; famiglia di F5 dentro la dispersione (voce 50)
  0,634 e 0,656; regola fino al 27 novembre 0,32 e 0,35; F5 da sola sulle stesse settimane 0,557 (0,528 con la famiglia).
* **Sensibilità ±10% e ±20% — OK, nessun picco isolato.** Parte `sensi` (quota 16-24%, media 80-120 giorni, dispersione e famiglie
  ferme): Sharpe fra 2,22 e 2,32, discesa fra −15,5% e −17,3%, probabilità fra 0,64 e 0,70 (mai 0,80); la condizione di promettente
  passa in 29 casi su 30 (cade solo media 90 con quota 24%, condizione 4). Le medie 110 e 120 danno le stesse settimane.
* **Da dove viene il miglioramento (Alto 2).** Parte `deriva`: quota a media zero A 2,02, B 2,14; a metà media A 2,13, B 2,22. Ricampionamento
  a blocchi di 4 settimane (5.000 volte): differenza di Sharpe ≤ 0 nel 29% (A) e 18% (B), sotto 0,10 nel 42% e 32%; percentili 5-50-95
  A −0,31 / +0,16 / +0,63, B −0,15 / +0,20 / +0,56. Correlazione F5-quota negativa in ogni anno (A da −0,08 a −0,20, B da −0,20 a −0,26),
  ma differenza di Sharpe per anno A +0,18 / −1,23 / +0,82 / +0,63, B +0,23 / −0,47 / +0,43 / +0,45.
* **Parametri liberi contro operazioni — OK** (2 numeri, 208 settimane). Le regole non chiedono un minimo di operazioni.
* **Validazione con finestre che avanzano — non prevista dalle regole.**

### F. Riproducibilità e parità
* **Rifatta — OK.** Parte `rifai`: quota della prova contro la mia differenza 0; miscele salvate contro le mie 1,06e-16 e 1,05e-16; tutte e
  sei le condizioni vere per A e B; esame identico con il mazzo del commit `878ae5a`.
* **Commit registrato — Basso.** Il file delle varianti registra `f4caa14`, che non contiene il codice (arrivato in `878ae5a`); il rapporto
  dice «non committato». Il codice di `878ae5a` rifà i numeri.
* **Parità con paper e bot — non esiste un'implementazione (Medio per la produzione).** F5 nel bot è al 300%, la serie al 200%: con F5 al
  300% (approssimata come 1,5 × la serie al 200%) F5 2,10, A 2,26, B 2,26, probabilità 0,558 / 0,663 / 0,664, condizione vera
  (`_esito_trecento.json`). Lo stop del conto di F5 (−35%) e la ripartenza non sono nella serie. F5 tiene BTCUSDT in 89 settimane su 208
  (venduto in 29, peso fra −0,25 e +0,21 del suo capitale al 200%): su un conto solo le due posizioni si sommano.

## Problemi

1. **Alto — l'esame in vigore non è passato, ma tutto dice «promettente».** Evidenza: `risultati_duecentocinquesima/esame.json`
   (candidate «205 A» e «205 B», `in_vigore.esito` «NON PROMETTENTE … 0.66 sotto 0,80» e «0.69»); `research/trials/duecentocinquesima.csv`
   righe 3-4 esito «promettente»; riga 205 del registro «A e B promettenti per la condizione scritta»; commit `878ae5a`. La condizione di
   `DUECENTOCINQUESIMA.md:47-49` non contiene l'esame; la riga 23 apre il periodo chiuso «se la miscela passa condizione e revisione»,
   mentre `research/VAULT.md:9-10,21` vuole l'esame. Riprodurre: `python3 -I audits/repro/prova205_2026-12-12.py esame sensi`.
   Correzione suggerita: scrivere accanto a «promettente» «esame non passato (0,66 / 0,69)» nel registro e nell'idea 201; non aprire il
   periodo chiuso per la 205 senza una decisione di Alessio; per le prove nuove mettere l'esame dentro la condizione.
2. **Alto — il miglioramento dipende dal guadagno di Bitcoin nel periodo, noto prima.** Evidenza: `DUECENTOCINQUESIMA.md:9` (il fatto che
   ha fatto nascere l'idea è misurato sulle settimane 2020-2024 di F5), `:12` (rendimenti di Bitcoin di ogni anno del periodo «a
   memoria»), `:17` (+30% l'anno). Parte `deriva`: a media zero A 2,02 e B 2,14 contro F5 2,10; ricampionamento: nessun miglioramento nel
   29% e nel 18% dei casi; 2022 peggiore. Correzione suggerita: dirlo nel registro accanto al risultato («la diversificazione da sola non
   basta: serve che Bitcoin salga»); l'unica prova vera è in avanti o nel periodo chiuso, che però per il problema 1 resta chiuso.
3. **Medio — due condizioni su sei quasi automatiche.** La 3 (guadagno nelle settimane di rialzo oltre +5% più alto di F5) è vera per
   costruzione: 0,2 × (quota − F5) con la quota sopra +5% e F5 a +0,89%. La 2 dipende dal passaggio di un quinto del capitale da una
   strategia al 200% a una senza leva. Correzione: nelle prove di miscela confrontare con una miscela banale (lo fa l'audit della 204).
4. **Medio — garanzia e liquidazione non mostrate dalla prova.** Misurate qui (sezione C): miscela −54% / −77% nel limite prudente contro
   −58% / −87% di F5 da sola; lontane dalla liquidazione. Correzione: una riga nel rapporto della prova.
5. **Medio — la configurazione da mettere sul conto non è definita.** Serie con F5 al 200% contro il bot al 300%; stop e ripartenza del
   conto assenti; posizione su BTCUSDT da sommare a quella di F5; riporto ai pesi sotto il minimo di 50 USDT. Con F5 al 300% i numeri
   restano quelli (sezione F). Correzione: scriverla prima di qualsiasi paper (con la somma dei pesi: 2,6 se F5 è sull'80%, 3,2 se la
   quota si aggiunge sopra F5 intera, oltre il 3,0 del conto vero).
6. **Basso — manca l'esame di F5 da sola «accanto»** chiesto da `DUECENTOCINQUESIMA.md:45-46`: misurato qui 0,557.
7. **Basso — commit registrato senza il codice** (`f4caa14` contro `878ae5a`) e «non committato» nel rapporto.
8. **Basso — regole committate un minuto dopo i risultati della 204** (`16c3ec7` 19:37:22, `06d5b5b` 19:38:23): l'80/20 è la variante
   della 204 che passò (la 65/35 no). Le regole dicono «prova 204 in corso». Sensibilità 16-24%: nessun effetto.
9. **Basso — ereditati da F5**: limiti al tocco (tutto a mercato A 2,19, B 2,22, F5 2,03), buchi del 2022, dati ricostruiti.
10. **Basso — B e l'ora d'entrata**: la quota B scende da +8,6% l'anno (00:00) a +7,6% (01:00) e +3,4% (04:00); la miscela da 2,29 a 2,27 e
    2,26.

## Problemi tornati da audit precedenti
* Voci 61 e 62 del catalogo, scritte lo stesso giorno dall'audit della 204 (letto dopo il verdetto): tornano tutte e due. La 62 (condizione
  della prova senza l'esame) è il problema 1; la 61 (miscela «promettente» per l'esposizione al mercato) è il problema 2: la 205 A è proprio
  la miscela banale con cui l'audit della 204 ha battuto la tendenza (2,27 lì, 2,25 qui con i costi della 205). Voce nuova 64 (condizione 3
  vera per costruzione). Voce 29 (esito accanto alla decisione): stessa famiglia di errore.
* Voce 26 (limiti al tocco): ereditata da F5 (problema 9). Voci 1 e 57 (buchi del 2022, dati ricostruiti): ereditate.
* Voce 14 (entrata all'istante della decisione): misurata, effetto piccolo.
* Voce 60 (ripartenza dopo lo stop) e voce 27 (una moneta fino al 66-73% al 300%): non modellate nella miscela; restano per F5.
* Nessun problema nuovo nei dati di Bitcoin.

## Segnalazioni per live-path-reviewer (solo se la miscela andasse nel bot)
* Una posizione sola per BTCUSDT sul conto (modo a un lato): l'obiettivo è la somma del peso di F5 e della quota; il tetto per moneta del
  90% e i minimi vanno sul netto.
* L'interruttore di B deve usare la candela giornaliera **chiusa** della domenica (dopo le 00:00 UTC del lunedì), non il prezzo del
  momento.
* Riporto ai pesi sotto il valore minimo (50 USDT, passo 0,001 BTC): decidere se la quota deriva o si riporta solo oltre una soglia.
* Lo stop del conto (−35%) e la ripartenza di F5 devono comprendere la quota; la somma dei pesi resta sotto il 3,0 del conto vero solo se
  F5 lavora sull'80% del capitale.

## Decisioni per Alessio
1. La 205 passa la sua condizione ma non l'esame (0,66 / 0,69; F5 da sola 0,56 sugli stessi anni). Il periodo chiuso, per
   `research/VAULT.md`, si apre solo dopo l'esame: lo si tiene chiuso, o si decide un'eccezione?
2. Una quota di Bitcoin migliora F5 solo se Bitcoin sale: va bene come scelta di portafoglio (decisione, non ricerca)? Nel 2022 costa
   30 punti di guadagno (A +7% contro F5 +37%).
3. Se andasse sul conto: F5 al 300% sull'80% del capitale più il 20% di Bitcoin (somma 2,6), oppure altro?
4. Commissioni: lo 0,05% a mercato e lo 0,01% di scarto su Bitcoin restano i valori delle prove (7 novembre).

## Domande aperte
1. Per le miscele con F5 (204, 205, 207) decide «promettente» la condizione scritta nella prova o l'esame in vigore? Le regole della 205
   (riga 23) e `research/VAULT.md` (riga 21) dicono due cose diverse sull'apertura del periodo chiuso.
2. «Bitcoin tenuto» è una famiglia nuova nel conto delle prove (`DUECENTOCINQUESIMA.md:53`)? L'esame l'ha messo nella famiglia di F5:
   le famiglie restano 215 in tutti e due i casi.
3. La 205 A diventa il paragone di ogni idea «per quando il mercato sale» (`DUECENTOCINQUESIMA.md:14`)? Con quale costo, dato che la sua
   parte di miglioramento dipende dal guadagno di Bitcoin nel periodo?
