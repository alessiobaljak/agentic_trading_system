# Prova 016: risultati (2016-2024)

Regole: `REGOLE.md`. Letture chiuse prima del calcolo: `AMBIGUITA.md`. Periodo 2025-2026 non letto.

## Riepilogo
**esame intero: no** in tutte e tre le letture (gruppo di 28, altre 20, ognuna delle 48 da sola). Nella versione che decide (C, 4 ore, 28 coppie): netto non positivo; 8 anni in perdita su 9 (2016, 2018, 2019, 2020, 2021, 2022, 2023, 2024); t robusto -3,47 (serve 3); probabilità che non sia fortuna 0,00 (serve 0,80). Il guadagno medio prima delle spese è circa zero o negativo in tutte le durate: le spese non sono l'unica causa.

## La prova come è scritta
Primo ritorno alla media esponenziale di 20 dentro una tendenza con ADX sopra 30, ordine a stop oltre la candela del ritorno, protezione sul minimo (massimo), obiettivo sul massimo (minimo) delle 20 candele prima, uscita dopo 20 candele. Candele di 1, 2, 4 ore (A, B, C; decide C). Quota min(1; 0,5% / distanza della protezione), somma aperta al massimo 5 volte, netto per valuta al massimo 2 volte.

## Implementazione
`calcolo.py` (segnali, ordini, uscite, spese), `conto.py` (conto, esame, file), `controllo.py` (ricalcolo a mano). Strumenti comuni `ricerca/dati.py`, `spese.py`, `esame.py`, non modificati. Nessun commit fatto da me (le regole erano già in git prima del calcolo). Nessun numero casuale, salvo la scelta delle tre operazioni del controllo (seme 16). Per rifare: `calcolo cambi`, `calcolo coppie`, `controllo`, `conto` (moduli `forex.ricerca.prova_016.*`).

## Controllo a mano di tre operazioni
Fatto dopo aver calcolato solo le coppie interessate e prima del calcolo intero; rifatto dopo, stesso esito (`controllo_a_mano.csv`). Candele, media, ADX, ordine e uscita ricostruiti con cicli semplici; differenza e interessi riletti da `differenze.csv` e `tassi.csv`. Ore di New York, senza prezzi.

| | GBPCAD, 4 ore | NZDJPY, 1 ora | EURPLN, 2 ore |
|---|---|---|---|
| Lato | vende | vende | vende |
| Fine candela del segnale | 29/3/2022 09:00 | 14/11/2017 20:00 | 31/8/2020 05:00 |
| Entrata | 29/3/2022 13:00 | 14/11/2017 20:33 | 31/8/2020 08:45 |
| Uscita | 4/4/2022 01:00, a tempo | 14/11/2017 21:06, obiettivo | 31/8/2020 08:58, protezione |
| Differenza pagata | 0,03712% | 0,02855% | 0,06532% |
| Scarto | 0,004% | 0,002% | 0,02% |
| Notti e interessi | 4, -0,01667% | 0 | 0 |

Segnale, ore, motivo, guadagno sui prezzi, differenza, scarto, interessi e netto coincidono con il programma in tutte e tre.

## Versioni provate
Tre (A, B, C), nessun'altra. Registro `varianti.csv` (sei righe: tre per le 28, tre per le altre 20). Nessuna esecuzione interrotta o fallita.

## Risultati per durata
Rendimento l'anno composto; discesa più grande; Sharpe su 260 giorni.

| Gruppo | Candele | Operazioni | L'anno | Discesa | Sharpe | t robusto | Probabilità | Anni in perdita | Leva massima |
|---|---|---|---|---|---|---|---|---|---|
| 28 | 1 ora | 3418 | -21,4% | -88,6% | -5,27 | -15,42 | 0,00 | 9 su 9 | 4,0 |
| 28 | 2 ore | 1960 | -13,4% | -72,7% | -3,14 | -9,41 | 0,00 | 9 su 9 | 4,0 |
| **28** | **4 ore (decide)** | **903** | **-4,6%** | **-36,1%** | **-1,20** | **-3,47** | **0,00** | **8 su 9** | **3,0** |
| altre 20 | 1 ora | 2920 | -32,0% | -96,9% | -7,27 | -19,06 | 0,00 | 9 su 9 | 3,6 |
| altre 20 | 2 ore | 1665 | -23,5% | -91,0% | -5,36 | -16,08 | 0,00 | 9 su 9 | 3,0 |
| altre 20 | 4 ore | 899 | -15,5% | -78,1% | -4,14 | -12,12 | 0,00 | 9 su 9 | 3,0 |

