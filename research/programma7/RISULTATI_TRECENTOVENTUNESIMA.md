# Risultati della prova 321: la rottura dell'area di rumore in giornata su Bitcoin ed Ether

Calcolo del 30 dicembre 2026, solo periodo di sviluppo (dal 4 gennaio 2021 al 29 dicembre 2024, 208 settimane).

### Riepilogo
* **Nessuna variante è promettente.** A e B perdono in tutti e quattro gli anni; C guadagna il 6,0% l'anno ma perde nel 2021 e ha il t robusto a 0,98 (ne serve 3).
* A e B hanno un lordo positivo ogni anno (dal 12% al 50% l'anno), ma le spese (dal 53% al 113% l'anno) sono il doppio o più.
* Il periodo chiuso non si apre e non c'è niente da mandare al revisore.

### La prova come è scritta e scala di tempo
Regole: `research/programma7/TRECENTOVENTUNESIMA.md`, con i 12 punti di «Chiuso prima del calcolo» (deposito 72af2fb). Candele a 30 minuti.
In breve, con le parole del file: «Lungo se `P > U`» (A), «`P > max(U, V)`» (B e C); «Moltiplicatore della banda 1, 14 giorni e controlli ogni 30 minuti»; dimensione
«`capitale × 0,5 × min(2; 2% / σ)`»; «Stop di emergenza [...] a `3 × σ`»; costi «0,05% più scarto 0,01%» a ogni entrata e uscita.

### Implementazione
* `research/programma7/trecentoventunesima.py` (non ancora depositato; nel registro delle varianti il deposito indicato è quello delle regole, 72af2fb).
* Motore scritto per questa prova, perché il motore ufficiale non simula un conto composto su due monete a 30 minuti: usa i costi scritti e il funding dell'archivio. La liquidazione non è simulata: l'esposizione è al massimo 2 volte il capitale.
* Uscite in `research/programma7/risultati_trecentoventunesima/`: `settimane_A|B|C.csv.gz` (netto, lordo, spese, funding), `operazioni_A|B|C.csv.gz`, `riassunto.json`.
* Controlli sul codice: cancello del punto 12 superato con conteggi identici; candele mancanti 0, giornate saltate 0; guastando le candele future gli ordini precedenti non cambiano;
  8.320 segnali rifatti candela per candela con un codice separato coincidono; netto di ogni operazione e saldo finale ricontrollati; nessun rientro dopo uno stop; `tests/test_vault.py` passa (4 su 4).
  Il primo lancio si è fermato su un controllo interno alla variante C (contava 209 settimane per il cambio di fuso nei giorni del conto) prima di mostrare qualsiasi risultato: corretto il conto a giorni UTC, senza toccare gli ordini, e rilanciato. Nel registro non c'è una riga a parte per quel lancio.

### Varianti provate
Tre (A, B, C), quelle scritte. Registro: `research/trials/trecentoventunesima.csv` (tre righe). Ritardo, banda piatta e passo di quantità sono controlli, non varianti.

