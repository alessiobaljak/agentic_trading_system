# Risultati della prova 197 (F5 con il funding che dura)

## Riepilogo
Fermata dal cancello 0: «F5 con memoria: nessuna differenza misurabile». Nessun rendimento è stato calcolato. Non promettente per regola (la prova non arriva all'esame). Sviluppo: 208 lunedì, dal 4 gennaio 2021 al 23 dicembre 2024; il periodo chiuso non è stato toccato.
Cancello 0 (media sui lunedì): quota di monete in comune con la lista di F5: A 70% (stesso lato 66%), B 72% (stesso lato 69%); correlazione per rango con F5: A +0,70, B +0,63. Soglie: 60% e 0,6. Tutte superate, in ogni lettura provata. Con G1: A 69%, B 72% (qualunque lato).

## La prova come è scritta e scala di tempo
Regole `research/programma7/CENTONOVANTASETTESIMA.md` (commit d374ad7): A = (giorni nel quinto più caro − giorni nel quinto più economico) / giorni validi su 30 giorni, short il 20% con score più alto; B = mediana del funding giornaliero a 30 giorni; minimo 25 giorni validi; poi pesi, banda 20/40 e motore come F5. Cancello 0: «se la quota in comune con F5 è sopra 60%, o la correlazione per rango sopra 0,6 in valore assoluto, la prova è F5 con un altro nome: si ferma e si scrive». Scala: settimanale (lunedì a lunedì).

## Implementazione
`research/programma7/centonovantasettesima.py` (modi `cancello` e `prova`; la `prova` si rifiuta di partire se il cancello ha fermato). Riusa `centottantanovesima.pesi_g1` e `quota_comune`, `vq.pesi_banda`, `ot.sigma_30`, `se.funding_7`; dati solo da `vault.pannello_sviluppo`. Commit di partenza d374ad7, codice non committato. Seme 197 (nessun elemento casuale). Il modo `prova` (conto, esame) è scritto ma non eseguito.

## Varianti provate
2 righe in `research/trials/centonovantasettesima.csv` (A, B), esito «fermata dal cancello 0», 0 settimane calcolate. Nessuna fallita. Le due letture di sensibilità (giorni validi dal prezzo, soglia stretta) sono solo confronti fra liste, nel file del cancello, non varianti.

## Risultati
Nessun rendimento, nessuno Sharpe, nessuna discesa, nessun costo: per regola non si calcolano. Il cancello completo è in `risultati_centonovantasettesima/cancello0.json` (monete con segnale: mediana 85 su 100, minimo 23 al primo lunedì; lista mediana: F5 52 nomi, A 45, B 43, G1 55). `settimane_A.csv.gz` e `settimane_B.csv.gz` non esistono perché il calcolo non è stato fatto.

## Variante migliore e sensibilità
Nessuna. Le due letture alternative cambiano le liste di A e B di meno del 2% e la quota con F5 di meno di 1 punto: il verdetto non dipende dalle letture.

## Anomalie e possibili errori di motore o dati
Nessuna. Controllo dati del periodo (`buchi_archivio`): eseguito, senza errori. Il funding del pannello ha il valore 0 dove manca il dato (78% delle celle, 4,5% dei giorni con prezzo): trattato come «non valido» (lettura 1).

## Varianti non previste che proporrei (non eseguite)
Nessuna sulla stessa idea: una memoria più lunga di F5 resta F5. Se si volesse ancora l'idea, servirebbe un segnale che misuri qualcosa che F5 non vede (per esempio la durata solo fra monete con funding alto e prezzo in calo), ma sarebbe un'idea nuova da scrivere prima.

## Domande aperte
1. Il tetto del 60% sulla quota in comune è sulla media dei lunedì (lettura mia); sul singolo lunedì A supera il 60% in 188 lunedì su 208, B in 184. Con altre letture della media il verdetto è lo stesso.
2. Il giorno valido «funding diverso da zero» è una mia lettura (le regole non la fissano); l'alternativa non cambia il verdetto.

## Letture delle regole che ho dovuto scegliere
1. Giorno valido = funding diverso da zero e moneta nell'universo di quel giorno (universo della settimana, come la 189).
2. Quinto alto = rango percentuale (medio sui pari merito) sopra 0,8 fra le monete valide del giorno; basso = fino a 0,2.
3. Segnali per `pesi_banda`: −score (A) e −mediana (B), come −S7 di F5; stesso insieme di monete di F5 (universo, sigma finita).
4. Quota in comune = media sui lunedì dei nomi della lista comuni con F5 diviso i nomi della lista della variante, «qualunque lato» e «stesso lato» entrambe sopra il 60%.
5. Correlazione per rango = Spearman per lunedì sulle monete dell'universo con entrambi i segnali, poi media.
6. Primo lunedì 4 gennaio 2021, ultimo 23 dicembre 2024 (come la 186).
