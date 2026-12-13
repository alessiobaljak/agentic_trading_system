# Prova 15: il premio del mese del dividendo, risultati (13 dicembre 2026)

## Riepilogo
Esito secondo l'esame scritto prima: **NON promettente**. Nessuna delle 3 varianti passa; tutte hanno rendimento netto negativo (-1,7%, -1,3%, -2,3% l'anno),
t robusto fra -0,8 e -1,6, beta vicino a zero (-0,06/-0,07, quindi in pari come voluto). Senza costi il rendimento è circa zero (0,5%, 0,9%, 0,0% l'anno):
l'effetto del mese del dividendo non si vede nei dati 2017-2024 sulle 500 azioni più scambiate. Il periodo chiuso non è stato toccato.
Non è un giudizio di credibilità (lo dà il revisore).

## La prova come è scritta e scala di tempo
Citazione: «Si comprano le azioni che hanno staccato un dividendo nello stesso mese l'anno prima e si vendono allo scoperto quelle che non l'hanno fatto: in pari».
«Lunghi: tutti gli "attesi"; corti: tutti i "non attesi"; pesi uguali dentro ogni lato (0,5 e 0,5). Entrata alla chiusura dell'ultimo giorno di M−1, uscita
alla chiusura dell'ultimo giorno di M.» Scala di tempo: una decisione al mese (rendimenti giornalieri netti sul 2017-2024, 252 giorni l'anno). Regole: `REGOLE.md`;
letture scelte: `VERIFICA.md` (scritto prima di calcolare i rendimenti).

