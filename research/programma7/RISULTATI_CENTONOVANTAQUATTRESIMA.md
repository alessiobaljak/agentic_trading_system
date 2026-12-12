# Risultati della prova 194 (LQ): l'illiquidita' fra le monete, a settimana come F5

### Riepilogo
* **Cancello 0**: la A (Amihud) si ferma: correlazione per rango con la dimensione (log del volume mediano) media **-0,947**, sopra 0,8 in valore assoluto: e' la dimensione (prova 49) con un altro nome. La B (Corwin-Schultz) passa (correlazione con la dimensione -0,052; quota in comune con F5 55% e con G1 57% «qualunque lato», sotto 60%).
* **B: non promettente.** Netto -25,5% l'anno (composto -76,5% in 256 settimane), Sharpe -0,58, t robusto -1,26, anni positivi 2021 e 2023 su 5. Il segno non si ribalta (regola).
* Varianti provate: 2 (A ferma al cancello, B calcolata). Registro: `research/trials/centonovantaquattresima.csv`.

### La prova come e' scritta e scala di tempo
Regole `research/programma7/CENTONOVANTAQUATTRESIMA.md` (d374ad7): segnale su 30 giorni chiusi, long il 20% piu' illiquido e short il 20% meno (banda 20/40, pesi di F5 con inverso della volatilita', ogni lato 100%, esposizione 200%, ordini limite, motore della 174). Scala: settimanale, lunedi' 00:00 UTC. Sviluppo dal 2020-02-03 al 2024-12-23 (+6 giorni): 256 settimane, di cui 30 senza posizioni (universo sotto 20 monete); prime posizioni 2020-08-31. Il 2020 conta fra gli anni dell'esame.

### Implementazione
`research/programma7/centonovantaquattresima.py` (non committato; commit di partenza d374ad7); usa `centottantanovesima` (pesi, pesi di G1, quota in comune), `terza.conto`, `cinquantaseiesima.spese_a_limite`, `asticella.esame`. Verifica: `risultati_centonovantaquattresima/VERIFICA.md`. Nessun dato dopo il 31 dicembre 2024 (`vault.controlla_serie`).

### Varianti provate
2: A Amihud (ferma al cancello 0), B Corwin-Schultz. Registro `research/trials/centonovantaquattresima.csv`, seme 194.

### Risultati
| | settimane | rendimento annuo composto | discesa max | Sharpe 52 | costo per unita' di giro |
|---|---|---|---|---|---|
| A | 0 (ferma) | - | - | - | - |
| B | 256 | -25,5% | -76,5% | -0,58 | 0,049% |

B per anno (composto): 2020 -52,7%, 2021 +1,2%, 2022 -22,9%, 2023 +24,3%, 2024 -48,7%. Lordo -20,1 punti l'anno, spese 1,96 (a mercato 2,79), funding -0,08. Giro medio 0,77 a settimana, 48 monete aperte. Ordini 12.413 variazioni, 12.109 col limite, 117 senza candele a 1 ora. Corr. F5 -0,11 (208 sett.), G1 -0,19; Sharpe dopo F5 -0,39, dopo G1 +0,14. Beta su Bitcoin +0,08, extra -27,6 punti l'anno. Senza la settimana migliore (2021-01-04) -80%; senza il 2021 -76,8%. Esame in vigore: NON PROMETTENTE (t robusto -1,26, 249 settimane efficaci, probabilita' 0,00; regola di prima uguale); famiglia: gruppo con «66 MAX». Cancello 0 completo in `cancello0.json`: BTC corto in 226 lunedi' su 226, ETH in 206 (descrittivo); monete con segnale mediana 100.

### Variante migliore e sensibilita'
Una sola calcolata (B): nessuna vicina ammessa. Non promettente.

### Anomalie
Nessun errore di motore o dati. Note: universo sotto 20 monete fino al 2020-08-24 (30 lunedi' a zero); quota in comune alta «qualunque lato» (55-57%) perche' i corti di B e di F5 sono simili (monete grandi) mentre il lato lungo e il corto di F5 coincidono col contrario: stesso lato 23-24%.

### Varianti non previste che proporrei (non eseguite)
Nessuna: il segno opposto e' escluso dalle regole (sarebbe una prova nuova e un ribaltamento dopo aver visto il risultato: non lo propongo).

### Domande aperte
* Il 2020 con 30 settimane a zero e poche monete (24 a settembre 2020) va nell'esame come scritto: confermare la lettura (tolto, il 2020 non pesa su Sharpe e anni, ma resta negativo anche tutto l'altro periodo: 2021-2024 composto -50,3%).
* La regola «sopra 60%» e' la media dei lunedi' (come la 193): confermare.
