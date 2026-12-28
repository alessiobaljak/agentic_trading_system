# Prova 209: comprare dopo l'annuncio di un frazionamento. FERMATA prima dei rendimenti

### Riepilogo
Il controllo 1 non è superato: su 25 annunci a caso, **21** sono davvero il primo annuncio di quel frazionamento (ne servivano 22). Le regole dicono di fermarsi.
**Nessun rendimento è stato calcolato**, né per le 4 versioni né per lo SPY. Le 6 condizioni dell'esame non sono state valutate.
L'esito dipende da come si legge il controllo (vedi AMBIGUITA.md, punto 17): è al limite.

### La prova come è scritta e scala di tempo
`REGOLE.md` (V0: entrata alla chiusura della seduta dopo il deposito, uscita dopo 252 sedute; V1 63 sedute; V2 fino al giorno del frazionamento; V3 entrata il giorno del frazionamento). Barre di un giorno, 2016-2024.
Controllo 1, testuale: «25 annunci a caso letti nel documento: almeno 22 sono davvero il primo annuncio di quel frazionamento (non una clausola di un contratto, non uno vecchio). Un annuncio «chiederemo ai soci di votare» vale come annuncio.»

### Implementazione
`eventi.py` (frazionamenti nei prezzi, società, annunci SEC), `operazioni.py` (filtro alla seduta di deposito), `controllo25.py` (documenti precedenti), `chiusura.py` (controlli e registro), `test_prova209.py` (2 test, superati). Nessun commit. Il conto e l'esame non sono stati scritti.

### Varianti provate
4 registrate in `varianti.csv` (V0-V3), tutte «FERMATA prima dei rendimenti», senza misure. Nessuna versione in più.

### Risultati
| | rendimento annuo | discesa | anni sopra SPY |
|---|---|---|---|
| V0, V1, V2, V3, SPY | non calcolati | non calcolati | non calcolati |

| Condizione | Esito |
|---|---|
| 1-6 | non valutate |

**Eventi**
* Frazionamenti nei prezzi: 174 (uguale alle regole); con 20 $ e 20 milioni: 123, di cui 96 legati da `legame.py` (uguale alle regole).
* Annunci cercati: 109 (società con prezzo e scambi sufficienti in almeno un giorno dei 200 prima). Trovati 86; 20 senza documento, 3 senza il rapporto. Sono il 79%, contro i 28 su 30 della prova delle regole.
* Operabili alla seduta di deposito: **83** (non operabili 3). Per anno di entrata 2016-2024: 8, 8, 8, 2, 10, 12, 9, 8, 18.
* Giorni fra deposito e frazionamento: mediana 31, da 0 a 167.

**Controlli**
| Controllo | Esito |
|---|---|
| 1. Primo annuncio | **21 su 25, soglia 22: NON superato** |
| 2. Almeno 70 operazioni e 7 anni | 83 operazioni, 9 anni: superato |
| 3. Niente righe dal 2025, nessuna entrata prima del deposito | superato sugli eventi |
| Ora del deposito (solo informazione) | 83 su 83 trovati; 52 accettati dopo le 16; nessuna entrata nel giorno di accettazione o prima |

I quattro che non sono il primo annuncio (`risultati/controllo25_precedenti.txt`):
| Società | Annuncio trovato | Annuncio precedente |
|---|---|---|
| SSNC | 26/5/2016 | 6/4/2016, proposta ai soci: azioni in più per un «possibile» 2 per 1 (il caso discutibile) |
| MCHP | 26/8/2021 (esito del voto) | 17/6/2021, proposta ai soci |
| DXCM | 20/5/2022 (esito del voto) | 25/3/2022, proposta ai soci |
| GME | 6/7/2022 | 31/3/2022, un 8-K senza il rapporto |

Altre letture: fra i soli 8-K 24 su 25; «documento vero, non clausola né vecchio» 25 su 25.

### Variante migliore e sensibilità
Nessuna: non calcolate.

### Anomalie e possibili errori di dati
* **Alto**: la regola «primo 8-K con il rapporto» arriva tardi quando la società ha annunciato prima in una proposta ai soci (che non è un 8-K) o in un 8-K senza rapporto: nel campione 4 casi su 25, con 1,5-3 mesi di ritardo.
* **Medio**: la ricerca nel testo della SEC non trova 8-K per diverse società americane che hanno frazionato (per esempio CGNX 2017, ACGL 2018, TJX 2018, PCAR 2023, CPRT 2022, WRB 2022 e 2024). Il perché non è verificato.
* **Medio**: BRO 2018 e CTAS 2024 hanno come «annuncio» un documento depositato il giorno stesso del frazionamento: non è il primo annuncio (non erano nel campione).
* **Basso**: il riconoscimento nei prezzi prende anche scorpori (DELL 2/11/2021, VMware); l'annuncio mancante li scarta.
* **Basso**: BLL, DWDP, TPX, SGH (simboli cambiati) non hanno la società e si perdono.

### Varianti non previste che proporrei (non eseguite)
* Cercare l'annuncio anche nelle proposte ai soci (PRE 14A, DEF 14A) e negli 8-K senza rapporto, prendendo il più vecchio. Sarebbe una regola nuova: va scritta e salvata prima di ogni rendimento.

### Domande aperte
1. Il controllo 1 va letto come «primo annuncio pubblico in assoluto» (21 su 25, prova ferma) o come «primo fra gli 8-K» (24 su 25, prova eseguibile)?
2. Se si corregge la ricerca dell'annuncio, la si fa come prova nuova o come aggiunta alle regole della 209? I rendimenti non sono ancora stati visti.

### Non verificato
* Il giudizio sui 21 «primi» si basa sul documento trovato e sulla ricerca nel testo della SEC per «stock split» (al massimo 12 documenti per società): un annuncio scritto in altro modo, o solo in un comunicato fuori dalla SEC, può esserci sfuggito. Il conteggio vero può solo essere uguale o più basso.
* Gli annunci fuori dal campione non sono stati controllati uno per uno.
* `rettifiche.correggi()`, MTUM, i rimescolati e l'esame: non eseguiti.

### Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-17).
