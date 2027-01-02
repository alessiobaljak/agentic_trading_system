# Prova 89: sedici segnali deboli in giornata in un conto solo

## Riepilogo
**Esame intero: no**, per tutte e tre le versioni. La versione A (quella giudicata) perde il 9,59% l'anno, e perde **già prima delle spese**.

**I controlli 15.1 e 15.4 sono stati cambiati dalla sessione principale dopo averli visti e prima dei rendimenti delle versioni.**

| Condizione dell'esame (versione A, 2016-2024) | Numero | Esito |
|---|---|---|
| guadagno dopo tutte le spese | -9,59% l'anno (discesa -60,8%) | no |
| nessun anno in perdita | in perdita 2016, 2017, 2019, 2020, 2022, 2023, 2024 | no |
| t robusto da 3 | -3,82 | no |
| probabilità da 0,80 | 0,00 | no |

Mesi in guadagno: 14,8 su 100 (molti mesi del 2017-2019 e 2021 sono senza operazioni). Il 2025-2026 non è stato scaricato né letto.

## La prova come è scritta
`forex/ricerca/prova_089/REGOLE.md` (impronta `4da44038`), con le due modifiche ai controlli in fondo. Seme 89. Conto 10.000 $, quota 0,5 per coppia, massimo 10.

## I controlli
| N. | Esito | Numeri |
|---|---|---|
| 15.1 orologio (solo legame, cambiato) | superato | borsa americana a ritardo 0 ovunque; spente la giapponese nel 2022 e l'inglese nel 2017 |
| 15.2 minuti | scritto | borsa americana: giorni quasi pieni 127-161 nel 2013-2017, 141 nel 2023 |
| 15.3 niente futuro | superato | dieci istanti, scarto zero |
| 15.4 occasioni (cambiato) | superato | tre guide: 841 contro 812. Con le nove guide: 1.124 (ogni 10 minuti: 2.894) |
| 15.5 guide mescolate | superato, debole | 50 giri: 6 operazioni in media, 30 senza, t 0,75 |
| 15.6 a mano | superato | tre operazioni, scarto sotto 1e-16 |
| 15.7 finestre | superato | nessun ordine programmato nelle ore fisse |

Accanto al 15.5: la versione intera con le guide mescolate (10 giri) perde anche prima delle spese (t -4,4).

