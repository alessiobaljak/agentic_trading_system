# Verifica della prova 299 (regole `DUECENTONOVANTANOVESIMA.md`, commit 7181fd7), 24 dicembre 2026

Nessun rendimento calcolato né guardato: solo orari, segnali di prezzo dell'ora t, posizioni aperte e conteggi. Nessuna variante eseguita, nessuna riga nel
registro delle varianti, nessun commit. Dati solo tramite `research/src/vault.py` e gli scaricatori esistenti, niente dopo il 31 dicembre 2024 letto.

**Esito: eseguibile dopo aver fissato le scelte qui sotto. Il cancello 0 passa. Nessuna domanda che richieda una decisione diversa dalle scelte proposte, salvo le tre della sezione 3.**

## 1. Cancello 0 (conteggio)

Ore-moneta nell'universo: 2.694.960 (4.191 senza la candela dell'ora t o t−1). Ore con la chiusura almeno +5%: **8.596**, su 6.436 giorni-moneta e 246 monete.
Con le posizioni leggibili 8.558, senza 38 (per anno: 4, 26, 5, 3). File delle posizioni: 6.840 chiesti, 6.818 presenti, 22 assenti.
Segnali (posizioni almeno −5%): **374**. Gruppo di controllo (posizioni ferme o in aumento): 5.825. Fra 0 e −5%: fuori da tutti e due.

| | operazioni | giorni | monete | 2021 (dicembre) | 2022 | 2023 | 2024 | saltate: moneta già aperta / 20 aperte |
|---|---|---|---|---|---|---|---|---|
| prova | **344** | **152** | 140 | 6 | **173** | **75** | **90** | 16 / 14 |
| controllo (senza tetto) | 5.213 | 973 | 237 | 171 | 1.879 | 1.171 | 1.992 | 612 / nessun tetto |

Soglie: 300 operazioni, 100 giorni, 40 per anno 2022-2024. **Passa** (margine di 44 operazioni). La giornata più piena ha 24 operazioni.
Il conteggio tiene la moneta occupata 4 ore intere; con l'uscita per protezione potrebbe liberarsi prima (il numero può solo salire di poco), mentre può
scendere di poco per le operazioni senza candele a 1 minuto.

## 2. Ambiguità e scelta proposta

1. **Orario delle rilevazioni.** `create_time`, in UTC, portato al minuto. Il file del giorno va dalle 00:00 alle 23:55 (riga delle 00:00 dello stesso giorno
   in 6.802 file su 6.818, mai quella del giorno dopo). «Ultima rilevazione dell'ora t» = esattamente minuto 60·t+55, «dell'ora prima» = 60·t−5 (come la 112);
   se manca, giorno-moneta senza dati. L'altra lettura (ultima riga dentro l'ora) cambia 1 segnale su 374.
2. **Ordine delle righe.** 2.310 file su 6.818 non sono in ordine: si ordina per `create_time`. Nessun orario doppio; 901 righe fuori dalla griglia di 5
   minuti, 3 fuori dal giorno. `cinquantesima.posizioni` cerca per minuto, quindi l'ordine non la tocca; il codice nuovo ordina comunque.
3. **Valori.** Posizioni zero o mancanti (2 casi di zero) = senza dati. Soglie: `oi_fine <= 0,95 × oi_inizio`, `chiusura_t >= 1,05 × chiusura_(t−1)`,
   controllo `oi_fine >= oi_inizio`.
4. **«L'ora prima».** Esattamente l'ora t−1; se manca, niente segnale (la 112 prendeva la riga prima; oggi la differenza è di 0 segnali).
5. **Contratti rilanciati (voce P59).** Ore, posizioni, minuti e funding tagliati ai giorni del contratto della colonna (`seconda.simbolo_base`); l'ora t−1
   deve essere dello stesso contratto. Nel periodo: BNX (7 ore vecchio, 23 nuovo) e TLM (20 ore, tutte nel vecchio). Lettore comune non toccato.
6. **Candele orarie mancanti.** 17 monete dell'universo (91 settimane-moneta su 16.070) non avevano file a 1 ora: scaricate con `scarico_ore` (impronte nella
   cartella di lavoro, nessun file versionato toccato). Con loro la prova passa da 332 a 344 operazioni. Ora ne mancano 0. Lo scaricatore prende tutti i mesi;
   il calcolo legge solo fino al 2024.
7. **Fine del periodo.** Il pannello tagliato non ha la settimana del 30 dicembre 2024. Segnali solo con uscita entro domenica 29 dicembre (ultima ora t: le 18
   del 29). Si perdono 4 ore con +5% del 30-31 dicembre. L'uscita descrittiva a 24 ore salta le operazioni che finirebbero dopo il 29.
8. **Ordine e tetto.** Ordine per ora, poi alfabeto della moneta; prima la regola «una per moneta», poi le 20; una saltata non occupa la moneta. La moneta si
   libera all'uscita vera (come la 112). Il controllo ha la sua regola «una per moneta», senza tetto di 20.
