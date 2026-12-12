# Prova 13: verifica delle regole (scritta PRIMA del calcolo, 12 dicembre 2026)

Le regole (`REGOLE.md`) sono nel repo. Non ho potuto leggere `git log` (bloccato dall'area «stock» ripartita da zero): la verifica è fatta sul file
così com'è. Dove la scelta può pesare ho preso la più prudente. Nessun numero della parte A o B è stato guardato prima di scrivere questo file.

1. **Barre «raw» e caricatore**: `barre_alpaca` scarica un titolo per volta e `_barre_molti` ha l'aggiustamento «all» fisso. Per non fare
   centinaia di migliaia di richieste scrivo in `prova.py` un piccolo scaricatore a gruppi di titoli (stessa interfaccia di Alpaca, `adjustment="raw"`,
   feed sip, stessa gestione del 429 e dei simboli rifiutati), con taglio al 31/12/2024 e file in `stock/ricerca/dati/`. Non modifico `dati_comuni.py`.
2. **Giorni campionati**: indici 0, 10, 20 ... dei giorni di borsa di SPY 2016-2024 (le date di `barre_alpaca("SPY","1Day",...)` come in prova 6: 2264
   giorni, circa 227 campionati). Dentro il giorno d: i titoli dell'universo del mese di d (`universo_mensile(500)`) che sono anche «eleggibili» come in
   prova 6 (chiusura aggiustata ≥ 5 $, almeno 60 giorni di storia): servono per avere lo stesso gruppo e le stesse posizioni della parte B.
3. **Prezzo medio di una barra**: il prezzo medio ponderato che Alpaca dà con la barra (`vw`); se manca, la chiusura della barra. Media della finestra =
   somma(prezzo medio × volume) / somma(volume), solo barre con volume > 0. «Barre con scambi» = barre presenti con volume > 0.
4. **Mezze giornate** (chiusura alle 13:00) e giorni senza barre alle 15:55-16:05: il caso manca e cade (quota tenuta più bassa, scritto).
5. **Controllo A contro minuto**: A_c (Close giornaliero raw) contro Close della barra delle 16:00, A_o (Open giornaliero raw) contro Open della barra delle
   09:30, tolleranza 0,01%, quota su tutti i casi con entrambi i valori. Se sotto il 90% (per auction, su tutto il campione), «cambio il riferimento»:
   leggo come «A diventa il valore della barra al minuto» (Close delle 16:00; Open delle 09:30) per tutti i casi di quell'asta; la quota si scrive in
   ogni caso. Il metodo (finestre, statistiche) non cambia.
6. **Gruppo (prime 100 / altre 400)**: mediana a 60 giorni di chiusura × volume come in prova 6 (`prepara`), fra gli eleggibili del giorno del segnale.
   Per l'asta di chiusura del giorno d il gruppo è quello del segnale di d; per l'asta d'apertura del giorno d è quello del segnale di d−1 (così a una
   notte sola corrisponde un solo gruppo, come nella parte B).
