# Prova 357: ambiguità chiuse prima di ogni rendimento

Chiuse il 2027-01-02 alle 02:08 UTC, prima del riconteggio e prima di qualunque rendimento.
Le regole non citano rendimenti di altre prove né del 2025-2026.

## Conteggio
1. **Mai usare il futuro.** «Mai un modulo N-2 o N-54A»: contano solo i moduli depositati fino al giorno 5. La lettura «in tutto l'indice 2014-2024» guarderebbe avanti; se dà un numero di casi diverso si scrive nel rapporto.
2. **Simbolo** (finestra fino a 270 giorni dopo il modulo): serve solo a riconoscere il titolo, come scritto nelle regole (dal vivo è nell'avviso della borsa). Si conta quanti casi hanno il simbolo solo da moduli depositati dopo il giorno 5.
3. **Società veicolo**: nel nome ACQUISITION o BLANK CHECK. Lo script del conteggio toglieva anche «CAPITAL CORP» seguito da numero romano: si tiene e si conta quanti casi tocca.
4. **Giorno 1** = prima barra giornaliera con scambi (volume sopra zero); **giorno 5** = quinta barra con scambi. Chi non ne ha cinque non è un caso.
5. **Scambi**: mediana dei giorni 1-5 di volume per prezzo medio pesato, prezzi grezzi. **Prezzo**: chiusura grezza del giorno 5.
6. **Più moduli entro 90 giorni**: si guarda la distanza dal modulo precedente della stessa società, dopo il filtro dei bilanci vecchi.
7. **Frase del bilancio**: ultimo 10-K o 10-KT depositato prima del modulo, solo documento principale, le parole scritte nelle regole. Il filtro è meccanico: i falsi positivi trovati leggendo si segnalano, non si tolgono a mano.
8. **Controllo del simbolo** (`README.md`): i prezzi delle compravendite nei moduli 3, 4, 5 si confrontano con la serie; un caso il cui prezzo non torna affatto (rapporto mediano fuori da 0,7-1,3) si rilegge a mano ed è un errore di dati solo se la serie è di un'altra società.

## Operazioni
9. **Giorno 6** = la seduta di borsa dopo il giorno 5. Se il titolo quel giorno non ha scambi, il caso si salta e si conta.
10. **Regola SEC 201**: si salta se chiusura giorno 5 / chiusura giorno 4 <= 0,90 o apertura giorno 6 / chiusura giorno 5 <= 0,90 (prezzi corretti).
11. **126ª seduta dopo l'entrata**: il giorno di entrata è la seduta zero (63 e 252 per B e C). Se quel giorno il titolo non ha scambi ma ne ha dopo, si ricompra alla prima chiusura successiva; se non ne ha più, all'ultima chiusura disponibile (il giorno stesso dell'ultima barra, liquidato alla seduta in cui ci si accorge, cioè a quel prezzo).
12. **Posizioni aperte al 31/12/2024**: valutate e chiuse all'ultima chiusura del 2024.
13. **Quote**: 8% del valore del conto alla chiusura del giorno 5, diviso la chiusura grezza del giorno 5, per difetto (quote intere decise il giorno prima). Se viene zero, o il prezzo supera l'8% del conto (800 $ all'inizio), si salta e si conta.
14. **Più casi che posti** (12): lo stesso giorno, prima chi ha più scambi nei giorni 1-5. Un posto liberato alla chiusura è libero dal giorno dopo.
15. **Limite del 200%**: se con il caso nuovo e la sua copertura si supera il 200% del conto, il caso si salta e si conta. Dopo, se i prezzi portano sopra, non si vende: si riporta al peso una volta al mese e si scrive il massimo toccato.
16. **IWM**: quote intere. All'entrata si comprano all'asta d'apertura le quote pari al valore della vendita (arrotondate); all'uscita si vende, in chiusura, la parte di IWM in proporzione al valore venduto che si chiude.
17. **Primo giorno del mese**: la prima seduta del mese, in chiusura; quote decise sui prezzi del giorno prima; ogni titolo torna all'8% del conto e IWM alla somma dei venduti. Scarto 0,05% sui titoli e 0,02% su IWM. Un titolo senza scambi quel giorno non si tocca.
18. **Prezzi**: rendimenti da barre di Alpaca corrette per tutto (`adjustment=all`), passate da `correggi()`; quote, spese e margini sui prezzi grezzi. I dividendi sono così dentro i prezzi: chi è venduto li paga, su IWM si incassano. SPY: «Adj Close» di `ricerca/dati/SPY.csv`.
19. **Giorni del confronto**: tutte le sedute dal 4/1/2016 al 31/12/2024; prima del primo caso il conto prende solo l'interesse.
20. **Interesse**: `ricerca/contanti.py` (buoni del Tesoro a 3 mesi) sul conto meno il valore di IWM, se positivo. Il ricavato delle vendite allo scoperto non rende.
21. **Segnale rimescolato**: per ogni operazione fatta da A, stessa entrata e stessa uscita, un titolo a caso di `barre_tutte.parquet` con chiusura del giorno prima da 3 $, mediana degli scambi dei 5 giorni prima nella stessa fascia del caso (1-3, 3-10, oltre 10 milioni), non caduto sotto la regola SEC 201, senza fondi, senza titoli di prova. Se smette di scambiare, ultima chiusura. Seme 357, 1.000 giri.
22. **Titoli non prestabili oggi** (solo informazione): colonna `vendibile_scoperto` di `ricerca/dati/titoli_alpaca.csv`; chi non c'è nell'elenco conta come non vendibile.

## Aggiunte dopo il riconteggio e i controlli dei dati, sempre prima di ogni rendimento (02:25 UTC circa)
23. **Riconteggio**: 69 casi, gli stessi titoli del primo conteggio; il minimo di 60 è rispettato.
24. **Falsi positivi della frase** (GLIBA, FBRT, TLS, REBN) e ritorni in borsa dopo un fallimento: restano, perché il filtro è meccanico (punto 7). Si segnalano nel rapporto; togliendoli si farebbe una versione non dichiarata.
25. **SEC 201 nel riporto mensile**: se il titolo è sceso del 10% o più quel giorno o il giorno prima, la vendita non si aumenta (si può solo ridurre).
26. **Segnale rimescolato, fondi e società**: universo = serie di `barre_tutte.parquet` legate a una società in `legame_tutte.parquet`, senza chi ha mai depositato N-2 o N-54A e senza i nomi da fondo (ETF, ETN, FUND, PROSHARES, DIREXION, ISHARES, INDEX).

## Dove sta ogni costo di `README.md` (file `conto.py`)
| Costo | Dove |
|---|---|
| Commissione 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | `spese_vendita`, vendite allo scoperto e vendite di IWM |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `spese_vendita` |
| Registro degli scambi 0,000003 $ per azione | `per_azione` |
| Aste 0,0043 $ per azione per lato | `per_azione`, entrate e uscite in asta |
| Scarto 0 in asta; 0,05% titoli e 0,02% IWM fuori asta | riporto mensile (`SCARTO`) |
| Prestito 3% l'anno sul valore vero (360 giorni, giorni di calendario) | ciclo dei giorni |
| Debito 6,75% sui comprati oltre il 100%, senza compensare il ricavato | ciclo dei giorni |
| Dividendi | dentro i prezzi corretti |
| Margine dei venduti e di IWM, chiusura forzata | ciclo dei giorni (sotto 5 $: il più alto fra 2,50 $ a quota e 100%; da 5 $: fra 5 $ a quota e 30%; IWM 30%) |
| Adesione a operazioni volontarie 100 $ | non si presenta: chi è venduto non aderisce, IWM non ne ha |
| Regola SEC 201 | punto 10 |
| Quote intere, 200%, conto di partenza 10.000 $ | punti 13-16 |
