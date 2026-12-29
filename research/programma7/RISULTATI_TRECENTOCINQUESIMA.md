# Prova 305: ordini d'acquisto in attesa molto sotto il prezzo. Risultati (27 dicembre 2026)

Periodo di sviluppo soltanto, 4 gennaio 2021 - 29 dicembre 2024. La credibilità la valuta il revisore, la promozione la decide il proprietario.

### Riepilogo
| variante | esito secondo l'esame scritto prima | perché |
|---|---|---|
| OA-A (5 scarti, 4 ore) | **non passa** | da sola: 2022 negativo, t 2,74, probabilità 0,35; compagna: manca il criterio (d) per 0,3 punti di discesa |
| OA-B (8 scarti, 4 ore) | **promettente, da sola** | t 4,51, probabilità 0,95, ogni anno positivo, tre controlli passati; come compagna manca (e) |
| OA-C (5 scarti, 24 ore) | **promettente, solo come compagna di F5** | cinque criteri e tre controlli passati; da sola no (2022 −47%, discesa −69%) |

* Non è un'idea nuova (idee I-016, J-009, J-010, bocciate con le soglie di allora) e i numeri a operazione erano in parte già visti. Il 2025 e il 2026 sono già stati visti da questa famiglia: si conferma solo in avanti.
* Il codice è girato una volta sola e non è stato ritoccato dopo i numeri.

### La prova come è scritta (citata) e scala di tempo
Regole `TRECENTOCINQUESIMA.md`, chiusure nel commit 707a7e9. «A inizio di ogni ora t, per ogni moneta senza posizione: ordine d'acquisto limite a `L = chiusura(t-1) * exp(-k * sigma(t-1))`, valido solo per l'ora t.» «**Eseguito** se `minimo(t) <= L * 0,999` [...]; prezzo pagato L.» «Uscita a mercato alla chiusura dell'ora t+H. Nessuno stop, nessun obiettivo.» «Ogni ordine vale il **2% del conto**.» «**Promettente** = controllo delle ore a caso, coda del libro e scarto largo passati, e poi il punto 1 o il punto 2.»
Scala: candele a 1 ora; 100 monete di F5 della settimana, anche le rimosse poi. Spese: 0,02% in entrata; 0,05% più 0,01% / 0,02% di scarto in uscita; funding vero.

### Implementazione
* `research/programma7/trecentocinquesima.py` (non ancora committato); dati con `research/src/vault.py`. Seme 305.
* Comando: `python3 -m research.programma7.trecentocinquesima` (circa 220 secondi).
* File in `risultati_trecentocinquesima/`: `risultati.json`, `esame.json`, `elenco_eseguiti_*.csv.gz`, `giorni_*.csv.gz`, `settimane_*.csv.gz`.
* Controlli fatti: eseguiti identici a quelli della verifica (anche con la coda del libro); conto rifatto con un secondo programma a partire dall'elenco e dalle candele (composto e discesa uguali a meno di 0,1 punti, netto per operazione uguale); `tests/test_vault.py` passato (4 su 4).

### Varianti provate
Tre (OA-A, OA-B, OA-C). Registro `research/trials/trecentocinquesima.csv`: 8 righe (le 3 varianti, 3 righe descrittive «a mercato», 2 di parità con I-016). Nessuna esecuzione fallita.

### Risultati
| | OA-A | OA-B | OA-C |
|---|---|---|---|
| eseguiti / ore / giorni | 13.299 / 1.759 / 801 | 4.831 / 465 / 325 | 11.384 / 1.468 / 766 |
| media netta / mediana per operazione | +0,63% / +0,84% | +2,30% / +2,11% | +1,27% / +1,16% |
| quota in guadagno | 61% | 72% | 59% |
| spese medie / funding medio pagato | 0,09% / −0,011% | 0,09% / −0,027% | 0,09% / −0,008% |
| composto | +339,7% | +747,6% | +737,9% |
| composto 2021 / 2022 / 2023 / 2024 | +120 / −7 / +70 / +27% | +105 / +13 / +65 / +122% | +170 / −47 / +228 / +77% |
| media netta per anno | +2,05 / −0,02 / +0,62 / +0,44% | +4,45 / +0,76 / +1,45 / +3,09% | +3,26 / −0,34 / +1,49 / +1,22% |
| discesa oraria ufficiale (chiusure) | −38,9% | −33,2% | −68,8% |
| discesa pessimistica (minimi) | −63,5% | −59,6% | −70,2% |
| discesa settimanale / Sharpe a 52 settimane | −32,2% / 1,39 | −16,7% / 2,46 | −54,8% / 1,30 |
| esposizione massima / media | 200% / 3,8% | 198% / 1,4% | 200% / 16,3% |
| valore d'acquisto aperto sul conto del momento, massimo | 2,6 volte | 2,3 volte | 4,2 volte |

