# Prova 81: letture scelte e dove sta ogni spesa

Ricerca nei dati: il terreno lascia libera la forma, quindi qui ci sono solo le letture dei dati, del conto e delle spese. Scritte il 2 gennaio 2027 fra le 12:20 e le 13:35 UTC.

## Letture
1. **Anni** (12:20): guadagni guardati solo dal 1° gennaio 2016 al 31 dicembre 2020. Il 2013-2015 dà storia ai segnali; il modello della ricetta 1 e 3 impara dal 1° gennaio 2015 («servono a insegnare o a dare storia a un segnale», `forex/README.md`).
2. **Cambi ufficiali dal 1999 e dati economici dal 2007** (12:40): usati per insegnare modelli provati nella ricerca; guardati solo il peso imparato e il guadagno del 2016-2020, mai un guadagno di prima del 2016. Nelle ricette congelate i cambi ufficiali servono solo per la distanza dalla media di 1, 3 e 5 anni.
3. **Ora dello scambio** (12:43): le 16:10 di Londra, cioè dopo il cambio di riferimento delle 16:00. Sono le 11:10 di New York, le 12:10 in 15-20 giorni l'anno.
4. **Fine del mese** (12:43): si conta sui giorni lavorativi di Londra (feste fisse, note da sempre). Le feste straordinarie non ci sono: non cadono a fine mese.
5. **Quando si conosce un dato**: prezzi fino a un minuto prima dello scambio; borsa, cambi ufficiali e dati economici del giorno di calendario prima; posizioni dei fondi dal martedì dopo (sette giorni dopo la fotografia, così valgono anche le settimane di festa); nei due periodi di ritardo del README, dal primo giorno utile dopo il recupero (11 marzo 2019, 22 marzo 2023).
6. **Prezzo mancante**: se all'ora dello scambio non c'è un prezzo entro 5 minuti, quella coppia resta com'è e si riprova il giorno dopo alla stessa ora (non al primo prezzo dopo). Le volte sono contate nella colonna `rimandati`.
7. **Taglia**: multipli di 1.000 unità della prima valuta (un centesimo di lotto) su un conto che parte da 10.000 $ e cresce; un ritocco sotto tre quarti di taglia non si fa.
8. **Leva**: somma delle quote 4,6 volte al massimo quando si decide, così con l'arrotondamento resta sotto 5.
9. **Scelta delle coppie**: con le quote per valuta decise, la scelta di quali coppie usare è un conto che minimizza valore aperto e scambi, con costi tondi scritti nel programma (non la tabella delle differenze, che contiene anche anni futuri).

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, commissione compresa | `conto.py`, `piano`: `spese.differenza` all'ora vera dello scambio; si paga tutta su ogni valore comprato, niente su quello venduto |
| Scarto | `conto.py`: `spese.scarto` su ogni ordine, comprato o venduto |
| Notizie forti, spesa per 3 | nessuno scambio cade in quelle finestre: le 16:10 di Londra sono fuori da tutte le ore dell'elenco |
| Interessi della notte e notte tripla, margine in tutti e due i versi | `conto.py`: `spese.notte` sul valore tenuto alle 17:00 di New York, ogni giorno |
| Ordini in attesa | non usati |
| Conversione in dollari | `conto.py`: al cambio del momento in cui si conta (16:10 di Londra e 17:00 di New York) |
| Leva massima 5 | `coppie_giuste.py` e `conto.py`, `tetto` |
| Lira turca, emergenti | non scambiate dalle ricette |
| Perdita dentro il giorno | `dentro_il_giorno.py`, a parte |
