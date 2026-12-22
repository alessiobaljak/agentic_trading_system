# Prova 136: ambiguità chiuse prima del calcolo (22 dicembre 2026)

Scritte prima di scaricare i prezzi e di calcolare qualunque rendimento. Nessuna è tale da fermare la prova: sono chiuse con la lettura prudente o letterale.

## Universo delle azioni
1. **Quali simboli**: unione di tutti i titoli di Alpaca (attivi e non attivi, qualunque borsa di oggi), della tabella DoltHub e di tutti i simboli che compaiono nelle operazioni societarie 2016-2024 (così entrano le società uscite e cambiate di nome). Le barre sono quelle «sip» (solo titoli quotati in borsa), chieste con `asof` = giorno d'acquisto della finestra: il simbolo è quello di allora e il titolo si segue attraverso i cambi di nome.
2. **Fondi e non azioni**: esclusi dal nome (ETF, ETN, fondo, fondo chiuso, privilegiate, warrant, diritti, obbligazioni, unità delle società veicolo) e i titoli oggi su ARCA o BATS (quasi solo fondi). ADR, società di partecipazione immobiliare e società veicolo restano.
3. **«Perdita dell'anno ... dalla prima chiusura dell'anno»**: serve una chiusura con scambi nei primi 5 giorni di borsa di gennaio. Chi è quotato dopo non ha quella chiusura e non entra.
4. **Perdita su quale prezzo**: la variazione di prezzo corretta per frazionamenti e per le società scorporate (è la perdita che si scarica dalle tasse), senza i dividendi.
5. **Filtri**: prezzo non rettificato alla chiusura del sesto ultimo giorno almeno 5 $; mediana di chiusura × volume (non rettificati) sui 63 giorni di borsa fino a quel giorno compreso, fra 1 e 20 milioni (i giorni senza barra contano zero). Serve uno scambio vero il sesto ultimo giorno.
6. **Acquisto**: se il titolo non ha scambi il quinto ultimo giorno non si compra (la quota resta ferma). Nessuna riserva: niente 31° titolo.

## Conto
7. «Uscita al decimo (ventesimo) giorno di gennaio» = chiusura del decimo (ventesimo) giorno di borsa di gennaio.
8. I titoli si comprano una volta a pesi uguali e non si ribilanciano nella finestra. Lo SPY torna al 100% del conto all'entrata e all'uscita. Se la somma di lunghi e corti supera 2 volte il conto a una chiusura, tutte le posizioni si riducono in proporzione fino a 2.
9. Titolo che sparisce nella finestra: esce all'ultima chiusura che c'è (controllo: con -30%); il denaro resta fermo fino alla fine della finestra.
10. Contanti fermi: tasso dei buoni del Tesoro a 3 mesi. Debito: 6,75% sui giorni di calendario / 360. Il ricavato dei corti non rende e non riduce il debito. La serie va all'esame come rendimento del conto (i contanti si tolgono una volta sola, tipo C0).
11. La finestra di dicembre 2024 non si apre nello sviluppo (finirebbe nel 2025). Il 2024 ha solo l'uscita della finestra di dicembre 2023.

## Fondi chiusi comunali (V5, V6)
12. **Elenco fissato per regola, prima dei prezzi**: tutti i titoli di Alpaca e DoltHub il cui nome contiene «Muni», senza ETF, fondi quotati, diritti, obbligazioni, partite sospese e senza i fondi «Taxable» (non esenti). Salvato in `dati/elenco_cef.csv` dallo scarico prima di chiedere i prezzi a Yahoo. Un fondo entra in un anno solo se Yahoo ha la sua serie dal primo giorno dell'anno al sesto ultimo di dicembre. Limite: Yahoo tiene quasi solo i vivi.
13. I fondi chiusi si classificano per variazione di prezzo (senza dividendi); il rendimento in finestra comprende i dividendi. Se i fondi disponibili sono meno di 15 si usano quelli che ci sono.

## Controlli
14. «Stessa regola a giugno»: perdita fino al sesto ultimo giorno di giugno, acquisto il quinto ultimo, uscita al decimo di luglio, anni 2016-2023 (8 finestre come a dicembre).
15. «30 titoli a caso dello stesso universo»: in ogni finestra, estratti senza ripetizione dai titoli ammissibili e comprabili, 1.000 volte, seme 136, stessa uscita di V1.
16. Gennaio 2021 ha solo 19 giorni di borsa: il «ventesimo giorno di gennaio» di V2 è l'ultimo giorno di gennaio (29/1/2021).
