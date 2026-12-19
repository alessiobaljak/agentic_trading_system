# Prova 274 (MZ): una regola di mezzanotte per i giorni in cui il lato venduto di G1 perde

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (19 dicembre 2026): «cerca la regola per il 2021», dopo l'analisi dei giorni in perdita di G1 nel 2021
(`research/programma7/analisi_2021/G1_2021_GIORNO_PER_GIORNO.md`, `riassunto_2021.json`, commit a3d7b05): 168 giorni in perdita su 362; in
119 di questi il lato venduto ha perso (in media −2,8 punti), e G1 fa in media −0,25% nei giorni con il Bitcoin sopra +3% e +1,41% in
quelli sotto −3%. Il guaio sono le salite di tutto il mercato, che spingono su le monete vendute. Una regola che serva deve essere
**nota alle 00:00 UTC**, prima della decisione di G1 (il bot decide alle 00:05 UTC): si cerca sul 2021 e si prova sul 2022-2024.
Accanto: la prova 206 (F5 con il lato venduto ridotto quando il Bitcoin sta sopra la media dei 100 giorni) ha guadagnato nel 2021 e perso la
protezione nei ribassi; qui la regola è di ogni giorno e si sceglie solo sul 2021.

## La strategia e il motore
G1 **al 300%** (pesi ×1,5) con lo stop del conto vero, dal motore orario della prova 257
(`research/programma7/duecentocinquantasettesima.py`, con i punti 1-15 della sua sezione «Chiuso prima del calcolo»), **senza** le regole di
uscita della 257: la giornata si tiene dalle 00:00 alle 00:00. Il motore si copia nel file della prova e non si tocca quello della 257.
Senza la regola, il motore deve ridare `risultati_duecentocinquantasettesima/base_G1.csv.gz` (capitale finale entro lo 0,1%).

La regola cambia solo i **pesi del giorno**: le monete scelte da G1 restano quelle (stessa banda, stesso universo); si moltiplica per un
fattore il lato indicato. Spese e funding si calcolano sui pesi cambiati, con lo stesso motore (un peso che cambia per la regola paga lo
scambio come ogni altro ribilancio).

## I segnali (tutti noti alle 00:00 UTC del giorno k: solo righe del pannello prima del giorno k)
Con `C` le chiusure del pannello giornaliero e `i` l'indice del giorno k nel pannello (la riga `i-1` è il giorno prima, chiuso alle 00:00):
* **S1** Bitcoin il giorno prima: `C[i-1]/C[i-2] − 1` sopra `x`, con `x` = 0, +1%, +2%, +3% (4 segnali);
* **S2** Bitcoin nei 3 giorni prima: `C[i-1]/C[i-4] − 1` sopra `x`, con `x` = 0, +3%, +6% (3);
* **S3** Bitcoin nei 7 giorni prima: `C[i-1]/C[i-8] − 1` sopra `x`, con `x` = 0, +5%, +10% (3);
* **S4** Bitcoin sopra la sua media: `C[i-1]` sopra la media di `C[i-n..i-1]`, con `n` = 20, 50, 100 (3);
* **S5** l'ampiezza: la quota delle monete dell'universo del giorno (`universo_del_giorno`) con `C[i-1]/C[i-2] − 1 > 0` sopra `x`, con
  `x` = 50%, 60%, 70% (3);
* **S6** il lato venduto di G1 ha perso il giorno prima: `Σ_j W1[k-1, j] · R[k-1, j]` sui soli pesi negativi (pesi senza il 300%, solo il
  prezzo) sotto `y`, con `y` = 0 e −2% (2);
* **S7** G1 ha perso il giorno prima: il rendimento del giorno k-1 della serie di G1 **senza la regola** sotto 0 (1).

19 segnali. Quando un segnale non si può calcolare (dati mancanti), quel giorno la regola non agisce.

## Le azioni
Quando il segnale è acceso, il giorno k:
* **a** il lato venduto a metà (pesi negativi × 0,5);
* **b** il lato venduto a zero;
* **c** tutto il conto a metà (pesi × 0,5).

19 × 3 = **57 regole**, ognuna nel motore su tutti i giorni dal 4 gennaio 2021 al 29 dicembre 2024.

## Come si sceglie (solo sul 2021) e come si prova (sul 2022-2024)
* **Scelta**: la regola con il rendimento composto più alto sui giorni del 2021 (dal 4 gennaio al 31 dicembre 2021), con spese e stop. A
  parità (meno di 0,1 punti), quella con il segnale acceso meno giorni. La scelta si scrive nel file dei risultati prima di guardare il
  2022-2024 (il programma stampa la scelta e poi calcola il resto; si consegnano comunque tutte e 57).
