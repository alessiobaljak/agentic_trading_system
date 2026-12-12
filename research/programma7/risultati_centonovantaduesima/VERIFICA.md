# Verifica della prova 192 (12 dicembre 2026)

Regole committate: 0b19e49. Nessuna ambiguita' che cambi i numeri in modo materiale; letture scelte (tutte fissate prima del calcolo):

1. Volume relativo: i 7 giorni sono le righe m-7..m-1 del pannello (m = riga del lunedi'), i 28 giorni prima le righe m-35..m-8. v finito solo se tutti i 35 giorni di
   quote_volume sono finiti e la media dei 28 giorni e' positiva; r7 = close[m-1]/close[m-8]-1 (uguale al composto dei 7 rendimenti giornalieri).
2. Mediana: l'universo e' le monete di `ps["U"]` con v e r7 finiti e volatilita' a 30 giorni positiva (come pesi_banda). Bassa = rango percentuale di v <= 0,5, alta = sopra 0,5
   (con un numero dispari la moneta di mezzo va nella metà bassa). Le due metà non hanno mai monete in comune.
3. «Il 20% della metà»: le bande di pesi_banda (entra 20%, resta fino al 40%) sul rango dentro la metà; la memoria della banda si azzera se la moneta cambia metà (esce dalla lista).
4. Cancello 0: «monete per lato almeno 8» e' descrittivo (si riporta la media e le settimane sotto 8, non si ferma); quota in comune = parte delle posizioni (moneta e segno) di A (e di B)
   presenti nella lista di confronto; F5 = pesi_banda su -funding a 7 giorni, intero universo; G1 non ha liste settimanali comparabili: per G1 solo la correlazione delle serie (57 G1).
   Si ferma solo se la quota con F5 supera 60% in media (A, come scritto «con F5»; B riportata).
5. Beta verso Bitcoin: regressione del netto settimanale sul rendimento settimanale di BTC (colonna di `ps["R"]`). Sharpe dopo F5: intercetta della regressione sul netto di `24 F5` (come la 181).
6. Prime settimane: l'inizio e' il 4 gennaio 2021; le monete senza 35 giorni di volume restano fuori dal lunedi' in questione.