Nella discesa il punto più basso è il 19 maggio 2021 per OA-A e OA-B, il 9 novembre 2022 per OA-C.

**I 5 giorni migliori e peggiori** (somma dei netti per operazione del giorno d'acquisto, non punti di conto; fra parentesi gli eseguiti)

| variante | migliori | peggiori |
|---|---|---|
| OA-A | 16 nov 2021 +6,16 (127); 26 dic 2023 +4,93 (99); 20 mag 2021 +4,50 (26); 3 mar 2024 +4,35 (92); 30 giu 2023 +4,23 (104) | 10 giu 2023 −9,47 (108); 8 nov 2022 −9,25 (152); 7 set 2021 −6,08 (108); 12 apr 2024 −5,89 (100); 4 dic 2021 −5,00 (106) |
| OA-B | 9 dic 2024 +10,27 (92); 30 giu 2023 +6,61 (93); 16 nov 2021 +4,92 (55); 3 mar 2024 +4,86 (70); 10 nov 2021 +4,82 (74) | 10 giu 2023 −5,93 (97); 7 set 2021 −2,79 (88); 5 giu 2023 −2,59 (88); 11 mag 2022 −2,45 (106); 17 ago 2023 −2,08 (101) |
| OA-C | 23 mag 2021 +15,03 (41); 9 nov 2022 +11,86 (96); 12 mag 2022 +8,39 (28); 24 feb 2022 +7,85 (82); 26 dic 2023 +7,09 (93) | 11 mag 2022 −24,06 (89); 8 nov 2022 −17,52 (99); 12 apr 2024 −12,93 (100); 20 gen 2022 −8,26 (54); 7 set 2021 −7,97 (86) |

**Senza i 5 giorni migliori** (conto rifatto): OA-A composto +177%, media netta +0,46%, Sharpe 1,08; OA-B +370%, +1,79%, 2,38; OA-C +248%, +0,85%, 0,89, con il 2022 a −67%.

**Tre controlli**
| | OA-A | OA-B | OA-C |
|---|---|---|---|
| ore a caso: vero / media del caso / 95° percentile | +0,63 / −0,11 / +0,10% | +2,30 / −0,11 / +0,23% | +1,27 / +0,03 / +0,47% |
| posizione del vero fra 1.000 estrazioni | sopra tutte | sopra tutte | sopra tutte |
| coda del libro 0,5%: eseguiti, media netta, composto | 11.019, +0,38%, +99% | 4.367, +2,20%, +530% | 9.716, +1,07%, +311% |
| coda del libro, media netta 2022 | −0,41% | +0,75% | −0,81% |
| scarto largo 0,15%: media netta, composto | +0,50%, +210% | +2,17%, +647% | +1,13%, +520% |
| esito dei tre | passati | passati | passati |

**Esame da sola** (in vigore; tre serie insieme)
| | OA-A | OA-B | OA-C |
|---|---|---|---|
| t robusto / probabilità / settimane efficaci | 2,74 / 0,35 / 203 | 4,51 / 0,95 / 175 | 2,44 / 0,29 / 184 |
| anni (somma delle settimane) 2021-2024 | +83 / −4 / +61 / +29% | +75 / +13 / +53 / +84% | +108 / −34 / +131 / +70% |
| non ufficiale, regola fino al 27 novembre (probabilità) | non passa (0,14) | passa (0,81) | non passa (0,10) |
| non ufficiale, 13 ritardi (t, probabilità) | 2,67 / 0,35 | 4,50 / 0,95 | 2,55 / 0,29 |
| non ufficiale, senza le serie a incasso quasi fisso (probabilità) | 0,35 | 0,95 | 0,29 |

**Compagna di F5** (80% F5 + 20% variante). F5 da sola: Sharpe 2,040, discesa −40,5%, composto +2.821%, nessun anno negativo. F5 + 20% Bitcoin: Sharpe 2,200, discesa −26,1%, composto +1.939%.

| | OA-A | OA-B | OA-C |
|---|---|---|---|
| miscela: Sharpe / discesa / composto | 2,293 / −26,45% / +2.151% | 2,318 / −25,2% / +2.389% | 2,425 / −21,2% / +2.675% |
| (a) Sharpe almeno 0,10 sopra F5 | sì (+0,252) | sì (+0,277) | sì (+0,385) |
| (b) discesa non più profonda di F5 | sì | sì | sì |
| (c) anni negativi non più di F5 | sì (0) | sì (0) | sì (0) |
| (d) meglio di F5 + 20% Bitcoin, Sharpe e discesa | **no** (discesa −26,45 contro −26,11) | sì | sì |
| (e) guadagno sopra il 95° percentile a settimane mescolate | sì (0,252 contro 0,239) | **no** (0,277 contro 0,323) | sì (0,385 contro 0,350) |
| esito | non passa | non passa | **passa** |

Descrittivo, con F5 con la tendenza come base: nessuna passa (guadagno 0,183 / 0,197 / 0,255, tutte sotto (d) ed (e)).

**Ore con più di 20 eseguiti contro le altre** (media / mediana netta)
| | più di 20 | altre |
|---|---|---|
| OA-A | 9.699 in 178 ore: +0,55 / +0,75% | 3.600 in 1.581 ore: +0,85 / +1,07% |
| OA-B | 3.899 in 63 ore: +2,30 / +1,93% | 932 in 402 ore: +2,29 / +2,62% |
| OA-C | 8.382 in 159 ore: +1,17 / +1,24% | 3.002 in 1.309 ore: +1,54 / +0,92% |

**Settimane con il Bitcoin** (media settimanale: variante / F5 / miscela)
| | sopra +5% (52 settimane, Bitcoin +11,6%) | sotto −5% (40 settimane, Bitcoin −10,8%) |
|---|---|---|
| OA-A | +0,90 / +1,33 / +1,24% | +0,04 / +4,35 / +3,49% |
| OA-B | +1,08 / +1,33 / +1,28% | +1,89 / +4,35 / +3,86% |
| OA-C | +2,92 / +1,33 / +1,65% | −4,20 / +4,35 / +2,64% |

Correlazioni settimanali (A / B / C): F5 −0,16 / +0,02 / −0,17; F5 con la tendenza −0,09 / +0,12 / −0,05; Bitcoin +0,11 / −0,01 / +0,33; F5 + 20% Bitcoin −0,13 / +0,01 / −0,07.

**Lo stesso acquisto a mercato alla chiusura dell'ora t** (quanto vale l'ordine in attesa)
| | OA-A | OA-B | OA-C |
|---|---|---|---|
| media / mediana netta | +0,03 / +0,23% | +0,86 / +0,69% | +0,67 / +0,65% |
| composto / Sharpe | −4% / 0,09 | +120% / 1,46 | +126% / 0,69 |
| ore con più di 20 / altre (media netta) | +0,14 / −0,26% | +1,15 / −0,37% | +0,82 / +0,24% |

