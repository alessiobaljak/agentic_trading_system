# Prova 357: i crolli sopra F5 sullo stesso conto. Risultati (1° gennaio 2027)

## Dopo la correzione (F5 ferma fino al lunedì): **A non passa più, B non passa. Nessun conto insieme passa tutti i criteri**
A cade sul solo criterio 5, «senza i 10 giorni migliori dei crolli»: rende ancora di più di F5TL (279% contro 226%) ma scende di 0,29 punti in più (-37,82% contro -37,53%). Tutti gli altri criteri sono sì, ritardo, spese doppie e caso compresi. Il periodo chiuso non è stato aperto.
4 gennaio 2021 - 29 dicembre 2024, 1.000 USDT. Calcolo: `prova_357.py` (F5 con il motore con cui è nata, a settimane; i crolli come una colonna in più). Numeri in `risultati_357/` (i file delle serie portano i numeri corretti; `riepilogo_prima_della_correzione.json` i vecchi).
Parità prima dei rendimenti: la F5 ferma del programma ridà la serie salvata di F5TL (scarto massimo di un giorno 5e-16); motore dei crolli 581 su 581; quota quasi zero identica al conto di F5TL.

| | l'anno | discesa (ogni ora) | Sharpe | 2021 | 2022 | 2023 | 2024 | stop |
|---|---|---|---|---|---|---|---|---|
| A | 313% | -36,4% | 2,90 | +709% | +151% | +252% | +303% | 1 (13 febbraio 2021) |
| B | 207% | -29,9% | 2,79 | +413% | +107% | +171% | +206% | 0 |
| F5TL, serie salvata | 226% | -37,5% | 2,50 | +417% | +128% | +200% | +215% | 1 |
| F5TL nel conto unico (con i minimi) | 226% | -37,6% | 2,50 | +409% | +129% | +197% | +220% | 1 |
| dodici a parti uguali | 150% | -22,2% | 2,72 | +347% | +79% | +75% | +175% | |
| F5TL salvata alla discesa di A (leva 104%) | 240% | -36,0% | 2,51 | +468% | +135% | +211% | +218% | 2 |
| F5TL nel conto alla discesa di A (103%) | 236% | -35,8% | 2,51 | +458% | +133% | +207% | +217% | 2 |

| Criterio | A prima | **A dopo** | B prima | **B dopo** |
|---|---|---|---|---|
| 1. più di F5TL a discesa non peggiore | sì | **sì** | no | **no** |
| 2. batte le dodici a parti uguali | sì | **sì** | sì | **sì** |
| 3. batte F5TL alla stessa discesa | sì | **sì** | sì | **sì** |
| 4. anni positivi, nessun anno sotto F5TL di oltre 2 punti | sì | **sì** | no | **no** |
| 5. senza le 4 settimane e senza i 10 giorni migliori | sì | **no** (4 settimane sì, 10 giorni no) | no | **no** |
| 6. un passo di ritardo e spese doppie | sì | **sì** | non serve | non serve |
| 7. il caso | sì, 100° | **sì, 100°** (2,90; caso: mediana 2,50, 95° 2,54) | non serve | non serve |
| 8. esame | sì | **sì** (t 4,65) | sì | **sì** (t 4,56) |

| A | l'anno | discesa | F5TL salvata / nel conto | F5TL alla stessa discesa |
|---|---|---|---|---|
| un passo di ritardo | 298% | -36,6% | 226% -37,5% / 226% -37,6% | 240% / 236% |
| spese doppie | 288% | -36,8% | 205% -37,9% / 205% -37,9% | 216% / 195% |

### Accanto, solo per informare
| | A l'anno, discesa | B | F5TL |
|---|---|---|---|
| stop al minuto (prezzo di riferimento) | 315%, -36,3% (stop 13 febbraio 03:27) | 207%, -30,7% (nessuno) | 228%, -36,1% (stop 13 febbraio 03:00) |
| fino a 20 posizioni | 374%, -35,5% (letto a ore; al minuto il 19 maggio 2021 scatta lo stop: 330%, **-38,9%**, misura del revisore) | 236%, -29,4% | |
| tutti i riempimenti della candela della decima | 429%, -35,7% | 253%, -29,5% | |
| copertura esatta | 304%, -36,8% | 204%, -30,2% | |
| senza la regola del margine | 314%, -35,9% | 207%, -29,9% | |

