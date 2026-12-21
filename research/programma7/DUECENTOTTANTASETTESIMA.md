# Prova 287 (RW): F5 con la tendenza, con i pesi riportati agli obiettivi a metà settimana

Regole di strategy-scout del 21 dicembre 2026 (giro delle 08:17), **scritte prima di ogni calcolo** (nessun risultato di questa idea è stato visto). Idea nuova
(numero di coda da dare). Numero di prova provvisorio 287; file da non committare finché la sessione principale non lo fa.

## Da dove viene (il perché forte)
* **Un fatto visto in avanti.** Domenica 20 dicembre F5 è salita a +1,4% e ha chiuso a −4,5% (`research/miglioramenti/misure_f5/f5_20dic.md`): tre monete vendute
  (USELESS +13%, INIT +17%, VVV +9%) hanno tolto da sole 3,4 punti. Una moneta venduta che sale **pesa di più ogni giorno** (il valore dello short cresce con il prezzo):
  dopo una settimana di rialzo una vendita nata al 2% del capitale può valere 3-4%, e il peso non torna mai indietro finché non è lunedì. Nel bot i pesi si fissano
  il lunedì e poi «si muovono con i prezzi» (`programma7/DUECENTOTTANTADUESIMA.md`: fino al 99,5% del capitale a metà settimana per una moneta, anche col tetto del 30%
  che vale solo al lunedì). È una perdita di forma convessa: il lato venduto perde più di quanto guadagna a parità di mossa.
* **Ragione economica.** Chi vende allo scoperto con leva risponde a un margine: un rialzo forte costringe i corti a ricomprare (Brunnermeier-Pedersen 2009, liquidità di
  mercato e di finanziamento) e la mossa si autoalimenta; ripristinare i pesi è la risposta classica dei gestori (ribilanciamento a soglia, Perold-Sharpe 1988 per la
  convessità delle regole di ribilancio; Rubinstein 1991). Qui l'altro lato è chi ricompra in fretta: il ribilancio vende (ricompra gli short) **dopo** che la moneta
  è salita, quindi può costare (inseguire il rialzo), per questo si misura.
* **Cosa è già chiuso, e perché questa è un'altra cosa.** Le uscite dentro la giornata (257, 258), lo stop a fine settimana (183), il tetto per moneta al lunedì (61, 152,
  282) **non** toccano i pesi a metà settimana: non è mai stato provato riportare le stesse monete ai pesi obiettivo prima del lunedì dopo. Cercato nel registro
  (`--cerca` ribilancio, soglia, pesi, tetto, deriva; prove 61, 152, 183, 257, 258, 282): nessuna prova. L'idea 255 (ora del ribilancio) cambia l'ora, non la frequenza.
* **Stima del guadagno** (su 1.000 USDT al 300%): non cerca più rendimento ma meno giorni brutti (obiettivo del proprietario). Se riesce: giorni sotto −4,5% ridotti di un
  quarto o più senza perdere il guadagno; vale circa 4-6 punti l'anno in discesa meno profonda e più leva sostenibile; probabilità circa 0,3 (le spese in più e il
  rincorrere i rialzi possono mangiare il vantaggio). **Atteso circa 5 USDT l'anno.**

## Dati
Pannello giornaliero e candele a 1 ora già nostre (`vault.pannello_sviluppo`, `vault.ore_sviluppo`), solo fino al 31 dicembre 2024. Funding vero. Nessun dato nuovo.

## Strategia e motore
Base: F5T della prova 278 (F5 al 300%, lunedì, filtro T1_s, stop del conto vero) con il tetto del 30% per moneta della 282 (variante C), motore orario copiato da
`research/programma7/duecentosettantottesima.py`. Cancello zero sul motore: senza ribilancio a metà settimana deve ridare `giorni_F5_T1_s.csv.gz` della 278 e la 282 C
(capitale finale entro lo 0,1%).

## Le 3 varianti (fissate qui; le monete non cambiano mai fra un lunedì e l'altro)
* **A, giovedì**: ogni giovedì alle 00:00 UTC ogni moneta torna al peso obiettivo del lunedì sul valore del conto di quel momento (tetto 30% compreso).
* **B, ogni giorno**: lo stesso ogni giorno alle 00:00 UTC (il caso estremo: massimo costo, massima disciplina).
* **C, a soglia**: ogni giorno alle 00:00 UTC solo le monete con peso sopra 1,5 volte il peso obiettivo (o sopra il tetto del 30%) tornano al loro peso obiettivo; le altre non si toccano.
Riferimento (non è variante): F5T 278 + tetto 282 C senza ribilancio. Scambi a mercato 0,05% più scarto (0,01% BTC, ETH, SOL, 0,02% le altre), funding vero, tutti
gli scambi in più contati. Stress: scarto triplo.