**F5 intera più la variante intera** (discesa giornaliera; F5 da sola: composto +2.821%, discesa −41,9%, Sharpe 2,04): A +13.291%, −33,8%, 2,59; B +24.413%, −34,3%, 2,84; C +26.584%, −61,4%, 2,48 (2022 −13%). L'esposizione può arrivare a 500% e il margine non è verificato: sono numeri di carta.

**Parità con I-016** (12 monete, 2021-2022, eseguiti comuni, lordo; non sono varianti)
| | comuni | lordo medio orario / al minuto | differenza media / mediana | 2021 orario / minuto | 2022 orario / minuto |
|---|---|---|---|---|---|
| 6 scarti | 563 | +2,27 / +2,00% | +0,27 / +0,03% | +3,85 / +3,23% | +0,72 / +0,79% |
| 4 scarti | 1.576 | +1,07 / +0,87% | +0,20 / +0,03% | +2,15 / +1,71% | +0,12 / +0,14% |

Correlazione fra i due lordi 0,97-0,98.

### Variante migliore e sensibilità alle vicine
OA-B è la migliore da sola (l'unica che passa l'esame e senza anni negativi). Passando da 8 a 5 scarti (OA-A) la media scende da +2,30% a +0,63%, compare un anno negativo e la probabilità va da 0,95 a 0,35: il risultato dipende molto dalla distanza dell'ordine. Allungando a 24 ore (OA-C) la media per operazione raddoppia rispetto a OA-A, ma discesa e 2022 peggiorano molto. Con due soli valori di distanza non si può dire che 8 sia un punto stabile.

