# Verifica della prova 298 (regole c5ee243), 23 dicembre 2026

**Eseguibile: sì, dopo aver scritto nelle regole le scelte qui sotto.** Nessun rendimento dopo il segnale è stato calcolato o guardato
(dell'ora d'entrata si è guardato solo se l'apertura esiste). Registro delle varianti non scritto. Script della verifica:
`duecentonovantottesima_cancello0.py` (148 secondi; usa le scelte proposte sotto). Regole committate (c5ee243). `buchi_archivio` non
lanciato, come da richiesta. Niente commit.

## Cancello 0 (almeno 300 eventi, 150 giorni, 30 eventi per anno): passato

| | 2021 | 2022 | 2023 | 2024 | Totale | Monete diverse | Ora d'entrata media / mediana (UTC) |
|---|---|---|---|---|---|---|---|
| Segnale (con il tetto di 10): eventi | 188 | 794 | 355 | 171 | **1.508** | 160 | 11,6 / 12 |
| Segnale (con il tetto di 10): giorni | 73 | 271 | 190 | 105 | **639** | | |
| Segnale senza tetto: eventi | 188 | 837 | 357 | 171 | 1.553 | 161 | 11,7 / 12 |
| Controllo senza tetto: eventi | 2.205 | 2.601 | 3.703 | 3.619 | 12.128 | 233 | 12,1 / 12 |
| Controllo senza tetto: giorni | 196 | 343 | 364 | 361 | 1.264 | | |
| Controllo con il tetto di 10 (solo a titolo di confronto): eventi | 1.582 | 2.106 | 2.756 | 2.672 | 9.116 | 231 | 10,7 / 10 |

* Posizioni saltate per il tetto: **45** in 7 giorni (massimo 29 segnali in un giorno). Controllo, se avesse il tetto: 3.012 in 462 giorni.
* Prima ora alle 23:00 (non si entra): 46 (controllo 405). Senza apertura nell'ora d'entrata: 0 (controllo 0).
* Eventi sul Bitcoin: 1 (controllo 65).
* Moneta-giorno con venduti affollati: 13.945, di cui 13.223 con soglia e prezzo.

## Cosa va saputo prima del calcolo
1. **Il minimo di 70 monete sposta l'inizio al 18 giugno 2021.** L'universo di F5 ha 29 monete a gennaio 2021, 41 a marzo, 67 a maggio
   (ne hanno 70 solo dal 24 maggio). La soglia chiede poi 25 eccessi giornalieri su 30. Dal 4 gennaio 2021 al 29 dicembre 2024 sono
   **169 giorni senza segnale possibile** (quasi tutti nel 2021, più 26-27 febbraio e 1-2 aprile 2022). Il 2021 vale sei mesi e mezzo.
   **Scelta proposta: la regola resta com'è** (70), lo si scrive nel rapporto; il cancello 0 passa comunque. Se la sessione principale
   vuole un altro minimo, lo scrive nelle regole prima del calcolo (non ho contato nessun'altra soglia).
2. **Mancano candele a un'ora.** 17 monete dell'universo non ne hanno nessuna (`ore_sviluppo` vuoto; fra le altre FRONT, PERP, BTT,
   AEVO, BOND, ETHW). In tutto 667 moneta-giorno su 135.827 hanno il prezzo giornaliero ma non l'ora delle 00:00 (0,5%): restano fuori
   da mediana ed eventi. File mancanti: non scaricati né corretti.
3. **Contratti rilanciati.** `ore_di` per il contratto nuovo legge anche le ore del contratto di prima (il funding invece si taglia).
   Scelta: tagliare le ore prima del giorno del rilancio (`seconda.simbolo_base(s, pan["rilanci"])`); tocca 1 moneta fra quelle usate.
   Da segnalare alla sessione principale; il caricatore non va modificato per questa prova.

## Punti ambigui: una scelta proposta ciascuno (dove il punto è lo stesso, quella della 295)

### Funding
4. **Orari e finestra.** Lettore `seconda._regolamenti(simbolo, api=False)` (non `motore5.funding`), orari arrotondati al minuto,
   tagliati ai giorni del contratto. Somma dei pagamenti con orario > 00:00 di d-1 e <= 00:00 di d (quello delle 00:00 di d è dentro).
   Perché: è la lettera della regola.
5. **Contratti ogni 4 ore o ogni ora.** Si sommano tutti i pagamenti della finestra; la soglia resta -0,03% qualunque sia il loro numero.
   Perché: conta quanto hanno pagato i venduti nelle 24 ore. La somma si arrotonda a 10 decimali prima del confronto.
6. **Nessun pagamento o pochi.** Nessun pagamento nella finestra: la moneta non è né segnale né controllo. Ne basta uno. Somma fra
   -0,03% e 0: né l'uno né l'altro.
7. **Funding della posizione.** Pagamenti con orario dopo l'entrata e fino alle 00:00 di uscita compresa (quello esattamente all'ora
   d'entrata non si paga); importo = tasso per il valore della posizione a quell'ora (apertura dell'ora diviso prezzo d'entrata).

### Segnale
8. **Mediana e ore mancanti.** Entra chi ha l'apertura delle 00:00; una chiusura oraria mancante vale l'ultima vista nel giorno. La
   mediana comprende la moneta stessa. Con meno di 70 monete il giorno non ha mediana (né segnale né eccesso giornaliero).
9. **Soglia con giorni mancanti.** Eccesso giornaliero = chiusura delle 23:00 meno la mediana di **quel** giorno con l'universo di
   **quella** settimana; si calcola per la moneta anche nei giorni in cui non era fra le 100. Finestra di 30 giorni di calendario d-30..d-1,
   almeno 25 validi, deviazione standard campionaria, «supera» = strettamente maggiore; rendimento dall'apertura strettamente > 0.
10. **Prima ora.** La prima candela (0-22) in cui le due condizioni valgono insieme. Se è la 23:00 non c'è evento. Se manca l'apertura
    dell'ora dopo non c'è evento, non si cerca un'ora più tardi e non occupa un posto (oggi 0 casi).

### Portafoglio
11. **Il 10% e la crescita del conto.** Nozionale di ogni posizione = 10% del conto alle 00:00 del giorno, uguale per tutte le posizioni
    del giorno; quantità ferme fino all'uscita; il conto cresce da un giorno all'altro. Tutto si chiude a mezzanotte, quindi il limite di
    10 aperte equivale a 10 al giorno.
12. **Ordine a parità.** Ora del segnale, poi funding più negativo, poi nome della moneta.
13. **Cosa è un «evento».** Cancello 0, medie per evento, giorni a caso e portafoglio: le **posizioni prese** (1.508). Il confronto del
    motivo economico: **tutti i segnali**, senza tetto, da tutte e due le parti (1.553 contro 12.128). Perché: il tetto è una regola di
    portafoglio e il controllo non è mai scambiato; dare il tetto a una parte sola sposta l'ora media (11,7 contro 10,7 nel controllo).
    Accanto, senza verdetto, il confronto con le sole posizioni prese.
14. **Uscita.** Apertura delle 00:00; se manca (moneta tolta), ultima chiusura prima. Costi sul valore scambiato all'entrata e all'uscita.
15. **SQ-B.** Vendita di Bitcoin per lo stesso nozionale, stessa ora d'entrata e uscita, costi 0,05% + 0,01% per lato e funding (con il
    segno di chi vende), una gamba per ogni posizione, senza compensazioni. **Evento sul Bitcoin**: si esegue alla lettera (lordo e
    funding si annullano, restano i costi doppi); è 1 solo caso.

### Controlli
16. **Motivo economico.** Netto senza funding = prezzo meno commissioni e scarto, solo la gamba della moneta; **un verdetto solo, valido
    per SQ-A e SQ-B** (il segnale è lo stesso; il Bitcoin si aggiungerebbe solo a una parte). Blocchi = settimane di calendario delle
    208, estratte con rimpiazzo, le stesse per le due parti; differenza delle medie per evento; limite inferiore = 2,5° percentile,
    1.000 giri, seme 298.
17. **Pareggio per ora d'entrata del controllo.** Nessuno nel confronto che decide (la regola chiede la differenza semplice). Accanto,
    senza verdetto, la differenza con il controllo pesato sulle ore d'entrata del segnale: chi entra prima tiene più a lungo.
18. **Giorni a caso.** Candidati: stessa moneta, stesso anno di calendario, fra il 4 gennaio 2021 e il 29 dicembre 2024, moneta fra le
    100 di quella settimana, venduti affollati, soglia calcolabile, nessun segnale nelle candele da 0 a h comprese, apertura all'ora h+1;
    escluso il giorno dell'evento. Estrazione con rimpiazzo, ogni evento per conto suo (eventi dello stesso giorno sono monete diverse,
    non hanno candidati in comune come Bitcoin ed Ether nella 295), generatore unico con seme 298. Netto con il funding di quel giorno (e
    la gamba del Bitcoin per SQ-B). Passa se la media vera supera il 95° percentile.
