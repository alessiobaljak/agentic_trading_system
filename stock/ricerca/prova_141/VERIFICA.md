# Prova 141: controllo dei dati (22 dicembre 2026). Prima lettura: non passato; dopo il chiarimento: passato

Programmi: `scarica.py`, `controllo_dati.py`. Tabelle: `risultati/controllo_dati*.csv`. Dati scaricati solo fino al 31/12/2024 (`dati/`).

## Cosa è stato confrontato
Alpaca (rettifica completa e prezzi grezzi, operazioni societarie) contro Yahoo per SPY, SSO, UPRO, DBMF, GLD, BTAL: rendimento totale per
anno, dividendi per anno, frazionamenti, giorni. Soglia delle regole: differenza annua sotto 0,5 punti, «se no fermarsi».

## Anni che superano la soglia (lettura A.1 di `AMBIGUITA.md`)
| Simbolo e anno | Rendimento Alpaca | Rendimento Yahoo | Dividendi Alpaca / Yahoo | Causa |
|---|---|---|---|---|
| DBMF 2019 (dal 8/5) | +1,7% | +10,7% | 0,42% / 8,50% | ad Alpaca manca la distribuzione di dicembre 2019 |
| SPY 2016 | +13,0% | +13,6% | 1,61% / 2,12% | ad Alpaca manca il dividendo del 18/3/2016 (1,05 $) |
| UPRO 2021 | +98,0% | +98,6% | 0,07% / 0,07% | prezzi di fine anno diversi (ultimo scambio contro chiusura ufficiale), non dividendi |
| BTAL 2024 | +12,8% | +12,8% | 0% / 3,37% | manca solo nell'elenco delle operazioni; la rettifica di Alpaca la contiene |

**DBMF, dicembre 2019**: Yahoo segna 2,29 $ con stacco il 27/12 (Alpaca 0,036 $). Il prezzo scende davvero: Yahoo da 27,75 (24/12) a 25,54
(27/12); Alpaca da 27,87 (24 e 27/12, barre senza scambi, ferme) a 25,35 (30/12). Con Alpaca ci sarebbe quindi un falso -9%.

## Cosa torna
* Frazionamenti: identici (SSO 2020 e 2022, UPRO 2018 e 2022; nessuno sugli altri).
* 2020-2024: dividendi e rettifiche di SPY, SSO, DBMF, GLD entro 0,5 punti; oltre la soglia restano solo UPRO 2021 (0,61, prezzo) e
  l'elenco delle distribuzioni di BTAL 2024.
* DBMF 2020-2024: differenza annua massima 0,27 punti. SSO, tutti gli anni: massimo 0,34 punti.

## Altri difetti dei prezzi giornalieri di Alpaca
* DBMF: barre senza scambi 46 nel 2019, 55 nel 2020, 3 nel 2021, zero dopo; 156 giorni con rendimento giornaliero diverso da Yahoo di oltre
  0,5% (48 nel 2019, 85 nel 2020, 22 nel 2021, 1 nel 2022), massimo 8,1% il 30/12/2019. Le aperture differiscono fino al 3,2%.
* Marzo 2020 (13/3): la chiusura di Alpaca differisce da quella di Yahoo di 2,7% su SPY, 2,0% su SSO (17/3), 13,2% su UPRO.
  [Probabile: la barra di Alpaca prende l'ultimo scambio e non l'asta di chiusura.]

## Fondi comuni di tendenza (solo informazione)
Alpaca non li ha e nessuna seconda fonte è stata raggiunta (l'indirizzo pubblico di Nasdaq non ha risposto): **non controllati su due
fonti**. Dentro Yahoo, rettifica contro quota più distribuzioni: differenza massima 0,09 punti (AQMIX 2022). Distribuzioni grandi (AQMIX
2022 11%, PQTIX 2022 13%): senza seconda fonte, un'eventuale distribuzione mancante o doppia non si vedrebbe.

## Dopo il chiarimento della sessione principale
Fonte principale Yahoo; soglia solo su dividendi e frazionamenti 2020-2024. Frazionamenti identici; dividendi nella rettifica entro 0,5 punti
(BTAL 2024 compreso: il dividendo manca solo nell'elenco delle operazioni di Alpaca, il rendimento rettificato differisce di 0,004 punti).
**Passato.** UPRO 2021 (0,61 punti) è uno scarto di prezzo, non di dividendi. Nessun giorno mancante nelle serie usate da `prova.py`.
