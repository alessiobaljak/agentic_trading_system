# Prova 331 (azioni): vendere dopo i grandi regali di azioni fatti da chi comanda la società
Regole scritte da strategy-scout-azioni il 1° gennaio 2027, prima di ogni rendimento. Solo dati fino al 31 dicembre 2024.
**In fondo alla fila: il conto a mente dice che, anche se lo studio ha ragione, non arriva a battere lo SPY.**

## Perché dovrebbe funzionare, e la fonte
Chi sa che la società va peggio di quanto sembra non può vendere quando vuole, ma può regalare le azioni a una fondazione o alla famiglia quando il prezzo è alto, e scaricare le tasse su quel prezzo. I regali hanno meno regole delle vendite.
* Avci, Schipani, Seyhun e Verstein, «Insider Giving» (Duke Law Journal, 2021; https://corpgov.law.harvard.edu/2022/01/07/insider-giving): oltre 9.000 regali dal 1986 al 2020, circa +6% oltre il mercato nell'anno prima e circa −4% nell'anno dopo.
* Yermack, «Deductio ad absurdum» (Journal of Financial Economics, 2009): i regali dei capi alle fondazioni di famiglia cadono subito prima dei cali.

## Parenti nel registro (solo nomi)
Le prove sulle operazioni dei dirigenti (per esempio 24, 128, 129, 294, 297, 300, 307) guardano acquisti e vendite. Nessuna sui regali (cercati: autori, «regal», «donat», «beneficen», «codice G»). Domanda diversa: il codice G dei moduli 4 e 5.

## Dati (gratuiti e scaricati)
SEC, «Insider Transactions Data Sets» (moduli 3, 4 e 5, un file a trimestre), scaricati i 36 trimestri 2016-2024 in `dati/p331/` con `conta.py`: 43.355 regali distinti per persona e giorno di deposito in 4.161 società.
Con valore (azioni × chiusura del giorno prima del deposito) di almeno 1 milione e prezzo almeno 5 $: 9.835 (società e giorni), da 837 a 1.550 l'anno; di almeno 5 milioni: 4.592. Prezzi `barre_tutte.parquet`, società `legame_tutte.parquet` (per il numero SEC, mai per il simbolo).

## Universo
Società con chiusura non corretta fra 5 e 250 $ e controvalore mediano di 20 giorni di almeno 5 milioni di dollari. Fondi esclusi.

## Segnale (noto alla data di deposito)
Deposito con almeno una riga di codice G di un dirigente, consigliere o socio oltre il 10%, valore dei regali di quel deposito di almeno 1 milione. Il modulo può uscire dopo la chiusura: si agisce il giorno dopo.

## Entrata, uscita, quote
Si vende allo scoperto all'asta di chiusura del primo giorno di borsa dopo il deposito; si chiude dopo 126 giorni di borsa. Copertura: comprato IWM per lo stesso valore venduto, riportate tutte e due le gambe al peso ogni fine mese.
Al massimo 25 posizioni, 4% del conto ciascuna (400 $). Se i segnali superano i posti liberi, vince il regalo più grande rispetto al controvalore giornaliero del titolo. Un titolo già aperto non si riapre.
* **V1 (fissata):** tutto quanto sopra.
* **V2:** solo i regali depositati almeno 30 giorni dopo la data del regalo (nello studio sono quelli col calo più forte).
* **V3:** solo i regali di almeno 5 milioni, tenuta 63 giorni.
La vendita si salta se il titolo è sotto la regola SEC 201.

## Spese (`stock/README.md`)
Tasse SEC e FINRA sulle vendite; 0,0043 $ per azione per lato nelle aste; IWM comprato e venduto in asta allo stesso modo; prestito 3% l'anno; dividendi pagati sui venduti e incassati su IWM. Accanto: prestito zero, cinque volte più caro, senza i titoli oggi non facili.

## Conto a mente
Circa −4% oltre il mercato l'anno su una gamba al 100% = +4 punti lordi, meno 3 di prestito e le spese = circa 1 punto (più gli interessi sui contanti). Lo SPY fa molto di più. Probabilità di passare: sotto 0,01.
**Anno di borsa in forte calo:** venduto e coperto, quindi il risultato non dipende dalla borsa ma da quanto i titoli regalati vanno peggio delle piccole società.

## Capitale di 10.000 $
25 posizioni da 400 $ più IWM; col tetto di 250 $ tutte apribili. Riportare la gamba venduta vera.

## La lettura scritta prima (2016-2024), tutte obbligatorie per la V1
1. Più dello SPY degli stessi giorni con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: stesse date, titoli presi a caso dall'universo di quel giorno; in 100 giri il criterio passa al massimo 5 volte.
4. Esame intero (`ricerca/giudizio.py`): nessun anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

## Nel 2025-2026
Solo dopo PASS del revisore: stesso codice, più dello SPY con discesa non superiore e guadagno netto positivo.

## Cosa la fa fallire
Quasi di sicuro il primo punto (rende troppo poco). Poi: dal 2023 i regali si depositano in due giorni e il trucco della data scelta dopo non c'è più; il calo avviene prima del deposito, dove non si può entrare.
