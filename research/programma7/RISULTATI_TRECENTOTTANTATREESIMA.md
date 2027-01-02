# Prova 383 — ricerca nei dati, dalle ore ai giorni: che cosa ho trovato

Terreno: `TRECENTOTTANTATREESIMA.md`. Programma: `trecentottantatreesima.py`. Calcolo del 2 gennaio 2027, partenza dal salvataggio `241c699a`. Anni letti: **solo fino al 31 dicembre 2022** (`anni_di_ricerca`). Il 2023-2024 non è mai stato letto.

## 1. Riepilogo
* Fra una moneta e l'altra c'è un guadagno grosso e largo nelle 8-24 ore dopo che una moneta si è mossa o che il suo perpetuo si è staccato dal prezzo a pronti. Non sta nella direzione del mercato: i segnali sulla salita o discesa di tutto il mercato non reggono (nessuno arriva a t 2,5 su 210 misure).
* Modelli che si riallenano ogni tre mesi **solo col passato** lo prendono molto meglio della formula a mano: tutti i 24 mesi del 2021-2022 in guadagno, con le spese accese.
* Tre ricette congelate: **A** (modelli, decisione ogni ora), **B** (stessi modelli, ogni 4 ore, leva più bassa), **C** (una formula di sei segnali, senza modelli).
* Gli importi composti sono fuori dal mondo (1.000 USDT che diventano miliardi) perché il conto non tiene conto di quanto è grande il mercato. Le percentuali valgono per un conto piccolo. La riga «mai oltre lo 0,5% del volume del giorno» nelle tabelle dice che cosa resta mettendo quel tetto.
* Il guadagno cala nel tempo: nel secondo semestre 2022 è molto sotto il primo del 2021, e i modelli allenati una volta sola e mai rinnovati perdono forza in un anno (parte 6). Nel 2023-2024 bisogna aspettarsi meno.

## 2. La prova come è scritta
Cercare negli anni 2020-2022 la regola che fa crescere di più il conto dopo le spese, con tenute da un'ora a tre giorni, discesa fino al 35%, leva fino a 3. Nessun tetto ai tentativi. Congelare da una a tre ricette; il 2023-2024 lo calcola un altro.

## 3. Le ricette congelate
Comune a tutte e tre:
1. **Monete**: le 150 più scambiate nei 30 giorni chiusi prima (nel 2021-2022 sono tutte quelle con 30 giorni di vita: 76 a inizio 2021, 142 a fine 2022).
2. **Quando**: all'apertura dell'ora, con le candele già chiuse. Ordini a mercato, commissione 0,05% e scarto del metodo.
3. **Quante**: lo stesso valore comprato e venduto, corretto per quanto ogni lato segue il mercato (il lato che si muove di più pesa meno). Dentro il lato, peso inverso a quanto balla la moneta (il più alto fra 24 ore e 7 giorni), mai oltre il 12% del lato.
4. **Leva**: quella della ricetta, moltiplicata per il minore fra 1 e 1,5% diviso il ballo orario mediano delle monete nelle ultime 24 ore. Quando tutto balla, si riduce.
5. **Chi resta**: chi è già dentro ha un vantaggio fisso (0,5% o 0,6% di guadagno atteso); chi vuole entrare deve battere anche quattro scatti minimi di prezzo della sua moneta. Serve a non pagare spese per niente.
6. **Ritocchi**: solo se il peso si sposta di oltre 2 punti del conto.
7. **Protezione**: una moneta venduta che in quell'intervallo sale del 30% si ricompra subito e non si rivende per 24 ore. Nessuno stop su quelle comprate: gli stop lì facevano perdere.

| | A | B | C |
|---|---|---|---|
| segnale | modelli a 8 e a 24 ore (peso 1,5 e 0,5), due copie ciascuno | gli stessi | formula |
| decisione | ogni ora | ogni 4 ore (00, 04, 08...) | ogni 4 ore |
| monete per lato | 12 | 15 | 20 |
| leva | 3 | 2,5 | 3 |
| vantaggio di chi è dentro | 0,5% | 0,5% | 0,6% |

