# Verifica della prova 304 (CM), prima di ogni calcolo — 26 dicembre 2026

Regole: `TRECENTOQUATTRESIMA.md`, commit 9cfea40. **Nessun rendimento calcolato né guardato**: solo segnali, presenza delle candele e conteggi. Dati solo con `research/src/vault.py` (fino al 31 dicembre 2024).

## Esito
Eseguibile con le scelte qui sotto da confermare. **Cancello 0: A e B passano, C non passa** (31 giorni con un acquisto, ne servono 40).

## Cancello 0

| | eventi | giorni diversi con un acquisto | 2021 | 2022 | 2023 | 2024 | esito |
|---|---|---|---|---|---|---|---|
| CM-A | 77 | 75 | 21 | 2 | 25 | 27 | passa |
| CM-B | 77 | 75 | 21 | 2 | 25 | 27 | passa |
| CM-C | 31 | 31 | 10 | 0 | 12 | 9 | **non passa: inconcludente** |

(Nelle colonne degli anni: giorni. Eventi per anno di A e B: 22, 2, 26, 27.)

* Lo scout ha contato 78 eventi in 76 giorni (23 nel 2021): il suo evento in più è quello del **2 gennaio 2021 alle 20:00**, prima dell'inizio del periodo (4 gennaio). Da quella data si hanno 77.
* CM-C: in 46 eventi su 77 nessuna moneta ha `z4 <= -5`. Negli altri 31: monete per evento da 1 a 87, mediana 7; in 17 eventi meno di 10 (parte del conto in contanti); il Bitcoin è fra le scelte in 7.
* CM-B: sempre 20 monete su 20 con le candele; nessun evento saltato.
* Candele mancanti all'entrata o all'uscita: 0 in tutte le varianti. Monete-evento senza alcun pagamento di funding nelle 12 ore: 0 su 2.063.
* I due eventi del 2022: 21 aprile 20:00 e 13 settembre 12:00. Giorni con il rialzo acceso: 2021: 248, 2022: 26, 2023: 276, 2024: 276.
* Senza il filtro del rialzo (serie descrittiva): 139 eventi.

## Dati e formula (chiusi, nessuna scelta)
* **z4**: stessa funzione della prova 4 (`quarta.z4`). `sigma(t-4)` è lo scarto tipo (n-1) dei rendimenti orari delle 720 ore **che finiscono a t-4** (almeno 500); il numeratore usa la chiusura di t. Nessuna informazione dopo t: su 40 ore a caso la serie troncata a t dà lo stesso valore (scarto 0). La frase delle regole «sigma = ... fino a t compresa» definisce sigma(t), poi si usa sigma(t-4).
* **Buchi**: candele orarie del Bitcoin senza nessun buco dal 1° gennaio 2020 al 31 dicembre 2024; chiusure giornaliere complete. La griglia intera si costruisce comunque (serve alle altre monete).
* **Base F5 e F5 con la tendenza**: 1.456 giorni ciascuna, dal 4 gennaio 2021 al 29 dicembre 2024, senza salti. Stesse 208 settimane delle varianti.

## Ambiguità e scelte proposte

