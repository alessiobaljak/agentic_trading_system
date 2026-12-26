# Prova 304 (CM): comprare il crollo di tutto il mercato dentro un rialzo — risultati (26 dicembre 2026)

Solo periodo di sviluppo (4 gennaio 2021 - 29 dicembre 2024). Il periodo chiuso non è stato letto. Costi e funding compresi, nessuna leva.

### Riepilogo
**Non promettente.** CM-A e CM-B passano i due controlli (ore a caso e scarto largo), ma non passano né l'esame da sole (2022 negativo, t sotto 3, probabilità che non sia fortuna 0,01 e 0,16) né i criteri della compagna di F5. CM-C è inconcludente al cancello 0 e non è stata calcolata.

### La prova come è scritta e scala di tempo
`TRECENTOQUATTRESIMA.md`, commit ce4660e, con la sezione «Chiuso prima del calcolo». Segnale: «`z4` del perpetuo BTCUSDT <= -3» con «la chiusura giornaliera di BTCUSDT del giorno prima ... sopra la media delle ultime 100»; «Acquisto all'apertura dell'ora t+1, vendita alla chiusura dell'ora t+12». Scala: candele a 1 ora, eventi di 12 ore.

### Implementazione
`research/programma7/trecentoquattresima.py` (non ancora committato); risultati in `risultati_trecentoquattresima/` (`risultati.json`, `esame.json`, `settimane_*`, `giorni_*`, `elenco_eventi_*`). Seme 304. Dati solo con `research/src/vault.py`.

### Varianti provate
3 dichiarate: CM-A e CM-B calcolate, CM-C ferma al cancello 0 (31 giorni, ne servono 40). Registro `research/trials/trecentoquattresima.csv`: 3 righe di varianti più 2 righe descrittive (senza filtro del rialzo, non sono varianti).

### Risultati

| | CM-A (BTC ed ETH) | CM-B (20 più scambiate) |
|---|---|---|
| Eventi / giorni con acquisto | 77 / 75 | 77 / 75 |
| Media lorda / netta per evento | +0,77% / +0,63% | +1,67% / +1,52% |
| Mediana lorda / netta | +0,44% / +0,30% | +0,96% / +0,79% |
| Quota in guadagno | 61% | 69% |
| Spese / funding medi per evento | 0,12% / 0,02% | 0,14% / 0,01% |
| Composto dei 4 anni | +54,3% | +190,9% |
| 2021 / 2022 / 2023 / 2024 (composto) | +29,9 / -5,0 / +6,9 / +16,9% | +69,3 / -3,2 / +24,0 / +43,2% |
| Eventi per anno | 22 / 2 / 26 / 27 | 22 / 2 / 26 / 27 |
| Media netta per anno | +1,37 / -2,51 / +0,28 / +0,60% | +2,68 / -1,60 / +0,88 / +1,43% |
| Mediana netta per anno | +0,71 / -2,51 / +0,10 / +0,38% | +2,39 / -1,60 / +0,71 / +0,52% |
| Discesa oraria / settimanale | -20,0% / -19,0% | -21,8% / -19,3% |
| Sharpe a 52 settimane | 0,72 | 1,19 |
| Tempo dentro il mercato | 2,6% | 2,6% |
| Evento peggiore | -11,4% (11 gennaio 2021) | -16,2% (3 dicembre 2021) |
| 5 giorni migliori (somma dei netti) | 8 gen 2021 +12,2; 25 apr 2021 +9,5; 20 dic 2024 +8,5; 5 gen 2021 +8,3; 8 set 2021 +4,9% | 20 dic 2024 +18,2; 25 apr 2021 +10,9; 5 gen 2021 +9,5; 7 set 2021 +9,3; 23 feb 2021 +9,2% |
| Senza i 5 giorni: composto / media / Sharpe | +1,9% / +0,07% / 0,10 | +69,7% / +0,83% / 0,79 |

**Ore a caso** (1.000 estrazioni)

| | media vera | media a caso | 95° percentile | percentile del vero | esito |
|---|---|---|---|---|---|
| CM-A | +0,63% | -0,01% | +0,41% | 99,8 | passa |
| CM-B | +1,52% | 0,00% | +0,53% | 100 | passa |

**Scarto largo** (0,15% a lato più 0,05% di commissione): CM-A media netta +0,35%, composto +24,4%, discesa -25,3%, passa. CM-B +1,26%, +137,8%, -22,4%, passa.

**Esame da sola** (`asticella.esame`; le due varianti formano una famiglia propria; 252 famiglie nel mazzo)

| | esito | probabilità | t robusto | settimane efficaci | ogni anno positivo |
|---|---|---|---|---|---|
| CM-A | non promettente | 0,01 | 1,50 | 229 | no (2022) |
| CM-B | non promettente | 0,16 | 2,45 | 219 | no (2022) |