* **I modelli**: alberi di decisione (`HistGradientBoostingRegressor`, 150 giri, 16 foglie, almeno 1.000 casi per foglia). Entrano 148 numeri per moneta: premio sul pronti, funding, rendimenti da 1 ora a 30 giorni, ballo dei prezzi, volumi, acquisti a mercato, volume a pronti, età. Si impara il rendimento delle 8 o 24 ore dopo, funding compreso, meno il mercato, diviso quanto balla la moneta. **Riallenati il 1° gennaio, aprile, luglio e ottobre**, su tutto il passato, con soli esiti già noti in quel momento. Primo modello: 1° luglio 2020.
* **La formula di C**: posizione in classifica fra le monete (da −0,5 a 0,5) di: premio medio di 24 ore (peso −1), premio dell'ultima ora (−0,3), rendimento di 8 ore (−0,3), ultimo funding (−0,3), poca liquidità (+0,3); più la «gobba» delle 24 ore (peso 1): 0,25 meno la distanza dal centro della classifica dei rendimenti di 24 ore divisi il ballo. Il tutto per il ballo della moneta, per la radice di 24, per 0,3.

**Come si lancia per il giudizio**: `python3 -m research.programma7.trecentottantatreesima tutto <cartella temporanea vuota>`. Legge con `lettori`, fa il 2021-2024 in un colpo, salva `settimane_A.csv`, `_B`, `_C`, operazioni, misure, l'esame e lo stesso voto sul solo 2023-2024. Con 2 processori: circa un'ora, fino a 4,5 GB di memoria e 4 GB di disco nella cartella temporanea (misurato con dati finti grandi uguale). **Prima di guardare il 2023**: le settimane fino a dicembre 2022 devono essere uguali a `ricerca_settimane_*.csv`; se no, ci si ferma.

## 4. Implementazione
`trecentottantatreesima.py`: dati, segnali, modelli, conto (numba), operazioni, misure, esame. Semi 383 e 1. Risultati in `risultati_trecentottantatreesima/` (i file della ricerca cominciano con `ricerca_`). Registro delle versioni: `research/trials/trecentottantatreesima.csv`. Le prove intermedie sono girate con programmi temporanei, non salvati: nel registro c'è quante e quali.

## 5. Risultati negli anni di ricerca
**Ricetta A**, conto da 1.000 USDT

| anno | composto | somma dei giorni | lordo | discesa a fine ora | discesa ai prezzi peggiori | Sharpe (365) | spese | funding incassato | ordini | mesi in guadagno |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 75.385.874% | 1.423% | 1.732% | 22% | 38% | 14.7 | 354% | 45% | 55003 | 12/12 |
| 2022 | 23.245% | 571% | 709% | 23% | 34% | 8.5 | 162% | 24% | 25896 | 12/12 |
| tutto | 17.598.651.722% | 1.994% | 2.441% | 23% | 38% | 11.6 | 516% | 69% | 80899 | 24/24 |

| lo stesso, 2021-2022 | composto | somma | discesa | Sharpe |
|---|---|---|---|---|
| conto da 10.000 | 17.670.066.901% | 1.994% | 23% | 11.6 |
| scarto 0,10% | 51.102.213% | 1.393% | 27% | 8.4 |
| scarto di uno scatto | 13.522.468.773% | 1.967% | 23% | 11.4 |
| un'ora dopo | 45.979.241% | 1.377% | 28% | 8.6 |
| mai oltre lo 0,5% del volume del giorno | 4.740.568% | 1.133% | 21% | 7.9 |
| conto nuovo nel 2021 | 75.230.219% | 1.423% | 22% | 14.7 |
| conto nuovo nel 2022 | 23.538% | 572% | 22% | 8.6 |

| operazioni | quante | vinte | vincita media | perdita media | durata mediana | la peggiore | dalle comprate | dalle vendute |
|---|---|---|---|---|---|---|---|---|
| 2021 | 23503 | 53% | 0,43% | -0,36% | 4 ore | -5,7% | 943% | 472% |
| 2022 | 9818 | 57% | 0,48% | -0,51% | 10 ore | -4,9% | 80% | 495% |

Esame in vigore, solo su 2021-2022 (non è il giudizio): ogni anno in guadagno sì, t robusto 6.63, probabilità 1.0000. Settimane in guadagno 93% su 103; giorno peggiore -11,6%; valore medio delle posizioni 2.79 volte il conto; ordini saltati per i minimi 27; stop 36; monete finite con la posizione aperta 8.

**Ricetta B**, conto da 1.000 USDT

| anno | composto | somma dei giorni | lordo | discesa a fine ora | discesa ai prezzi peggiori | Sharpe (365) | spese | funding incassato | ordini | mesi in guadagno |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 377.543% | 855% | 952% | 25% | 41% | 12.5 | 127% | 30% | 28296 | 12/12 |
| 2022 | 2.383% | 333% | 375% | 18% | 29% | 7.3 | 60% | 18% | 13702 | 12/12 |
| tutto | 9.378.174% | 1.188% | 1.327% | 25% | 41% | 10.0 | 187% | 48% | 41998 | 24/24 |