### Risultati
Netto, lordo, spese e funding per anno sono la media settimanale per 52 (come l'esame); netto = lordo - spese + funding. L'anno è quello del lunedì della settimana.
Vincita, perdita e peggiore operazione sono in percentuale del capitale al momento dell'entrata.

#### Variante A

| anno | netto % | lordo % | spese % | funding % | netto composto % | entrate | durata media (ore) | vinte % | vincita media % | perdita media % |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -45,7 | +11,7 | 56,0 | -1,4 | -38,3 | 1959 | 3,3 | 22 | +0,5 | -0,2 |
| 2022 | -38,5 | +29,6 | 68,0 | -0,0 | -34,7 | 1730 | 3,4 | 20 | +0,6 | -0,2 |
| 2023 | -60,0 | +49,5 | 109,1 | -0,4 | -47,4 | 1734 | 3,2 | 16 | +0,9 | -0,2 |
| 2024 | -27,5 | +27,5 | 54,3 | -0,7 | -24,9 | 1169 | 3,3 | 21 | +0,6 | -0,2 |
| 2021-2024 | -42,9 | +29,6 | 71,8 | -0,6 | -84,1 | 6592 | 3,3 | 20 | +0,6 | -0,2 |

| anno | uscita | inversione | fine giornata | stop | peggiore operazione % | giorno peggiore % | settimana peggiore % | discesa ai prezzi peggiori % |
|---|---|---|---|---|---|---|---|---|
| 2021 | 1656 | 10 | 293 | 0 | -2,1 | -4,0 | -9,7 | -41,2 |
| 2022 | 1445 | 20 | 265 | 0 | -2,7 | -7,4 | -8,7 | -66,9 |
| 2023 | 1454 | 29 | 251 | 0 | -1,8 | -4,8 | -8,6 | -80,9 |
| 2024 | 986 | 13 | 170 | 0 | -2,6 | -4,2 | -5,3 | -84,5 |
| 2021-2024 | 5541 | 72 | 979 | 0 | -2,7 | -7,4 | -9,7 | -84,5 |

#### Variante B

| anno | netto % | lordo % | spese % | funding % | netto composto % | entrate | durata media (ore) | vinte % | vincita media % | perdita media % |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -47,6 | +13,0 | 59,3 | -1,3 | -39,3 | 2066 | 3,0 | 23 | +0,5 | -0,2 |
| 2022 | -46,8 | +26,6 | 73,4 | +0,0 | -39,5 | 1869 | 2,9 | 21 | +0,6 | -0,2 |
| 2023 | -67,7 | +45,2 | 112,6 | -0,3 | -51,0 | 1767 | 2,7 | 18 | +0,7 | -0,2 |
| 2024 | -29,1 | +24,8 | 53,3 | -0,6 | -26,0 | 1181 | 2,9 | 22 | +0,5 | -0,2 |
| 2021-2024 | -47,8 | +27,4 | 74,7 | -0,5 | -86,7 | 6883 | 2,9 | 21 | +0,6 | -0,2 |

| anno | uscita | inversione | fine giornata | stop | peggiore operazione % | giorno peggiore % | settimana peggiore % | discesa ai prezzi peggiori % |
|---|---|---|---|---|---|---|---|---|
| 2021 | 1791 | 8 | 267 | 0 | -2,1 | -3,4 | -7,8 | -42,8 |
| 2022 | 1600 | 18 | 251 | 0 | -2,7 | -7,3 | -8,1 | -67,5 |
| 2023 | 1521 | 22 | 224 | 0 | -1,8 | -4,8 | -8,9 | -83,6 |
| 2024 | 1021 | 9 | 151 | 0 | -2,6 | -3,3 | -4,6 | -87,1 |
| 2021-2024 | 5933 | 57 | 893 | 0 | -2,7 | -7,3 | -8,9 | -87,1 |

#### Variante C

| anno | netto % | lordo % | spese % | funding % | netto composto % | entrate | durata media (ore) | vinte % | vincita media % | perdita media % |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -9,4 | +3,0 | 12,4 | -0,0 | -9,3 | 428 | 1,7 | 33 | +0,3 | -0,2 |
| 2022 | +5,7 | +20,7 | 14,9 | -0,0 | +4,7 | 396 | 1,7 | 27 | +0,6 | -0,2 |
| 2023 | +26,9 | +52,7 | 25,8 | +0,0 | +28,9 | 410 | 1,8 | 32 | +0,7 | -0,2 |
| 2024 | +0,9 | +23,1 | 22,1 | -0,1 | +0,3 | 469 | 1,8 | 35 | +0,4 | -0,2 |
| 2021-2024 | +6,0 | +24,9 | 18,8 | -0,0 | +22,8 | 1703 | 1,7 | 32 | +0,5 | -0,2 |

| anno | uscita | inversione | fine giornata | stop | peggiore operazione % | giorno peggiore % | settimana peggiore % | discesa ai prezzi peggiori % |
|---|---|---|---|---|---|---|---|---|
| 2021 | 290 | 3 | 135 | 0 | -1,3 | -3,1 | -3,7 | -15,6 |
| 2022 | 278 | 0 | 118 | 0 | -1,4 | -3,6 | -6,5 | -14,7 |
| 2023 | 281 | 1 | 128 | 0 | -1,6 | -2,5 | -3,1 | -13,1 |
| 2024 | 316 | 0 | 152 | 1 | -3,1 | -2,4 | -2,8 | -12,3 |
| 2021-2024 | 1165 | 4 | 533 | 1 | -3,1 | -3,6 | -6,5 | -15,6 |

#### Esame

| variante | netto annuo % | Sharpe | t robusto | probabilità | settimane efficaci | discesa a fine giornata % | discesa ai prezzi peggiori % | conto finale (da 1.000) | esito |
|---|---|---|---|---|---|---|---|---|---|
| A | -42,9 | -1,81 | -3,85 | 0,000 | 236 | -84,2 | -84,5 | 159 | NON PROMETTENTE |
| B | -47,8 | -2,21 | -4,77 | 0,000 | 243 | -86,7 | -87,1 | 133 | NON PROMETTENTE |
| C | +6,0 | 0,44 | 0,98 | 0,843 | 250 | -14,8 | -15,6 | 1228 | NON PROMETTENTE |

#### Controlli scritti prima

| variante | conto | netto % | lordo % | spese % | entrate | t robusto | netto 2021 / 2022 / 2023 / 2024 % | conto finale |
|---|---|---|---|---|---|---|---|---|
| A | regole | -42,9 | +29,6 | 71,8 | 6592 | -3,85 | -45,7 / -38,5 / -60,0 / -27,5 | 159 |
| A | una candela di ritardo | -46,8 | +24,7 | 71,0 | 6506 | -4,39 | -46,8 / -49,5 / -48,6 / -42,5 | 137 |
| A | banda piatta | -16,7 | +44,4 | 60,5 | 5574 | -1,59 | -11,9 / -9,8 / -19,5 / -25,5 | 454 |
| A | passo 0,001 | -40,2 | +27,3 | 66,9 | 6435 | -3,75 | -42,2 / -34,1 / -57,4 / -27,0 | 180 |
| B | regole | -47,8 | +27,4 | 74,7 | 6883 | -4,77 | -47,6 / -46,8 / -67,7 / -29,1 | 133 |
| B | una candela di ritardo | -53,7 | +19,6 | 72,8 | 6747 | -5,42 | -52,4 / -50,3 / -63,9 / -48,2 | 106 |
| B | banda piatta | -27,0 | +39,2 | 65,7 | 6006 | -2,92 | -21,6 / -21,5 / -38,3 / -26,6 | 307 |
| B | passo 0,001 | -45,9 | +24,9 | 70,3 | 6799 | -4,62 | -43,1 / -41,4 / -69,2 / -29,8 | 145 |
| C | regole | +6,0 | +24,9 | 18,8 | 1703 | 0,98 | -9,4 / +5,7 / +26,9 / +0,9 | 1228 |
| C | una candela di ritardo | -4,1 | +14,8 | 18,8 | 1703 | -0,84 | -16,1 / +6,2 / +14,2 / -20,5 | 831 |
| C | banda piatta | +3,1 | +20,0 | 16,8 | 1519 | 0,50 | -10,0 / +7,2 / +21,6 / -6,3 | 1095 |
| C | passo 0,001 | +5,8 | +24,1 | 18,3 | 1703 | 0,96 | -8,8 / +5,0 / +26,4 / +0,5 | 1216 |

| variante | parte | entrate | netto % l'anno | lordo % | spese % | funding % |
|---|---|---|---|---|---|---|
| A | lungo | 3412 | -19,0 | +19,9 | 37,5 | -1,3 |
| A | corto | 3180 | -23,9 | +9,7 | 34,3 | +0,7 |
| A | BTC | 2727 | -19,0 | +14,8 | 33,7 | -0,2 |
| A | ETH | 3865 | -23,8 | +14,8 | 38,2 | -0,5 |
| B | lungo | 3554 | -22,0 | +18,1 | 39,0 | -1,1 |
| B | corto | 3329 | -25,8 | +9,3 | 35,6 | +0,6 |
| B | BTC | 2725 | -20,9 | +12,7 | 33,5 | -0,1 |
| B | ETH | 4158 | -26,8 | +14,7 | 41,2 | -0,4 |
| C | lungo | 777 | +9,0 | +18,0 | 8,7 | -0,3 |
| C | corto | 926 | -3,0 | +6,8 | 10,1 | +0,2 |
| C | BTC | 843 | +4,6 | +14,8 | 10,1 | +0,0 |
| C | ETH | 860 | +1,4 | +10,1 | 8,7 | -0,0 |

| variante | correlazione con BTC | con ETH | con metà e metà | controlli senza ordine perché sotto il minimo (BTC / ETH) |
|---|---|---|---|---|
| A | -0,02 | -0,02 | -0,02 | 6540 / 0 |
| B | -0,01 | -0,01 | -0,01 | 7326 / 0 |
| C | 0,05 | 0,04 | 0,05 | 0 / 0 |

| variante | i 5 giorni peggiori (%) | 19 maggio 2021 | 9 novembre 2022 | 5 agosto 2024 |
|---|---|---|---|---|
| A | 2022-05-11 -7,4; 2023-01-18 -4,8; 2024-03-05 -4,2; 2021-01-29 -4,0; 2023-04-26 -3,7 | +5,6 (minimo -0,5) | +6,1 (minimo -0,6) | +2,8 (minimo -0,2) |
| B | 2022-05-11 -7,3; 2023-01-18 -4,8; 2023-08-09 -3,6; 2021-01-29 -3,4; 2024-03-05 -3,3 | +2,7 (minimo -0,5) | +6,1 (minimo -0,7) | +3,3 (minimo -0,2) |
| C | 2022-06-15 -3,6; 2021-01-11 -3,1; 2022-09-21 -2,5; 2023-02-07 -2,5; 2024-02-28 -2,4 | +0,0 (minimo +0,0) | +1,0 (minimo -1,0) | +0,0 (minimo +0,0) |

### Variante migliore e sua sensibilità alle varianti vicine
C è la migliore, ma non passa. Una candela di ritardo la porta da +6,0% a -4,1% l'anno: il poco guadagno dipende dall'eseguire subito. La banda piatta scende a +3,1%.
La quantità arrotondata a 0,001 cambia poco (+5,8%). Le spese (18,8% l'anno) si mangiano tre quarti del lordo (24,9%). La parte lunga fa +9,0% l'anno, quella corta -3,0%.
B (uscita più stretta) fa peggio di A: più entrate, più spese, meno lordo.

### Anomalie e casi strani
* **Il conto di A e B diventa troppo piccolo per Bitcoin**: scende a 159 e 133 USDT, e da un certo punto il nozionale di Bitcoin sta sotto il minimo di 100 USDT. I numeri in tabella (6.540 e 7.326) sono controlli in cui l'ordine non è partito, non segnali distinti (si riprova ogni 30 minuti finché il segnale resta).
  Entrate di Bitcoin in A nel 2021-2024: 969, 814, 797, 147 (Ether: 974, 932, 937, 1.022); in B 1.021, 867, 746, 91. Il 2024 di A e B è quindi quello di un conto quasi solo su Ether. L'esito non cambia: perdono già nel 2021.
* **La banda piatta perde meno di A e di B** (-16,7% contro -42,9%; -27,0% contro -47,8%) e ha il lordo più alto (44,4% contro 29,6%; 39,2% contro 27,4%). Per la lettera del controllo 2, in A e B il motivo dichiarato (il confronto con la stessa ora) non regge. In C regge per poco (+3,1% contro +6,0%).
* **Lo stop di emergenza non lavora quasi mai**: zero volte in A e B, una in C (perdita del 3,1% del capitale). L'uscita per rientro nella banda arriva prima.
* La correlazione giornaliera con il tenere Bitcoin ed Ether è circa zero.
* Nessun errore trovato nei dati. Candele a volume zero (5 Bitcoin, 3 Ether) trattate come presenti.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
* Il controllo 2 dice: «Se guadagna almeno quanto la variante, si scrive che il motivo dichiarato non regge e si chiede al proprietario prima di andare avanti». In A e B è successo. Nessuna variante passa l'esame: va comunque posta la domanda al proprietario, o la prova si chiude così?

### Letture delle regole scelte oltre ai 12 punti
1. Il giorno di uscita delle operazioni è il giorno UTC della candela di uscita (l'uscita delle 23:30 conta nel suo giorno, non in quello dopo); il conto a giorni è in giorni UTC anche per C.
2. «Netto» annuo = media settimanale per 52; accanto il composto. «Vinta» = netto dell'operazione sopra zero. Durata dall'entrata all'uscita.
3. Lungo, corto e per moneta: somma dei netti delle operazioni divisi per il capitale di inizio settimana, riportata all'anno (le parti si sommano al totale).
4. Discesa ai prezzi peggiori: le due monete valutate insieme al loro prezzo peggiore della stessa candela, contro il massimo precedente del conto a chiusura di candela. Una posizione fermata dallo stop conta al prezzo dello stop.
5. Ordine sotto il minimo: contato a ogni controllo in cui non parte. Nel controllo del passo 0,001 il minimo si guarda sulla quantità già arrotondata.
6. Correlazione: rendimenti giornalieri del conto contro chiusure a mezzanotte UTC, metà e metà ribilanciata ogni giorno.
7. Funding applicato prima degli ordini dello stesso istante; alle 00:00 A e B sono già piatti.
