# Prova 147: controllo dei dati (28 dicembre 2026)

## Ricerca nel testo SEC
* 5.035 documenti (moduli 8-K e 6-K, 2016-2024) con le due frasi «rounded up» e «reverse stock split»; interrogati 108 mesi, documenti letti = totale dichiarato dalla ricerca, nessun mese vuoto. 5.030 letti, 5 non testuali.
* Salvati solo i pezzi di testo attorno alle parole chiave (5,7 MB con i prezzi, in `ricerca/dati/p147/`, fuori da git).

## Passo 3: controllo a mano di rapporto, data e clausola (50 casi)
* **Primo giro (seme 147): non passato**, circa 40 giusti su 50. Errori: clausole di fusioni, scorpori o contratti di dipendenti (INPX, SFT, VIEW, NRBO); clausole al passato o di un raggruppamento precedente (RNVA, MULN, BCAN); raggruppamento seguito da frazionamento (NTN); data legale presa come primo giorno (RMGN). Il lettore è stato corretto prima di leggere qualsiasi prezzo (AMBIGUITA 16).
* **Secondo giro (seme 1470, casi nuovi): 45-46 giusti su 50**. Sbagliati: VIVE (rapporto 10 invece di 8), HCMC (rapporto e clausola del raggruppamento precedente), SWI (efficacia un giorno prima del primo scambio raggruppato), SKYE (clausola di fusione); dubbio WINR (rapporto). Sulla sola lettura di rapporto e data: 46-47 su 50. **Passa** (limite 90%).
* Il controllo è fatto dalla stessa istanza che ha scritto il lettore, leggendo i pezzi di testo e non i documenti interi.
* Dopo il secondo giro un solo ritocco (parole delle fusioni), senza un terzo controllo.
* Rapporto letto dal testo uguale a quello di Alpaca: 84% di 191 eventi (nel calcolo vale quello di Alpaca; le differenze viste sono per lo più intervalli «da 1 a N» o rapporti di raggruppamenti vecchi).

## Passo 4: prezzi
* Eventi tenuti dal testo: 261. Buoni 198; senza prezzo 32; salto non visto nei prezzi 7; fuori borsa 22; vendita oltre il 31/12/2024: 2.
* **Senza prezzo o dato sbagliato: 39 su 237 = 16,5% (limite 20%): passa**, con poco margine.
* I «senza prezzo» sono in buona parte società che con ogni probabilità erano fuori borsa ma il cui testo non lo dice (regola 9 applicata alla lettera).
* Alcuni titoli quotati (per esempio UAVS ottobre 2024, CETX gennaio 2023) hanno in Alpaca barre a volume zero nell'ultimo giorno utile: non comprati, contati fra i «senza prezzo». Può essere un buco di Alpaca o una sospensione: non verificato.
* I 7 scartati dal controllo del salto avrebbero tutti perso: -5,34 $ in tutto (`risultati/scartati_dal_salto.csv`). Il filtro usa un prezzo successivo all'acquisto, quindi abbellisce di circa 0,6 $ l'anno.
* Volume zero buttato; nessuna serie dopo il 31/12/2024 (`vault.taglia`, `vault.controlla_serie`).
* Test dei conti: `test_prova147.py`, 2 superati.