### Guadagno medio per operazione (in % del valore della posizione)
| Gruppo, candele | Prima delle spese | Differenza | Scarto | Dopo le spese | Interessi pagati | Interessi incassati | Netto |
|---|---|---|---|---|---|---|---|
| 28, 1 ora | -0,0167 | 0,0430 | 0,0046 | -0,0643 | -0,0007 | +0,0002 | -0,0647 |
| 28, 2 ore | -0,0164 | 0,0450 | 0,0045 | -0,0660 | -0,0016 | +0,0003 | -0,0673 |
| 28, 4 ore | -0,0017 | 0,0451 | 0,0042 | -0,0509 | -0,0033 | +0,0007 | -0,0535 |
| altre 20, 1 ora | -0,0001 | 0,1007 | 0,0203 | -0,1211 | -0,0020 | +0,0005 | -0,1226 |
| altre 20, 2 ore | -0,0175 | 0,1129 | 0,0215 | -0,1519 | -0,0048 | +0,0011 | -0,1557 |
| altre 20, 4 ore | -0,0315 | 0,1306 | 0,0196 | -0,1817 | -0,0083 | +0,0010 | -0,1890 |

Differenza contata nei tre modi, media per operazione sulle 28 (1, 2, 4 ore): metà e metà 0,0372 / 0,0381 / 0,0382; intera del lato che compra 0,0411 / 0,0430 / 0,0423; usata (la più cara operazione per operazione) 0,0430 / 0,0450 / 0,0451. Con qualunque dei tre il netto resta negativo.

### Per anno (rendimento del conto, %)
| Anno | 28, 1 ora | 28, 2 ore | 28, 4 ore | altre, 1 ora | altre, 2 ore | altre, 4 ore | operazioni 28, 4 ore |
|---|---|---|---|---|---|---|---|
| 2016 | -21,6 | -11,9 | -9,1 | -30,6 | -24,5 | -17,3 | 77 |
| 2017 | -23,6 | -14,7 | +3,6 | -30,6 | -26,3 | -12,2 | 106 |
| 2018 | -16,0 | -12,2 | -4,6 | -36,5 | -25,0 | -16,1 | 92 |
| 2019 | -22,2 | -9,1 | -5,1 | -23,2 | -18,6 | -13,0 | 108 |
| 2020 | -27,9 | -14,8 | -0,2 | -44,3 | -27,4 | -26,9 | 94 |
| 2021 | -18,8 | -14,9 | -2,0 | -30,1 | -24,2 | -11,4 | 81 |
| 2022 | -23,7 | -13,4 | -11,8 | -35,5 | -21,4 | -19,5 | 107 |
| 2023 | -19,4 | -16,1 | -2,4 | -27,7 | -16,7 | -6,3 | 88 |
| 2024 | -18,8 | -13,5 | -8,7 | -26,6 | -26,3 | -15,5 | 150 |

## Coppia per coppia (`per_coppia.csv`, tutte le 48, tre durate)
Nessuna delle 48 passa. Per la probabilità si contano i 144 Sharpe (48 coppie per 3 durate): sono molto diversi fra loro e la soglia che ne esce è alta; la probabilità è 0,00 per tutte. Anche senza di essa: nessuna coppia, a nessuna durata, ha tutti gli anni in guadagno, e nessun t arriva a 3.

| Durata | Coppie in guadagno netto | Guadagno medio positivo prima delle spese | Positivo dopo differenza e scarto |
|---|---|---|---|
| 1 ora | 0 su 48 | 14 | 0 |
| 2 ore | 2 su 48 (USDCAD, CADJPY) | 19 | 2 |
| 4 ore | 4 su 48 (GBPAUD, AUDCHF, CADCHF, CADJPY) | 16 | 5 |

Coppia, operazioni, rendimento l'anno, t.

