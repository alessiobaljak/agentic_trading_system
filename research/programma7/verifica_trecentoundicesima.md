# Prova 311: verifica prima del calcolo (29 dicembre 2026)

Regole: `TRECENTOUNDICESIMA.md`, commit a5f81d8 (21:48 UTC). Nessun rendimento calcolato o guardato, nessuna uscita simulata: solo conteggi di dati e di riempimenti. Niente dopo il 31 dicembre 2024. Nessun commit.

## Esito
La prova è eseguibile. Vanno confermate le letture qui sotto (la prima riguarda il peso dello scaricamento). La condizione per scaricare scritta nelle regole non perde casi ma quasi non riduce.

## Universo e dati
* Moneta-giorni 2021-2024: 143.573; 327 simboli; da 76 a 100 monete al giorno (76 nei primi giorni, per i 30 giorni richiesti). Settimane dell'esame: 208 (4 gennaio 2021 - 29 dicembre 2024); 1-3 gennaio 2021 e 30-31 dicembre 2024 entrano nel conto ma non nelle settimane.
* Indice: esiste per tutte le 327 monete, da quando esiste il contratto nel periodo (archivio dal 2020). I file mensili dell'indice saltano giorni interi (31 luglio 2022, 2 ottobre 2022, 24 febbraio 2023 per tutte; altri sparsi) che i file giornalieri hanno: vanno uniti. Uniti, le ore di indice mancanti nell'universo sono zero.
* Contratto: 439 ore mancanti anche dopo i file giornalieri. Le candele locali hanno buchi noti (voci P60, P65 del backlog): la prova deve usare i file dell'archivio presi da sé, non `esecuzione.ore_di`.
* Minuti dell'universo (206,7 milioni): senza contratto 26.725; senza indice nel minuto prima 781; indice fermo da 15 minuti 85.935; senza mediana (più di 4 ore su 24 mancanti) 29.040. Orari tutti allineati al minuto intero in UTC, nessuno fuori griglia.
* Multipli: le monete «1000...» hanno l'indice con lo stesso multiplo (scarto mediano 0,06%, massimo giornaliero 6%). Scarto mediano del giorno oltre il 20% in 79 moneta-giorni (UNFI, SRM, BTCST, TLM, FTT i principali): le regole non li filtrano.
* Rinate: BNXUSDT (22 febbraio 2023) e TLMUSDT (29 marzo 2023) sono due colonne ciascuna; 45 monete dell'universo smettono di scambiare prima del 31 dicembre 2024.
* Funding: in casa mancano i regolamenti di 866 moneta-giorni (ICPUSDT 388, TLMUSDT 311, BNXUSDT 162, il resto singoli giorni).

## Peso dello scaricamento
| condizione necessaria | moneta-giorni A | B | C | unione |
|---|---|---|---|---|
| ore (come scritta, con la mediana) | 123.930 | 63.992 | 122.992 | 125.101 (87%) |
| 15 minuti, con la mediana | 97.711 | 34.063 | 95.957 | 100.418 (70%) |

* Minuti di tutto l'universo (mesi interi, contratto e indice): 14,2 GB. Solo i giorni della condizione a 15 minuti: circa 10,3 GB. Sopra i 3 GB in ogni caso.
* Riduzione senza perdere casi: non salvare i minuti. Ogni file mensile si scarica in memoria, si calcola e si butta, tenendo le impronte di controllo. Provato per i conteggi: 327 monete, 19 minuti con 2 processi. Così non serve neppure la condizione necessaria.
* Controllo di completezza: su tutti i minuti, zero riempimenti di A, B, C fuori dalla condizione a ore e da quella a 15 minuti.
* Già scaricati in `research/data/p311/` (fuori da git): candele a 1 ora e 15 minuti con il controllo di integrità. I minuti dei conteggi (circa 14 GB di traffico) non sono stati salvati e il loro controllo di integrità non è stato verificato: nel calcolo vero si verifica.

## Entrate (prima entrata per moneta al giorno, senza simulare le uscite)
| variante | 2021 | 2022 | 2023 | 2024 | totale |
|---|---|---|---|---|---|
| A | 8.038 | 5.730 | 7.087 | 5.895 | 26.750 |
| B | 2.084 | 1.194 | 2.131 | 2.104 | 7.513 |
| C | 9.061 | 5.187 | 4.221 | 5.242 | 23.711 |
| A, coda 0,10% | 7.256 | 5.185 | 6.537 | 5.487 | 24.465 |
| B, coda 0,10% | 1.993 | 1.119 | 2.040 | 2.042 | 7.194 |
| C, coda 0,10% | 8.120 | 4.666 | 3.840 | 4.729 | 21.355 |
| controllo lontano di A | 8.244 | 5.034 | 6.662 | 5.775 | 25.715 |
| controllo lontano di B | 1.929 | 948 | 1.862 | 2.019 | 6.758 |