### Anomalie e cose che non tornano
1. **OA-C passa solo come compagna**, mentre da sola perde il 47% nel 2022 e scende del 69%. Il guadagno supera il caso di poco (0,385 contro 0,350) e con F5 con la tendenza non passa.
2. **OA-B, la migliore da sola, non passa il criterio (e)**: il suo guadagno accanto a F5 non è distinguibile da quello con le sue settimane in ordine casuale.
3. **L'uscita oraria è più generosa di quella al minuto nel 2021** (+0,4 e +0,6 punti di lordo per operazione sugli eseguiti comuni), quasi nulla nel 2022. Il 2021 di questa prova è probabilmente gonfiato rispetto a un'uscita esatta dopo 4 ore.
4. **Gli eseguiti sono ammassati**: in OA-B l'81% sta in 63 ore. I casi indipendenti sono molti meno di 4.831.
5. **Il rischio dentro l'ora è molto più grande di quello alle chiusure** (−60/−70% sui minimi, se tutti i minimi cadessero insieme). La liquidazione non è simulata; il conto ai minimi non scende mai sotto il 21% del valore d'acquisto aperto.
6. Ore a caso: il vero è sopra tutte le 1.000 estrazioni in tutte le varianti. Il caso compra a mercato e l'ordine in attesa no: il confronto contiene anche il vantaggio di prezzo dell'ordine.
7. BNXUSDT: il caricatore orario legge anche le ore di prima del rilancio (`esecuzione.ore_di` chiama `simbolo_base` senza i rilanci). Tolte nel codice della prova; effetto sugli eseguiti zero. Da correggere in un altro momento, a cura della sessione principale.
8. Le candele orarie non dicono la coda nel libro né i limiti di prezzo di Binance: gli eseguiti veri si misurano solo in avanti.

### Varianti non previste che proporrei (non eseguite)
Nessuna variante nuova sul passato. Se il revisore la lascia passare, vale la sezione 9 delle regole: ombra in avanti con la misura degli eseguiti veri e dell'uscita vera.

### Domande aperte
1. OA-C va al revisore come compagna anche se da sola ha −47% nel 2022 e −69% di discesa?
2. Se va avanti una sola variante, quale: OA-B (regge da sola, non come compagna secondo (e)) o OA-C (regge solo come compagna)?

### Letture delle regole
Le 18 chiusure di `verifica_trecentocinquesima.md` con le risposte della sessione principale. Scelte minori fatte nel codice:
* discesa pessimistica: nell'ora d'uscita si usa il minimo dell'ora senza le spese d'uscita;
* discesa per anno: parte dal valore di chiusura dell'anno prima;
* esposizione: 2% per posizione aperta; accanto, il valore d'acquisto diviso il conto del momento;
* 5 giorni migliori e peggiori: per somma dei netti del giorno d'acquisto (ora UTC);
* F5 più variante: somma dei rendimenti giornalieri, Sharpe sulle settimane;
* acquisto a mercato alla chiusura: il regolamento all'istante dell'acquisto non si paga (come nelle ore a caso);
* settimane con il Bitcoin: apertura del lunedì contro apertura del lunedì dopo, come nella 304.

## Il periodo aperto: 30 dicembre 2024 - 27 dicembre 2026 (calcolato il 29 dicembre 2026, una volta sola)

