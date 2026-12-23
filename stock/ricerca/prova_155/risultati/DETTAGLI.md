# Prova 155: dettagli (23 dicembre 2026)

## Riepilogo
Esame non passato da nessuna delle 6 varianti (2018 e 2022 negativi oltre i contanti, t robusto sotto 3, probabilità contro lo SPY 0,27-0,55).
Criterio del proprietario: V1 e V4 sì in entrambi i periodi. Lettura delle regole per V1: «interessante» (vedi la correzione in `../RISULTATI.md`).

## La prova come è scritta e scala di tempo
`../REGOLE.md`: «P(m) = penultimo giorno di borsa del mese»; «z(m) = resto(m) diviso la deviazione standard dei resti di quella stima»;
«V1: z > +0,5: e = 0,5; z < −0,5: e = 1,5; altrimenti 1»; lettura: «interessante solo se V1 passa il criterio del proprietario sia sul 2016-2024
sia sul 2019-2024 e rende più di V6». Scala: mesi (V5: settimane); conto giornaliero su 252 giorni.

## Implementazione
`scarica.py`, `controllo_dati.py`, `controllo_fonti.py`, `prova.py`, `verifiche_prova155.py`, `diagnosi.py`. Codice non salvato in git.
Seme 155. Serie in `rendimenti_giornalieri.csv`, `z_mensile.csv`, `z_settimanale.csv`.

## Varianti provate
6 dichiarate, ognuna sui periodi 2016-2024, 2019-2024, 2010-2015; più 9 misure accanto (SSO 0,02% per le 6, ordine il giorno dopo, le due
letture alternative). Registro: `../varianti.csv`, 90 righe: due giri identici nei numeri, il secondo con il criterio corretto. Nessun errore.

## Risultati: misure accanto (nessuna giudica)
| Misura | 2016-2024 | 2019-2024 |
|---|---|---|
| V1, SSO 0,02% | 15,32% | 17,54% |
| V1, ordine alla chiusura del giorno dopo | 15,61% (−33,7%) | 18,34% (−33,7%) |
| V1, pesi riportati solo quando e cambia | 15,28% | 17,48% |
| V6 togliendo la media | 13,10% (−26,3%) | 14,44% (−26,3%) |
| Mesi di V1 a 0,5 / 1 / 1,5 | 5 / 91 / 12 (media 1,03; 29 cambi) | 3 / 60 / 9 (media 1,04) |
| Correlazione di z con VIX / variazione VIX / rendimento del mese | −0,01 / +0,26 / −0,24 | −0,03 / +0,22 / −0,17 |
| Permutazioni di V1: percentile annuo / Sharpe | 75,3 / 75,5 | 49,5 / 50,9 |
| Permutazioni: mediana / 95° dell'annuo | 14,53% / 16,37% | 17,49% / 20,12% |
| V1 marzo-aprile 2020 (SPY) | −1,41% (−1,37%) | uguale |
| V1 senza marzo-aprile 2020 (SPY) | 15,79% (14,89%), discesa −25,3% (−24,5%) | 18,33% (17,94%), idem |

2010-2015 (dentro il campione dell'autore): V1 14,9% con −17,3% contro SPY 12,9% e −18,6% (criterio sì, t 2,66); V2 14,3%; V3 12,7%; V4 15,1%;
V5 11,0%; V6 8,7%. Per anno: `per_anno.csv`. V1 meno SPY, punti: 2010 +0,1; 2011 +8,9; 2012 +2,7; 2013 −5,6; 2014 −0,6; 2015 +5,0; 2016 +6,6;
2017 0,0; 2018 −0,8; 2019 +2,4; 2020 +6,4; 2021 −1,8; 2022 −0,9; 2023 −1,0; 2024 −2,4. Marzo-aprile 2020 di tutte: `marzo_aprile_2020.csv`.

## Variante migliore e vicine
Per rendimento V4 (solo in più: 15,8% / 18,6%), ma non è la fissata e ha quota media 1,06-1,09 (più SPY in media). V3 (solo in meno) rende meno
dello SPY: ridurre quando si compra al rialzo non ha aggiunto niente dal 2016. V2 (continua) sotto lo SPY. V5 (settimane) molto sotto.

## Cosa regge
Il segnale batte il controllo col solo prezzo (V6) in tutti i periodi; le quote sono quelle pubblicate allora; un giorno di ritardo e il costo di
SSO non cambiano l'esito; 2016-2024 e 2010-2015 sopra lo SPY.

## Cosa non regge
Vantaggio piccolo e in calo (dal 2021 sotto lo SPY), concentrato in pochi mesi (`diagnosi.txt`, aggiunta dopo aver visto i numeri); fuori campione
uguale alla mediana delle permutazioni: il +0,36 del 2019-2024 è quello di chi ha in media 1,04 di SPY. Discesa «non peggiore» solo perché nel
2020 la quota era 1.

## Anomalie e possibili errori di motore o dati
* Confronto delle discese in virgola mobile: `discesa >= discesa_spy` senza tolleranza dà «no» a parità. Lo stesso confronto è in altre prove
  (per esempio `prova_142/prova.py`, `prova_151/prova.py`): da controllare dalla sessione principale.
* `esame.py`: il rapporto fra varianze supera 1 (t più alto di quello con i giorni veri); qui non cambia esiti.
* QID e SDS nel 2006: quote con due decimali di migliaia (errore fino a 1%); pesa solo sulla stima iniziale.

## Varianti non previste che proporrei (non eseguite)
Nessuna che valga, a mio giudizio, con questi numeri.

## Domande aperte
1. La discesa uguale a quella dello SPY conta come «non peggiore»? L'ho letta di sì (è la lettera). Se no, la lettura è «non interessante».
2. Si manda al revisore una prova il cui vantaggio fuori campione è +0,36 punti l'anno e al 50° percentile delle permutazioni? La regola scritta
   dice sì; l'apertura del periodo chiuso la decide la sessione principale.

## Letture delle regole scelte
`../AMBIGUITA.md` (A1-A14), fissate prima del calcolo. Aggiunta dopo: parità di discesa entro 0,000000001.
