# Prova 60: verifica delle regole (15 dicembre 2026, PRIMA di ogni rendimento)

Stato iniziale: lavoro fermo prima del calcolo (superato: vedi in fondo). Nessun rendimento calcolato, nessuna variante registrata (`varianti.csv` non esiste).
Motivo: lo scarico di FRED (DFF e DTB3) con `scarica.py` ha dato un errore del proxy (connessione chiusa) al primo tentativo; il secondo tentativo e' stato negato dal
controllo automatico dei permessi. Non ho cercato altre vie. Senza DFF e DTB3 il costo del prestito e il rendimento dei contanti non si possono calcolare, quindi non si parte.
Il log di git per la cartella e' bloccato dal controllo dell'area: il commit 096bedc delle regole non l'ho verificato io, e' quello dato dal brief.

## Letture proposte per le ambiguita' (da chiudere prima del calcolo)
1. **Volatilita' solo con dati fino a ieri.** `sigma(t)` usa i rendimenti fino alla chiusura del venerdi' (ultimo giorno della settimana) compreso; l'ordine e' all'apertura del giorno dopo. Il rendimento
   del venerdi' e' noto alla chiusura, quindi niente dati posteriori all'ordine. Finestra n giorni = gli ultimi n rendimenti chiusura-chiusura aggiustati, ddof 1, per radice di 252.
   Variante 3: media esponenziale dei quadrati, lambda 0,94, partenza = varianza campionaria dei primi 60 rendimenti, poi ricorsione; media zero. Variante 4: massimo fra finestra 21 e finestra 63.
2. **Ultimo giorno di borsa della settimana** = ultimo giorno presente nei dati di quella settimana di calendario (copre i venerdi' festivi). **Prima quota** = primo venerdi' con almeno 63 rendimenti
   (anche per le varianti con finestra 21, per avere lo stesso inizio; v3 parte dal primo venerdi' dopo 63 giorni). Periodo di conto: dal 4 gennaio 2016; se il primo venerdi' valido cade dopo
   la partenza, i giorni prima sono fuori dalla serie (si dichiara la data di inizio).
3. **Banda.** Si confronta `E_nuova` con la quota attualmente tenuta; si scambia solo se differenza >= 0,10. La prima quota si apre sempre. Una quota che resta e' tenuta con il suo valore (non si ribilancia
   la deriva dei prezzi: la quota e' sul valore del conto, come in una regola di rendimento giornaliero `E x rendimento`).
4. **Rendimento giornaliero** = `E x (apertura aggiustata(d) / apertura aggiustata(d-1) - 1)`, dove l'apertura aggiustata e' `Open x AdjClose / Close`; E e' quella tenuta fra l'apertura di d-1 e quella di d.
5. **Costo del prestito sulla parte oltre 1.** `(E - 1)+ x (DFF + 1,0%) / 365` per ogni giorno di calendario (il venerdi' pesa 3 notti); DFF dell'ultimo valore noto il giorno prima.
   La parte sotto 1 (`1 - E` se E < 1) rende `DTB3 / 365` per giorno di calendario. La parte di E fra 0 e 1 e' nello SPY; l'interesse sul contante non si conta come costo ma come rendimento.
6. **Costi di scambio.** `0,0001 x |dE|` per lato piu' tassa SEC `0,0000206 x` valore venduto (quando dE < 0: `|dE|`; ogni chiusura parziale e' una vendita). Il lordo e' prima di questi tre costi.
   Lo SPY di confronto e' tenuto al 100% sugli stessi giorni, con un solo acquisto iniziale (costo trascurabile, dichiarato).
7. **Numero N dello sconto = 7.** Contato in `stock/REGISTRO.md` e in `prova_028/griglia.py` (famiglia K: 2 varianti, finestre 21 e 63) piu' le 5 della prova 60, come scritto nelle regole. Nessun'altra riga
   del registro e' etichettata «volatilita' gestita». Accanto, non ufficiale, N = 5 (solo le varianti di questa prova).
8. **Esame.** `prova_001/esame.py` per t robusto e probabilita' con sconto N = 7 via `prova_018/conto.py` (V = dispersione degli Sharpe delle 5 varianti senza quelle con |t| sopra 3; se ne restano
   meno di 2 si usano tutte e lo si scrive). «Ogni anno positivo» = rendimento medio annuo dei netti > 0. Il passo ufficiale conta «batte lo SPY» solo come probabilita' >= 0,80 (lettura severa);
   «guadagno per unita' di rischio sopra lo SPY» e' riportato accanto.
9. **Correlazione con la prova 36**: dalle serie nette in `prova_036/risultati/serie_nette.csv.gz` (colonna V1_media_dei_voti), sui giorni in comune.
10. **Quota a meta' febbraio 2020**: quota tenuta il 14 febbraio 2020 (ultimo venerdi' prima del 19 febbraio, massimo dello SPY).
11. **Giorni con SPY sotto -2%**: rendimento chiusura-chiusura dello SPY del giorno d; si somma il rendimento della variante nello stesso giorno (apertura-apertura, indicato a d).
    Le due basi di tempo differiscono di una seduta: lo dichiaro e basta.
12. **Dati.** SPY da `dati/SPY.csv` (fino al 31/12/2024, `vault.taglia`); DFF e DTB3 da `scarica.py` (richiesta FRED con agente «Mozilla/5.0»; valori vuoti riempiti col precedente). Controllo salti falsi
    sull'apertura aggiustata in `risultati/controllo_dati.md`.

Nessuna variante nuova proposta.

## Cosa serve per ripartire
Che il proprietario o la sessione principale ammetta lo scarico di DFF e DTB3 da FRED (`python3 -m stock.ricerca.prova_060.scarica`), oppure metta i due file CSV in `stock/ricerca/dati/p60_fred_DFF.csv` e `p60_fred_DTB3.csv`
(colonne Date, serie). Poi: `prova.py`, i test, le 5 varianti, `RISULTATI.md`, lezioni in `leve_di_profitto.md`.

## Aggiornamento (15 dicembre 2026, dopo il messaggio della sessione principale)
Niente scarico da FRED. DFF e DTB3 letti in sola lettura da `dati/p61_fred_DFF.csv` e `dati/p61_fred_DTB3.csv` (scaricati dalla prova 61). Controllo con `vault.controlla_serie`: nessun errore.
DFF: colonna `DFF`, 6.940 righe 2006-01-01 / 2024-12-31, 0 vuoti. DTB3: colonna `DTB3`, 4.956 righe 2006-01-03 / 2024-12-31, 202 vuoti (festivi: riempiti col valore precedente). `scarica.py` ora legge solo questi file.
N = 7 confermato dalla sessione principale. Letture aggiunte durante la scrittura del codice (non cambiano le regole):
13. Il conto parte dalla prima decisione dal 2016-01-04 (primo ultimo-giorno-di-settimana: 8 gennaio; ordine l'11, quota dal 12 gennaio 2016). I dati prima servono solo per le finestre.
14. Costi di scambio addebitati nel giorno in cui la nuova quota comincia a rendere (apertura-apertura successivo). Prima apertura: costo 0,01% della quota piena.
15. V3: la ricorsione parte dalla varianza dei primi 60 rendimenti disponibili del file (1993) e arriva al 2016 convergita (memoria 0,94: effetto della partenza nullo).
16. Giorni con SPY sotto -2%: rendimento apertura-apertura dello SPY dello stesso giorno della serie (non chiusura-chiusura).
17. L'1,0% di prestito e DFF sono presi il giorno prima di ogni intervallo; l'interesse sul contante e' sulla parte `1 - E` (se E < 1).