## Implementazione
`prova.py` (calcolo), `scarica.py` (date di stacco), `test_prova015_dati.py` (2 controlli, passano). Commit: non committato (richiesta della sessione principale).
Fonte delle date di stacco: **Alpaca, corporate actions (`cash_dividend`, `ex_date`)**, gratis; dati in `stock/ricerca/dati/p15_dividendi_alpaca.csv.gz`.
Il file `date_stacco.csv` richiesto dalle regole non è stato scritto come copia (21.737 righe, 800 simboli su 1.472 dell'universo): il file sopra è lo stesso dato;
si può copiare se serve. Quota con almeno uno stacco: 800/1.472 = 54%; fra i titoli vivi a fine 2024 56% (728/1.299), fra quelli usciti 42% (72/173).
**Il 2015 non c'è in Alpaca** (nulla prima del 2016): vedi anomalie.

## Varianti provate (3 in totale, registro `varianti.csv`)
Variante 1 tutti; variante 2 solo pagatori regolari (due anni); variante 3 finestra ritardata di un mese. Il registro ha **6 righe**: le prime 3 sono la prima
esecuzione (la serie partiva dal 30 dicembre 2016 e il costo d'entrata creava un «anno 2016» di un solo giorno col solo costo: errore mio di costruzione,
trovato prima di leggere il verdetto); le ultime 3 sono la riesecuzione con il costo d'entrata sul primo giorno tenuto. Le misure principali sono quasi identiche
(es. variante 1: Sharpe -0,40 in entrambe). Contano le ultime 3. Nessun parametro è stato cambiato fra le due esecuzioni.

## Risultati (dopo i costi; anni = giorni di borsa/252)
| Variante | Inizio | Giorni | Rend. annuo (media×252) | Discesa più grande | Sharpe | t robusto | Prob. non fortuna | Costo medio annuo | Beta | Alfa annuo (t) | Prob. di battere lo SPY |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 tutti | 2017-01 | 2.012 | -1,7% | -21,4% | -0,40 | -1,15 | 0,13 | 2,26% | -0,07 | -0,7% (-0,47) | 0,0002 |
| 2 regolari | 2018-01 | 1.761 | -1,3% | -15,9% | -0,32 | -0,83 | 0,20 | 2,26% | -0,06 | -0,4% (-0,26) | 0,002 |
| 3 ritardata | 2017-02 | 1.992 | -2,3% | -21,4% | -0,54 | -1,58 | 0,06 | 2,26% | -0,06 | -1,3% (-0,88) | 0,00002 |

Sharpe dello SPY tenuto sugli stessi giorni: 0,85 / 0,77 / 0,84. Il «costo» comprende commissioni, tassa SEC e prestito 3% (circa 1,5% l'anno solo il prestito).
Giorni in guadagno 46%/47%/46%. Anni solari: variante 1: 2017 -3,6%, 2018 -2,6%, 2019 -2,1%, 2020 -10,3%, 2021 +6,3%, 2022 +6,9%, 2023 -5,8%, 2024 -2,6% (6 anni su 8 negativi).
Variante 2: 2018 -1,7%, 2019 -2,0%, 2020 -9,6%, 2021 +7,0%, 2022 +5,8%, 2023 -6,2%, 2024 -2,7%. Variante 3: 2017 -4,4%, 2018 -2,5%, 2019 -0,7%, 2020 -10,2%, 2021 +4,6%, 2022 +6,0%, 2023 -5,7%, 2024 -5,5%.
I 5 anni peggiori della variante 1: 2020, 2023, 2017, 2018, 2024. 2020-2024 a parte: Sharpe -0,22 (v.1), -0,24 (v.2), -0,42 (v.3), rendimento -1,1%, -1,1%, -2,2%.
Senza costi (Sharpe, rendimento): v.1 0,12 e +0,5%; v.2 0,22 e +0,9%; v.3 0,00 e 0,0%. Lunghi: mediana 112 titoli (min 46); corti: mediana 373 (min 333) nella v.1.
Con t robusto a 65 ritardi: -1,13 / -0,80 / -1,49. Probabilità con più famiglie (N=10, solo accanto, non ufficiale): 0,00 / 0,01 / 0,00. Giorni efficaci 2021/1730/2200.
La variante 3 (controllo): senza costi è a zero, quindi non c'è un'altra stagionalità nascosta; anche lei non passa.
Il tratto «tutti gli anni positivi» e t da 3 sono lontanissimi; il t da 3 con 96 mesi era l'ostacolo, qui nemmeno si avvicina (come previsto, la soglia non è cambiata).

## Variante migliore e sensibilità
La «migliore» per Sharpe è la 2 (-0,32), cioè comunque negativa e peggiore dello SPY: non c'è una variante promettente. Le tre varianti vicine danno
lo stesso segno (netto negativo, lordo vicino a zero), quindi l'esito non dipende dalla scelta.

## Anomalie e possibili errori di motore o dati
1. **Alpaca non ha dividendi prima del 2016**: la variante 2 parte a gennaio 2018 e la 3 a febbraio 2017 (invece di gennaio 2017); l'esame della 2 è su 7 anni.
2. I titoli usciti dalla borsa hanno meno stacchi registrati (42% contro 56%): può essere vero (pagano meno) o dato mancante; un titolo senza stacco registrato diventa «non atteso» (corto). Effetto sul risultato non misurato.
3. Il 54% dell'universo non ha alcuno stacco; i lunghi sono pochi (mediana 112) rispetto ai corti (373): il corto è in gran parte non-pagatori (spesso titoli di crescita): la prova di fatto è anche «pagatori contro non pagatori».
4. 184 righe duplicate (stessa data di stacco due volte): contano una. Il prestito 3% fisso per ogni corto è una stima prudente (titoli facili da prestare costano meno), e pesa circa 1,5% l'anno.
5. Nessun errore di motore trovato. Il costo d'entrata del primo giorno è stato spostato al primo giorno tenuto (vedi sopra).

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte. Una sola nota: la versione originale dello studio usa i dividendi regolari (esclusi i speciali) e rendimenti non pesati per dimensione su tutti i titoli, non sulle 500 più scambiate; è un'altra prova, non una variante.

## Domande aperte
1. Si vuole un controllo dei dividendi di Alpaca su un secondo dato (Yahoo) per i titoli usciti dalla borsa, per capire se i 42% sono veri? (Non cambierebbe l'esito: il lordo è zero.)
2. Il file `date_stacco.csv` va copiato nella cartella della prova (ora vive in `stock/ricerca/dati/p15_dividendi_alpaca.csv.gz`, ignorato da git)?

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (punti 2, 4-13): 2015 mancante, serie 2 e 3 più corte, dividendi speciali compresi, «13 mesi di storia» con censura a sinistra al 4 gennaio 2016, pesi alla deriva
con conto composto, costo pieno su ogni cambio con aliquota del mese entrato, titoli usciti dalla borsa congelati, prestito 3%/365 per giorni di calendario, costo d'entrata sul primo giorno tenuto.
