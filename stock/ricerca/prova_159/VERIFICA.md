# Prova 159: verifiche

## Ordine dei lavori
Regole (salvataggio 274a529, indicato nel compito; `git log` è bloccato per l'area) → `AMBIGUITA.md` → conteggio degli eventi → passo 0. Nessun rendimento calcolato.
Il codice non è ancora salvato in git.

## Come rifare
    python3 -m stock.ricerca.prova_159.controllo_date        # ripetere finché scrive «finito» (con argomento 2 per i 250 eventi)
    python3 -m stock.ricerca.prova_159.controllo_date esito  # applica le correzioni a mano e scrive risultati/controllo_date*.{csv,json}
    python3 -m stock.ricerca.prova_159.verifica_ricerca      # i 24 non trovati riletti per intero
    python3 -m stock.ricerca.prova_159.verifiche_prova159    # verifiche automatiche
    python3 -m stock.ricerca.prova_159.prova                 # si rifiuta di partire

La ricerca di EDGAR risponde spesso «errore 500» e va ritentata. Documenti e risposte scaricati stanno in `dati/` (non salvati in git).
I documenti sono stati letti il 23 dicembre 2026.

## Verifiche automatiche, esito
1. Nessun dato dal 2025 in prezzi, dividendi, lista, date lette e depositi: sì.
2. Lista calcolata a fine M-1, stacco almeno 2 giorni prima di P, documento depositato entro P-2: sì (1.104 eventi V1).
3. Conto a mano: AT&T al 30/4/2020, 4 stacchi, 2,060 $ / 30,47 $ = 6,76%, uguale al programma.
4. Il calcolo si rifiuta di partire: sì.

## Che cosa è stato riletto a mano
Tutti i casi «non coincide», le frasi dei «coincide» dei primi 150 e del secondo gruppo, i nomi dei codici SEC diversi da quelli di Alpaca.
I «non trovato» con una data candidata (4) e un campione di 24 con la lettura completa. Non sono stati riletti a mano gli altri «non trovato».

## Registro
`varianti.csv`: quattro giri del passo 0 (tre interrotti o rifatti) e le 5 versioni, scritte come non eseguite. I file dei giri vecchi sono in `dati/`.