## Cosa si scrive per ogni variante e per il riferimento (2021-2024 e 2022-2024)
Rendimento di ogni anno, composto, Sharpe dei giorni, deviazione di un giorno, **numero e quota dei giorni sotto −4,5% e sotto −3%**, peggior giorno, discesa più grande,
giorni «positivi a metà giornata e chiusi sotto −3%» non si misurano (serve il minuto), stop, peso massimo di una moneta e giorni sopra 1,5 volte l'obiettivo, spese
in più l'anno, differenza giornaliera contro il riferimento con t robusto.

## Cancello zero contro F5 e G1
È una variante di F5T: le monete sono le stesse (quota sullo stesso lato 100% per costruzione), correlazione dei rendimenti giornalieri col riferimento attesa sopra 0,95.
Non è una strategia nuova né una compagna: entra, se passa, accanto a F5T e non al suo posto.

## Quando passa (con le regole scritte ora)
Una variante passa se, sul 2022-2024 e su 2021-2024: (1) il composto è almeno il 95% di quello del riferimento; (2) i giorni sotto −4,5% sono almeno un quarto meno
del riferimento e la deviazione di un giorno e la discesa più grande non peggiorano; (3) ogni anno positivo; (4) con scarto triplo il composto resta almeno il 90% del
riferimento; (5) Sharpe non più basso del riferimento. Le 3 varianti si contano nel conto delle famiglie (`asticella.esame`). Se passano più varianti vale la
meno costosa (C prima di A prima di B). Esito possibile e da scrivere: «il ribilancio costa quanto risparmia».

## Chiuso prima del calcolo (sessione principale, 21 dicembre 2026, 09:25 UTC; verifica in `verifica_duecentottantasettesima.md`)
Le quindici scelte della verifica sono accettate tutte, prima di vedere qualunque rendimento (la verifica non ha calcolato nessuna variante).
1. Il cancello zero è contro `giorni_F5_T1_s` della 278 (giorno per giorno) e contro il capitale finale di `C_ora` della tabella della 282, entro lo 0,1%
   (la serie `giorni_F5T_C` della 282 ha lo stop al minuto e il motore orario non la ridà).
2. Lo stop del conto è quello orario, come nella 278; il bot ha lo stop al minuto: limite scritto nel rapporto.
3. Il ribilancio a metà settimana si fa alla chiusura dell'ora 23 del giorno prima: A il giovedì; B e C da martedì a domenica; il lunedì mai (c'è il cambio di F5).
4. Se lo stop scatta, prima lo stop e nessun ribilancio.
5. Il peso obiettivo è quello del lunedì (con il filtro e il tetto del 30%), in quota del valore del conto in quel momento.
6. I costi solo sul volume scambiato, a mercato (0,05% più lo scarto); l'apertura del lunedì come nella 278.
7. Il funding è lineare sui pesi del lunedì in tutte le serie (non misura il funding in più delle vendute salite: limite scritto).
8. Una moneta senza una candela oraria vera nelle 24 ore prima: peso non toccato, costo zero; si contano le coppie moneta-giorno.
9. Variante C: il peso di deriva alla chiusura dell'ora 23; «sopra 1,5 volte» vuol dire strettamente maggiore; le monete sopra tornano al peso obiettivo, le altre
   non si toccano.
10. I giorni sotto −4,5% (e sotto −3%): i giorni UTC del motore, compresi quelli fermi per lo stop, confronto stretto; la condizione 2 vuol dire al massimo 0,75 volte
    i giorni del riferimento; con meno di 4 giorni nel riferimento il punto non è valutabile e conta come non passato.
11. «Tenere il 95% del composto»: (1 + rendimento della variante) / (1 + rendimento del riferimento) ≥ 0,95; con lo scarto triplo ≥ 0,90, con anche il riferimento
    a scarto triplo (si triplica solo lo scarto e si rifanno i periodi).
12. Discesa e deviazione «non peggiorano» senza tolleranza; la discesa come `discesa_con_chiusure_orarie`; dal 2022 il massimo riparte dal 1° gennaio 2022, come nella 282.
13. Peso massimo e giorni sopra 1,5 volte misurati alla chiusura dell'ora 23, prima del ribilancio del giorno dopo.
14. Il t robusto settimanale come nella 278 (ufficiale), più un controllo giornaliero con 28 ritardi; `asticella.esame` accanto, come numero in più.
15. I nomi: `287_A_giovedi`, `287_B_ogni_giorno`, `287_C_soglia`, `287_rif`; il registro delle varianti `research/trials/duecentottantasettesima.csv`.
