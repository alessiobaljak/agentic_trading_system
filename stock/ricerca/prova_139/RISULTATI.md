# Prova 139: notizie vecchie ripetute contro notizie nuove (archivio FNSPID), risultati del 22 dicembre 2026

### Riepilogo
**Non misurabile: fermata al primo passo.** L'archivio non supera il controllo delle date: su 100 risultati trimestrali a caso la prima
notizia cade entro un giorno dal salto di volume in 41 casi (ne servivano 90). La copertura invece passa in tutti gli anni 2016-2023.
L'esame e il criterio del proprietario non sono stati calcolati: non c'è nessun rendimento, né buono né cattivo. L'idea non è né confermata
né bocciata. Dettagli in `VERIFICA.md`.

### La prova come è scritta, e scala di tempo
Da `REGOLE.md`: «data vera: su 100 risultati trimestrali a caso, la prima notizia deve cadere entro un giorno dalla data del salto di volume in
almeno 90 casi»; «se fallisce, fermarsi». Scala: giorni di borsa, notizia del giorno d usata dalla chiusura di d+1, tenuta 5 giorni.

### Implementazione (file, commit)
`scarica.py`, `profilo.py`, `controllo.py`, `accanto.py`, `registra.py`, `verifiche_prova139.py`. Codice non committato. `prova.py` e
`risultati/rendimenti_giornalieri.csv` non ci sono: nessuna variante è stata calcolata.

### Varianti provate
Calcolate: **0 su 6**. In `varianti.csv` ci sono V1-V6 segnate «non eseguita (solo controllo dell'archivio)».

### Risultati per variante
Nessuno.

### Variante migliore e sensibilità
Nessuna. Il controllo «etichette rimescolate» non è stato eseguito.

### Anomalie dei dati
1. Dal 2020 mancano quasi tutte le società poi uscite (coperte: 37% nel 2020, 5% nel 2021, 8% nel 2022, 0% nel 2023): archivio di sopravvissuti.
2. Notizie di altre società messe sotto un simbolo: falsano sia la data della prima notizia sia il confronto «vecchia / nuova».
3. Quasi nessuna notizia delle 500 ha l'ora (0,1% nel 2017-2019, 0% nel 2021-2022). I giorni invece tornano con gli indirizzi.
4. Le fonti cambiano: dal 2021 resta solo nasdaq.com. Le soglie «sui 12 mesi precedenti» misurerebbero anche questo cambio.

### Varianti non previste che proporrei (non eseguite)
* Stessa prova su un archivio diverso, con regole nuove scritte prima: le notizie di Alpaca (Benzinga), che le regole già indicano per il
  giudizio in avanti. Hanno l'ora di pubblicazione [da controllare: da che anno, se ci sono le società uscite, quali limiti di scarico]; il
  primo passo sarebbe lo stesso controllo delle 100 date.

### Domande aperte
1. Si vuole la stessa idea riscritta come prova nuova sulle notizie di Alpaca, con lo stesso controllo davanti? (Decide la sessione principale.)

### Letture delle regole che ho dovuto scegliere
Le nove di `AMBIGUITA.md` (scritte prima del conto). La più pesante è la 7-8 (quale è «la prima notizia»): con le letture più larghe il numero
sale a 68 o 78, sempre sotto 90. Le ambiguità sulle regole di scambio non sono state chiuse, perché non si è arrivati al calcolo.
