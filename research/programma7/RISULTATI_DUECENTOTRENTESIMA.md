# Risultati della prova 230: il gestore di tutte le strategie provate

Periodo di sviluppo (2022-2024), 156 settimane (dal 3 gennaio 2022 all'ultima settimana finita entro il 31 dicembre 2024: lunedì 23 dicembre 2024).
Nessun dato dopo il 2024 letto né stampato (le serie sono tagliate al caricamento; `controlla_serie` prima di salvare).

## Riepilogo
**Nessuna variante passa** (A: 0 punti su 5, B: 0 su 5, C: 1 su 5, solo il confronto con la scelta a caso). Esame in vigore: tutte e tre NON PROMETTENTE.
Biblioteca: 267 strategie (295 serie, meno le 2 bocciate dal revisore, meno quelle con meno di 150 settimane).

| | Sharpe | Rend. annuo | Composto | Discesa | Anni neg. | Esame (prob., t robusto) | Sharpe contro il caso (percentile) | Punti |
|---|---|---|---|---|---|---|---|---|
| F5 da sola | 1,77 | 46,2% | +260% | -31,0% | 0 | | | |
| Quattro a quote fisse | 1,54 | 37,0% | +178% | -26,8% | 0 | | | |
| A mercato simile | 0,05 | 2,4% | -23% | -70,4% | 1 (2022) | NON PROMETT. (0,001; 0,08) | 77 | 0/5 |
| B alberi | 0,00 | 0,0% | -21% | -60,9% | 2 (2022, 2023) | NON PROMETT. (0,002; 0,00) | 73 | 0/5 |
| C Hedge | 0,99 | 37,4% | +147% | -34,7% | 1 (2022) | NON PROMETT. (0,08; 1,46) | 98 | 1/5 |

Scelta a caso (200 giri): mediana -0,40, 95° percentile 0,64.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTOTRENTESIMA.md` (commit 8697d59), citate nel file e non riformulate qui. Scala di tempo: una decisione ogni lunedì, rendimenti
settimanali netti (lunedì-domenica).

## Implementazione (file, commit)
`research/programma7/duecentotrentesima.py`, non committato (il registro ha il commit HEAD al momento del calcolo: d6d7df7 sul primo giro, le regole sono 8697d59).
Seme 230 (scelta a caso, `HistGradientBoostingRegressor`). Tempo: circa 1 minuto e mezzo.

## Varianti provate (numero totale, elenco, percorso del registro)
Tre varianti (A, B, C) più la sensibilità delle spese doppie (A, B, C) e i confronti (tutte a pesi uguali, scelta perfetta, scelta a caso): tutte registrate in
`research/trials/duecentotrentesima.csv`, con le righe `<variante>_esito` per i cinque punti. Nessuna variante fallita.

## Risultati
Confronti sulle stesse 156 settimane. Composto per anno:
* F5: 2022 +43%, 2023 +29%, 2024 +95%. Quattro a quote fisse: +35%, +12%, +84%. G1: +33%, +5%, +90%. G11: +50%, +5%, +60%. G1 neutra: +15%, +10%, +87%.
* Tutte le strategie a pesi uguali (con le spese del cambio): Sharpe 1,01, annuo 8,6%, discesa -9,1%, 0 anni negativi.
* Scelta perfetta delle 5 migliori della settimana (tetto, senza spese): Sharpe 10,97 (numero senza senso pratico, solo tetto).
* A: 2022 -43%, 2023 +1%, 2024 +33%; spese del cambio 5,95 punti l'anno; ricambio medio 0,82 a settimana (somma dei |cambi di peso|, massimo 2); lordo (senza spese) annuo 8,4%.
* B: 2022 -17%, 2023 -45%, 2024 +73%; spese 10,53 punti l'anno; ricambio 1,45; lordo 10,5%.
* C: 2022 -16%, 2023 +39%, 2024 +110%; spese 1,77 punti l'anno; ricambio 0,24; lordo 39,1%.
* Spese doppie (Sharpe, composto): A -0,07 e -36%; B -0,26 e -42%; C 0,95 e +135%.
* Quanto della distanza fra le quattro a quote fisse e la scelta perfetta si recupera (sul rendimento annuo): A -4,3%, B -4,6%, C +0,04% (sullo Sharpe: -16%, -16%, -6%).
  La distanza è enorme (la scelta perfetta è un tetto senza costi) e nessuna variante si avvicina.
* Strategie scelte più spesso (quota di settimane con peso sopra zero; per C il peso medio):
  * A (56 strategie diverse): 149 SOLUSDT_1d_A 67%, 174 B 59%, 149 SOLUSDT_4h_A 56%, 149 DOGEUSDT_4h_A 34%, 158 B 27%, 149 DOGEUSDT_1d_A 21%, 149 BTCUSDT_4h_B 20%, 84 G20 15%, 149 DOGEUSDT_4h_B 13%, 149 BNBUSDT_4h_A 13%, 149 MATICUSDT_1d_B 13%, 149 ETHUSDT_4h_A 12%, 149 MATICUSDT_1d_A 12%, 149 BCHUSDT_1d_B 11%, 149 SOLUSDT_1d_B 10%, 149 BCHUSDT_4h_B 10%, 110 SS 10%, 114 KP 7%, 55 C3 6%, 149 BTCUSDT_1d_A 6%.
  * B (152 diverse): 149 SOLUSDT_1d_A 15%, 149 MATICUSDT_1d_A 15%, 56 F9 14%, 149 DOGEUSDT_4h_C 13%, 149 BCHUSDT_4h_A 13%, 149 SOLUSDT_4h_A 13%, 72 G14 11%, 149 SOLUSDT_1d_B 11%, 149 DOGEUSDT_1d_A 11%, 149 BCHUSDT_1d_A 11%, 58 G2 10%, 149 MATICUSDT_1d_B 10%, 149 XRPUSDT_4h_A 9%, 149 BCHUSDT_4h_C 9%, 149 SOLUSDT_4h_B 8%, 149 SOLUSDT_1d_C 8%, 149 XRPUSDT_1d_A 8%, 149 DOGEUSDT_4h_A 7%, 149 LTCUSDT_4h_A 7%, 149 DOGEUSDT_1d_B 6%.
  * C (tutte e 267 con peso; 28 hanno toccato almeno il 5%), peso medio: 174 B 15,1%, 183 A 9,0%, 183 B 9,0%, 174 A 7,4%, 187 A 6,8%, 187 B 6,5%, 110 SS 5,5%, 149 SOLUSDT_1d_A 4,0%, 114 KP 4,0%, 178 F5_A 3,8%, 84 G20 3,3%, 223 A 2,4%, 149 BNBUSDT_4h_A 2,4%, 149 DOGEUSDT_4h_C 2,1%, 178 F5_B 2,0%, 149 MATICUSDT_4h_A 1,8%, 149 SOLUSDT_4h_A 1,7%, 123 RRB 1,1%, 149 SOLUSDT_1d_B 1,1%, 218 B 1,0%.
* Mercati (terzili della prova di 13 settimane del Bitcoin e del funding medio, 52 settimane ciascuno): media settimanale di A meno F5, in punti: Bitcoin in discesa -1,36, fermo -0,65, in salita -0,51; funding basso -1,11, medio -0,30, alto -1,11. B: discesa -0,93, fermo -1,69, salita -0,04; funding basso -1,29, medio -1,14, alto -0,23. In nessun mercato A o B stanno sopra F5 in media.

## Variante migliore e sua sensibilità alle varianti vicine
La migliore è C (Hedge), ma non passa: Sharpe 0,99 contro 1,77 di F5 e 1,54 delle quattro; con spese doppie 0,95 (poco sensibile alle spese). A e B sono sensibili alle spese
(spese doppie le portano sotto zero) e sono vicine al caso (percentile 77 e 73). Nessuna variante vicina è stata provata (non previste).

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati rilevato. Le misure del mercato sono finite in tutte le settimane (controllo nel codice).
* La scelta perfetta ha un composto di miliardi: è solo il tetto matematico delle 5 migliori su 267, senza senso come obiettivo.
* La biblioteca contiene serie di cui molte sono la stessa strategia in versioni diverse (per esempio decine di «149 ...»): il filtro 0,8 le evita solo in parte.
* Il commit nel registro delle varianti è quello di HEAD al momento della corsa; il codice non è committato (come da brief).

## Chiuso prima del calcolo (letture delle regole che ho dovuto scegliere)
Nessuna lettura che cambia l'esito in modo visibile, ma i numeri dipendono da queste scelte, tutte fissate prima di vedere il risultato:
1. Dati delle strategie solo dal 4 gennaio 2021 (anche per chi aveva valori prima); «26 settimane prima» = almeno 26 valori non mancanti nel pool dal 2021; «ha il valore di quella settimana» = valore non mancante.
2. Settimana di una misura/caratteristica = decisione del lunedì con i dati fino alla domenica (apertura del lunedì inclusa); il target di B e il rendimento in A sono quelli della settimana che parte quel lunedì.
3. Misure: rendimenti da apertura a apertura; volatilità = scarto tipo (ddof=1) dei rendimenti giornalieri × √365; altcoin = universo di G1 (le 100 per volume, `terza.universo_lunedi`) meno Bitcoin, media semplice dei rendimenti a 4 settimane; funding = media dei 7 giorni (`sesta.funding_7`/7) e dispersione con ddof=1; velocità con correlazione dei ranghi fra monete dell'universo di oggi; ampiezza = chiusura di ieri sopra la media delle 50 chiusure fino a ieri (monete con tutti i 50 giorni).
4. A: standardizzazione e vicini sulle settimane dal 4 gennaio 2021 fino alla settimana prima; punteggio = media dei valori mancanti esclusi (nessun minimo di settimane); i candidati si prendono in ordine di punteggio con media positiva; filtro 0,8 con correlazione sulle 52 settimane prima con i valori in comune.
5. B: `early_stopping=False` (di serie scatterebbe sopra le 10.000 righe e non farebbe 300 alberi); caratteristiche: rendimento composto a 4, 13, 26 settimane, scarto tipo a 26 × √52, correlazione a 26 con il Bitcoin (apertura-apertura) e con F5 (valori mancanti nella finestra: caratteristica mancante, gli alberi la trattano). Addestramento il primo lunedì di gennaio, aprile, luglio, ottobre con le coppie con settimana finita; mediana delle strategie disponibili di quella settimana.
6. C: i pesi esistono per le strategie disponibili (con 26 settimane); partenza uguale alla prima settimana con disponibili (5 luglio 2021); chi entra prende il peso medio; chi esce cade e si rinormalizza; tetto 20% applicato a ogni lunedì sul peso tenuto (anche come stato per la settimana dopo), eccesso ridiviso in proporzione ai pesi restanti.
7. Spese: pesi vecchi = pesi della settimana prima senza il ribilanciamento del prezzo; la prima settimana del 2022 parte da F5 al 100%. «Tutte a pesi uguali» e «scelta perfetta» con le stesse spese (la perfetta anche senza).
8. Quattro a quote fisse: F5, G1, G11, G1 neutra al 25% dai file della prova 228 (stessi percorsi).
9. Regimi: terzili sul periodo (13 settimane del Bitcoin; funding medio dell'universo), solo descrittivi.
10. Quando meno di 5 strategie sono scelte il resto va a F5: non è mai successo (quota di F5 come riempimento 0).

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: il problema sembra essere il filo spezzato fra scelta e risultato della settimana dopo (previsione quasi nulla), non un parametro.

## Domande aperte
* Nessuna che cambi i numeri. Da decidere al lettore: se la scelta perfetta (tetto) vale la pena di restare nella tabella con un composto di miliardi, o se riportare solo il rendimento annuo.

## Nota del 16 dicembre 2026 (dopo il calcolo): il file di F5
Il file di F5 usato qui (`programma6/risultati_ventiquattresima/settimane_F5.csv.gz`) non ha la correzione del funding del 23 ottobre;
quello corretto (`programma6/risultati_controllo_parita/settimane_F5.csv.gz`) dà uno Sharpe un po' più basso (2021-2024: 2,04 contro 2,09;
2022-2024: 1,69 contro 1,77). L'esito non cambia: nessuna variante arriva nemmeno all'F5 corretto. Voce P44 del backlog.
