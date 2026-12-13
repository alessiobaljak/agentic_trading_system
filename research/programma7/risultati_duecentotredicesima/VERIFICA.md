# Verifica della prova 213 (13 dicembre 2026) - nessun calcolo eseguito

Regole committate: af40ede (13 dicembre 2026). Dati e periodo: sviluppo, nessun dato dal 1 gennaio 2025.

## Ambiguita' che cambiano i numeri (la prova e' FERMA finche' la sessione principale non le chiude)
1. Ingrediente 3 (cambio del funding): «S7 meno la media del funding dei 28 giorni prima dei 7». S7 e' una SOMMA di 7 giorni; la «media»
   dei 28 giorni e' ambigua: (a) media giornaliera (confronta una somma con un valore di un giorno), (b) media giornaliera x 7 (la somma
   settimanale tipica), (c) media delle quattro somme settimanali. (b) e (c) coincidono; (a) no. Cambia i terzi di A e l'ingrediente di B.
2. Variante A, limite del moltiplicatore: «m della posizione = prodotto dei 6 moltiplicatori dei suoi terzi, fra 0,25 e 3». Il prodotto
   di sei valori in {0,5; 1; 1,5} va da 0,0156 a 11,39, non da 0,25 a 3. Va tagliato a [0,25; 3]? O i valori di 0,5/1,5 sono altri? Cambia
   quasi ogni combinazione.

## Letture minori che non cambierebbero i numeri in modo sostanziale (le sceglierei cosi', da confermare)
- Ingrediente 12: media dei risultati grezzi (non divisi per la volatilita'), col lato di allora, ultime 12 posizioni finite (settimane < k).
- Ingrediente 14: chiusura del giorno prima del lunedi' contro la media delle 100 chiusure fino a quel giorno compreso.
- Ingrediente 11: conteggio delle settimane precedenti consecutive con lo stesso lato, senza la settimana corrente.
- Ingredienti a 7/28/30 giorni: giorni lun-7..lun-1 ecc. (stesso schema di `funding_7` e `sigma_30`); funding mancante = 0 come nel pannello.
- Risultato posizione = lato x (R - F) della settimana k (stesse serie di `te.conto`).
- B: primo riallenamento al primo lunedi' con 52 settimane finite di posizioni, poi ogni 4 lunedi' (riallenamento anche in quella ricorrenza 4k).
  Anche questa lettura sposta B (ancora di calendario) ma non il senso; da confermare insieme alle due sopra.
- A: la scelta del lunedi' k usa le settimane k-52..k-1 (settimane finite); i terzi si calcolano su tutte le posizioni (lunghe e corte insieme).