Apertura in `research/vault/aperture.json` (richiesta del proprietario); regole e criterio nella sezione «Il periodo chiuso» delle regole (commit b756697, criterio corretto prima dei numeri: l'esito **decide** se la strategia resta nel paper). Parenti della strategia avevano già visto il periodo: passare vale meno che per un'idea nuova. Nessun ritocco dopo i numeri.

### Verdetto, riga per riga
| criterio | OA-B | OA-C |
|---|---|---|
| netto positivo | **no** (−3,1%) | sì (+73,8%) |
| Sharpe almeno la metà dello sviluppo | **no** (0,08; serviva 1,23, sviluppo 2,46) | sì (0,94; serviva 0,65, sviluppo 1,30) |
| discesa oraria non oltre 1,5 volte | sì (−37,9%; limite −49,9%) | sì (−56,7%; limite −103,2%, che non si può superare) |
| discesa settimanale (accanto, non decide) | no (−29,1%; limite −25,1%) | sì (−47,2%; limite −82,2%) |
| **esito** | **non passa** | **passa** (con l'avvertenza sotto) |

### Numeri
| | OA-B | OA-C |
|---|---|---|
| eseguiti / ore / giorni con acquisti | 1.370 / 417 / 277 | 4.599 / 1.242 / 551 |
| media netta / mediana / in guadagno | +0,14% / +1,12% / 58% | +0,81% / +0,98% / 57% |
| funding medio pagato a operazione | −0,078% | −0,104% |
| composto 2025 (con 30-31 dic 2024) / 2026 | −24,9% / +29,0% | −5,5% / +84,0% |
| media netta 2025 / 2026 | −2,21% / +1,59% | +0,25% / +1,23% |
| discesa oraria / pessimistica sui minimi | −37,9% / **−126%** | −56,7% / **−127%** |
| ore con più di 20 eseguiti / altre (media netta) | +0,25% (12 ore) / +0,02% | +1,05% (59 ore) / +0,46% |

Composto per mese (%):
| | gen | feb | mar | apr | mag | giu | lug | ago | set | ott | nov | dic |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| OA-B 2025 | +0,1 | −2,2 | −0,5 | −1,5 | +1,1 | −0,2 | 0,0 | +1,4 | +5,0 | −29,0 | +2,6 | −0,2 |
| OA-B 2026 | +7,3 | +13,1 | +0,5 | −3,8 | 0,0 | +1,4 | +0,7 | +3,2 | +9,6 | −1,6 | 0,0 | −3,1 |
| OA-C 2025 | +3,1 | +20,8 | +13,0 | +13,4 | −7,1 | +5,0 | +0,4 | −6,2 | +4,8 | −37,9 | −4,4 | +3,5 |
| OA-C 2026 | +3,1 | +9,6 | +0,9 | −4,4 | +8,6 | −4,0 | −5,1 | +17,3 | +12,1 | +10,1 | +33,4 | −11,7 |

(30-31 dicembre 2024: nessun acquisto, 0%.)

### Con F5 negli stessi giorni (30 dicembre 2024 - 13 dicembre 2026, 102 settimane: la serie di F5 finisce lì)
F5 = `risultati_duecentottantaduesima_chiuso/giorni_F5_R_chiuso.csv.gz` (F5 con lo stop del conto vero; in sviluppo differisce poco dalla base usata sopra).
| | composto | discesa settimanale | Sharpe | correlazione con F5 |
|---|---|---|---|---|
| F5 | +241% | −39,3% | 1,73 | |
| 80% F5 + 20% OA-B | +176% | −31,8% | 1,74 | −0,05 |
| 80% F5 + 20% OA-C | +214% | −32,9% | 1,88 | +0,05 |

### Cose che non tornano
1. **10 ottobre 2025, ore 21**: 100 posizioni aperte (200% del conto) e, in media, −63% (OA-B) e −66% (OA-C) dal prezzo d'acquisto al minimo dell'ora. Con tutti i minimi insieme **il conto va sotto zero** (perdita 126% e 132% del valore di quel momento). Alle chiusure orarie il conto perde molto meno e l'esame guarda le chiusure: per questo OA-C passa. Su un conto vero a margine unico sarebbe stata probabilmente una liquidazione. Non ho controllato il prezzo di riferimento di Binance (mark), che decide la liquidazione, né se i minimi sono caduti nello stesso minuto. La liquidazione non è nella simulazione.
2. Il 10 ottobre da solo pesa −14,8 (OA-B) e −20,2 (OA-C) in somma dei netti per operazione: è quasi tutto l'ottobre 2025.
3. Alcune monete perdono quasi tutta la posizione in poche ore o in un giorno (BULLA −102%, di cui 12% di funding, OM −91%, TRADOOR −89%).
4. Il limite di discesa per OA-C (−103%) non poteva mai essere superato.

### Controlli e dati
* Prima del calcolo lo stesso programma ha rifatto lo sviluppo: 4.831 e 11.384 eseguiti identici, composto identico.
* Conto del periodo aperto rifatto con un secondo programma dall'elenco e dalle candele: composto e discesa uguali. File giornalieri: 728 giorni senza buchi. `tests/test_vault.py` passato.
* Ore scaricate dall'archivio di Binance (file a 1 ora) in `research/data/p7_305_chiuso/`, solo per questa prova; pannello fino al 27 dicembre 2026 (aggiornamento del mattino).
* Ore ancora mancanti: 1.802 su 160 giorni-moneta di monete con scambi; dentro l'universo 110 ore senza minimo su 1.747.200, una sola in cui sarebbe potuto nascere un ordine. Funding: nessun giorno mancante (l'archivio non ha dicembre 2026: presi dall'interfaccia pubblica di Binance).
* Programma: `research/programma7/trecentocinquesima_chiuso.py` (usa le funzioni della prova, cambia solo date e fonti). Differenza dichiarata dallo sviluppo: il funding comprende anche l'interfaccia pubblica, perché l'archivio mensile non arriva a oggi.
* Registro: righe `vault_OA-B` e `vault_OA-C` in `research/trials/trecentocinquesima.csv`.
