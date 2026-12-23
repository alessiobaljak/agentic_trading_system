# Prova 294 (PA, la pressione di chi è affollato): risultati sul periodo di sviluppo, 23 dicembre 2026

## Riepilogo
Secondo l'esame scritto prima: **non promettente**. La A (funding x D) e la B (funding x logaritmo di 1+D) si fermano al cancello 0 e non hanno
rendimenti. La C (la A con la tendenza e il tetto al 50%) è calcolata e non passa **nessuno** dei sei punti. La credibilità non la giudico io.

## La prova come è scritta (citata) e scala di tempo
Citazioni da `DUECENTONOVANTAQUATTRESIMA.md` (regole 6761540, chiuse in cab8594):

### Regole, sezione 3. Segnale (noto al lunedì 00:00, solo dati prima)
`D = interesse aperto in dollari (ultima ora prima del lunedì) / volume medio giornaliero dei 7 giorni prima` (giorni per sciogliere). `S = funding medio dei 7 giorni (lo stesso di F5) × D`. Si vende il 20% con S più alto (folla lunga grande), si compra il 20% con S più basso (folla corta grande); pesi, quote, 300%, stop e spese come F5 (motore della 282, senza tendenza).
Varianti: **A** `S = funding × D`; **B** `S = funding × log(1 + D)` (meno peso ai valori estremi); **C** la A con la tendenza T1_s della 278 e il tetto al 50% della 282-B. Totale **3**.

### Regole, sezione 4. Cancello 0 (lezione delle prove 189-196)
Quota di monete **sullo stesso lato** di F5 (a caso circa 25%) e correlazione per rango fra S e il solo funding. Si ferma la variante se la quota sullo stesso lato è sopra 70% o la correlazione per rango sopra 0,9 (è F5 con un altro nome); si scrivono tutti i numeri. Controllo del caso: 1.000 classifiche con D mescolato fra le monete, stesso funding.

### Regole, sezione 5. Esame
Contro F5 sugli stessi lunedì (A e B) e contro la 282-B, F5 con la tendenza e il tetto al 50% (C): rendimento composto più alto e in almeno 2 anni su 3, Sharpe non più basso, discesa non più profonda di oltre 3 punti, caso sotto il 95° percentile, esame in vigore (`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`) con le 3 varianti nel conto. **Regola delle compagne** (prova 224), letta anche se una variante non batte la sua base da sola: metà F5 e metà variante, contro F5 da sola e contro F5 + 20% Bitcoin, sugli stessi lunedì; si scrive il risultato e basta, un eventuale passo dopo lo decide la sessione. Si scrivono le settimane migliori e la quota del guadagno nelle 5 migliori.

### Regole, sezione 6. Periodo e consegna
Fino al 31 dicembre 2024 (`research/VAULT.md`). `research/programma7/duecentonovantaquattresima.py`, `RISULTATI_DUECENTONOVANTAQUATTRESIMA.md`, `risultati_duecentonovantaquattresima/` (serie giornaliere `giorni_PA-A.csv.gz`, `giorni_PA-B.csv.gz`, `giorni_PA-C.csv.gz`), `research/trials/duecentonovantaquattresima.csv`; 20 righe a schermo. Una famiglia nuova, 3 varianti.

### Regole, sezione Chiuso prima del calcolo (sessione principale, 23 dicembre 2026, 08:28 UTC; verifica in `verifica_duecentonovantaquattresima.md`)
0. **Il dato**: la verifica ha trovato che «l'ultimo valore del giorno» dell'interesse aperto era l'ultima riga del file, non l'ora più tarda. Controllato alla fonte su 56 file: in ordine nel
   2022-2023 (salvo 1), in disordine in tutti quelli del 2024 visti. Corretto (`scarico_metrics.riassunto`, con un test) e riassunti rifatti (`rifai_metrics`). **Il cancello 0 si rifà sul dato
   corretto e vale quello**, qualunque numero dia; quello sul dato sbagliato (A 70,85%, B 72,15%, C 69,50%) non conta.
1. Ogni variante si giudica da sola al cancello 0, come scritto nelle regole («si ferma la variante»): la quota è quella contro F5 per tutte e tre, la media dei lunedì, soglia 70%, e la correlazione
   per rango 0,9. Se la A si ferma e la C no, la C si calcola. Una variante ferma si registra senza rendimenti.