19. **Giorni a caso senza candidati.** L'evento esce dalla media vera e da quella a caso, si conta; resta nel portafoglio e nell'esame.

### Esame, compagne e numeri da riportare
20. **Serie.** Giornata 00:00-00:00, settimane lunedì-domenica dal 4 gennaio 2021 (a zero prima del primo segnale: restano). Una chiamata
    sola di `asticella.esame` con «298 SQ-A» e «298 SQ-B»; «ogni anno positivo» e t sono quelli di `in_vigore`.
21. **Compagne.** Come nella 295: 0,8 base + 0,2 variante ogni lunedì; basi `base_F5.csv.gz` (257) e `confronto_T1s_F5.csv.gz` (289);
    base + 20% Bitcoin con `riferimento_g1`; i criteri della 224 (correlazione <= 0,5 compresa), 200 rimescolamenti, seme 224; verdetto
    per base. La conferma sul 2025-2026 non si fa: «passa la scelta, conferma da fare».
22. **«F5 ha in acquisto».** Peso > 0 nella riga della settimana di F5, costruita come nella 257 (`ventiquattresima.pesi_banda` sul
    pannello di sviluppo).
23. **Sensibilità e descrittivi.** Scarto 0,10% per lato al posto di 0,01/0,02% su tutte le gambe (commissione invariata). «Senza i 5
    eventi migliori»: tolti i 5 con il netto più alto, i saltati non rientrano. «Senza le 5 giornate migliori»: a zero i 5 giorni con il
    rendimento di conto più alto. 300% = nozionale 30% per posizione (per gamba in SQ-B), senza stop e senza liquidazione simulata.
    Discesa ora per ora sulle chiusure orarie. Settimane del Bitcoin: apertura di lunedì su apertura del lunedì dopo.

## Tempi
Cancello 0: 148 secondi misurati (quasi tutto lettura delle 259 monete). Calcolo completo: stima sotto i 10 minuti (`asticella.esame`
non misurato). Programma, esecuzione e rapporto da parte mia: circa 15-20 minuti.