* Con lo stop al minuto A scende **più** di F5TL (di 0,2 punti): il criterio 1 non reggerebbe. I minuti sono solo quelli già in casa: 47 giorni a rischio di F5TL, 22 di A e 8 di B sono rimasti letti a ore (1.261 moneta-giorno senza file).
* A su F5 con la tendenza e tetto 50%: 291%, -36,9%, tre stop (F5 da sola nel conto: 209%, -37,6%).
* Ogni 5 minuti: discesa A -36,7%, B -30,2%; crolli nel momento peggiore di un giorno -14,1% e -8,9% del conto (19 maggio 2021).
* A: 546 entrate, 42 perse per margine (53 candele con ordini tolti, minimo 13), 45 durante lo stop, 15 sotto i minimi, 0 coperte; lordo fino a **658%**; 10 ore in cui le sole posizioni superano la leva 5 (il vero Binance lì rifiuta ogni ordine che aumenta: non simulato per F5).

### Letture di questa correzione
1. F5: quantità ferme nella settimana; i minimi (a 1.000 USDT) si guardano ogni lunedì, con la stessa regola di prima.
2. Lo stop orario guarda il conto senza il funding maturato dentro la settimana, come il motore di F5TL. Per questo scatta il 13 febbraio 2021 anche a ore (il revisore, col funding ora per ora, lo vedeva a 0,1 punti).
3. Ritardo: F5 un'ora dopo (candele spostate, rendimento della settimana dall'una di notte, funding invariato).
4. «Fino a 20 posizioni»: il limite dei posti passa da 10 a 20, come ha fatto il revisore.
5. Stop al minuto: motore `duecentottantaduesima.simula_m`; i crolli contano ogni 5 minuti e si chiudono alla fine dell'ora dello stop.

### Periodo chiuso
Programma `prova_357_chiuso.py` scritto, **non aperto**. La sola prova fatta è a secco sul 2021-2024: ridà la A salvata (scarto 1e-16). Come è scritto oggi rifiuta di aprire, perché A non passa il criterio 5. Confronta A con tutte e due le F5TL.

---

# Prima della correzione (superato: F5 riportata ogni notte ai pesi del lunedì)

**A («sopra») passa tutti i criteri. B («a fette») non passa.** In attesa del revisore; periodo chiuso non aperto. 4 gennaio 2021 - 29 dicembre 2024, 1.000 USDT, spese e funding; discesa segnata ogni ora.
Calcolo: `prova_357.py`; numeri completi in `risultati_357/` (`riepilogo.json`, `parita.json`, `cinque_minuti.json`, `caso_A.csv`, serie e operazioni); registro `research/trials/trecentocinquantasettesima.csv`. Versioni su strategie insieme negli stessi anni: **19**.

### Parità (tutte reggono)
Motore dei crolli: 581 operazioni su 581, scarto 3e-14. F5TL da sola: scarto 3e-14. Quota zero: identico al conto di F5TL. Il ciclo nuovo dei crolli senza F5 ridà le 581 operazioni (scarto 6e-14).

### Tabella
| | l'anno | discesa | Sharpe | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| **A**, F5 300% + crolli 3,33% a posizione | **328%** | **-29,4%** | 3,02 | +782% | +141% | +260% | +332% |
| B, F5 240% + crolli 2% | 211% | -25,1% | 2,92 | +418% | +106% | +172% | +220% |
| F5TL, serie salvata (uno stop, 13 febbraio 2021) | 226% | -37,5% | 2,50 | +417% | +128% | +200% | +215% |
| F5TL nel conto unico | 232% | -33,6% | 2,58 | +417% | +121% | +207% | +241% |
| dodici a parti uguali | 150% | -22,2% | 2,72 | +347% | +79% | +75% | +175% |
| F5TL e crolli a metà, conti separati (di servizio) | 167% | -16,2% | 3,47 | +399% | +85% | +122% | +146% |
| F5TL salvata alla discesa di A (leva al 72%) | 144% | -29,3% | 2,48 | +249% | +85% | +127% | +138% |
| F5TL nel conto alla discesa di A (86%) | 187% | -29,4% | 2,60 | +320% | +106% | +163% | +195% |

### Criteri
| Criterio | A | B |
|---|---|---|
| 1. più di F5TL a discesa non peggiore (o pari con 5 punti in meno) | sì | no |
| 2. batte le dodici a parti uguali | sì | sì |
| 3. batte F5TL alla stessa discesa | sì | sì |
| 4. anni positivi e nessun anno sotto F5TL di oltre 2 punti | sì | no (2022 -16, 2023 -35, 2024 -21 punti) |
| 5. regge senza le 4 settimane migliori e senza i 10 giorni migliori dei crolli | sì | no |
| 6. un passo di ritardo e spese doppie | sì (sotto) | non serve |
| 7. il caso, almeno 95° percentile | sì, 100° (Sharpe 3,02; caso: mediana 2,59, 95° 2,63) | non serve |
| 8. esame in vigore | sì (t 4,70) | sì (t 4,58) |