| insieme | A | B | C |
|---|---|---|---|
| massimo nello stesso minuto | 91 | 94 | 84 |
| massimo nella stessa ora | 99 | 97 | 98 |
| entrate in 62 minuti, massimo (limite alto delle posizioni insieme) | 112 | 98 | 117 |
| ore con più di 20 monete | 241 | 84 | 112 |
| entrate in quelle ore | 12.755 | 4.473 | 5.079 |
| nuova entrata sulla stessa moneta entro 61 minuti dal giorno prima (limite alto) | 43 | 18 | 57 |

Cancello: basta per come è scritto (il minimo è 948 entrate in un anno, tutte le varianti giudicabili). Non dice nulla sulla concentrazione: in A il 48% delle entrate è in ore con più di 20 monete.

## Stesso minuto
* Riempimento e stop: determinato. L'ordine esiste solo se il minuto apre dalla parte giusta di P, quindi per arrivare allo stop il prezzo passa prima da P: se il minimo tocca lo stop, è entrata e stop nello stesso minuto.
* Obiettivo: dal minuto dopo. Stop e obiettivo insieme: stop. Minuti senza scambi: apertura, massimo e minimo uguali, nessun riempimento possibile.

## Controllo «ordine qualunque lontano»
Calcolabile sugli stessi minuti, su tutto il periodo: nessun campione, il seme 311 non serve.

## Domande aperte e scelta proposta
1. Scaricamento sopra i 3 GB (14 GB di traffico). Proposta: in memoria senza salvare, con impronte di controllo; codice di scarico proprio della prova che riusa le funzioni di `scarico.py` e `scarico_giorni.py`; file giornalieri dove il mensile salta un giorno.
2. Quota del 2%: su quale valore. Proposta: valore del conto alle 00:00 UTC del giorno d'entrata (posizioni aperte all'ultima chiusura), uguale per tutte le entrate del giorno.
3. Oltre 100 posizioni possibili a cavallo della mezzanotte, contro il lordo massimo 200%. Proposta: l'entrata che supererebbe 100 posizioni non si fa; nello stesso minuto precedenza per posto nella classifica del volume.
4. Posizione del giorno prima ancora aperta. Proposta: nessun ordine su quella moneta finché è aperta, poi dal minuto dopo l'uscita.
5. Obiettivo già superato all'apertura del minuto (spostato sotto il mercato). Proposta: eseguito al livello dell'obiettivo con spese limite (lettura letterale, a nostro sfavore).
6. Uscita a tempo. Proposta: apertura del minuto t+61 (t = minuto d'entrata); stop da t a t+60, obiettivo da t+1 a t+60. Minuti mancanti: prima apertura disponibile da t+61; se non ce ne sono, ultima chiusura con scambi, a mercato.
7. Indice mancante o fermo con la posizione aperta. Proposta: l'obiettivo resta all'ultimo livello valido.
8. «Indice fermo da 15 minuti». Proposta: le 15 chiusure fino al minuto prima tutte uguali (è quella contata sopra).
9. Funding mancante (866 moneta-giorni). Proposta: scaricarlo dall'interfaccia pubblica di Binance; se non risponde, zero, dichiarando quante posizioni ne sono toccate. Paga o riceve la posizione aperta prima del regolamento e chiusa nel minuto del regolamento o dopo.
10. Controllo lontano: stesse condizioni di ammissione. Proposta: sì (indice presente e non fermo, mediana disponibile), così cambiano solo P e obiettivo.
11. Conto ai prezzi peggiori. Proposta: minimo del minuto per gli acquisti, massimo per le vendite; chi esce nel minuto, al prezzo d'uscita. Serie giornaliera alla chiusura delle 23:59. Ogni variante e controllo ha un conto suo.
12. Universo. Proposta: media del volume sui 30 giorni, tutti presenti nella colonna del pannello (le rinate ripartono da zero); `USTCUSDT` resta (dopo il crollo non è più una moneta stabile).

## Tempo previsto
Circa 1 ora dal via (codice, circa 25 minuti di scaricamento e calcolo con 2 processi, controlli e rapporto). Tra le 23:55 e le 01:45 UTC mi fermo: se il via arriva dopo le 23:00, finisce dopo le 01:45.
