# Prova 131: ambiguità trovate nella verifica (22 dicembre 2026)

**La prova è FERMA prima di ogni rendimento.** Nessuna variante, nessun controllo sui rendimenti, periodo chiuso non aperto. Ho fatto
solo lo scarico (2016 - 31/12/2024) e i conteggi (`copertura.py`, `risultati/copertura.csv`).

## 1. Ferma la prova: come si conta la copertura (l'esito è «parte» o «elenco insufficiente»)
La regola: «quante SPAC quotate per anno si trovano contro il numero noto (Ritter); sotto il 60% in un anno fra 2019 e 2023 la prova
si ferma». Non dice se l'anno è quello del collocamento (unità) o della prima azione ordinaria, né se si conta prima o dopo il filtro
del prezzo. Ritter conta i collocamenti: 59, 248, 613, 86, 31 (2019-2023).

| Lettura | 2019 | 2020 | 2021 | 2022 | 2023 | Esito |
|---|---|---|---|---|---|---|
| A: dopo il filtro, anno dell'azione ordinaria | 59% | 32% | 64% | 155% | 81% | ferma |
| B: elenco prima del filtro, anno dell'azione ordinaria | 68% | 60% (148 su 248: ne manca 1) | 69% | 159% | 90% | ferma |
| C: elenco prima del filtro, anno del collocamento (prima barra dell'unità) | 75% | 70% | 72% | 100% | 87% | passa |
| D: dopo il filtro, anno del collocamento | 51% | 40% | 69% | 95% | 77% | ferma |
| E: titoli quotati durante l'anno | 256% | 113% | 105% | 734% | 1529% | passa (confronto non omogeneo) |

**Proposta: C.** Confronta la stessa cosa di Ritter (collocamenti, per anno di collocamento); l'azione ordinaria comincia a scambiare
settimane dopo le unità, e per questo A e B spostano molte società di fine 2020 nel 2021 (e il 2022 supera il 100%). Il filtro del
prezzo è un passo successivo della regola, non un difetto dell'elenco. **Attenzione**: propongo C dopo aver visto quale lettura passa,
quindi la scelta non spetta a me. Anche con C l'elenco perde il 25-30% delle SPAC del 2019-2021, e con il filtro (D) nel 2020 resta il 40%.

## 2. Altre ambiguità, da chiudere nello stesso giro (lettura prudente che userei)
1. **Titoli già quotati a gennaio 2016** (inizio non osservabile): fra gli ammessi sono 6. Lettura: fuori.
2. **SPAC diventate un'altra società con lo stesso simbolo**, e nomi non da SPAC: 111 ammessi su 748 hanno almeno una chiusura sotto 8 $
   dopo il giorno 60, e «i più sotto il valore per primi» li comprerebbe per primi (38 ammessi non hanno «Acquisition» o «Merger» nel nome).
   Lettura: la regola com'è scritta, senza soglie nuove. Domanda aperta: si vuole escludere chi è sceso molto sotto il deposito? Sarebbe
   un parametro nuovo, da fissare adesso, prima dei rendimenti.
3. **Cambi di simbolo quasi assenti prima del 2019** nelle operazioni di Alpaca (2 nel 2017, 2 nel 2018, 53 nel 2019): nel 2016-2018
   l'uscita 10 giorni prima in pratica non si può fare e si esce all'ultimo prezzo del vecchio simbolo. Nello sviluppo nessun cambio
   dopo il 31/12/2024 viene usato.
4. **Segmento che nasce da un cambio di simbolo**: non è una nuova quotazione, fuori. Buco di oltre 10 giorni di borsa: titolo nuovo.
5. **«Holdings Corp» di classe A**: «classe A» vale solo per «Holdings Corp», non per le altre tre parole. Nessun filtro di borsa.
6. **Orari**: decisione il venerdì (o ultimo giorno della settimana) con i dati del giorno prima, ordine alla chiusura del venerdì.
   L'uscita prima del cambio si esegue alla chiusura del giorno esatto; le vendite a 11,00 / 11,50 / 12,00 $ solo il venerdì.
7. **Peso**: ogni acquisto vale 1/25 del conto (V3 1,5/25) e non si ribilancia; il limite del 2% del controvalore vale per gli acquisti.
8. **V4 e V5**: la parte V2 è lo stesso portafoglio di V2; V5 si ribilancia ogni venerdì; SPY costa 0,02% per lato (`README.md`), i titoli
   sottili 0,15%. Nel controllo 0,40% cambia solo il costo dei titoli sottili.
9. **Controllo a caso** («pavimento tolto»): stessa V2, ma l'acquisto sceglie a caso fra tutti i titoli ammessi, senza soglia di prezzo,
   200 volte; uscite uguali.

## 3. Dopo i chiarimenti (REGOLE.md, «Chiarimenti del 22 dicembre 2026»): controllo a mano e letture aggiunte, tutte prima dei rendimenti

### Controllo a mano di 10 dei 111 titoli (seme 131, `controllo_a_mano.py`)
| Titolo | Cosa si vede | Esito |
|---|---|---|
| ARIZ (Arisz) | da 11,19 a 7,36 il 23/2/2024, cambio in FUFU l'1/3 | vero, resta |
| BRAC (Black Ridge, poi Broad Capital) | 4,45 fermo a volume zero dal 2019 al 2022, poi un'altra società | **errore provato: simbolo riusato** |
| DHCA (DHC) | da 11,01 a 7,49 prima del cambio in BNAI | vero, resta |
| ESAC (ESGEN) | da 11,52 a 6,21 prima del cambio in ZEO | vero, resta |
| GLAC (Greenland, poi Global Lights) | 7,02 fermo a volume zero dal 2019 al 2023, poi un'altra società | **errore provato: simbolo riusato** |
| IACB (ION 2) | 7,95 l'ultimo giorno prima del cambio in CTV | vero, resta |
| KYCH (Keyarch) | discesa a 7,01 e risalita prima del cambio in ZOOZ | vero, resta |
| LGST (Semper Paratus) | da 11,05 a 4,51 prima del cambio in TVGN | vero, resta |
| LTN (Union Acquisition) | da 10 a 5,35 nel mese della fusione (marzo 2019), nessun evento in Alpaca | vero per quanto si vede, resta |
| TLGA (TLG One) | discesa a 6,06 prima del cambio in ELIQ | vero, resta |

Correzione dell'errore provato (meccanica, per tutti i titoli, non solo per i 10): un tratto di **almeno 60 giorni di fila a volume zero**
si toglie, e il simbolo si divide in due titoli. I titoli veri restano tutti. La soglia di 60 è una scelta mia. Controllo di copertura rifatto
sui dati puliti, stessa lettura: 2019 83%, 2020 69%, 2021 77%, 2022 102%, 2023 90% (`risultati/copertura_pulita.csv`): passa.

### Letture aggiunte
1. Un «cambio» con lo stesso simbolo prima e dopo (83 casi in Alpaca) non è un cambio di simbolo.
2. È un cambio di simbolo anche la fusione con scambio di azioni in cui il nuovo simbolo è diverso (`stock_mergers`): senza, molte SPAC
   passate a una nuova società non avrebbero l'uscita prima del voto. Non ho calcolato la prova senza questa lettura.
3. La simulazione parte in contanti il 2/1/2019: nessun risultato del 2016-2018 entra, neanche per le posizioni ereditate.
4. Un ordine si esegue solo in un giorno con scambi veri; dividendi e frazionamenti di Alpaca applicati ai titoli tenuti.
5. Il limite del 2% si calcola sul valore dell'ordine con un conto fisso di 25.000 $ (V3: 1.500 $).