| lo stesso, 2021-2022 | composto | somma | discesa | Sharpe |
|---|---|---|---|---|
| conto da 10.000 | 9.619.220% | 1.191% | 25% | 10.0 |
| scarto 0,10% | 1.108.362% | 970% | 27% | 8.3 |
| scarto di uno scatto | 8.582.675% | 1.179% | 25% | 9.9 |
| un'ora dopo | 924.348% | 953% | 30% | 8.0 |
| mai oltre lo 0,5% del volume del giorno | 1.698.200% | 1.010% | 20% | 9.1 |
| conto nuovo nel 2021 | 376.914% | 855% | 25% | 12.5 |
| conto nuovo nel 2022 | 2.309% | 330% | 18% | 7.3 |

| operazioni | quante | vinte | vincita media | perdita media | durata mediana | la peggiore | dalle comprate | dalle vendute |
|---|---|---|---|---|---|---|---|---|
| 2021 | 12448 | 55% | 0,44% | -0,38% | 12 ore | -5,8% | 663% | 199% |
| 2022 | 5391 | 57% | 0,47% | -0,49% | 24 ore | -5,4% | 12% | 325% |

Esame in vigore, solo su 2021-2022 (non è il giudizio): ogni anno in guadagno sì, t robusto 5.96, probabilità 1.0000. Settimane in guadagno 88% su 103; giorno peggiore -8,6%; valore medio delle posizioni 2.33 volte il conto; ordini saltati per i minimi 10; stop 68; monete finite con la posizione aperta 8.

**Ricetta C**, conto da 1.000 USDT

| anno | composto | somma dei giorni | lordo | discesa a fine ora | discesa ai prezzi peggiori | Sharpe (365) | spese | funding incassato | ordini | mesi in guadagno |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 3.065% | 361% | 417% | 16% | 36% | 6.9 | 119% | 62% | 27754 | 12/12 |
| 2022 | 1.483% | 285% | 340% | 14% | 27% | 7.3 | 108% | 52% | 23615 | 11/12 |
| tutto | 49.988% | 645% | 757% | 16% | 36% | 7.0 | 226% | 114% | 51369 | 23/24 |

| lo stesso, 2021-2022 | composto | somma | discesa | Sharpe |
|---|---|---|---|---|
| conto da 10.000 | 50.874% | 647% | 16% | 7.0 |
| scarto 0,10% | 4.042% | 394% | 23% | 4.3 |
| scarto di uno scatto | 43.196% | 631% | 16% | 6.8 |
| un'ora dopo | 16.997% | 537% | 17% | 5.8 |
| mai oltre lo 0,5% del volume del giorno | 50.810% | 647% | 16% | 7.0 |
| conto nuovo nel 2021 | 3.058% | 360% | 16% | 6.9 |
| conto nuovo nel 2022 | 1.483% | 285% | 14% | 7.3 |

| operazioni | quante | vinte | vincita media | perdita media | durata mediana | la peggiore | dalle comprate | dalle vendute |
|---|---|---|---|---|---|---|---|---|
| 2021 | 12223 | 54% | 0,40% | -0,40% | 16 ore | -5,7% | 465% | -81% |
| 2022 | 10522 | 54% | 0,35% | -0,35% | 20 ore | -6,8% | -46% | 325% |

Esame in vigore, solo su 2021-2022 (non è il giudizio): ogni anno in guadagno sì, t robusto 7.33, probabilità 1.0000. Settimane in guadagno 81% su 103; giorno peggiore -8,3%; valore medio delle posizioni 2.78 volte il conto; ordini saltati per i minimi 27; stop 73; monete finite con la posizione aperta 7.


