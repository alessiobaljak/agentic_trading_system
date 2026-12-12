# Prova 189 (RB) — il rischio al ribasso fra le monete, a settimana come F5: risultati

### Riepilogo
* **Non promettente, né A né B.** A: Sharpe −0,11, −5,3% l'anno, discesa −44,5%, t robusto −0,23. B: Sharpe 0,13, +0,1% l'anno, discesa −34,2%, t robusto 0,26. Probabilità che non sia fortuna: 0,00 per tutte e due (soglia 0,80).
* Correlazione con F5 e G1 bassa (A −0,01 e −0,02; B −0,16 e −0,16), ma senza rendimento non serve a niente. Il conto senza la settimana migliore è negativo per tutte e due.
* Periodo: 182 settimane, dal 5 luglio 2021 al 29 dicembre 2024 (2021 solo da luglio). Nessun dato dal 1° gennaio 2025 letto o stampato.
* 2 varianti provate (A e B), più il cancello 0; registro `research/trials/centottantanovesima.csv` (2 righe di varianti, 3 righe con l'intestazione).

### La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/CENTOTTANTANOVESIMA.md` (committate in 5f84aa1). Segnale ogni lunedì 00:00 UTC con i dati fino alla domenica prima; finestra di 180 giorni, almeno 150 validi.
«**A** — β⁻ = cov(r, m) / var(m) calcolati solo sui giorni con m sotto la media di m nella finestra; β = su tutti i giorni; segnale = β⁻ − β. Long il 20% più alto, short il 20% più basso (entrata nel 20%, uscita sotto il 40%, come F5).»
«**B** — ε = r − media(r), μ = m − media(m); coskew = media(ε·μ²) / (radice(media(ε²)) · media(μ²)). Long il 20% più basso, short il 20% più alto.»
«Pesi, costruzione: come F5 (inverso della volatilità a 30 giorni, ogni lato 100% del conto, esposizione 200%, quantità ferme dal lunedì al lunedì, ordini limite come la 56, funding vero, costi confermati).»
Scala di tempo: **a settimana** (da lunedì a lunedì), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024.

### Implementazione (file, commit)
* `research/programma7/centottantanovesima.py` (modi `cancello` e `prova`); non committato (lo fa la sessione principale). Commit di partenza 5f8f0a7 (alla data della prova); regole 5f84aa1.
* Pannello con `vault.pannello_sviluppo()`, candele a 1 ora con `vault.ore_sviluppo`, pesi con `ventiquattresima.pesi_banda` (come F5), conto con `terza.conto`, spese con `cinquantaseiesima.spese_a_limite`, esame con `asticella.esame` (mazzo tagliato al periodo di sviluppo, come la 187), `vault.controlla_serie` su ogni serie salvata. Nessuno stop (esposizione 200%, regola della 174 non usata).
* Verifica delle regole e letture: `risultati_centottantanovesima/VERIFICA.md`. Seme 189 (il calcolo non è casuale).

### Varianti provate (numero totale, elenco, percorso del registro)
2 varianti: **A** (beta dei giorni in calo meno beta pieno), **B** (co-asimmetria). Nessuna altra. Registro: `/home/user/agentic_trading_system/research/trials/centottantanovesima.csv`.
Cancello 0 (`cancello0.json`): 182 lunedì; monete con il segnale nell'universo del lunedì: mediana 100, minimo 70 (inizio 2021), massimo 100, per A e per B; mai sotto 20.
Quota di monete in comune (lista = pesi diversi da zero), media sui lunedì: con F5 stesso lato A 26%, B 26%; qualunque lato A 55%, B 53%. Con G1: stesso lato A 27%, B 27%; qualunque lato A 57%, B 55%. Mai sopra 60% in media né in mediana: la prova non è F5 con un altro nome (lettura 6 in VERIFICA.md). A e B fra loro: 62% stesso lato.

### Risultati (per variante: operazioni o giorni, rendimento, discesa più grande, Sharpe su 52 settimane, costo medio)
| | A | B |
|---|---|---|
| Settimane | 182 | 182 |
| Variazioni di peso (eseguite con il limite) | 10.610 (10.338), 103 senza candele | 10.368 (10.121), 78 senza candele |
| Monete aperte in media | 54 | 53 |
| Rendimento composto totale / l'anno | −17,3% / −5,3% | +0,4% / +0,1% |
| Discesa più grande (fine settimana) | −44,5% | −34,2% |
| Sharpe su 52 settimane | −0,11 | 0,13 |
| Ogni anno, composto | 2021 (da luglio) +32,9%, 2022 −7,1%, 2023 −8,9%, 2024 −26,5% | 2021 (da luglio) −10,5%, 2022 +35,8%, 2023 −2,0%, 2024 −15,7% |
| Spese l'anno (punti, a limite) | 1,7 (a mercato 2,2) | 1,4 (a mercato 2,1) |
| Funding l'anno (punti; negativo = incassato) | −0,15 | +1,4 |
| Lordo l'anno (punti) | −1,1 | +5,9 |
| Costo medio per unità di giro | 0,05% | 0,05% |
| Correlazione con F5 / G1 (182 settimane) | −0,01 / −0,02 | −0,16 / −0,16 |
| Sharpe dopo F5 (t dell'intercetta) | −0,10 (−0,18) | 0,40 (0,75) |
| Beta verso il Bitcoin del netto; extra l'anno | −0,08; +0,6 punti | 0,00; +3,0 punti |
| Conto senza la settimana migliore | −26,1% (migliore: 25 ott 2021, +11,9%) | −10,8% (migliore: 26 feb 2024, +12,6%) |
| Conto senza il 2021 | −37,8% | +12,2% |
| Senza la migliore e senza il 2021 | −37,8% | −0,3% |

Esame in vigore (`asticella.esame`): A e B «NON PROMETTENTE». A: netto non positivo, anni non positivi 2022-2024, t robusto −0,23, probabilità 0,00 (settimane efficaci 223). B: anni non positivi 2021, 2023, 2024, t robusto 0,26, probabilità 0,00 (settimane efficaci 216). La regola di prima del 27 novembre (non ufficiale) dà lo stesso esito. A e B cadono nello stesso gruppo di famiglia nel mazzo.
**Condizione di «promettente» scritta nelle regole** (supera l'esame, correlazione con F5 sotto 0,3, regge senza la settimana migliore): **A no** (solo la correlazione è soddisfatta), **B no** (solo la correlazione è soddisfatta).

### Variante migliore e sua sensibilità alle varianti vicine
Fra le due, B ha il numero più alto (Sharpe 0,13, +0,1% l'anno), ma è praticamente zero e non è una variante migliore in senso utile. Varianti vicine (altre finestre, quinti, segno opposto) vietate dalle regole e non provate. Non si ribalta il segno: l'ipotesi del segno opposto sarebbe una prova nuova.

### Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati trovato. Nessuna variante fallita.
* Avviso di funzionamento: nei primi lunedì (2021) l'universo ha 70-99 monete (la storia minima di 200 giorni lo limita); da gennaio 2022 sono 100.
* Letture che toccano le liste (VERIFICA.md): la covarianza di β⁻ con le medie dei soli giorni in calo (lettura 3) cambia il 26% delle monete in lista di A rispetto alla covarianza con le medie dell'intera finestra (rango 0,83); su B non cambia nulla. Non ho eseguito il conto con la lettura alternativa (non prevista).
* I file di F5 e G1 usati per le correlazioni sono quelli delle prove 24 e 1 (F5 a mercato, G1 a limite), tagliati subito al periodo di sviluppo.

### Varianti non previste che proporrei (non eseguite)
Nessuna. Il segnale è debole in entrambe le versioni; nessuna proposta con un perché forte da questo risultato.

### Domande aperte
1. Il cancello 0 («quota in comune») è definito in modo diverso da come l'ho misurato? «Qualunque lato» è vicino al 50% per costruzione; in nessuna lettura la media o la mediana supera il 60%, ma 24-64 lunedì su 182 sono sopra 60% a seconda della coppia. Il risultato non cambia (la prova non è promettente comunque).
2. Lettura 3 (covarianza di β⁻ con le medie dei giorni in calo, cioè la covarianza condizionata): va bene come scritta, o la regola voleva le medie dell'intera finestra? Cambierebbe A (26% di monete diverse).
3. Inizio al 5 luglio 2021 come scritto, benché il pannello abbia dati dal 2020 (24 monete a ottobre 2020): confermato?

### Elenco delle letture scelte
1. Inizio 5 luglio 2021. 2. m con l'universo della settimana di ogni giorno. 3. β⁻ con covarianza e varianza sui soli giorni in calo (medie del sottoinsieme), minimo 2 giorni e varianza positiva. 4. Medie di ε e μ sui giorni validi della moneta. 5. Rendimenti chiusura su chiusura con NaN. 6. Cancello: stesso lato e qualunque lato, media e mediana; G1 = pesi di G1 nel lunedì. 7. Esposizione 200% e nessuno stop. 8. Esame col mazzo tagliato al 23 dicembre 2024 (ultimo lunedì intero). 9. Anni composti: 2021 parziale (da luglio) mostrato ma contato come anno.
File: `risultati_centottantanovesima/` (`settimane_A.csv.gz`, `settimane_B.csv.gz`, `conto_A.csv.gz`, `conto_B.csv.gz`, `cancello0.json`, `esame.json`, `risultati.json`, `VERIFICA.md`).
