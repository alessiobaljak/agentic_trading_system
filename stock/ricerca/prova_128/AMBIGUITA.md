# Prova 128: ambiguità trovate nella verifica (22 dicembre 2026)

**La prova è ferma prima del calcolo.** Nessun rendimento è stato calcolato o guardato. Sono stati fatti solo lo scarico dei dati e il
conteggio dei segnali (`conteggi.py`). `varianti.csv` non esiste ancora, perché nessuna variante è stata eseguita. Il periodo chiuso non è
stato toccato.

## A. Che cosa fa il tetto di 30 posizioni (cambia l'esito: da decidere)
La regola: «Al massimo 30 posizioni, peso 1/30 ciascuna della gamba (se i segnali sono di più: i depositi più recenti, a parità il valore
più alto)», «uscita dopo H giorni di borsa», «Un nuovo evento sullo stesso titolo allunga la tenuta».

Il tetto non è un caso raro: lavora **tutti i giorni**. Conteggi 2016-2024 (da aprile 2016), dopo i filtri di prezzo e controvalore
(il filtro sui fondi per nome non è ancora applicato):

| Segnale | H | titoli con segnale ancora valido (mediana; 5° e 95° percentile) | giorni sopra 30 | lettura A: tenuta effettiva mediana | lettura B: eventi scartati |
|---|---|---|---|---|---|
| GRUPPO | 63 | 121 (84; 232) | 100% | 7 giorni | 75% |
| GRUPPO | 126 | 227 (165; 488) | 100% | 7 giorni | 83% |
| CAPO | 63 | 101 (69; 182) | 100% | 12 giorni | 65% |

* **Lettura A** (testo preso alla lettera come classifica): ogni giorno si tengono i 30 titoli con il deposito più recente fra quelli con il
  segnale ancora valido; un titolo nuovo spinge fuori il più vecchio. Con questi numeri H non conta più: **V5 è identica a V3**, la tenuta è
  di circa 7 giorni invece di 63 e gli scambi sono circa nove volte tanti.