Dal 1° luglio 2020, un conto nuovo per semestre; fra parentesi lo stesso con i prezzi veri **due minuti dopo** ogni ora (dai minuti; presi per tutte le 100 più scambiate nel 2021 e per il 94% nel 2022; per le altre resta l'apertura) e lo scarto di uno scatto intero:

| ricetta | 2020, secondo | 2021, primo | 2021, secondo | 2022, primo | 2022, secondo |
|---|---|---|---|---|---|
| A | 2.111% (1.933%) | 519.790% (368.070%) | 14.180% (10.250%) | 1.973% (1.285%) | 1.015% (601%) |
| B | 556% (532%) | 29.324% (27.867%) | 1.178% (913%) | 633% (542%) | 231% (187%) |
| C | 222% (213%) | 994% (931%) | 176% (149%) | 383% (325%) | 226% (194%) |


* **A**: correlazione con Bitcoin 0,08; mesi da gennaio 2021 a dicembre 2022, in %: 668, 388, 332, 399, 270, 74, 108, 229, 120, 123, 145, 77, 57, 76, 44, 72, 80, 66, 18, 22, 48, 46, 169, 37; senza i cinque giorni migliori 2021 29.246.364% e 2022 23.245%.
* **B**: correlazione con Bitcoin 0,12; mesi da gennaio 2021 a dicembre 2022, in %: 347, 185, 142, 199, 117, 47, 71, 68, 37, 51, 77, 22, 24, 22, 34, 40, 72, 55, 3, 23, 18, 21, 54, 16; senza i cinque giorni migliori 2021 181.077% e 2022 2.383%.
* **C**: correlazione con Bitcoin 0,07; mesi da gennaio 2021 a dicembre 2022, in %: 79, 50, 84, 42, 34, 16, 23, 18, 17, 41, 16, 3, 24, 26, 44, 27, 54, 11, -3, 25, 31, 23, 36, 23; senza i cinque giorni migliori 2021 2.057% e 2022 1.359%.


## 6. Sensibilità e controlli
* **Valori vicini dei modelli** (100 monete, prezzi veri): monete per lato da 8 a 25, leva da 2 a 3, vantaggio da 0,4% a 1%, pesi fra i due modelli, freno sulla leva, stop, fascia: tutte in guadagno in ogni semestre, Sharpe fra 8 e 10. Nessuna scelta è un picco isolato.
* **Valori vicini della formula C** (150 monete, prezzi veri): monete per lato da 12 a 25, decisione da 1 a 8 ore, peso della gobba da 0 a 2, leva da 2 a 3: tutte in guadagno in ogni semestre, Sharpe fra 4,6 e 6,6. Ogni ora va peggio di ogni 4 (troppe spese).
* **Metà monete a caso, l'altra metà, solo le 50 più scambiate, solo le 50 meno**: ognuna da sola in guadagno in ogni semestre, Sharpe fra 7,4 e 7,8.
* **Modelli non rinnovati** (100 monete, conto con prezzi veri): allenati fino a giugno 2021 e poi fermi danno ancora +193% e +59% nei due semestri del 2022, contro +453% e +354% di quelli rinnovati; allenati solo sul 2020 nel 2022 fanno +7% e −14%. Le regole imparate **cambiano col tempo**: senza riallenare non funziona. Allenare solo sugli ultimi 6 o 12 mesi è peggio che su tutto il passato.
* **Nessuno sguardo avanti**: i segnali rifatti con i dati tagliati a metà giornata (30 giugno 2022, ore 13) sono identici in tutte le 148 colonne. Tutto il programma (segnali, modelli, conto) rifatto con i dati che finiscono il 31 dicembre 2021 dà per A, B e C le stesse 50 settimane del 2021, fino alla sedicesima cifra.
* **Si rifà da zero**: un secondo giro completo, partendo da una cartella vuota, dà gli stessi file, identici.
* **Una ricerca uguale su esiti mescolati** (ogni settimana gli esiti dati alla moneta sbagliata, poi gli stessi modelli e la scelta della versione migliore): con le 150 monete e le regole di A, 3 giri da 64 versioni: la migliore fa in due anni 176% (Sharpe 1.1, t 1.7), 78% (Sharpe 0.8, t 1.2), -63% (Sharpe -0.9, t -1.0); con 100 monete, 4 giri da 54 versioni: da −90% a +213%, Sharpe da −2,2 a 1,5. La ricerca vera: Sharpe 11,6 e t 6,6.
* **200 scelte a caso** delle monete, stesso conto (100 monete): tutte perdono quasi tutto, mediana di Sharpe −6,3, la migliore −4,5; la vera 10,4. Il conto a caso perde per le spese.
* **Discesa vera al minuto** nei dieci giorni peggiori: A 27% (2022-06-15), B 25% (2021-12-03), C 17% (2021-08-21). Dove i minuti di una moneta mancano si usa la fine dell'ora. La colonna «prezzi peggiori» delle tabelle somma il peggio di ogni moneta come se capitasse nello stesso istante: è molto più severa del vero.

## 7. Perché guadagna: chi paga
Luglio 2021 - dicembre 2022, rendimento delle 8 ore dopo meno il mercato, in centesimi di punto percentuale:
* **perpetuo sopra il pronti e funding alto**: il quinto più caro fa −8 e −9, il più scontato +5. Paga chi compra a leva in ritardo.
* **appena salita molto** (ultime 1-24 ore): l'ultimo quinto fa da −5 a −10. Se in più il perpetuo è caro, −11. Paga chi insegue lo strappo.
* **appena mossa molto in un verso o nell'altro** (24 e 72 ore): vanno male tutti e due gli estremi (il quinto più sceso −6, il più salito −10, quello in mezzo +4). È una gobba, non una riga: una formula che mette le monete in fila non la vede, gli alberi sì. Paga chi corre dietro alle monete di cui tutti parlano.
* chi è scesa nelle ultime 4 ore con il perpetuo scontato fa +2,5: lo sconto lo lascia chi vende di corsa.
* monete poco liquide e con più acquisti a mercato negli ultimi sette giorni vanno un po' meglio.

Presi da soli questi effetti sono piccoli; i modelli li mettono insieme. Mescolando una famiglia di segnali alla volta la differenza fra scelte migliori e peggiori cala così (modello a 8 ore, secondo semestre 2021 e 2022): rendimenti da 1 a 30 giorni −54% e −45%; premio e funding −14% e −32%; rendimenti da 1 a 12 ore −28% e −19%; volumi, acquisti a mercato, liquidita' −27% e −16%; quanto ballano i prezzi −11% e −5%. La famiglia dei rendimenti da 1 a 30 giorni è quella della gobba qui sopra. **Che cosa aggiungano le mosse più lunghe di tre giorni non si capisce**: da sole non ordinano niente, contano solo insieme alle altre.

## 8. Anomalie e limiti
* **Capienza**: le cifre composte sono solo aritmetica. Con il tetto allo 0,5% del volume di un giorno per moneta il conto di A si ferma a circa 47 milioni in due anni, e nel 2022 rende 82% invece di 23.245%.
* **Modello d'esecuzione**: a mercato all'apertura dell'ora. Due minuti dopo si perde un pezzo del guadagno ma non il segno; dopo un'ora intera ancora di più (tabelle). L'ordine limite simulato all'ora era più bello del vero (4,4 contro 6-7 centesimi di punto misurati al minuto): per questo tutte le ricette sono a mercato.
* Le quantità minime e i passi sono quelli di oggi; le posizioni chiuse per moneta tolta dal listino sono 8.
* La liquidazione non è simulata; il conto non è mai arrivato vicino (discesa vera al minuto sotto il 30%).
* Il 2018-2020 a pronti non si può fare: servono le ore e il premio del perpetuo.
* Interesse aperto e rapporti comprati/venduti non aggiungono niente (un anno solo di dati).
* Un mio comando di avvio è stato fermato perché conteneva `env`; l'ho rilanciato senza.

## 9. Versioni che proporrei (non eseguite)
Tutte le monete con 30 giorni invece delle prime 150 (nel 2021-2022 è la stessa cosa, dal 2023 no); segnali dentro l'ora dai minuti; riallenamento ogni mese (sul 2021-2022 è pari).

## 10. Domande aperte
1. Se passa più di una ricetta, il terreno manda avanti quella con il t più alto. Negli anni di ricerca è **C** (7,3 contro 6,6 di A e 6,0 di B), anche se A rende molto di più: il t di A è tenuto basso dai mesi enormi di inizio 2021. Va bene così o conta quanto cresce il conto? Meglio deciderlo prima del giudizio.

## 11. Letture del terreno che ho scelto
* Universo di 150 e non 100: il terreno lascia libere le monete; con 150 tutte e tre vanno meglio.
* Il funding di un'ora vale come noto a quell'ora (parte 2, punto 17 del metodo); nei segnali «ultimo funding» è la somma delle ultime 8 ore, così non cambia senso dove i regolamenti diventano ogni 4 ore.
* Lo stop sulle vendite si conta dal prezzo dell'ultima decisione, non dall'entrata.
* Lo scatto minimo di prezzo è stimato dai prezzi dei 30 giorni prima.

## Fatti per la scheda
* Le candele a 1 minuto in casa coprono tutte le 100 monete più scambiate nel 2021 e il 94% nel 2022.
* Il prezzo due minuti dopo l'apertura dell'ora dista in mediana 0,16% da quello d'apertura (2021-2022, tutte le monete).
* Lo scatto minimo di prezzo vale in mediana 0,02% del prezzo nel secondo semestre 2022, oltre lo 0,07% per una moneta su dieci, fino allo 0,24% (XEM).
