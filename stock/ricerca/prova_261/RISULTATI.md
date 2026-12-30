# Prova 261: non misurabile (fermata al conteggio, nessun rendimento calcolato)

## Riepilogo
Le regole chiedono almeno 30 eventi validi con intensità almeno 2% in **ogni** anno. Il minimo non è raggiunto in 8 anni su 9 (va oltre 30 solo il 2022, con 35).

| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Eventi primi nel testo | 28 | 23 | 42 | 38 | 16 | 32 | 49 | 28 | 22 |
| Validi (filtri dell'universo) | 16 | 20 | 40 | 35 | 14 | 32 | 47 | 27 | 19 |
| Validi con intensità almeno 2% | 10 | 12 | 29 | 23 | 12 | 20 | 35 | 19 | 11 |

Le quattro condizioni della lettura non sono calcolate. **Esame intero: non calcolato** (non è né «passa» né «no»). Probabilità, anni in perdita e tabella contro lo SPY non esistono.

## La prova come è scritta
`REGOLE.md`: «Se in un anno qualsiasi gli eventi validi con intensità almeno 2% sono meno di 30, la prova è "non misurabile"». Scala: barre giornaliere.

## Implementazione
`cerca.py` (ricerca SEC e testi), `lettore.py` (regole di lettura), `eventi.py` (ora, società, filtri, valore di borsa). Elenco: `eventi.csv`. Controllo: `controllo_a_mano.csv`. Commit: non letto e nessun salvataggio in git (incarico). `prova.py` non è stato scritto.

Numeri: 3328 documenti, 2689 depositi, 278 eventi primi 2016-2024, 250 validi. Scartati: 12 con meno di 60 sedute, 11 sotto 10 milioni, 3 non ordinarie, 2 senza serie. 10 validi senza valore di borsa (2 ciascuno nel 2018, 2019, 2021, 2022, 2024). Ora di accettazione uguale alla pagina del deposito in 10 casi su 10. Prezzi: 248 dalle barre in casa, 2 da Alpaca.

## Controllo a mano
Letto dalla sessione, sui pezzi di testo estratti, con un solo lettore.
* Primo giro (seme 261): **27 su 50**, fallito.
* Secondo giro (seme 262, altri 50): **42 su 50**, passato.

Correzioni di lettura fra i due giri (decise verso le 23:25 UTC del 30 dicembre 2026, prima di ogni rendimento; stanno nel codice di `lettore.py`):
1. solo il modulo 8-K e gli allegati 99 (fuori i contratti);
2. importo entro 400 caratteri dalla frase; si legge anche «$120 .0 million»; la parola di autorizzazione esclude solo nello stesso pezzo di frase;
3. fuori le finestre con tutte le date più vecchie di 20 giorni dal deposito;
4. senza parole al futuro, fuori i racconti di un periodo chiuso («during the quarter», «at year end», «year to date» e simili);
5. il secondo campione è preso fra gli eventi non già letti.

**Queste correzioni non sono in `AMBIGUITA.md`**: l'aggiunta dal terminale con un percorso corto è stata bloccata dal controllo delle aree (ha preso il file per uno delle crypto). Come da incarico non è stata rifatta con un altro strumento. Il comando fermato non ha eseguito nulla.

## Varianti provate
Zero calcolate. V1, V2 e V3 sono in `varianti.csv` come «non misurabile: non calcolata».

## Risultati, variante migliore, sensibilità
Nessuno.

## Anomalie e limiti
* **Alto**: la nota del secondo giro manca da `AMBIGUITA.md` (sopra).
* Non è misurato quanti annunci veri le regole perdono (1225 depositi senza uno dei verbi scritti). Con le regole del primo giro, più larghe, il 2020 aveva 30 eventi primi prima di ogni filtro: anche così il minimo non si raggiunge. Con verbi diversi da quelli scritti non è verificato.
* La regola dei 2% nel 2018 (29) potrebbe arrivare a 30-31 con i due eventi senza valore di borsa; gli altri anni restano lontani.
* La sezione dei costi in `AMBIGUITA.md` rimanda a `prova.py`, che non è stato scritto: nessun costo è stato applicato perché non c'è nessun conto.
* Per riusare il codice ho letto `cerca.py`, `scarica_testi.py`, `eventi.py`, `prova.py` della prova 252 e le sue scelte di lettura in `AMBIGUITA.md` (nessun risultato aperto).

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
In `AMBIGUITA.md` (punti 1-19, scritti prima di ogni ricerca o rendimento) e nelle cinque correzioni qui sopra.
