# Verifica della prova 305 (ordini d'acquisto in attesa sotto il prezzo), prima del calcolo

Regole: `TRECENTOCINQUESIMA.md`, commit bf26fd2 (27 dicembre 2026). Solo conteggi, fino al 31 dicembre 2024: nessun rendimento di operazione calcolato o guardato,
nessuna variante registrata, nessun commit. Del file di F5 e delle operazioni dell'idea I-016 lette solo date, moneta e minuto (ma i riassunti di I-016 per periodo, già citati nelle regole, li ho aperti).

**Esito: eseguibile, con le chiusure sotto.** Vanno scritte nelle regole («Chiuso prima del calcolo») e ricommittate. Quelle che possono cambiare un numero o un verdetto sono le 7, 9 e 11.

## Ambiguità e scelta proposta
1. **Informazione dell'ora t.** sigma(t-1) = scarto tipo (con n-1) dei rendimenti logaritmici orari nelle 720 righe della griglia fino a t-1, almeno 500 validi; un rendimento esiste solo fra due chiusure consecutive. L usa solo chiusura(t-1) e sigma(t-1). Se manca chiusura(t-1) non c'è ordine (niente ultima chiusura vecchia).
2. **Minimo mancante o candela piatta.** Minimo mancante: non eseguito. Candela piatta: vale la regola generale (se sta 0,1% sotto L è eseguito). Sull'universo: 1.421 ore piatte su 3.242.064, 83 ore con chiusura precedente e senza minimo, 4.108 senza chiusura precedente; nessun eseguito con sigma sotto 0,1%.
3. **Contratto rilanciato (solo BNXUSDT).** `ore_sviluppo` della colonna nuova legge anche 7.221 ore di prima del rilancio (`esecuzione.ore_di` chiama `simbolo_base` senza i rilanci; lo stesso fa il codice della 304). Scelta: nel codice della prova si tolgono le ore prima del giorno del rilancio. Effetto misurato sugli eseguiti: zero in tutte e tre le varianti. Da segnalare alla sessione principale come piccolo difetto del caricatore.
4. **Universo.** Si ordina solo se la moneta è nelle 100 del lunedì della settimana dell'ora t. Se ne esce con una posizione aperta, la posizione va fino a t+H; niente ordini nuovi. Se entra, ordina subito se ha sigma. Osservato: 13 / 3 / 42 eseguiti (A / B / C) fuori universo all'uscita.
5. **Valore del conto per il 2%.** E(t) = conto alla chiusura di t-1: cassa più posizioni aperte alla chiusura di t-1, con le spese d'entrata e il funding già pagati, senza le spese d'uscita future. Tutti gli ordini dell'ora t valgono 0,02 x E(t). Quantità fissa = 0,02 x E(t) / L fino all'uscita.
6. **Limite all'esposizione.** Nessun limite (le regole dicono di non annullare ordini). Il tetto per costruzione è una posizione per moneta; a cavallo del lunedì potrebbe superare le 100 monete, ma nei dati non succede mai (massimo 100 posizioni). La liquidazione non è nelle regole: si riporta il minimo del conto con tutte le posizioni ai minimi dell'ora e si segnala se scende sotto l'1% del valore delle posizioni.
7. **Perdita dentro l'ora dell'esecuzione.** Discesa oraria ufficiale alle chiusure (come scritto al punto 3 delle regole: entrata a L, valore alla chiusura di t). In più, solo descrittiva, la discesa pessimistica: ogni posizione al minimo dell'ora (nell'ora d'acquisto il minore fra minimo e L), tutte insieme. Il criterio (b) della compagna è settimanale e non cambia.
8. **Funding.** Si pagano i regolamenti con orario da inizio di t+1 **compreso** (la posizione c'è già) a inizio di t+H+1 compreso (l'uscita). Il regolamento all'inizio dell'ora t non si paga. Importo = tasso x quantità x apertura dell'ora del regolamento (se manca, ultima chiusura). Solo regolamenti fino al 31 dicembre 2024. Nota: la 304 escludeva il regolamento esatto dell'entrata perché comprava a quell'istante; qui no.
9. **Uscita e monete senza candele.** Uscita alla chiusura dell'ora t+H (tenuta fra H e H+1 ore dall'esecuzione). Se quella candela manca (buco o rimozione), ultima chiusura disponibile, con costi normali; il blocco della moneta finisce comunque a t+H+1. Casi: 0 / 0 / 27. Si sa che per una moneta rimossa l'ultima chiusura è solo un'approssimazione del prezzo di chiusura forzata.
10. **Candele orarie sbagliate.** Nessun filtro. Controllo fatto: una sola ora-moneta dell'universo ha il minimo orario sotto il minimo del giorno del pannello di oltre lo 0,1% (nessuna oltre il 5%); non ci sono minimi nulli o negativi né candele incoerenti. Code (minimo sotto il minore fra apertura e chiusura): 190 oltre il 20% (18 in ore con al massimo 2 monete), 8 oltre il 40%, nessuna oltre il 60%. Le 8 sono fatti noti: 19 maggio 2021 (AAVE, MATIC, RUNE, SXP, THETA, XTZ), LUNA il 12 maggio 2022, FTT l'8 novembre 2022. Solo 4 giorni-moneta hanno ore incomplete. Il controllo non vede un errore presente sia nel file orario sia in quello giornaliero.
11. **Ore a caso.** Per ogni ora t con eseguiti si estrae un'ora t' dello stesso anno fra **tutte** quelle con t'+H entro il 29 dicembre 2024 (nessuna esclusa, neanche le ore con eseguiti: le regole non escludono niente). Stesse monete di t; acquisto all'apertura di t', uscita alla chiusura di **t'+H** (stesso orologio della variante; l'alternativa t'+H-1, H ore esatte come nella 304, va esclusa per scritto). Spese 0,05% più scarto in entrata e in uscita; funding dopo l'apertura di t' (escluso l'istante d'entrata) fino a inizio di t'+H+1. Moneta senza apertura in t': saltata; uscita mancante: ultima chiusura. Nessun controllo d'universo in t' e nessun blocco fra estrazioni. Media = somma dei netti / operazioni valide, per estrazione; generatore con seme 305.
12. **Coda del libro.** Si rifà tutta la simulazione (anche i blocchi) con minimo <= L x 0,995, prezzo pagato L.
13. **Scarto largo.** 0,15% **al posto di** 0,01% / 0,02% in uscita (non in aggiunta), per tutte le monete; commissione invariata; stessi eseguiti.
14. **Inizio, fine, settimane.** Primo ordine il 4 gennaio 2021 ore 00 (sigma usa il 2020). Si ordina solo se t+H cade entro le 23 del 29 dicembre 2024 (esclusi 1 / 0 / 1 segnali). Settimana = lunedì-domenica, conto alla chiusura delle 23 della domenica con le posizioni aperte valutate a quel prezzo; prima settimana da 1. `base_F5.csv.gz` ha 1.456 giorni, dal 4 gennaio 2021 al 29 dicembre 2024: stesse 208 settimane.
15. **Compagna.** Solo (a)-(e), senza il limite di correlazione della 224 (come la 304). (b) e (d) sulla discesa settimanale; (c) anni sul composto delle settimane; (d) contro 80% F5 + 20% Bitcoin di `riferimento_g1` con `quota`; (e) 200 permutazioni delle settimane, seme 305, superare strettamente il 95° percentile. Base ufficiale F5; F5 con la tendenza solo correlazione.
16. **Netto per operazione e descrittivi.** Netto in frazione del valore d'acquisto: uscita/L - 1, meno 0,02%, meno (0,05% + scarto) x uscita/L, meno funding; media semplice per operazione. «5 giorni migliori» = giorni UTC d'acquisto con la somma dei netti più alta, conto rifatto senza i loro eseguiti (blocchi invariati). «Più di 20» = eseguiti nella stessa ora. Confronto a mercato: stessi eseguiti, comprati alla chiusura di t con costi a mercato, stessa uscita.
17. **F5 intera più la variante sopra.** Di F5 esiste solo il giornaliero: la somma e la discesa si fanno **giornaliere**; l'oraria solo per la variante. Si dichiara che l'esposizione può arrivare a 300% + 200% e il margine non è verificato.
18. **Esame.** `asticella.esame(serie, lista)` con le tre serie settimanali insieme, come la 304.

