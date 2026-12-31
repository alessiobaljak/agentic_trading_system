# Prova 300: le lettere di richiesta di chiarimenti della SEC, quando diventano pubbliche

Scritta il 31 dicembre 2026, prima di ogni rendimento e prima di scaricare le lettere.

## Perché dovrebbe funzionare
La SEC scrive alle società con domande sui bilanci e pubblica lo scambio solo settimane dopo la chiusura, senza annuncio: pochi lo leggono. Fonte: Dechow, Lawrence e Ryans, «SEC Comment Letters and Insider Sales», The Accounting Review
91(2), 2016: i dirigenti vendono prima della pubblicazione quando il tema è il modo di contare i ricavi, e il titolo perde fra l'1% e il 5% nei 50 giorni dopo (letto solo nel riassunto trovato in rete; il campione è da controllare
sull'articolo). Paga chi compra o tiene senza aver letto. È un dato mai usato nella ricerca.

## Parenti (solo nome e domanda diversa)
* 27 (allarmi nei documenti, moduli 8-K): là avvisi della società, qui le domande della SEC.
* 25 e 286 (testi dei bilanci), 244 (avviso di ritardo), 295 (dubbio del revisore): altri documenti.

## Dati (gratuiti, SEC) e condizione zero
* Elenchi di EDGAR, moduli `UPLOAD` (lettera della SEC) e `CORRESP` (risposta della società). Ritmo: al massimo 1 richiesta ogni 2 secondi, programma generico.
* **Condizione zero, da controllare prima di tutto**: la data che EDGAR scrive sul modulo è quella della lettera, **non** quella in cui diventa pubblica. Serve la data di pubblicazione (prima strada: l'elenco del giorno di EDGAR in cui
  il modulo compare). Lo scout **non l'ha verificato**: la sua richiesta di prova è stata fermata da un blocco del sistema. Se la data di pubblicazione non si trova, la prova si ferma e lo si scrive: usare la data della lettera vuol dire
  guardare nel futuro.
* Testo: risposte `CORRESP` in pagina web, che riportano le domande; le lettere in PDF dove serve.
* Prezzi: `barre_complete.parquet` e `attacca_serie()` (`ricerca/serie_complete.py`), con `rettifiche.correggi()`; SPY totale da `ricerca/dati/SPY.csv`; IWM da Alpaca.
* Casi: non contati. Se la V1 ha meno di 300 eventi fra 2016 e 2024, o meno di 15 in un anno, la prova si dichiara non misurabile prima di guardare i rendimenti.

## Segnale
Un evento per ogni scambio (la stessa revisione): il primo giorno in cui una sua lettera è pubblica, se lo scambio riguarda un bilancio annuale o trimestrale e nel testo c'è il tema dei ricavi («revenue recognition», «ASC 605»,
«ASC 606»). Il segnale è noto la sera del giorno di pubblicazione.
Universo: azioni ordinarie americane, chiusura non corretta almeno 5 $, valore scambiato mediano delle 60 sedute almeno 5 milioni di dollari; esclusi fondi e società veicolo; segno di prestabilità di Alpaca riportato quando c'è.

## Entrata, uscita, quote
* Venduto allo scoperto all'asta di chiusura della seduta dopo la pubblicazione; ricomprato all'asta dopo 50 sedute (la finestra dello studio).
* Ogni posizione 5% del conto, al massimo 20 (100%), quote intere. IWM comprato per lo stesso valore dei corti. Contanti con gli interessi.
* Serie che finisce durante la tenuta: ultima chiusura disponibile.

## Spese (`stock/README.md`)
Commissione 0; tasse SEC e FINRA sulle vendite; 0,0043 $ per azione per lato in asta; prestito 3% l'anno; dividendi pagati sui corti; margine di Alpaca (30% per lato, chiusura forzata sotto il minimo). Accanto, solo come informazione, prestito zero e
scarto dello 0,05% per lato. Riportare quante posizioni non si aprono con 10.000 $ (posizione da 500 $).

## Versioni (tre, fissata la V1)
* **V1 (fissata)**: tema dei ricavi, 50 sedute.
* V2: ogni scambio su un bilancio con almeno due lettere della SEC, qualunque tema, 50 sedute.
* V3: la V1 solo se nelle 60 sedute prima della pubblicazione i dirigenti hanno venduto più di quanto hanno comprato (moduli 4, depositati prima del segnale).

## La lettura scritta prima
1. Criterio del proprietario: la V1 rende più dello SPY degli stessi giorni con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`: solo le versioni di questa prova).
3. Segnale rimescolato, 100 giri: stesse date di entrata, società a caso fra quelle dello stesso universo. Il criterio 1 passa al massimo 5 volte.
4. Esame intero (`ricerca/giudizio.py`): **nessun anno del 2016-2024 in perdita**, col guadagno contato oltre gli interessi sui contanti; t robusto da 3; probabilità da 0,80. Conto di partenza 10.000 $.

## Nel periodo chiuso (solo se passa tutto e il revisore dice PASS)
Stesso codice, V1. Passa se rende più dello SPY degli stessi giorni con discesa non superiore e guadagna oltre gli interessi sui contanti.

## Cosa la fa fallire
La data di pubblicazione che manca; pochi casi; un anno in cui i titoli venduti salgono più di IWM; il guadagno che c'è anche con società a caso.

## Stima onesta prima del calcolo
L'effetto dello studio è piccolo: al conto, se riesce, pochi punti l'anno sopra i contanti, quindi è difficile battere lo SPY. Probabilità di passare l'esame intero: intorno a 2 su 100. È un giudizio dello scout, non una misura.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Condizione zero, come si controlla**: l'elenco giornaliero di EDGAR (`https://www.sec.gov/Archives/edgar/daily-index/AAAA/QTRn/form.AAAAMMGG.idx`) porta i moduli nel giorno in cui sono stati diffusi. Si confronta su 30 lettere prese a caso la
  data dell'elenco con quella scritta sul modulo: se sono sempre uguali, la data di pubblicazione non si ricava e la prova si ferma. Il giorno utile è quello dell'elenco; il segnale vale dalla sera di quel giorno.
* Gli elenchi si scaricano con un programma `.py` della cartella della prova (i comandi larghi di ricerca sono bloccati), si tengono solo le righe `UPLOAD` e `CORRESP` e il resto si cancella.
* **Conteggio prima dei prezzi**: se la soglia dei casi non c'è, la prova si dichiara non misurabile senza scaricare né calcolare altro.