* **Lettura B** (il tetto vale all'ingresso): chi è dentro resta H giorni; i posti liberi vanno ai segnali nuovi del giorno, i più recenti
  prima e a parità il valore più alto; chi non trova posto è perso.

**Proposta: lettura B.** Motivi, tutti sul testo e nessuno sui rendimenti: le regole fissano l'uscita dopo H giorni; V5 differisce da V3
solo per H, e con la lettura A le varianti sarebbero 5 e non 6. Dettagli proposti:
1. candidati del giorno = eventi depositati dopo l'ultimo ordine; ingresso alla chiusura del primo giorno di borsa dopo il deposito;
2. «più recenti» = data e ora del deposito;
3. un nuovo evento su un titolo già dentro allunga sempre la tenuta a H giorni dal nuovo ingresso, anche a portafoglio pieno;
4. un segnale scartato non va in coda: rientra solo con un deposito nuovo.

Da sapere per decidere: con la lettura B si tiene circa un quarto degli eventi di GRUPPO, scelti di fatto dal giorno in cui si libera un
posto. Se invece si vuole tenere tutti gli eventi (peso uguale fra tutti, senza tetto) è una variante nuova: non la eseguo.

## B. Il debito quando c'è anche la gamba corta (V3-V6: da confermare)
«Debito oltre il 100% del conto 6,75%» e «corti: ... nessun interesse sul ricavato». In V3-V6 i lunghi sono il 140% e il corto il 40%.
* Lettura alla lettera (**proposta**): il debito è lunghi meno 100%, cioè 40% al 6,75% (2,7 punti l'anno), più il prestito del corto (1,2 punti).
* Altra lettura: il ricavato del corto copre gli acquisti, nessun debito.

La differenza di 2,7 punti l'anno può decidere il criterio del proprietario. Vale presumibilmente anche per le prove 130-133 con la stessa forma.

## C. Letture minori (scelta prudente, si applicano se non arriva altro)
1. **Carica**: si esclude chi ha come titolo solo «10%», «Member of a Group» o niente; tutti gli altri titoli (anche «See Remarks») contano.
2. **CEO o CFO**: parola «CEO» o «CFO» nel titolo (anche «Co-CEO»). I 50.000 $ sono la somma per persona nei depositi dello stesso giorno.
3. **GRUPPO**: finestra di 30 giorni di calendario per data di deposito, compreso il giorno; i 100.000 $ sono la somma degli acquisti con
   carica nella finestra; ogni nuovo deposito con la condizione vera è un nuovo evento; persone distinte per nome.
4. **Moduli corretti** (segno «A»): un acquisto già visto (stesso titolo, persona, data dell'operazione, quantità e prezzo) non crea un evento nuovo.
5. **Universo**: prezzo e controvalore non rettificati, noti alla chiusura dell'ultimo giorno fino al deposito compreso; mediana su 20 giorni
   pieni; fondi esclusi dal nome dell'elenco di Alpaca, come in `dati_comuni.universo_mensile`.
6. **V6**: chiusura dell'ultimo giorno prima del deposito contro quella di 63 giorni di borsa prima, rettificate, almeno -20%.
7. **Pesi**: ogni giorno i pesi tornano all'obiettivo (1/30 della gamba per titolo, IWM sui posti liberi, SPY 100%) pagando i costi sullo
   scostamento. L'IWM dei posti liberi si compensa con l'IWM corto: corto e prestito solo sul netto.
8. **Inizio**: il segnale usa i depositi dal 2015; i prezzi partono dal 2016, quindi nelle prime settimane i posti sono in IWM.

## Controllo dei dati
* OpenInsider, acquisti 2015-2024: 164.109 righe; il mese più pieno ha 4.965 righe (sotto il tetto di 5.000).
* Completezza: 20 giorni su 20 identici a un secondo scarico (`dati/completezza_20_giorni.csv`; due dei giorni sono festivi, con zero righe).
* 30 righe contro la SEC: **non verificato** (la SEC risponde 403).
* Prezzi Alpaca non rettificati: 8.031 simboli chiesti, 6.739 con barre; l'8,4% delle righe con carica 2016-2024 non ha barre. La quota vera
  sugli eventi dell'universo, i simboli riusati e le società sparite vanno ancora controllati.
* Le colonne dei rendimenti futuri (1d, 1w, 1m, 6m) non sono state salvate.

## Dove sono i dati (servono anche alla prova 129)
* `dati/openinsider_P_2015_2024.csv.gz` (e i mesi in `dati/openinsider_mesi/`): colonne di OpenInsider più `url_sec`.
* `dati/barre_raw.csv.gz`: barre giornaliere non rettificate 2016-2024.
* Per la prova 129 mancano ancora gli anni dal 1/7/2003 al 2014 e le vendite.

## D. Dopo le risposte (22 dicembre): come sono state applicate, e scelte sui dati
Le domande A e B hanno risposta in `REGOLE.md`, «Chiarimenti del 22 dicembre 2026»: la riga «La prova è ferma» in cima vale solo per la
prima passata. Le scelte sotto sono state fissate prima di vedere qualsiasi rendimento di portafoglio; le 2 e 3 dopo aver guardato i soli
movimenti estremi dei singoli titoli.

1. **Simboli**: per ogni anno Y le barre sono chieste ad Alpaca con `asof` = 30/6/Y (il titolo che portava quel simbolo allora, seguito nei
   cambi di nome); se il prezzo del modulo non combacia si riprova con `asof` vicino al deposito. Un evento vale solo se la chiusura non
   rettificata al giorno dell'operazione sta fra 0,5 e 2 volte il prezzo del modulo (per le operazioni di prima del 2016 basta che la serie ci sia).
2. **Barre senza scambi** (volume zero): non sono un prezzo. Un buco oltre 10 giorni di borsa chiude il tratto e il titolo conta come sparito.
3. **Rettifiche sbagliate**: rettificato oltre il 50% in un giorno con il non rettificato entro il 25% = si usa il movimento non rettificato.
4. **Fondi**: esclusi dal nome della società nel modulo (ETF, Fund, Income Trust, Term Trust, Closed-End e simili).
5. **Titolo sparito**: esce all'ultima chiusura che c'è, il posto passa all'IWM.
6. **Data spostata**: deposito trattato come avvenuto 63 giorni di borsa dopo (filtri alla nuova data); calcolata solo su V3, la versione fissata.
7. **200 a caso**: stessa data di ingresso e di uscita di ogni posizione di V3, titolo estratto fra gli ammissibili dello stesso quinto di
   controvalore di quel giorno; il confronto è sull'annuo composto del conto (accanto lo Sharpe).
8. **«Titoli» in `operazioni_anno`**: ingressi più uscite; il riallineamento giornaliero dei pesi non è contato come operazione (il costo sì).