## Cancello 0 (superato da tutte)
| variante | eseguiti | ore | giorni (minimo 40) | giorni 2021 / 2022 / 2023 / 2024 (minimo 5) | eseguiti per anno | quota in ore con più di 20 | eseguiti con la coda a 0,5% (giorni) |
|---|---|---|---|---|---|---|---|
| OA-A | 13.299 | 1.759 | 801 | 132 / 184 / 267 / 218 | 2.031 / 3.439 / 4.684 / 3.145 | 73% | 11.019 (731) |
| OA-B | 4.831 | 465 | 325 | 53 / 80 / 113 / 79 | 826 / 841 / 1.812 / 1.352 | 81% | 4.367 (296) |
| OA-C | 11.384 | 1.468 | 766 | 124 / 177 / 254 / 211 | 1.693 / 2.631 / 4.319 / 2.741 | 74% | 9.716 (702) |

Coincidono con i conteggi dello scout (circa 13.400 in 800 giorni; circa 4.800 in 325).

## Distribuzione dell'esposizione (2% per posizione aperta, senza muovere i prezzi; 34.944 ore)
| variante | massimo | ore con posizioni | media su tutte le ore | nelle ore con posizioni: mediana / 90% / 99% | ore oltre 100% / oltre 150% |
|---|---|---|---|---|---|
| OA-A | 200% | 20% | 3,8% | 2% / 62% / 196% | 463 / 286 |
| OA-B | 198% | 5,9% | 1,4% | 2% / 96% / 196% | 204 / 134 |
| OA-C | 200% | 55% | 16,3% | 4% / 120% / 200% | 2.193 / 1.397 |

