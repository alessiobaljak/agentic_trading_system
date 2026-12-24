# Prova 182: punti che si prestano a più letture (scritto il 24/12/2026, prima di scaricare le barre e di vedere risultati)
Per ognuno la scelta presa, la più prudente.
1. **Prima barra dopo la chiusura**: la prima barra esistente dalle 16:00 (13:00) del titolo non può far scattare (contiene l'asta di chiusura).
2. **Entro le 9:28**: valgono solo le barre che iniziano entro le 9:20 (finiscono alle 9:25), per lo scatto e per l'uscita; la barra delle 9:25 arriverebbe alle 9:30.
3. **Controllo del simbolo (15%)**: si confronta la chiusura della barra delle 15:55 (12:55) con l'asta di chiusura originale della tavola (prima di `prudente`). Se dista oltre il 15%, o la barra non c'è, titolo escluso dallo scatto quella notte e contato. La barra serve solo a questo.
4. **Simbolo**: parte prima di `~`, chiesto ad Alpaca con `asof` uguale al giorno g (la società che aveva quel simbolo allora).
5. **Prezzo di partenza**: l'asta originale della tavola (`ch`); `prudente` cambia `ch` solo per la grandezza della posizione, che resta quella di `conto_finale.py`.
6. **Soglia**: chiusura della barra oltre la soglia in senso stretto, con almeno 100 azioni nella barra. L'uscita non chiede volume minimo, basta uno scambio; prezzo minimo se vendiamo, massimo se ricompriamo. Un prezzo estremo nella barra si prende com'è.
7. **Dividendi e frazionamenti**: escluso dallo scatto se ha una data di stacco dopo g e fino alla seduta dopo compresa, secondo le operazioni societarie di Alpaca (dividendi in contanti e in azioni, frazionamenti, raggruppamenti, scorpori) **oppure** secondo un salto oltre 0,5% del rapporto fra chiusura aggiustata e non aggiustata nei file giornalieri già scaricati.
8. **Rendimento con uscita anticipata**: prezzo di uscita / asta di chiusura - 1, stessi costi di prima (compresi 0,01% per lato e il prestito di una notte per i venduti); nessun costo aggiunto per l'orario. Senza scatto resta il rendimento prudente di `conto_finale.py`.
9. **Notte del 31/12/2024**: finisce nel 2025, periodo chiuso. Si chiedono solo le barre fino alle 20:00 del 31/12 e non si guarda oltre.
10. **Sedute corte**: elenco fisso delle chiusure alle 13:00 del 2018-2024.
11. **Rapporto guadagno / discesa per anno**: guadagno composto dell'anno diviso la discesa più grande dentro l'anno. Se uno dei due guadagni è negativo il rapporto inganna: conta migliorato solo se guadagno e discesa sono entrambi non peggiori (e almeno uno meglio).
12. **Discesa e notte peggiore migliorano**: in senso stretto. **Non cala di oltre 1 punto**: guadagno annuo composto, stop meno base almeno -1,0.
13. **Controllo a caso**: per ogni scatto vero con uscita, stessa notte, si sceglie a caso (senza ripetere nella notte) una posizione non esclusa che ha una barra a quella stessa ora (se nessuna, la prima barra dopo) e si esce al prezzo peggiore per noi di quella barra. 200 volte, seme 182, sulla versione fissata (stop 5%).
14. **Posizioni con scambi fuori orario**: almeno una barra con scambi oltre la prima dopo la chiusura, entro le 9:20.
15. **`boats`**: unito alle barre `sip`; si chiede dal 2024 e si scrive il primo giorno con dati.

## Correzione dopo la prima passata (24/12/2026, difetto di scarico, non una scelta sui risultati)
La prima passata (risultati in `risultati/prima_passata/`, righe lasciate in `varianti.csv`) aveva 3.854 posizioni senza barre. Causa: il punto 4. Con `asof` = giorno g i simboli cambiati **dopo** (XYZ, ONC, DJT...) tornano vuoti, perché la tavola è costruita con i nomi di oggi. Correzione: se con `asof` = g il simbolo non supera il controllo del punto 3, si richiede senza `asof` (come fu costruita la tavola) e vale lo stesso controllo.
Seconda correzione (punto 7): il controllo del rapporto aggiustata / non aggiustata usava file che mancano per 1.046 simboli; ora usa anche i pannelli della tavola (`p167`, `prova_006`, `grezze1500`).
