# Prova 247: fusioni pagate in azioni (comprata la società presa, venduta quella che compra)

Scritte il 30 dicembre 2026, prima di ogni calcolo. Parenti (solo i nomi): 70, 77 e 144 «accordi di acquisto per contanti». Domanda diversa: pagamento in azioni a rapporto fisso, con la borsa coperta dalla vendita di chi compra.

## Perché dovrebbe funzionare
Chi ha le azioni della società comprata vende per non portare il rischio che l'accordo salti; chi lo porta incassa lo scarto. Mitchell e Pulvino, Journal of Finance, 2001 (4.750 fusioni 1963-1998, circa 4% l'anno in più, ma legato ai crolli forti);
Baker e Savasoglu, 2002. Studi successivi: lo scarto si è ristretto molto dopo il 2002. Stima: 1-3% l'anno sopra lo SPY, probabilità di passare circa 5% (stima).

## Dati
EDGAR (8-K con voce 1.01, moduli 425, DEFM14A, con l'ora), prezzi e aste di Alpaca dal 2016, `legame.py` e `simboli.py` per chi è uscito dalla borsa. **Casi non contati** (SEC fermata dal blocco): primo passo del ricercatore.

## Universo
Accordi firmati fra due società quotate NYSE, Nasdaq o NYSE American, pagati per almeno il 90% in azioni a **rapporto fisso** (esclusi collari, scelta del socio, rapporti legati al prezzo). Società presa: prezzo almeno 5 $, controvalore mediano almeno 1 milione di $.
Il rapporto si legge dal documento e si salva prima di guardare i prezzi successivi.

## Segnale, esecuzione, quote
* Segnale: ora di accettazione del primo documento con il rapporto. Entrata all'asta d'apertura della seconda seduta dopo, solo se lo scarto (rapporto x prezzo di chi compra - prezzo della presa) / prezzo della presa, alle ultime chiusure note, è almeno 2%.
* Comprata la presa per il 10% del conto, venduto allo scoperto chi compra per rapporto x quantità (azioni intere), al massimo 5 accordi insieme, sopra il 100% SPY, in ordine di arrivo.
* Uscita: alla chiusura dell'accordo (le azioni ricevute coprono il corto); accordo annullato: asta d'apertura dopo la notizia.
* Spese di `stock/README.md`: aste 0 di scarto più 0,0043 $ per azione per lato, tasse sulle vendite, prestito 3%, dividendi, debito 6,75% sui lunghi oltre il 100%, margini.

## Versioni (2)
* **V1 (fissata)**: come sopra. V2: solo scarti che, riportati all'anno sulla durata mediana degli accordi **già chiusi a quella data**, valgono almeno l'8%.

## Lettura scritta prima (tutte le condizioni, su V1, 2016-2024)
1. Rende più dello SPY (rendimento totale, Yahoo) degli stessi giorni con discesa peggiore non superiore.
2. Probabilità di battere lo SPY, tutti e due i numeri almeno 0,80 (`stock/README.md`), con `stock/ricerca/prova_001/esame.py`: `contanti=`, `sharpe_versioni=`, `n_versioni=2`.
3. Segnale rimescolato, 100 giri: stesse date e durate, coppie a caso di società dello stesso settore e grandezza; il criterio del punto 1 passa in al massimo 5 giri.
4. Esame intero (`stock/ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Conto di partenza 10.000 $.

## 2025-2026 (solo dopo esame e revisione)
Stesso codice: più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
Accordi saltati insieme a un crollo (la discesa peggiora rispetto allo SPY); scarti troppo piccoli; pochi accordi in azioni a rapporto fisso.