## Candele orarie contro minuto
* L'entrata non perde quasi niente: il minimo dell'ora è il minimo dei suoi minuti. Si perde l'ordine dentro l'ora (quanto si scende dopo l'acquisto) e il momento esatto dell'esecuzione.
* L'uscita cambia: fra H e H+1 ore dall'esecuzione invece di H ore esatte. Con H = 4 la differenza può pesare; con H = 24 poco.
* Lo scarto in uscita è semplice, I-016 lo metteva doppio: la 305 è più generosa (lo copre in parte lo scarto largo).
* Se il prezzo apre già sotto L si paga L: prudente.

## Controllo di parità (conteggio già fatto, 12 monete, 2021-2022, stesse regole con 6 e 4 scarti e 4 ore; non sono varianti)
| | eseguiti I-016 | ricostruiti | stessa moneta e ora | ore di I-016 con minimo orario <= L x 0,999 | con minimo sotto L ma entro lo 0,1% | minimo non sotto L |
|---|---|---|---|---|---|---|
| 6 scarti | 595 | 564 | 563 | 563 | 32 | 0 |
| 4 scarti | 1.709 | 1.605 | 1.576 | 1.580 | 129 | 0 |

La parità regge: in tutte le ore di I-016 il minimo orario passa sotto L; le differenze vengono dal margine dello 0,1% (più qualche caso di blocco).

**Proposta per il calcolo (dichiarata ora, descrittiva, senza verdetto):** sugli eseguiti comuni (stessa moneta e ora) confrontare il lordo orario (chiusura di t+4 / L - 1) con il lordo di I-016 al minuto (colonna `lordo`): media, mediana e distribuzione della differenza, per 2021 e 2022. Solo lordo, così non entrano le differenze di costo.

## Domande aperte
1. Ore a caso: uscita a t'+H (proposta, stesso orologio della variante) o a t'+H-1 (H ore esatte)?
2. Ore a caso: va bene non escludere le ore con eseguiti (lettura letterale)?
3. F5 più la variante sopra: va bene la discesa giornaliera, dato che di F5 non c'è l'orario?
4. Confermate il confronto di parità sul lordo scritto sopra?

## Tempo previsto
Mio, per codice, calcolo e rapporto dopo il via: 15-25 minuti (i conteggi completi girano in circa 35 secondi con un processo).