| Durata | Prime cinque | Ultime cinque |
|---|---|---|
| 1 ora | GBPCAD 146, -0,23%, -0,68; NZDUSD 115, -0,28%, -0,87; EURUSD 99, -0,38%, -1,79; GBPUSD 114, -0,45%, -1,43; AUDUSD 125, -0,47%, -1,56 | USDZAR 138, -2,48%, -4,05; USDHUF 141, -2,48%, -6,18; EURCZK 207, -2,91%, -8,74; EURTRY 151, -3,45%, -5,86; ZARJPY 152, -4,08%, -7,86 |
| 2 ore | USDCAD 70, +0,03%, 0,15; CADJPY 68, +0,02%, 0,08; USDJPY 70, -0,12%, -0,35; EURUSD 59, -0,12%, -0,61; USDDKK 67, -0,17%, -0,69 | USDHUF 86, -2,05%, -5,27; USDTRY 79, -2,17%, -4,89; EURCZK 133, -2,31%, -7,21; ZARJPY 81, -2,37%, -4,44; EURTRY 84, -2,93%, -7,02 |
| 4 ore | GBPAUD 20, +0,34%, 1,56; AUDCHF 41, +0,32%, 1,11; CADCHF 41, +0,01%, 0,05; CADJPY 27, +0,01%, 0,04; USDJPY 29, -0,00%, 0,00 | EURNOK 60, -1,28%, -3,66; EURHUF 53, -1,35%, -4,91; EURPLN 62, -1,41%, -4,81; EURCZK 61, -1,42%, -4,38; USDTRY 48, -1,58%, -4,82 |

## Accanto, senza decidere
* 15/1/2015: fuori dai dati.
* Giorni segnati, versione C, 28 coppie: 7/10/2016 +0,15%; 3/1/2019 0; 5/8/2024 0. Altre 20: 0; 0; -0,63%. Le altre versioni in `gruppi.csv` (il peggiore: -1,60% il 5/8/2024, 28 coppie, 1 ora).
* Una sola valuta: non c'è un guadagno da attribuire; ogni valuta è in perdita in tutti e due i gruppi (`per_valuta.csv`, versione C).
* Differenza doppia (stesse operazioni): 28 coppie -33,3%, -21,5%, -8,7% l'anno (1, 2, 4 ore); altre 20 -50,4%, -37,0%, -25,0%. Esito invariato.
* Lira turca con 20 punti in più: cambia solo le altre 20 (-32,2%, -23,7%, -15,8% l'anno) e USDTRY (da -1,58% a -1,78%) ed EURTRY (da -0,69% a -0,81%) a 4 ore. Esito invariato.

## Sensibilità alle versioni vicine
Le tre durate hanno tutte lo stesso segno. Candele più lunghe perdono meno soprattutto perché le operazioni sono meno.

## Anomalie e possibili errori
* Conteggi coerenti con le regole (28 coppie: circa 380, 218, 100 operazioni l'anno contro 380, 220, 110 previste).
* Protezione toccata nello stesso minuto dell'entrata: sulle coppie da sole, 130 su 3555 (1 ora, 28), 649 su 2987 (1 ora, altre 20), 10 su 958 (4 ore, 28), 88 su 929 (4 ore, altre 20). La protezione si guarda sul prezzo opposto a quello di entrata: dove la differenza è larga rispetto alla candela si esce subito. Segue le regole.
* Per chi vende la protezione è sul prezzo d'acquisto: 20-65 uscite a versione cadono fra le 17 e le 18 di New York, quando la differenza si allarga.
* Buchi: ordini annullati perché il prezzo è riapparso già oltre il livello dopo più di 60 minuti vuoti: 23, 15, 7 (28 coppie; 1, 2, 4 ore) e 29, 27, 29 (altre 20). Candele di 1 ora del 2023: 13% in meno della media degli altri anni (a 4 ore quasi uguali). Giorni di una coppia senza nessuna candela valida: 2, 2, 3 (28) e 60, 67, 80 (altre 20), sommati sulle coppie.
* Ordini non scattati: circa un quarto dei segnali.
* Nessun errore trovato negli strumenti comuni o nei dati.

## Cosa non è verificato
* Le differenze sono misurate su un mese per anno; lo scarto è una stima.
* Le notizie sono orari fissi, non un calendario vero (l'8:15 è messo il primo mercoledì del mese).
* Il controllo a mano copre tre operazioni, non il conto del gruppo, i limiti di leva e l'esame; usa gli stessi `dati.minuti` e `dati.giorni` del programma.
* Nessuna revisione indipendente.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che fermi la lettura. Da sapere: la differenza usata è un po' più cara di tutti e due i modi puri, e agli orari delle notizie delle regole ho aggiunto i due di `forex/README.md`; entrambe le scelte rendono le spese più alte, e il netto resta negativo anche con il conteggio metà e metà.

## Letture scelte
Tutte in `AMBIGUITA.md` (punti 1-25). Le più pesanti: entrata la domenica ammessa dalle 18:00 di New York; ordine che aspetta dopo la fascia vietata; annullamento dopo un buco dei dati; differenza più cara operazione per operazione; conto di riferimento alle 17:00 del giorno prima.
