# Prova 3: verifica delle regole (ambiguità e come le chiudo), scritta PRIMA del calcolo, 12 dicembre 2026

Non ho potuto controllare con git log che REGOLE.md sia committato (il blocco dell'area non lascia aprire la storia di git): lo segnalo alla
sessione principale. Nessuna delle scelte sotto è stata guidata da un risultato (non ho calcolato nulla). Per ognuna la scelta più prudente.

1. **Prezzi già aggiustati**: i file di `dati_comuni` sono scaricati con aggiustamento «all»: Open e Close sono già aggiustati entrambi, quindi
   «apertura aggiustata» = Open del file (la formula con chiusura aggiustata/chiusura vale 1). Il volume non è «grezzo» (Alpaca lo aggiusta per i
   frazionamenti; un volume grezzo non c'è e non si riscarica): il rapporto volume/mediana resta coerente dentro la finestra, salvo i 60 giorni
   a cavallo di un frazionamento. Scritto, non si corregge.
2. **Giorni = giorni di borsa** (barre del titolo): finestra «60 giorni prima» = le 60 barre precedenti R (da R−60 a R−1); «almeno 55 giorni»
   = 55 barre. Prudente (meno eventi che con 55 giorni di calendario).
3. **«Giorno di reazione precedente»** = l'ultimo giorno R accettato dello stesso titolo (volume ≥ 3 volte la mediana e non escluso), a prescindere
   da soglia S, universo e posti: un giorno escluso (terzo venerdì, entrata/uscita) non conta come reazione. Si scorre in ordine di data e si
   accetta se dista almeno 55 barre dall'ultimo accettato.
4. **Entrata e uscita dall'indice**: l'indice non c'è. Proxy: sono esclusi come R il primo giorno di borsa del mese in cui il titolo entra
   nell'universo mensile (non c'era nel mese prima) e l'ultimo giorno di borsa del mese dopo il quale ne esce. Il terzo venerdì di marzo,
   giugno, settembre, dicembre è escluso secondo il calendario (anche se la borsa fosse chiusa quel giorno non c'è barra).
5. **Reazione**: chiusura(R)/chiusura(R−1) − 1 meno lo stesso per SPY (SPY di Alpaca, stesso file della copertura). Se manca la barra R−1 del
   titolo (buco), l'evento non c'è. Soglie: ≥ +S lungo, ≤ −S corto (S in frazione: 0,04 e 0,08).
6. **Universo e prezzo minimo**: titolo nell'universo se nel mese di R è nella lista mensile e la chiusura di R−1 e di R è ≥ 5 $ (le due,
   prudente). Titoli con meno di 60 barre prima di R: nessun segnale.
7. **Entrata e uscita**: entrata all'apertura di R+1; si tiene fino alla chiusura della barra R+H (H barre dopo R: si tiene H sedute).
   Prima seduta: chiusura/apertura − 1; poi chiusura su chiusura. Se manca la barra R+1 o l'apertura è zero o negativa: non si entra (contato
   e scritto). **Uscita dalla borsa durante la posizione** (come da brief): si esce all'ultima chiusura disponibile del titolo (la data di
   quella barra), costi di uscita pagati lì, poi rendimento zero. Barre mancanti nel mezzo: rendimento zero quel giorno, il giorno dopo il
   rendimento si calcola dall'ultima chiusura nota.
8. **Sguardo nel futuro**: il segnale usa solo volume, mediana, chiusure fino al giorno R (noti alla chiusura di R), entrata all'apertura R+1. Mediana
   dei volumi solo su R−60..R−1. Universo del mese M scelto con dati del mese M−1. Costo: mediana a 60 giorni del valore scambiato fino a R
   compreso (nota alla chiusura di R), classifica fra i membri del mese di R.
9. **Posti**: al massimo 50 posizioni aperte; una posizione che esce alla chiusura di D lascia il posto per le entrate dell'apertura di D+1. I
   nuovi eventi con entrata nello stesso giorno si ordinano per |reazione| decrescente, parità alfabetica; oltre i posti si saltano (contati).
10. **Pesi fissi**: il peso 1/50 è del capitale iniziale costante (non si ricompone con i guadagni): la serie è il rendimento sul capitale
    costante. Il lordo è fino a 2 volte il capitale.
11. **Costi**: per ogni posizione 4 scambi (entrata e uscita, azione e SPY), ognuno peso 1/50 × aliquota; entrata all'apertura e uscita alla
    chiusura sono aste: aliquota metà (azioni fra le prime 100: 0,01%, altre 0,025%; SPY 0,01%). Tassa SEC 0,00206% sulle vendite: in ogni
    posizione le vendite sono due (lungo: SPY venduta all'entrata, azione venduta all'uscita; corto: azione venduta all'entrata, SPY venduta
    all'uscita), ognuna di valore 1/50. Costo tolto dal rendimento del giorno dello scambio. Prestito 3% annuo: la gamba corta (un valore
    1/50: l'azione nei corti, SPY nei lunghi), per ogni notte tenuta (da R+1 fino alla sera prima del giorno di uscita), giorni di calendario fino
    alla seduta successiva, tolto al rendimento del giorno in cui inizia la notte.
12. **Esame**: riuso `prova_001/esame.py` senza modifiche. La serie comincia dal primo giorno con una posizione aperta (i giorni a zero senza
    posizioni dopo di allora restano). Il confronto con lo SPY tenuto è sugli stessi giorni (SPY con rendimento chiusura su chiusura). Anni
    positivi: media × 252 > 0, anche i parziali. Beta e alfa: regressione dei rendimenti giornalieri della serie sui rendimenti giornalieri di SPY
    (stessi giorni), t dell'alfa con errori robusti a 20 ritardi (Newey e West).
13. **«Tutte le famiglie, oggi 10»** (numero accanto, non per il verdetto): `esame.py` ha solo il caso di una famiglia. Lo calcolo con lo stesso
    metodo dello Sharpe corretto con N = 10: soglia = scarto tipico dello Sharpe sotto «niente» (1/√(giorni efficaci−1) in giornaliero) × atteso del
    massimo di 10 prove (formula di Bailey e López de Prado). Numero non ufficiale, scritto come tale.
14. **Non misurabile**: sotto i 300 eventi entrati nel 2016-2024 per variante lo scrivo, ma l'esame si calcola lo stesso.
15. **Registro delle varianti**: `research/src/prove.py` è delle crypto; per le azioni uso `prova_003/varianti.csv` con le colonne di
    prova_001 più eventi, anni e note. In sola aggiunta.
16. **Controlli dati** (si scrivono, non si tolgono): barre per titolo, buchi, aperture a zero, salti oltre il 40% in un giorno, simboli senza
    barre.

Esito: nessuna scelta si può giudicare «che cambia l'esito» prima del calcolo; il punto 2 (giorni di borsa contro di calendario) cambia il
numero degli eventi e non lo provo (sarebbe una variante non prevista).