2. Le altre scelte della verifica sono accettate tutte: interesse aperto di fine domenica (mancante = moneta esclusa quella settimana), volume medio con almeno 5 giorni su 7, nessun taglio agli
   estremi, funding col suo segno, banda 20-40% su S, liste vuote e conto nuovo il 3 gennaio 2022 per varianti e basi, stop orario per tutte, ultimo lunedì 23 dicembre 2024, il caso con D mescolato
   (seme 294, 1.000 giri, senza spese e senza stop anche per la variante vera), le compagne a metà e metà ogni settimana contro F5 e contro 80% F5 e 20% Bitcoin.

Scala: settimanale (lunedì) con candele a 1 ora, stop orario; 3 gennaio 2022 - 29 dicembre 2024, 156 settimane, 1.092 giorni.

## Implementazione (file, commit)
* `research/programma7/duecentonovantaquattresima.py` (non ancora committato; nelle righe del registro c'è il commit di partenza).
* Tutto importato, niente modificato: motore 282 (`simula_m`, `periodi`, `tetto`), 275/278 (tendenza), `ventiquattresima.pesi_banda`,
  `undicesima.pannello_metrics`, `centottantanovesima.quota_comune`, `asticella.esame`, dati con `research/src/vault.py`.
* Il motore dal 2022 è ottenuto tagliando le righe nel codice della prova, con le spese di apertura dal conto vuoto nella prima settimana.
* Nel cancello di partenza la riproduzione al minuto legge solo i file mark già in cache (lo scarico è disattivato nel processo della prova).
* Seme 294. `python -m pytest tests/test_vault.py -q`: 4 passati. Calcolo: 348 secondi.

## Il dato
* L'interesse aperto di fine giornata è quello **rifatto** dopo la correzione (righe ordinate per orario, commit acbf351, `rifai_metrics`).
* Zero o negativo vale mancante. La sessione principale conta 12 giorni-moneta a zero fino al 2024 (buco dell'archivio, per esempio NEARUSDT e
  ONDOUSDT il 14 luglio 2024): nell'universo e di domenica ne cade **uno** (NEARUSDT, 14 luglio 2024), moneta esclusa quella settimana.
* Nel 2021-2023 alcuni file sono stati ripubblicati da Binance e i rapporti medi cambiano un poco: la prova usa solo l'interesse aperto.

| Anno | Monete-settimane | Con D | Manca la domenica | Zero | D: quantili 0,1% / 50% / 99,9%, massimo |
|---|---|---|---|---|---|
| 2022 | 5.170 | 5.147 | 23 | 0 | 0,02 / 0,21 / 1,07, 1,74 |
| 2023 | 5.200 | 5.196 | 4 | 0 | 0,03 / 0,27 / 1,26, 2,15 |
| 2024 | 5.200 | 5.199 | 0 | 1 | 0,03 / 0,30 / 1,68, 2,61 |

## Varianti provate
3 dichiarate, 1 calcolata (PA-C), 2 ferme al cancello 0 (PA-A, PA-B). Nessuna variante in più. Registro:
`research/trials/duecentonovantaquattresima.csv` (controlli, ferme, cancello della C, basi, caso, PA-C).

## Risultati
### Cancello di partenza
F5 (motore orario) contro `base_F5.csv.gz`: differenza 0,0. 282 B (al minuto) contro `giorni_F5T_B.csv.gz`: differenza 0,0.

### Cancello 0 (sul dato corretto, vale questo)
| Variante | Stesso lato di F5, nuovo | (vecchio, dato sbagliato) | 2022 / 2023 / 2024 | Correlazione per rango | Esito |
|---|---|---|---|---|---|
| PA-A | 70,77% | 70,85% | 82 / 69 / 61% | 0,769 | ferma |
| PA-B | 72,23% | 72,15% | 83 / 71 / 63% | 0,787 | ferma |
| PA-C | 69,42% (contro la sua base 68,65%) | 69,50% | 82 / 68 / 58% | 0,769 | passa di 0,58 punti |

### PA-C e le basi (dal 3 gennaio 2022, conto nuovo, stop orario, al 300%)
| Serie | Guadagno composto | All'anno | Sharpe (365 giorni) | Discesa (chiusure orarie) | 2022 | 2023 | 2024 | Stop | Costo annuo (punti) |
|---|---|---|---|---|---|---|---|---|---|
| F5 | +466% | +79% | 1,83 | -43,0% | +57,7% | +50,3% | +139,0% | 1 | 0,049 |
| F5 con tendenza e tetto (base della C) | +2.319% | +190% | 2,40 | -35,8% | +141,3% | +190,5% | +245,1% | 1 | 0,075 |
| **PA-C** | **+793%** | **+108%** | **1,73** | **-43,2%** | +74,1% | +125,6% | +127,5% | 2 (30 marzo 2023, 4 luglio 2024) | 0,069 |

Il «costo» è quello del motore della 282 (`costo_annuo_punti`, spese per unità di conto l'anno). Giorni fermi: F5 2, base 4, PA-C 6.

### I sei punti dell'esame (PA-C contro la sua base)
1. Composto più alto: **no** (+793% contro +2.319%).
2. Almeno 2 anni su 3 sopra la base: **no** (0 su 3).
3. Sharpe non più basso: **no** (1,73 contro 2,40).
4. Discesa entro 3 punti: **no** (7,4 punti più profonda).
5. Sopra il 95° percentile del caso: **no**. La vera (+1.029% senza spese e senza stop) è al 55,7° percentile; mediana del caso +957%,
   95° percentile +2.178%. Con le spese: vera +820%, percentile 58,9, mediana +729%, 95° +1.682%.
6. Esame in vigore: **no**. «t robusto 2,56 sotto 3; probabilità che non sia fortuna 0,48 sotto 0,80» (t semplice 2,77; 134 settimane
   efficaci; ogni anno positivo). Conto: 742 serie, 248 famiglie.

Contro la base: differenza media -0,64% a settimana (t con settimane efficaci -1,46); correlazione settimanale 0,75.

### Regola delle compagne (chiusure settimanali, 156 lunedì)
| Serie | Composto | Sharpe (52 settimane) | Discesa | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|
| F5 da sola | +466% | 1,71 | -40,5% | +57,2% | +50,8% | +139,0% |
| 80% F5 + 20% Bitcoin | +416% | 1,92 | -25,7% | +21,1% | +72,8% | +146,4% |
| 50% F5 + 50% PA-C | +696% | 2,01 | -19,9% | +67,5% | +91,5% | +148,3% |

Solo il risultato, come da regole. La metà e metà è contro F5, non contro la base della C (F5 con tendenza e tetto, che da sola fa più di tutte).

### Le 5 settimane migliori di PA-C (data del lunedì)
28 agosto 2023 +32,9%; 6 giugno 2022 +27,0%; 4 marzo 2024 +25,5%; 4 settembre 2023 +24,8%; 7 marzo 2022 +19,1%. Fanno il 52% del guadagno
(somma dei logaritmi); senza di loro il composto è +184%. F5: 37%, senza +198%; base: 35%, senza +683%.

## Variante migliore e sua sensibilità alle varianti vicine
L'unica calcolata è PA-C; la sensibilità alle vicine (A e B) non si può leggere perché sono ferme.

## Anomalie e possibili errori di motore o dati
* L'errore dell'ordine delle righe (verifica) è corretto; il rifacimento del 2025-2026 non riguarda questa prova e non l'ho letto.
* Le quote del cancello sono vicine alla soglia (A 70,77%, C 69,42%) e calano molto negli anni (82% nel 2022, circa 60% nel 2024).
* Nessun altro errore di motore visto. `research/programma6/ricontrollo_oi.py`, non tracciato, non è mio.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole che ho scelto
Quelle della verifica sono state accettate e scritte nelle regole. In più, fatte scrivendo il codice:
1. Caso «con spese»: spese dell'ordine limite (`costi_limite` della 293), senza stop, scritto accanto; non decide.
2. Il caso usa lo stesso generatore (seme 294) e D mescolato solo fra le monete con D e volatilità valide di quel lunedì.
3. Sul punto «composto più alto e in almeno 2 anni su 3» ho scritto due punti separati, più Sharpe, discesa, caso ed esame: sei in tutto.
4. Compagne: costo dello 0,05% sullo spostamento del ribilancio solo per il riferimento con Bitcoin, con la formula della prova 224.
5. «Quota del guadagno nelle 5 migliori»: somma dei logaritmi.

File in `research/programma7/risultati_duecentonovantaquattresima/`: `giorni_PA-C.csv.gz`, `base_F5.csv.gz`, `base_F5T50.csv.gz`,
`caso_PA-C.csv.gz`, `cancello0.json`, `copertura.json`, `controlli.json`, `esame.json`, `tabella_varianti.json`.