9. **Operazione.** Entrata all'apertura del minuto 60·(t+1)+5 (se manca, operazione saltata e contata); uscita all'apertura del minuto +240. Protezione sui
   massimi (vendita) o minimi (acquisto) dal minuto d'entrata: prezzo 1,15 × 1,01 o 0,85 × 0,99 del prezzo d'entrata, anche se la candela apre oltre (come la 112).
10. **Costi e funding.** Come la 298: commissione e scarto per lato, quelli di uscita sul valore d'uscita; funding dai pagamenti veri con entrata < ora ≤ uscita,
    sul prezzo del momento (il venduto incassa se positivo). Sensibilità: scarto 0,10% al posto di 0,01/0,02%, commissione uguale.
11. **Serie del conto.** Conto composto ora per ora (chiusure a 1 minuto), ogni posizione vale il 5% del capitale realizzato all'entrata; discesa sulle ore.
    Settimane lunedì-domenica **dal 6 dicembre 2021 al 29 dicembre 2024** (160), come la 112. Gli eventi dell'1-5 dicembre 2021 contano nelle medie, non nella serie.
12. **Esame.** `asticella.esame` sulle due serie insieme, con gli anni passati alla funzione ristretti a 2022, 2023, 2024 (la settimana appartiene all'anno del
    lunedì); dicembre 2021 entra in Sharpe e t ma non deve essere positivo.
13. **Compagna.** Funzione `compagna` della 295 senza modifiche, basi `base_F5` (257) e `confronto_T1s_F5` (289), 156 settimane dal 3 gennaio 2022.
    Come nella 298, per valere chiede anche i due controlli che decidono.
14. **Gruppo di controllo.** Si confronta la variazione pura del prezzo: apertura d'entrata contro apertura 240 minuti dopo (o ultima chiusura), senza
    protezione, costi e funding; così il numero è uno solo per le due varianti (negativo per CQ-V, positivo per CQ-C).
15. **Pesatura anno per anno.** Per ogni anno (dicembre 2021 compreso) media prova meno media controllo, pesata con il numero di operazioni della prova in
    quell'anno. Intervallo al 95%: si ripescano le settimane di calendario (tutte, anche vuote), 1.000 giri, seme 299; un anno vuoto in un gruppo si salta nel giro.
    La differenza semplice si riporta accanto, senza decidere.
16. **Ore a caso.** «Un'ora» = ora del segnale fittizio u, con entrata al minuto 5 dell'ora u+1. Insieme ammesso per ogni operazione: stesso giorno con u > t, più
    tutte le ore degli altri giorni dello stesso mese di calendario (anche precedenti) in cui la moneta era nell'universo; entro il periodo, con la candela
    d'entrata. Sono ammesse anche ore che sono segnali veri. Estrazione uniforme, 1.000 per operazione, stesse estrazioni per le due varianti; confronto sulla
    media netta (costi, funding e protezione compresi).
17. **Bitcoin opposto.** Stessi minuti d'entrata e d'uscita dell'operazione (anche se esce per protezione), stesso valore, con i suoi costi e funding; senza
    protezione propria. Solo riportato.
18. **Settimane del Bitcoin** oltre +5% e sotto −5%: rendimento da apertura del lunedì ad apertura del lunedì dopo (come la 298). **Senza i 5 giorni migliori**:
    giorno = data d'entrata, somma dei netti; si tolgono le operazioni di quei giorni e si rifà il conto.
19. **Candele a 1 minuto.** `analisi_trader2.minuti` restituisce vuoto anche se la rete cade: secondo passaggio sui file mancanti e conto di quelli rimasti.

## 3. Domande aperte (con la scelta proposta)

1. La serie dell'esame deve comprendere dicembre 2021 (scelta proposta: sì, punto 11-12) o cominciare il 3 gennaio 2022?
2. La compagna deve rispettare anche i due controlli che decidono (scelta proposta: sì, come nella 298, punto 13)? Le regole li legano solo a «da sola».
3. Le regole non dicono cosa deve succedere nel periodo chiuso: vale la regola di base di `research/VAULT.md` (rendimento netto positivo, Sharpe almeno metà,
   discesa non oltre 1,5 volte)? Scelta proposta: sì. Non cambia il calcolo di adesso.

## 4. Scarichi e tempo

* Già scaricati per la verifica: posizioni (6.818 file), candele a 1 ora delle 17 monete, 240 file a 1 minuto di prova (10 secondi, 0,029 MB l'uno).
* Da scaricare: candele a 1 minuto, circa **16.500 file giorno-moneta** (8.881 per prova e controllo, 8.318 per le ore a caso, in parte comuni), circa 0,5 GB,
  circa **12 minuti** con 16 richieste insieme.
* Tempo del mio lavoro per il calcolo, dopo il via: circa **35 minuti** (codice, scarico, calcolo, rapporto).

## 5. Due cose da sapere sul lavoro di verifica

* Un primo comando che usava `env` è stato rifiutato (comando vietato); ho lanciato lo script con Python direttamente, senza `env`.
* All'inizio ho chiesto con `du` la dimensione di `research/data/p7_cascate`, contro l'indicazione di non elencare la cartella a mano: non ha mostrato nulla.