* **Prova sul 2022-2024** (giorni dal 1° gennaio 2022 al 29 dicembre 2024), contro G1 senza la regola, stesso motore e stessi costi. La regola
  scelta passa se:
  1. il rendimento composto del 2022-2024 è più alto di G1, e più alto in almeno 2 dei 3 anni;
  2. lo Sharpe dei giorni del 2022-2024 (annualizzato su 365) non è più basso di quello di G1;
  3. **la somma delle perdite dei giorni in perdita** del 2022-2024 è più piccola di quella di G1 (l'obiettivo del proprietario: meno giorni
     in perdita o perdite più piccole);
  4. la discesa più grande (con le chiusure orarie) sul 2021-2024 non è più profonda di quella di G1 di oltre 3 punti;
  5. l'esame in vigore (`research/programma6/asticella.py`, `esame`) sul 2021-2024, con le 57 regole nel conto, e nessun anno negativo.
* Si scrivono anche: per le **5 regole migliori del 2021** i numeri del 2022-2024 (per vedere se la classifica regge fuori dal 2021), e per
  tutte le 57 il rendimento di ogni anno, i giorni con il segnale acceso e la differenza settimana per settimana contro G1 (media, t con
  le settimane efficaci).

## Il periodo chiuso
Solo il periodo di sviluppo, fino al 31 dicembre 2024 (`research/VAULT.md`). Una regola che passa i punti 1-5 va dal revisore; il periodo
chiuso si apre una volta sola, con lo stesso codice.

## Cosa si consegna
`research/programma7/duecentosettantaquattresima.py`, `RISULTATI_DUECENTOSETTANTAQUATTRESIMA.md`, `risultati_duecentosettantaquattresima/`
con la serie dei giorni di ogni regola (`giorni_<segnale>_<azione>.csv.gz`, colonne `rendimento` e `capitale_fine_giorno`), la tabella delle
57 regole e `research/trials/duecentosettantaquattresima.csv` (una riga per regola, anche le fallite). A schermo al massimo 20 righe.

## Conto delle prove
57 varianti, una famiglia: «ridurre l'esposizione di G1 con un segnale noto a mezzanotte».

## Chiuso prima del calcolo (verifica di strategy-researcher, 19 dicembre 2026; letture della sessione principale)
Si accettano **tutte le 19 proposte** di `verifica_duecentosettantaquattresima.md`, così come sono scritte lì (quel file fa parte delle
regole), con una sola correzione: la scelta del 2021 si scrive in `risultati_duecentosettantaquattresima/scelta_2021.json` prima di calcolare le
misure del 2022-2024; il registro lo scrive solo la sessione principale. Le principali:
1. «Sopra» e «sotto» sempre stretti; S4 con la chiusura `i-1` dentro la media; un controllo automatico azzera le righe del pannello da `i`
   in poi e verifica che i segnali del giorno k non cambino.
2. S5: denominatore = monete dell'universo del giorno con le due chiusure finite; con 0 monete la regola non agisce.
3. S6 con `W1[k-1]` senza il 300% e `R[k-1]` (−2% è del lato venduto, non del conto); S7 con il rendimento del giorno k-1 della base
   riprodotta (`< 0` stretto; i giorni fermi dopo lo stop non accendono); il 4 gennaio 2021 S6 e S7 non agiscono.
4. Pesi della regola `W_r = W1 · 1,5 · f`; `te.conto`, `spese_a_limite` e `apertura` si rifanno su `W_r`; candele orarie e `nz` dai pesi senza
   regola, con `w = W_r[:, nz]`.
5. Una corsa sola e continua per regola dal 2021 al 2024: lo stato dello stop passa al 2022-2024 (scritto come limite). Parità del 2021: 0,001
   sul composto, poi meno giorni accesi, poi l'ordine della tabella.
6. Punti 1-4: composto e anni sui 1.094 giorni del 2022-2024, «più alto» stretto; Sharpe con `ddof=1` e √365, giorni fermi compresi, `≥`
   senza tolleranza; punto 3 = somma dei rendimenti negativi in valore assoluto, stretto; discesa `dd_regola ≥ dd_G1 − 0,03`.
7. Esame: le 57 serie in `nuove` come nella 257, la scelta come candidata; si scrive quante famiglie conta `asticella`. Accanto, senza peso,
   i numeri del solo 2022-2024.
8. Controllo del motore: capitale finale entro lo 0,1% di `base_G1` e stessi giorni di stop.
