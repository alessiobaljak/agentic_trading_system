# Prova 159: verifiche

## Ordine dei lavori
Regole (salvataggio 274a529, indicato nel compito; `git log` è bloccato per l'area) → `AMBIGUITA.md` → conteggio degli eventi → passo 0. Il passo 0 è fallito con la regola di partenza (77 documenti su 100); la sessione principale ha corretto la regola e solo dopo sono stati calcolati i rendimenti, una volta sola: nessuna modifica al codice o alle letture dopo aver visto i numeri.
Il codice non è ancora salvato in git.

## Come rifare
    python3 -m stock.ricerca.prova_159.controllo_date        # ripetere finché scrive «finito» (con argomento 2 per i 250 eventi)
    python3 -m stock.ricerca.prova_159.controllo_date esito  # correzioni a mano, risultati/controllo_date*.{csv,json}
    python3 -m stock.ricerca.prova_159.verifica_ricerca      # i 24 non trovati riletti per intero
    python3 -c "from stock.ricerca.prova_159 import eventi as E; E.prepara_puliti(rifai=True)"   # circa 100 secondi
    python3 -m stock.ricerca.prova_159.controllo_simboli     # prezzo della società di allora (chiede Alpaca)
    python3 -m stock.ricerca.prova_159.prova                 # versioni, C1, C3, misure; aggiunge righe a varianti.csv
    python3 -m stock.ricerca.prova_159.prova c2              # ripetere fino a «C2 finito»
    python3 -m stock.ricerca.prova_159.prova c4              # ripetere fino a «C4 finito»
    python3 -m stock.ricerca.prova_159.verifiche_prova159

## Verifiche automatiche, esito
1. Nessun dato dal 2025: sì.
2. Lista di fine M-1, stacco almeno 2 giorni prima di P, documento entro P-2, esclusioni applicate: sì (1.075 eventi V1).
3. Conto a mano: AT&T al 30/4/2020, 2,060 $ / 30,47 $ = 6,76%, uguale al programma.
4. Passo 0 con la regola nuova: 75 su 77, limite 0,920; con 70 su 77 il calcolo si rifiuta: sì.
5. V1 rifatta con un secondo programma, evento per evento: uguale su 1.196 giorni.
6. 1/10/2020: un evento (PPL, peso 10%), conto +0,697%, SPY +0,642%.

## Simboli
Con Alpaca (simbolo di allora) su 2.587 eventi di V1 e V2 dopo le esclusioni: 1 solo non confrontabile (LUMN, settembre 2020, cambio di simbolo; non in V1).

## Che cosa è stato riletto a mano
Tutti i casi «non coincide», le frasi dei «coincide», i codici SEC con nomi diversi da Alpaca, 24 «non trovato» con la lettura completa.

## Registro
`varianti.csv`: giri del passo 0, le 5 versioni prima scritte «non eseguite» e poi calcolate, i controlli. Righe solo aggiunte.