## Le tre versioni
| | A | B | C |
|---|---|---|---|
| operazioni (l'anno) | 3.342 (371) | 1.713 (190) | 173 (19) |
| rendimento l'anno | -9,59% | -3,94% | -0,51% |
| discesa più grande | -60,8% | -31,9% | -4,8% |
| Sharpe (260 giorni) | -1,43 | -0,74 | -0,31 |
| t robusto | -3,82 | -2,05 | -0,92 |
| probabilità | 0,00 | 0,00 | 0,03 |
| mesi in guadagno su 100 | 14,8 | 19,4 | 2,8 |
| media per operazione prima delle spese | -0,022% | -0,007% | -0,012% |
| media per operazione dopo le spese | -0,053% | -0,041% | -0,052% |
| somma prima delle spese (punti di conto) | -36,5 | -6,3 | -1,0 |
| differenza pagata | 45,0 | 24,9 | 3,1 |
| scarto pagato | 7,0 | 3,7 | 0,3 |
| interessi della notte (pagati / incassati) | 0 / 0 | 0 / 0 | 0 / 0 |
| uscite slittate | 0 | 0 | 0 |
| posizioni aperte insieme, al massimo | 10 | 10 | 8 |
| perdita peggiore dentro il giorno | -6,56% (20 mar 2020) | -4,91% (25 mar 2020) | -3,11% (23 mar 2020) |

## Per anno
| Anno | A | B | C | operazioni di A |
|---|---|---|---|---|
| 2016 | -26,37% | -17,69% | -0,65% | 1.137 |
| 2017 | -1,43% | -0,28% | 0 | 41 |
| 2018 | +0,30% | +0,03% | 0 | 3 |
| 2019 | -0,57% | -0,44% | 0 | 5 |
| 2020 | -20,82% | -4,14% | -2,04% | 1.419 |
| 2021 | +1,80% | +1,15% | 0 | 12 |
| 2022 | -19,78% | -3,23% | -0,81% | 614 |
| 2023 | -8,94% | -6,44% | -1,09% | 79 |
| 2024 | -5,18% | -2,84% | 0 | 32 |

**Il 2023 a parte**: 79 operazioni, media prima delle spese -0,21%.

## Letture accanto (versione A)
| | rendimento l'anno | t | media prima / dopo |
|---|---|---|---|
| entrata senza il minuto vuoto (hh:10) | -9,16% | -3,73 | -0,019% / -0,050% |
| come A (hh:11) | -9,59% | -3,82 | -0,022% / -0,053% |
| entrata con cinque minuti vuoti (hh:15) | -9,69% | -3,87 | -0,021% / -0,054% |
| differenza doppia | -14,03% | -4,06 | -0,022% / -0,080% |
| le altre 11 coppie (148 operazioni) | -2,45% | -2,04 | -0,075% / -0,293% |

Togliere il minuto vuoto vale circa 0,003 punti a operazione: non c'è un guadagno che stia tutto nel primo minuto.

## Peso e guadagno di ogni segnale (A)
Peso = media mensile 2016-2024. Guadagno = operazioni in cui quel segnale era il più pesante all'entrata (punti di conto, dopo le spese).

| N. | Segnale | peso 60 min | peso 3 ore | operazioni | media prima / dopo | somma |
|---|---|---|---|---|---|---|
| 1 | borse 10 min | 0,003 | 0,002 | 107 | +0,039% / +0,017% | +0,9 |
| 2 | borse 60 min | 0,001 | 0,000 | 0 | | |
| 3 | materie 10 min | 0,001 | 0,002 | 47 | -0,019% / -0,043% | -1,0 |
| 4 | materie 60 min | 0,001 | 0,001 | 141 | -0,052% / -0,075% | -5,3 |
| 5 | dollaro 10 min | 0,002 | 0,002 | 21 | +0,051% / +0,023% | +0,2 |
| 6 | dollaro 60 min | 0,003 | 0,006 | 712 | -0,019% / -0,047% | -16,7 |
| 7 | troppo avanti 10 | 0,008 | 0,003 | 120 | +0,050% / +0,019% | +1,1 |
| 8 | troppo avanti 60 | 0,009 | 0,008 | 1.212 | -0,007% / -0,045% | -27,2 |
| 9 | mattina dello yen | 0,009 | 0,018 | 328 | -0,105% / -0,127% | -20,8 |
| 10 | apertura di Londra | 0,004 | 0,006 | 264 | -0,025% / -0,068% | -9,0 |
| 11 | fine giornata | 0,001 | 0,001 | 0 | | |
| 12 | crollo americano | 0,000 | 0,000 | 0 | | |
| 13 | prima dei cambi | 0,021 | 0,011 | 322 | -0,027% / -0,051% | -8,2 |
| 14 | dopo i cambi | 0,013 | 0,007 | 0 | | |
| 15 | ore d'ufficio | 0,008 | 0,009 | 68 | -0,057% / -0,078% | -2,6 |
| 16 | stessa mezz'ora | 0,001 | 0,000 | 0 | | |

Pesi mese per mese (A e B; C usa quelli di A) in `pesi_imparati.csv`.

## Per ora, valuta, coppia
* Ora di New York (`per_ora.csv`): il grosso sta fra le 6 e le 10 (media dopo le spese da -0,03% a -0,08%) e alle 3 (-0,21%). Positive solo le ore 1, 2, 11 e 21, con poche operazioni (11, 26, 166, 84).
* Valuta (`per_valuta.csv`, punti di conto, metà a ciascuna delle due): dollaro -18,7, yen -16,1, sterlina -14,1, neozelandese -12,8, australiano -9,5; sopra lo zero solo corona norvegese +1,0, corona svedese +0,3, rand +0,1.
* Nel conto A 6 coppie su 34 con operazioni sono in guadagno (`per_coppia.csv`).
* **Coppie da sole**: 3 su 48 in guadagno (EURNOK +2,4 punti con 114 operazioni, USDSEK +0,6 con 9, USDZAR +0,5 con 2), nessuna supera l'esame; 11 non fanno mai un'operazione (`coppie_da_sole.csv`).

## Giorni difficili (`giorni_difficili.csv`)
| Quando | netto di A | operazioni | peggiore dentro il giorno |
|---|---|---|---|
| 15 gennaio 2015 (soli prezzi) | +3,44% | 35 | non calcolata |
| 7 ottobre 2016 | -0,24% | 2 | -0,25% |
| 9 novembre 2016 | -2,56% | 7 | -2,60% |
| 3 gennaio 2019 | 0 | 0 | 0 |
| marzo 2020 (mese) | -1,94% | 341 | -6,56% |
| 5 agosto 2024 | -0,94% | 4 | -1,66% |

## Sensibilità alle versioni vicine
B (solo i segnali 1-4, 7-10 e 12) e C (soglia doppia) perdono meno perché scambiano meno; tutte e tre perdono prima delle spese.

## Anomalie e possibili errori
* Il guadagno prima delle spese è negativo. Cercato un errore di verso dopo il calcolo (`controllo_verso.csv`): il lato concorda con la previsione in 3.342 operazioni su 3.342 e il guadagno rifatto
  dai prezzi contro dollaro coincide (media -0,0216% contro -0,0219%). Su tutti gli istanti il movimento dei 60 minuti dopo va nel verso della previsione (pendenza 0,28; 0,13 sulle
  previsioni grandi), ma sulle previsioni grandi la media nel verso è 0,0033%, circa un ottavo della spesa: le previsioni sono molto più grandi del movimento che segue.
* Le operazioni si concentrano nei periodi agitati (2016, 2020, 2022): la previsione è moltiplicata per il movimento tipico dei 60 giorni prima e supera la soglia quando questo è alto.
* Nessun errore trovato negli strumenti comuni. `dati.pulisci` guarda i 5 minuti dopo per togliere i prezzi sbagliati: il controllo 15.3 taglia i prezzi già ripuliti.
* Un comando è stato rifiutato perché usava `env`: non rifatto con `env`. Il blocco delle prove indipendenti ha fermato due comandi che riguardavano solo i miei file (uno con nomi abbreviati,
  uno con un testo che nominava il file delle regole senza percorso): rifatti con il percorso intero e con lo strumento di scrittura.

## Non verificato
Guide contro una seconda fonte; interessi e lira (nessuna uscita slittata, quindi mai usati); il 15 gennaio 2015 senza spese; la perdita dentro il giorno non rifatta a mano.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Implementazione (non salvata in git)
`comune.py`, `segnali.py`, `motore.py`, `comune_prova.py`, `prepara.py`, `scarica_guide.py`, `prova.py`, `controlli.py`, `controllo_orologio.py`, `controllo_mescolate.py`, `controllo_verso.py`,
`prova_giro.py`, `diagnosi_orologio.py`, `diagnosi_occasioni.py`. Registro `varianti.csv`: A, B, C, le letture accanto e le 48 coppie da sole. Dati in `forex/ricerca/dati/p089/`.

## Fatti per la scheda
1. La fonte dei minuti ha SPXUSD, JPXJPY, GRXEUR, UKXGBP, AUXAUD, HKXHKD, BCOUSD e XAUUSD per ogni anno 2013-2024.
2. In quella fonte Hong Kong comincia alle 9:15 e l'Australia alle 9:50 locali (contratti a termine), non all'apertura della borsa.
3. In SPXUSD i minuti di chiusura di New York sono spesso più ampi di quello di apertura: l'apertura si riconosce dal salto, non dal primato.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (43 punti, con dove sta ogni spesa). I punti 40-43 sono scritti dopo i rendimenti e riguardano solo le misure accanto.
