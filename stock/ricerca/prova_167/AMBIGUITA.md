# Prova 167: ambiguità e letture scelte (scritte PRIMA di ogni calcolo, 24 dicembre 2026)

Il controllo del salvataggio delle regole con la storia di git è bloccato per quest'area: le regole sono prese dal file così com'è.

1. **Universo e gruppo «501-1500»**: universo = `dati_comuni.universo_mensile(1500)` del mese (stessi filtri della 13, anche il «5 $» sul prezzo
   aggiustato di M−1). Un titolo è «501-1500» nel mese M se è nei 1.500 e non nei 500 (`universo_mensile(500)`) di M. Gli altri tengono i gruppi
   della 13: «top100» (prime 100 per mediana a 60 giorni del valore scambiato fra gli idonei dei 500) e «altre».
2. **Barre giornaliere dei 1.500**: stessa richiesta di `giornalieri_universo` (stessa funzione `_barre_molti`, stesso periodo), scaricata a pezzi
   in `dati/p167/` per poter riprendere. La V6 e la 13 usano il file dei 500 già salvato, identico a quello della 13.
3. **Parte A, quali posizioni**: C_posizioni del gruppo 501-1500 si misura due volte: (a) sulle posizioni della V4 (100+100 solo nel gruppo) e
   (b) sulle posizioni della V2 che cadono nel gruppo. Per ogni asta si usa il PIÙ ALTO dei due (negativo = 0). Stessa regola della 13 per le due
   finestre (se meno di metà dei casi le ha entrambe, resta quella «buona»: dopo per l'apertura, prima per la chiusura). C_assoluto su tutti gli idonei del gruppo.
4. **Scarto fra domanda e offerta**: le quote di tutti i casi sono troppe; si prende un campione a caso (seme 167) di 1.500 casi titolo-giorno fra le
   posizioni del gruppo 501-1500 e 750 fra quelle dei gruppi della 13: ultime 100 quote prima delle 16:00 (15:59:00-16:00:00) e prime 100 dalle 09:31:00;
   per caso la mediana di (offerta−domanda)/2/medio, poi media e mediana dei casi. Solo a confronto: non entra nelle nette.
5. **Seconda e terza lettura**: +0,02% e +0,05% per lato IN PIÙ rispetto a C_posizioni, su ogni acquisto e vendita, SPY compreso. «Scarto che azzera»
   = costo in più per lato (oltre C_posizioni) che porta a zero la media giornaliera oltre gli interessi; accanto il totale per lato (dal lordo meno tassa e prestito).
6. **V5 e V6**: rendimento = 0,5 × media notte dei 50 al rialzo − 0,5 × notte dello SPY (barre aggiustate, apertura/chiusura prima). Costo SPY 0,01% per
   lato. Tassa sulle vendite come la 13. **Prestito 3% anche sullo SPY** (lettura più prudente); accanto il numero senza.
7. **Conto e interessi**: la serie lunghi-corti è «oltre gli interessi»; il conto rende interessi + serie. L'esame si chiama con serie+contanti e
   `contanti=`, `n_versioni=6` e gli Sharpe oltre i contanti delle 6 versioni (la 13 è solo riferimento). Giorni, settimane, mesi in guadagno sul conto
   (con interessi) e, accanto, senza interessi.
8. **Giorni comuni**: tutte le versioni, la 13 e lo SPY sugli stessi giorni (dal primo giorno in cui esistono tutte, al 31/12/2024). Il 2016 è parziale.
9. **Idonei minimi**: almeno 2 × N titoli (come 100 per 50+50); per V5 e V6 almeno 100.
10. **Parte C**: capitale fisso alla cifra scritta ogni giorno (senza reinvestire); parte per nome = peso × capitale; azioni = parte / chiusura NON
    aggiustata di t, per difetto (in pratica l'ordine si scrive prima con un prezzo di poco diverso: non simulato). Il rendimento della notte resta quello
    aggiustato. V5: SPY al ribasso per la somma davvero comprata al rialzo, anche lui in azioni intere. Tassa e prestito sulle somme davvero impegnate.
    Si riportano i posti saltati e il capitale davvero investito. Costi C_posizioni (e le altre due letture).
11. **Notti oltre ±40%**: si elencano quelle delle posizioni di V1-V6 e della 13, si confrontano con prezzi non aggiustati ed elenco delle operazioni
    societarie di Alpaca, e si riporta ogni versione anche con quelle notti messe a zero. Nessuna notte si toglie dal risultato principale.
12. **Controllo, non versione**: il «5 $» sul prezzo aggiustato usa frazionamenti futuri (trappola 4); si riporta accanto V2 con il 5 $ sul prezzo non
    aggiustato di t. Non entra nell'esame.

## Aggiunta delle 06:10 (`stock/ricerca/prova_162/AGGIUNTA_ASTE.md`), letture scritte sempre PRIMA di ogni risultato
13. **Lettura che decide**: notte = (asta d'apertura di t+1 × f(t+1)) / (asta di chiusura di t × f(t)) − 1, con f = chiusura aggiustata / non aggiustata
    della barra giornaliera dello stesso giorno (barre dei 1.500 scaricate oggi, tutte e due); nessun C_posizioni. Segnale, idoneità e gruppi restano
    sulle barre, come scritto nelle regole. Gamba senza prezzo d'asta: si usa la barra e si conta. SPY (V5, V6) anche lui d'asta, con il suo 0,01% per
    lato tenuto. «+0,02%» e «+0,05%» per lato sopra costo zero. Parte C con le quote calcolate sulla chiusura d'asta non aggiustata.
14. **Confronto con le barre (come la 13 di prima)**: C_posizioni della 13 per «top100» e «altre»; per «501-1500» non viene più misurato (parte A
    sostituita, barre al minuto non scaricate: le poche già prese non si usano), quindi si usano i valori di «altre».
15. **Parte A (sostituita)**: «costo misurato» = quanto la barra è migliore dell'asta sulle posizioni, per lato: lato × ln(asta/barra) in entrata e
    −lato × ln(asta/barra) in uscita, per gruppo e per asta, tutti i giorni (V2 e V4 per 501-1500; la 13 per top100 e altre). Non entra nelle nette d'asta.
    Il punto 3 non si usa più. Scarto domanda-offerta: campione ridotto a 600 casi del gruppo 501-1500 e 300 degli altri (limite di richieste diviso fra quattro lavori).