Non ufficiale (regola fino al 27 novembre): 0,001 e 0,04, non passano.

**Compagna di F5** (80% F5 + 20% variante)

| | Sharpe | discesa | composto | anni negativi |
|---|---|---|---|---|
| F5 da sola | 2,040 | -40,5% | +2.821% | 0 |
| F5 + 20% Bitcoin | 2,200 | -26,1% | +1.939% | 0 |
| Miscela con CM-A | 2,077 | -32,2% | +1.653% | 0 |
| Miscela con CM-B | 2,148 | -33,0% | +1.902% | 0 |

| criterio | CM-A | CM-B |
|---|---|---|
| (a) Sharpe almeno +0,10 su F5 | no (+0,036) | sì (+0,107) |
| (b) discesa non più profonda di F5 | sì | sì |
| (c) anni negativi non più di F5 | sì (0) | sì (0) |
| (d) meglio di F5 + 20% Bitcoin | no (2,077 contro 2,200 e discesa più profonda) | no (2,148 contro 2,200 e discesa più profonda) |
| (e) sopra il 95° percentile delle settimane mescolate | no (+0,036 contro +0,080; 7,5° percentile) | no (+0,107 contro +0,177; 5° percentile) |

Accanto, senza cambiare il verdetto. Miscela 70/30: Sharpe 2,093 e 2,200, discesa -28,1% e -29,4%. Base F5 con la tendenza: da sola 2,186 (discesa -33,7%), con 20% Bitcoin 2,321 (-21,8%), miscela CM-A 2,231 e CM-B 2,278 (-27,8%); nessuna passa (mancano a, d, e).

**Settimane con il Bitcoin forte** (medie settimanali)

| | settimane (con eventi) | variante | F5 | miscela | Bitcoin |
|---|---|---|---|---|---|
| sopra +5%, CM-A | 52 (12) | +0,97% | +1,33% | +1,26% | +11,57% |
| sopra +5%, CM-B | 52 (12) | +1,08% | +1,33% | +1,28% | +11,57% |
| sotto -5%, CM-A | 40 (17) | -0,03% | +4,35% | +3,48% | -10,85% |
| sotto -5%, CM-B | 40 (17) | +1,17% | +4,35% | +3,72% | -10,85% |

**Correlazioni settimanali** (F5 / F5 con la tendenza / Bitcoin / F5 + 20% Bitcoin): CM-A 0,11 / 0,00 / 0,19 / 0,16; CM-B 0,12 / 0,08 / 0,06 / 0,13.

**Senza il filtro del rialzo (descrittiva, da non adottare)**

| | eventi | media netta | composto | 2021 / 2022 / 2023 / 2024 | discesa oraria | composto senza i 5 giorni |
|---|---|---|---|---|---|---|
| CM-A | 139 | +0,42% | +55,6% | +52,7 / -11,0 / +4,5 / +9,6% | -25,0% | -14,0% |
| CM-B | 138 | +1,10% | +244,9% | +88,9 / -6,1 / +21,7 / +59,8% | -39,7% | +57,8% |

(Composti per anno sulle settimane.)

### Variante migliore e sua sensibilità alle varianti vicine
CM-B è la migliore su quasi tutto. La vicina CM-A ha lo stesso segno ma meno della metà della media per evento, e senza i 5 giorni migliori resta quasi a zero. CM-C non è confrontabile. Nessuna variante nuova è stata provata.

### Anomalie e possibili errori di motore o dati
Nessun errore trovato. Da sapere:
* Controllo interno: il netto di ogni evento calcolato in due modi (ora per ora e in blocco per le ore a caso) coincide.
* Le ore a caso si passano nettamente ma l'esame da soli no: il rimbalzo c'è rispetto a un'ora qualunque, però gli eventi sono pochi e la distribuzione ha code lunghe.
* Criterio (e): il guadagno vero sta al 5° e al 7,5° percentile, cioè quasi sempre le settimane messe a caso aiutano F5 di più di quelle vere: il momento in cui la variante guadagna non aiuta.
* Il 2022 ha 2 soli eventi: decidono da soli il segno dell'anno.
* Le settimane efficaci (229 e 219) risultano più delle 208 di calendario: è il conto della funzione ufficiale, lasciato com'è.
* La base F5 è quella salvata prima del completamento delle candele del 24 dicembre (backlog P60), come da regole.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna.

### Letture delle regole scelte
Tutte nella sezione «Chiuso prima del calcolo» e in `verifica_trecentoquattresima.md`, approvate prima del calcolo. Due dettagli di calcolo: la tabella per anno degli eventi usa l'anno del giorno di uscita, l'esame quello del lunedì della settimana (nessuna differenza di segno); le serie senza filtro del rialzo sono scritte nel registro come descrittive.
