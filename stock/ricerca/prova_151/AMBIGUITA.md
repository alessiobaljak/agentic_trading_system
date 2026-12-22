# Prova 151: letture delle regole, chiuse PRIMA di qualsiasi rendimento (22 dicembre 2026)
Quando questo file è stato scritto esistevano solo: l'universo, le barre giornaliere, l'elenco dei salti d'apertura, i moduli della SEC.
Nessun rendimento dall'ingresso all'uscita era stato calcolato.

1. **Ora dei moduli.** `acceptanceDateTime` è in UTC (controllo in `VERIFICA.md`): si converte in ora di New York. La frase delle regole
   «(`acceptanceDateTime` dei file submissions, ora di New York)» si legge come «la finestra è in ora di New York».
2. **Giorni della serie**: dal 1° febbraio 2016 (primo mese con l'universo) al 31 dicembre 2024. SPY = rendimento con dividendi (Yahoo,
   `dati/SPY.csv`, «Adj Close»), stessi giorni.
3. **Universo, fascia e precedenza**: `prova_140/risultati/universo_V1_sviluppo.csv.gz`; il posto nel file dentro il mese è la classifica per
   scambi del mese prima (usata per i 10 posti, per la fascia di scarto e per «prime 100»).
4. **Salto**: apertura giornaliera / chiusura del giorno di borsa prima − 1, prezzi rettificati; la chiusura prima NON rettificata deve essere
   almeno 5 $; il titolo deve avere la barra del giorno di borsa prima (dopo una sospensione di più giorni non c'è salto). Soglia compresa
   (−4% e oltre). **Errori di dato scartati prima**: giorno di scorporo (operazioni societarie di Alpaca), oppure salto rettificato diverso di
   oltre 1 punto da quello ricostruito con prezzi veri, frazionamenti e dividendo del giorno, oppure prezzo vero mancante (8 casi su 25.390).
5. **Notizia ufficiale**: moduli `8-K` o `6-K` (non le correzioni `/A`) accettati fra le 16:00 del giorno di borsa prima e le 9:30 del giorno,
   estremi compresi; nelle mezze sedute resta 16:00.
6. **«Senza modulo» vuole una società trovata.** Società trovata = almeno un CIK candidato con un deposito qualsiasi entro 180 giorni dal
   giorno. Se non è trovata, l'evento non si sa classificare: fuori da V1, V3, V4, V5; dentro V2 e V6.
7. **Simbolo → CIK** (`lega.py`): simbolo dichiarato nei moduli 3/4/5 della SEC entro ±270 giorni (anche coi nomi precedenti del simbolo;
   solo i CIK con almeno il 20% delle segnalazioni del più frequente), più `company_tickers.json` di oggi (per i titoli aggiunti dalla 134
   solo se i moduli 3/4/5 non danno niente). Più candidati: basta il modulo di uno. Usare moduli 3/4/5 di dopo il giorno serve solo a dire
   chi è la società, non entra nel segnale.
8. **Entrata**: apertura della prima barra al minuto fra le 9:35 e le 9:40; se non ce n'è (titolo sospeso), l'ordine non si esegue e il posto
   resta vuoto. I 10 posti si decidono prima (con quello che si sa alle 9:30). Se nessuna serie al minuto del simbolo torna con l'apertura
   giornaliera vera entro il 3%, l'evento non si scambia (si conta).
9. **Uscita**: chiusura giornaliera non rettificata (asta di chiusura).
10. **Costo d'entrata**: la prova 30 non ha una finestra alle 9:35; si usa la finestra delle **10:00** (la sua regola: «le prove che entrano
    all'apertura usano i valori delle 10:00»), `mezzo_scarto` per fascia e anno, **raddoppiato**. Alle 9:35 lo scarto vero può essere più largo:
    lo si misura a parte come informazione (`VERIFICA.md`), senza cambiare il costo, e si scrive il costo che annulla V1.
11. **Costo d'uscita**: `prova_013`, C_posizioni all'asta di chiusura, «tutti» (0,13 punti base sulle prime 100, 0,33 sulle altre).
12. **Tassa SEC** 0,00206% sulle vendite (come la 13 e la 30). **Corti**: prestito 3% l'anno per un giorno (su 360), solo se l'apertura vera è
    almeno 10 $; quelli sotto 10 $ si tolgono prima di contare i 10 posti.
13. **Conto**: rendimento del giorno = SPY + somma di 10% × (lato × rendimento del titolo − costi). Il 10% è del conto alla chiusura prima.
    Niente interessi sulla leva in giornata, niente costi sullo SPY tenuto. All'esame va il conto, con `contanti=`.
14. **V4**: i lunghi di V1 più i corti dei salti ≥ +4% senza modulo, un solo tetto di 10 per classifica. **V6**: V2 ristretta ai 16 titoli
    (quando sono nell'universo del mese; GOOGL, non GOOG). **V5**: salto ≤ −8% senza modulo.
15. **Costo che annulla V1**: si scrive il costo per operazione (entrata più uscita) che porta a zero il guadagno medio sopra lo SPY.
16. **Misure per evento** (accanto): su tutti gli eventi della variante, senza il tetto dei 10; «coperto» = rendimento del titolo meno quello
    dello SPY dalle 9:35 alla chiusura. «SPY in apertura sotto −2%»: apertura dello SPY / chiusura prima − 1 ≤ −2%.
17. **Controllo a caso** (solo V1): per ogni operazione di V1 si estrae un altro giorno dello stesso mese in cui lo stesso titolo è
    nell'universo (qualunque salto), stessa entrata alle 9:35 e uscita in chiusura, costi della stessa regola; 500 estrazioni, seme 151. Il
    conto di ogni estrazione mette l'operazione nel giorno estratto.
18. **Controllo Yahoo**: 50 eventi a caso (seme 151) fra quelli che Yahoo ha; i simboli che Yahoo non ha più si saltano e si contano.
    Salto Yahoo = (apertura + dividendo del giorno) / chiusura prima − 1. **Controllo dei risultati trimestrali**: 50 eventi a caso fra gli
    eventi che sono anche in `prova_100/risultati/eventi_scelti.csv.gz` (stesso simbolo e giorno).
19. **Barre al minuto**: servono solo 9:30-10:05 (entrate) perché l'uscita è la chiusura giornaliera; non si scarica il resto della seduta.
20. **Nota aggiunta dopo lo scarico delle barre al minuto, ancora prima di ogni rendimento.** 1.126 eventi non hanno una barra fra le 9:35 e le 9:40
    (962 perché neanche lo SPY ha scambi: blocchi di tutto il mercato di marzo 2020). Resta la scelta del punto 8 (ordine non eseguito). Accanto,
    senza giudicare, si calcola anche «eseguito alla prima barra fra le 9:35 e le 10:05» (cioè alla riapertura).
