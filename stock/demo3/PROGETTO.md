> **Superato il 25/12/2026**: il proprietario non vuole un terzo conto; e sul demo di Alpaca gli ordini d'asta si eseguono al prezzo del momento, non all'asta (Alpaca, forum 13906 e 19155). Il codice è in `stock/demo_notte/`.

# Terzo demo: la notte con il modello, con ordini d'asta veri (progetto del 24/12/2026, NON costruito: aspetta il sì del proprietario)

**A cosa serve**: misurare l'unica cosa che i calcoli non dicono: quanti ordini d'asta si eseguono, per intero e a che prezzo. Non serve a guadagnare. Limite noto: la documentazione di Alpaca dice che il conto demo esegue contro il prezzo del momento e non nomina le aste: la prova dice se ordini, orari, vendite allo scoperto e uscite funzionano; lo scarto
vero dall'asta si misura solo con soldi veri, che **decide solo il proprietario** e oggi non si propongono.

**Conto**: un conto demo nuovo di Alpaca (se ne possono avere tre), saldo 10.000 $, chiavi solo sulla macchina, separato dagli altri due per non mescolare i conti.
**Giro**
| Ora di New York | Cosa fa |
|---|---|
| 10:30 | scarica la storia (barre, aste, elenco dei titoli facili da prestare), prepara i dati d'ingresso noti, li salva |
| 15:45:05 (12:45:05 nelle sedute corte) | prezzi in diretta IEX 15:40-15:44, finisce i dati, sceglie 25 e 25, manda 50 ordini `cls` in azioni intere entro le 15:48; oltre le 15:49:30 non manda niente |
| 16:10 | legge gli eseguiti, scrive prezzo ottenuto e prezzo ufficiale dell'asta |
| 9:00 (giorno dopo) | manda l'ordine contrario `opg` per ogni posizione in mano, riprova fino alle 9:26 |
| 9:40 | se resta qualcosa in mano: chiude a mercato, conta l'uscita mancata, allarme |

**Limiti nel codice**: solo indirizzo del demo; valore lordo massimo 1,05 volte il conto; ordine massimo 1/20 del conto; mai più di 50 titoli; niente ordini se i dati coprono meno di 1.300 titoli o il calcolo dà meno di 20 titoli per lato; file di arresto (che blocca gli acquisti, mai le chiusure); nessun ordine se il giorno prima è rimasto qualcosa in mano; stato scritto prima
di ogni ordine; identificativo unico per giorno, titolo e verso.
**Cosa si guarda, scritto prima** (soglie del revisore): dopo 20 notti, uscite mancate sotto il 10% e scarto medio dall'asta ufficiale entro 0,02% per lato. Altrimenti ci si ferma.
**Percorso**: codice → live-path-reviewer (APPROVE) → il proprietario crea il conto, installa e accende → 20 notti → si decide insieme.
**Da verificare per primo**: memoria della macchina (il calcolo su 1.500 titoli usa circa 2 GB) e durata dello scarico (circa 600 richieste, 4-5 minuti).
