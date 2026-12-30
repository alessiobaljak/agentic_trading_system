# Prova 234: letture scelte, scritte il 2026-12-30 15:10 UTC, prima di ogni rendimento

## Dati e orari
1. Prezzo delle 15:45: chiusura dell'ultima barra di 15 minuti della seduta che comincia entro le 15:30 (è la stessa cosa dell'ultima barra al minuto chiusa entro le 15:45). Titoli e fondi di valuta allo stesso modo.
2. Periodo: tutto il 2016-2024. I primi mesi (servono 120 giorni per la sensibilità e 60 per la mediana) restano senza posizioni notturne.
3. Sedute corte di New York (chiusura 13:00): nessuna operazione (un ordine inviato «entro le 15:50» non entra). In V1 e V3 resta lo SPY.
4. Ora di chiusura di casa: Londra 16:30, Parigi/Amsterdam/Bruxelles/Francoforte/Madrid/Milano/Zurigo 17:30, Copenaghen 17:00, Helsinki 18:30 locali; il 24 e 31 dicembre Londra 12:30 ed Euronext 14:05. Fusi e ora legale da zoneinfo. SPY a quell'ora: ultima barra di 15 minuti chiusa entro quell'ora.
5. Asia, Australia, Hong Kong: m dalla chiusura d'asta dello SPY della seduta americana prima (più il dividendo nei giorni di stacco).
6. d usa il prezzo di New York corretto per i soli frazionamenti (chiusura «split»/«raw» di Alpaca dello stesso giorno), perché la chiusura Yahoo è già corretta per i frazionamenti; il prezzo vero (non corretto) vale per la soglia di 5 $, le quote e i costi.
7. Uscita dalla borsa o società non servite da Yahoo: nessun dato, nessun sostituto. CRH.L non è servita da Yahoo: la coppia CRH resta senza dati. I simboli usciti dalla borsa hanno la data «asof» (elenco in comune.py).

## Segnale e ammissione
8. «Variazioni giornaliere di d su m»: regressione con intercetta di d(t)-d(t precedente con dati) su m(t); ultimi 250 giorni con dati della coppia fino a t-1, almeno 120.
9. Mediana: valori d(s)-b(t)*m(s) dei 60 giorni con dati prima di t (tutti con lo stesso b di oggi), servono tutti e 60.
10. Scarto oltre 20%: il giorno è escluso, esce anche dalla regressione, e la mediana ricomincia (servono di nuovo 60 giorni).
11. «La borsa di casa ha scambiato»: riga Yahoo con chiusura e volume sopra zero.
12. Volume mediano: chiusura non corretta per volume delle 60 sedute prima di t (almeno 40). Barre a volume zero buttate.
13. Stacchi: unione di dividendi e frazionamenti Yahoo (casa e New York) e cambi del rapporto fra chiusure corrette e non corrette di Alpaca; la coppia esce se lo stacco cade fra t e la seduta americana dopo, comprese.
14. «Almeno 30 coppie ammesse»: coppie che passano tutti i filtri e hanno e calcolato.

## Entrata, uscita, quote
15. Comprati: fino a 10 con e più basso fra quelli con e <= -0,5%. Venduti: fino a 10 con e più alto fra quelli con e >= +0,5% E facili da prendere in prestito nell'elenco stock/ricerca/dati/titoli_alpaca.csv (scaricato il 12/12/2026); chi non è nell'elenco non si vende.
16. Quote intere: posto / prezzo delle 15:45, per difetto; posto = 5% del conto (V1), 10% (V2, V3); conto stimato alle 15:45. Il prezzo pagato è l'asta di chiusura, l'uscita l'asta d'apertura della seduta dopo. Se manca l'asta si usa la barra giornaliera (contata); se il titolo non ha più prezzi il giorno dopo, esce al prezzo d'entrata.
17. SPY: anche lui a quote intere, riportato ogni giorno all'asta di chiusura a conto/prezzo per difetto. Dividendi dello SPY da Yahoo, accreditati nel giorno di stacco. Confronto: SPY di Yahoo con i dividendi (chiusura aggiustata), senza costi.
18. V3: le notti con almeno un candidato lo SPY si vende alla chiusura e si ricompra all'apertura (posti vuoti in contanti); le notti senza candidati, o con meno di 30 coppie, resta lo SPY.
19. I contanti fermi non rendono (Alpaca di base non paga interessi). L'esame toglie il buono del Tesoro a 3 mesi da strategia e SPY.

## Dove sta ogni costo di stock/README.md (prova.py)
| Voce | Dove |
|---|---|
| Commissione 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto, per tutti gli anni | costo_vendita() |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ per ordine | costo_vendita() |
| Aste: nessuno scarto, 0,0043 $ per azione per lato | COMM, in ogni acquisto e vendita, SPY compreso |
| Scarto 0,05% (SPY 0,02%) | solo nelle due misure di informazione |
| Fuori seduta 0,10% | non si applica (solo aste e seduta) |
| Prestito 3% l'anno sui venduti, giorni di calendario/360 | PRESTITO, nella notte |
| Dividendi a chi spetta | SPY: accredito; titoli esteri: esclusi i giorni di stacco, e il fattore corretto/non corretto entra nel prezzo d'uscita |
| Debito 6,75% l'anno su 360 sui comprati oltre il 100% (il ricavato dei corti non riduce) | DEBITO, per i giorni di calendario della notte |
| Margine dei corti e dei lunghi (30% sullo SPY), conto mai sotto zero | margine(), controllato a ogni entrata; conto dopo l'apertura controllato |
| Corti: fondi quotati esclusi e prestabilità | l'universo non ha fondi; prestabilità come al punto 15 |

## Lettura
20. «Rende più dello SPY con discesa non peggiore»: rendimento composto annuo e discesa massima della serie intera.
21. I due numeri: (a) probabilità di Sharpe (oltre i contanti) sopra lo SPY, come la calcola esame.py; (b) esame.py sulla serie V1 meno SPY con lo sconto per 3 versioni. N = 3.
22. Segnale rimescolato: 100 giri, seme 234, e permutati fra le coppie ammesse dello stesso giorno, poi stesse regole; si conta quante volte passa il criterio 1.
23. Due metà: 2016 - giugno 2020 e luglio 2020 - 2024. Quota di corti non apribili: fra i primi 10 per e (>= +0,5%) senza il filtro del prestito, quanti non sono facili o avrebbero zero quote.
24. Entrata alle 15:58 (solo informazione): ultima barra al minuto fra 15:50 e 15:57, più lo scarto; uscita all'asta d'apertura.
25. Le regole nominano parenti (famiglia «notte fra azioni», 59) senza numeri: letto come nomi, non come risultati.

## Aggiunte del 2026-12-30 15:11 UTC, prima di ogni rendimento
26. Stacchi di Alpaca (punto 13): conta un cambio del rapporto fra chiusura corretta e non corretta oltre lo 0,2% (sotto è arrotondamento dei prezzi corretti).
27. Sedute corte: l'elenco delle date è quello del codice (prova_162/scarica.py).
28. Regressione (punto 8): fuori anche le variazioni di d oltre 0,20 in valore assoluto.
29. Guadagno per area: utile netto in dollari delle sole posizioni estere (senza l'interesse sul debito).
30. (15:35 UTC) Prezzo delle 15:45: per 2017-2024 si guarda dalle 14:00 (una richiesta al giorno, per non superare il limite condiviso di Alpaca); un titolo o un fondo di valuta senza scambi fra le 14:00 e le 15:45 quel giorno non ha il dato. Il 2016 è scaricato sull'intera seduta: anche lì si tiene solo l'ultima barra dalle 14:00.
