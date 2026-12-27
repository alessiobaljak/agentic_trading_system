# Prova 200: privilegiati e obbligazioni da 25 $ a fine mese. Risultati

## Riepilogo
**Fermata al controllo 3: «non misurabile».** La V0 ha **26 eseguiti** dal 2017 al 2024; le regole ne chiedono almeno 150. Nessun rendimento calcolato: niente tabella, niente condizioni, niente rimescolati, niente mezzo scarto, niente guadagno sopra PFF.

## La prova come è scritta, e scala di tempo
`REGOLE.md` (pubblicata in 38f33e54), comprese le precisazioni. Scala: 1 giorno, ordini nell'ultima seduta del mese. Controllo 3: «Almeno 150 eseguiti della V0 in tutto, altrimenti "non misurabile"».

## Implementazione
`dati.py` (elenco e scarico), `base.py` (tavola, conto, condizioni; lo usa anche la 201), `prova.py` (`controlli`; `scarto` e `corri` scritti ma non eseguiti), `test_prova200.py`. Dati in `stock/ricerca/dati/p200/` (15 MB). Nessun salvataggio in git.

## Varianti provate
4 (V0-V3), registrate come fermate in `varianti.csv`; nessuna eseguita sui rendimenti.

## Controlli
| Controllo | Esito | Numeri |
|---|---|---|
| Candidati | | 717 nomi (le regole stimavano circa 760), 616 con prezzi, 576 ammessi almeno a una fine mese |
| 1. Nomi giusti (almeno 28 su 30) | passa, 28-29 su 30 | 1 sbagliato (LMRKN è convertibile, scritto «Conv»); 1 dubbio (PIY, certificato di deposito da 25 $ su un'obbligazione) |
| 2. La spinta esiste (almeno 2 volte) | passa | dal 2020, titoli con asta vera in tutte e due le sedute (8.346 coppie): mediana 18.221 contro 200 (91 volte); 2017-2019: 5.685 contro 151 (38 volte) |
| 3. Almeno 150 eseguiti V0 | **non passa** | 26 |
| 4. Niente dal 2025 | passa | ultima data 31/12/2024 |

Letture accanto del controllo 2 (non decidono): contando zero quando l'asta manca, la mediana della decima seduta è 0 (rapporto non definito). Sui soli 20 ordinati dal 2020: asta in 431 casi su 1.200 l'ultima seduta, 262 la decima; con due aste 160 casi, mediana 533 contro 7,5.

### Conteggi per anno (V0)
| Anno | Ammessi medi | Ordini | Con asta vera | Eseguiti |
|---|---|---|---|---|
| 2017 | 131 | 240 | 17 | 0 |
| 2018 | 179 | 240 | 25 | 1 |
| 2019 | 228 | 240 | 40 | 1 |
| 2020 | 296 | 240 | 53 | 4 |
| 2021 | 292 | 240 | 66 | 2 |
| 2022 | 301 | 240 | 99 | 5 |
| 2023 | 311 | 240 | 119 | 4 |
| 2024 | 347 | 240 | 94 | 9 |

Ordini con asta vera 513 su 1.920; asta sotto il limite 35; anche abbastanza grande 26. Stesso conteggio per le altre versioni: V1 59, V2 7, V3 26 (stessi ordini della V0, cambia solo l'uscita).

Il capitale usato sarebbe stato di circa 60-70 $ in media (conto a mente: 26 acquisti di circa 500 $ per 10 sedute su 2.012 sedute).

### Salti oltre il 30% (`risultati/salti.csv`)
208 serie con ordini, 190 salti: 171 nel crollo del 2020. Fuori dal 2020 sono 19, di cui 8 rientrano (B. Riley agosto e ottobre 2024, crisi della società; AIRTP giugno 2019 e FBIOP agosto 2023 non verificati). La classificazione completa non è stata finita perché il controllo si era già fermato sul conteggio.

### Cedole
11.914 note (11.424 da Alpaca, 490 solo da Yahoo); 10 titoli senza nessuna. Mancanti stimate dalla cadenza: circa 508 su 11.725 attese (4%). Yahoo: 439 simboli presenti, 166 assenti, 11 rifiutati.

## Variante migliore e sensibilità
Non calcolate.

## Anomalie e possibili errori nei dati
* Titoli con asta vera nelle cinque fine mese delle regole: trovati 67, 215, 286, 321, 344 contro 44, 147, 231, 276, 296 scritti nelle regole. La causa non è stata cercata; con meno aste gli eseguiti sarebbero ancora meno.
* Circa 90 privilegiati con nome abbreviato (tipo `.PR` senza le parole cercate) restano fuori per la regola sui nomi.

## Varianti non previste che proporrei (non eseguite)
Ordinare tutti gli ammessi invece dei 20 meno scambiati: il solo conteggio (senza rendimenti) darebbe 683 eseguiti con il limite del 2%. È un'altra prova, con fino a centinaia di ordini da 500 $ e un tetto da ridefinire.

## Domande aperte
* «Ordinare tutti gli ammessi (683 eseguiti al 2%) è una prova nuova che vuoi scrivere, o la 200 resta non misurabile?»

## Letture scelte
`AMBIGUITA.md`, scritto prima di conteggi e rendimenti (il punto 8 è stato chiarito dopo il primo scarico, prima di ogni conteggio: quotazione in vigore alle 15:58). Il tetto di 10.000 $ nel codice conta il costo delle posizioni aperte più gli ordini eseguiti, non quelli in attesa (mai usato: nessun rendimento calcolato).

## Operazioni rifatte a mano
10 ordini richiedendo di nuovo barre e aste ad Alpaca (5 a caso fra quelli con asta, 5 fra gli eseguiti): limite, quote ed esito coincidono in tutti (`prova_201/rifai.py`). Test: 4, passati.