| A | l'anno | discesa | F5TL salvata | F5TL nel conto | F5TL alla stessa discesa (salvata / conto) |
|---|---|---|---|---|---|
| un passo di ritardo | 311% | -27,6% | 226% / -37,5% | 232% / -33,6% | 132% / 165% |
| spese doppie | 298% | -30,0% | 205% / -37,9% | 209% / -34,1% | 137% / 171% |

Ritardo solo di F5: 312% / -27,3%; solo dei crolli: 328% / -30,1%. Come in 324, la versione in ritardo è confrontata con F5TL **non** ritardata (F5TL nel conto in ritardo: 219% / -31,1%).

### Senza uno stesso episodio (A)
* Senza le 4 settimane dall'8 febbraio 2021: 323% / -29,4% contro 244% (salvata) e 240% (conto).
* Senza i 10 giorni migliori dei crolli: 282-290% contro 226-232%.
* Il vantaggio su F5TL nel conto è disuguale: +365 punti nel 2021, +20 nel 2022, +53 nel 2023, +91 nel 2024.

### Margine, posizioni, momenti peggiori
| | A | B |
|---|---|---|
| entrate dei crolli (coperte) | 577 (0) | 566 (0) |
| saltate per i minimi | 17 | 63 |
| candele con un riempimento possibile e ordini tolti per margine | 14 su 256 (minimo 31 ordini), 0 entrate perse | 0 |
| lordo massimo, segnato a ogni ora | 381% | 298% |
| ore oltre il 300% | 51% | 0 |
| ore in cui le sole posizioni superano il margine | 0 | 0 |
| entrate su una moneta che F5TL in quel momento aveva venduta | 152 | 151 |
| crolli, momento peggiore dentro un giorno, sul conto (5 minuti, 19 maggio 2021) | -14,1% | -8,9% |
| discesa del conto con i crolli ogni 5 minuti (F5 fermo all'ora prima) | -29,4% | -25,1% |

* Il lordo massimo di A è sopra il 367% scritto nelle regole: quel numero era a conto fermo, dentro la giornata F5 si allarga.
* Il giorno peggiore di A è il 21 febbraio 2021 (-12,5%, quasi tutto F5). Fra i dieci peggiori i crolli pesano solo il 12 maggio 2022 (-2,7% su -8,6%; nel momento peggiore -4,9%). Elenco intero in `riepilogo.json`.
* Nessuno stop scattato in A e B: «i crolli senza stop» è identico.

### Di servizio (non sono versioni)
| | l'anno | discesa |
|---|---|---|
| A con copertura esatta (conto grande) | 320% | -29,8% |
| A senza la regola del margine | 328% | -29,4% |
| A con tutti i riempimenti della candela della decima posizione (1.005 entrate: se l'annullamento non arrivasse; non è ottenibile per scelta) | 453% | -33,5% |
| A su F5 con la tendenza e tetto 50% (uno stop, 29 maggio 2024) | 293% | -36,0% |
| F5 con la tendenza e tetto 50% da sola nel conto | 207% | -35,9% |

### Letture scelte calcolando
1. Margine: il nominale di F5 è quello dell'ora finita prima (F5 ha solo prezzi orari); restano su gli ordini delle prime monete del mese fra quelle senza posizione e non a riposo.
2. Crolli: quantità e minimi come a 1.000 USDT, la dimensione segue il conto. Entrate solo dal 4 gennaio 2021.
3. Stop: le posizioni dei crolli si chiudono alla chiusura dell'ora, a mercato (qui non è mai successo in A e B).
4. Ritardo: conto e candele dei crolli partono un'ora dopo insieme a F5; l'ordine usa il Bitcoin di una candela più vecchio (2.519 entrate possibili, 639 operazioni nella 348 da sola).
5. «Senza i 10 giorni migliori dei crolli»: in quei giorni la versione prende il rendimento di F5TL.
6. Caso: monete e ore a caso, quantità senza arrotondamento, limite di 10 posizioni rispettato. Batterlo dice solo che comprare 12% sotto vale più di un'entrata qualunque.
7. Nel registro A ha due righe: la prima «da completare», la seconda è quella finale.

### Cosa non dice
* Il periodo chiuso, quando si aprirà, confermerà pochissimo: tutte e due le strategie l'hanno già visto.
* A usa più del 300% lordo: nessun limite è cambiato. Il conto unico vale sulla carta.
* La discesa fra un'ora e l'altra di F5 non è misurata.