7. **Soglia del 50%**: la quota tenuta si calcola per gruppo × asta su tutto il campione richiedendo entrambe le finestre; se sotto il 50% lì si ricalcola
   con una sola finestra («prima» per la chiusura, «dopo» per l'apertura, richiedendo ≥2 barre in quella) e R = quel solo prezzo. Il gruppo e l'asta
   cambiano modo, non i casi altrove.
8. **Segno**: scarto = ln(A/R); costo di un caso = lato × scarto (lato +1 compra, −1 vende). Chiusura: lunghi +1, corti −1; apertura: lunghi −1 (vendono),
   corti +1 (riacquistano).
9. **Posizioni (C_posizioni)**: ricostruite con la regola della parte B, W = 252, 50 lunghi e 50 corti, ogni giorno di segnale con almeno 100 titoli.
   Per la chiusura del giorno campionato d si usa il segnale di d; per l'apertura di d il segnale di d−1 (se d−1 è il giorno prima nella serie di SPY).
   Prima del 2017 (segnale W = 252 non ancora disponibile) non ci sono posizioni: C_posizioni parte da lì (il 2016-18 conta quindi solo 2017-18).
10. **«Mediana sui titoli della media sui giorni»**: per ogni titolo la media dei suoi casi nel gruppo; poi la mediana fra i titoli. Nessun minimo di casi per
    titolo (la regola non lo dice): scrivo numero di titoli e di casi, e accanto la media semplice di tutti i casi (non per il verdetto).
11. **C_assoluto**: sui casi tenuti di tutti gli eleggibili (non solo posizioni; la regola lo dice solo per C_posizioni). Accanto, non per il verdetto, lo
    stesso valore sui soli casi con posizione.
12. **C_solo_tasse**: SEC 0,00206% sulle vendite + prestito (3%/365 per giorno di calendario sul peso corto 0,5), scarto zero: è la prova 6 con costo di
    scambio zero. Scritto come limite alto.
13. **Intervallo**: bootstrap a blocchi (mese di calendario come blocco, i mesi si ripescano con rimessa), 1000 ripetizioni, seme 13, percentili 2,5 e 97,5,
    sulla stessa statistica (mediana dei titoli delle medie sui giorni) ricalcolata sui casi dei mesi estratti.
14. **Applicazione nella parte B**: costo di ogni lato = valore (gruppo, asta) uguale per tutti i giorni 2016-2024; la notte paga il valore della chiusura
    (entrata) e quello dell'apertura (uscita) per ognuno dei 100 titoli, peso 0,01 per titolo come in prova 6; tassa SEC e prestito come in prova 6.
    Il costo di scambio è un numero frazionario (ln ≈ percentuale).
15. **Variante 3** = prova 6 variante 3 (metà costi 0,01% e 0,025% per ogni lato, chiusura e apertura uguali): deve riprodurre Sharpe −0,32 (differenza
    ≤ 0,02). Lo controllo anche chiamando direttamente `prova_006.prova.serie_variante`.
16. **Esame**: `prova_001/esame.py` come in prova 6; beta contro SPY giorno e notte entrambi in ±0,3 (scelta 10 di prova 6). Senza costi = lordo di prova 6.
17. **Periodo chiuso**: nulla dal 2025. `taglia` e `controlla_serie` su ogni serie. Il costo del periodo chiuso non si misura qui.
18. **Note sul limite**: la parte A usa gli stessi giorni del test: costo e risultato non indipendenti (scritto nei risultati).

Aggiunte scritte prima di guardare qualsiasi numero della parte A (stesso giorno, prima del calcolo):
19. **Quota tenuta**: denominatore = tutte le coppie (titolo eleggibile del gruppo, giorno campionato); un titolo senza barra giornaliera quel giorno o senza
    barre al minuto vale «non tenuto». Più prudente di contare solo i casi con la barra, perché abbassa la quota e porta prima al riferimento unico.
20. **Titoli senza dati**: titolo eleggibile senza barra giornaliera raw quel giorno: caso perso. Barre giornaliere con Open o Close ≤ 0: caso perso.
21. **Gruppi**: la mediana fra i titoli usa i casi del titolo nel gruppo e nell'asta indicati (un titolo può stare in due gruppi in giorni diversi: ogni
    gruppo lo conta con i suoi casi).
22. **C_solo_tasse** si scrive come numero (costo medio giornaliero di tassa e prestito, e Sharpe lordo meno tasse) a titolo di limite alto: non è una
    delle tre varianti, non si registra come variante e non si esamina.

Esito: nessuna scelta sopra, da sola, cambia in modo evidente l'esito (la 5 e la 11 potrebbero spostare un costo: se C_assoluto sui soli casi con posizione
fosse molto più alto, lo scrivo nelle anomalie). Nessuna fermata prima del calcolo.