1. **La regola delle 12 ore.** «Quelli delle 12 ore dopo si saltano» può voler dire: nuovo segnale accettato da t+12 (codice della prova 4) oppure da t+13. Scelta: da t+12, come la prova 4. Non c'è sovrapposizione (uscita alle t+13:00, la nuova entrata è al più presto nello stesso istante; vende e ricompra pagando i costi: 1 caso a distanza esatta 12). Numero di eventi uguale nelle due letture (77).
2. **Ordine fra filtro e pausa.** Scelta: «segnale» = crollo **e** rialzo, poi la pausa (un crollo con rialzo spento non blocca). L'altra lettura dà lo stesso conteggio (77).
3. **Mezzanotte.** «Il giorno di t» è quello in cui la candela t si apre; il rialzo si legge sulla chiusura del giorno prima anche per t = 23:00 (alla lettera). 2 eventi alle 23:00; in 1 il rialzo del giorno dopo sarebbe diverso.
4. **Paniere delle 20.** Si legge nel giorno di t (30 giorni di volume prima di quel giorno, universo della sua settimana). In 1 evento il paniere del giorno d'entrata sarebbe diverso. Se meno di 15 delle 20 hanno la candela t+1 l'evento si salta per B (mai successo); pesi uguali sulle presenti.
5. **CM-C, quale segnale.** Il segnale «uguale per tutte le varianti» è il crollo del Bitcoin nel rialzo: C compra, agli stessi eventi, le monete fra le 100 della settimana del giorno di t con `z4(t) <= -5` (BTC compreso se è fra quelle). Non eventi propri per moneta.
6. **CM-C, pesi e nessuna moneta.** Peso = minore fra 10% e 1/n, con n = monete comprate (con la candela t+1). Il resto in contanti. Se n = 0 l'evento non esiste per C (nessun costo, non conta nel cancello).
7. **CM-C al cancello 0.** Si ferma: nessun rendimento calcolato, registrata come «inconcludente (cancello 0)», fuori dall'esame e dalle miscele. **Vedi domanda aperta 1.**
8. **Uscita.** Chiusura della candela t+12 (non l'apertura di t+13, che è il modo della 295: la funzione `gamba` della 295 non si riusa per l'uscita). Se quella candela manca si usa l'ultima chiusura precedente (0 casi).
9. **Funding e costi.** Pagamenti con minuto in (apertura di t+1, chiusura di t+12], tasso per prezzo del momento diviso prezzo d'entrata, come la 295 (solo archivio vero). Commissione più scarto sul valore d'entrata e sul valore d'uscita (`motore5.scarto`). Un solo file di regole, nessuna leva: dentro il 100%, fuori 0%.
10. **A.** Metà del conto su BTC e metà su ETH a ogni evento; quantità ferme nelle 12 ore.
11. **Eventi a cavallo.** Il rendimento intero va nella settimana (e anno) del giorno della candela t+12, l'uscita (1 evento entra in una settimana ed esce nella successiva; nessuno cambia anno). Periodo: segnale dal 4 gennaio 2021 e uscita entro il 29 dicembre 2024 (nessun evento oltre; quello del 2 gennaio 2021 è fuori e non blocca).
12. **Giorni con un acquisto e 5 migliori.** Giorno = quello dell'apertura di t+1 (UTC). «I 5 giorni migliori» = i 5 giorni con la somma più alta dei netti dei loro eventi; il «senza» ricompone il conto senza quegli eventi.
13. **Ore a caso.** Si estrae un'ora-segnale finta t' (entrata a t'+1) dello stesso anno di t, con il rialzo acceso nel suo giorno, uscita entro il periodo e nessun segnale grezzo (crollo e rialzo, anche quelli saltati dalla pausa) nelle ore da t'-12 a t' comprese. Stesse monete e stessi pesi dell'evento (non il paniere del giorno estratto), tutte con la candela d'entrata. Estrazioni indipendenti per evento, con ripetizione, 1.000 medie, seme 304; passa se la media vera è sopra il 95° percentile. Ore ammesse per anno: 5.661, 608, 6.271, 6.248 (2022: 608 ore per 2 eventi, sono sufficienti; il minimo con le monete dell'evento è 476 per B).
14. **Scarto largo.** Commissione 0,05% invariata più scarto 0,15% a lato su tutte le monete (0,40% andata e ritorno, come la prova 4). Si rifanno i netti, non le estrazioni a caso.
15. **Miscela 80/20.** `0,8 x F5 + 0,2 x variante` sulle 208 settimane, anche quando la variante è ferma (il 20% sta in contanti, non torna a F5); nessun costo di ribilanciamento.
16. **F5 + 20% Bitcoin.** Come nella 295: `riferimento_g1(base, quota(pannello, lunedì, False))`, stessa base, funding del Bitcoin e 0,05% sullo spostamento.
17. **I criteri della compagna.** Solo (a)-(e) scritti; Sharpe su 52 settimane (`asticella.sharpe`), discesa sulle settimane, anni composti. La funzione `compagna` della 295 ha il seme 224 e aggiunge il limite di correlazione 0,5: se ne scrive una copia con **seme 304**, senza modificare la 295. La correlazione si riporta e non decide. Per la base F5 con la tendenza il riferimento Bitcoin si costruisce sulla stessa base.
18. **Esame da sola.** `asticella.esame` sulle serie settimanali com'è: le famiglie si formano per correlazione (il nome «crollo di mercato nel rialzo» è solo un'etichetta, si riporta il gruppo che risulta) e la funzione toglie le settimane ferme prima della prima operata. «Ogni anno positivo» e «t robusto da 3» sono quelli di `in_vigore`. Nel 2022 il segno dell'anno lo decidono 2 eventi.

## Domande aperte
1. CM-C si ferma al cancello 0 con 31 giorni (servono 40). Confermate che non se ne calcola nessun rendimento, nemmeno descrittivo, e che il conto dell'esame si fa con le sole serie di A e B (la riga di C resta nel registro delle varianti come «inconcludente»)?

## Tempo previsto
Scrittura del programma ed esecuzione di A e B con controlli, esame e rapporto: 15-25 minuti.

Script dei conteggi (temporanei): `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/v304/conta304.py` e `conta304b.py`.
