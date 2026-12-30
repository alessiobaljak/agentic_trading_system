# Prova 250: ambiguità chiuse prima di ogni rendimento

Scritto il 2026-12-30 alle 19:20 UTC, dopo lo scarico degli archivi della SEC e la tabella dei paesi, prima di calcolare un qualunque rendimento di strategia, segnale o titolo.
Non controllato: che le regole fossero salvate in git prima del calcolo (l'incarico vieta di leggere la storia di git).

## Dati della SEC
1. Moduli: 10-K e 10-K/A. Valori: 4 trimestri, fine periodo = `period` del bilancio, voce standard `us-gaap`, senza co-registrante, senza assi oppure con il solo asse geografico. Più valori uguali per posto: vale `iprx` più basso.
2. Voce: la prima nell'ordine delle regole che ha i membri geografici; il totale è quello della stessa voce, se manca quello della prima voce che lo ha, nella stessa moneta.
3. «Ultimo 10-K»: fra quelli accettati entro le 16:00 del giorno del segnale e non più vecchi di 18 mesi, quello con la fine periodo più recente e poi l'accettazione più recente. Una rettifica conta solo se porta voci di ricavo. Se l'ultimo non ha il dettaglio geografico la società non è ammissibile (non si torna a quello prima).

## Paesi (`paesi.csv`, scritta dal programma `paesi.py` guardando solo i nomi)
4. Stati Uniti, loro stati, città e bacini, e le zone che li contengono (Nord America, Americhe): nessun fondo. «Fuori dagli Stati Uniti», «Nord America senza Stati Uniti», esportazioni: ACWX.
5. Paese con il suo fondo: quello. Paese senza fondo: ACWX (lettura letterale, anche per i paesi europei). Due o più paesi o zone insieme: ACWX; eccezioni: Cina con Hong Kong o Taiwan = MCHI, Europa-Medio Oriente-Africa = VGK.
6. Il resto di una zona («Altra Europa», «Altra Asia») va al fondo della zona; «Altre Americhe» ad ACWX.
7. Totali ed eliminazioni fra settori non sono luoghi: si ignorano. Nomi di attività o generici non riconosciuti: ACWX (come da regole).
8. Sigle di due lettere: codici di paese; se lo stesso bilancio ha almeno due sigle che sono solo di stati americani (TX, NY, FL...), tutte le sue sigle di stato valgono Stati Uniti.
9. Oltre 1,05: prima si tolgono gli aggregati internazionali (NonUs, International, Foreign, Outside, «diversi dagli Stati Uniti»; non quelli «Other»), poi le zone (anche Nord America e Americhe) che contengono un paese elencato; se resta sopra, il bilancio non dà dati. Valori negativi o zero: scartati.

## Universo e segnale
10. Barre: `ricerca/dati/p176d_barre.parquet` (Alpaca giornaliere 2016-2024 di tutte le serie, anche uscite dalla borsa, già in casa: nessuno scarico), senza volume zero, con `correggi()`. Usato come dato, non come risultato di un'altra prova.
11. Società: `legame.impronte` e `legame.scegli` sulle serie di quel pannello (stesso codice, moduli fino al 31/12/2024), poi `legame.attacca()`: il file `legame.parquet` usa i simboli di oggi e perderebbe le società che il pannello tiene col simbolo di allora (BK, MMC, SQ, FISV).
12. «Azione ordinaria americana» = serie legata a una società che deposita il 10-K (negli ultimi 18 mesi), senza fondi, warrant, privilegiate, quote e ricevute estere (dal nome nell'elenco di Alpaca). Sede legale fuori dagli Stati Uniti: resta, se deposita il 10-K.
13. Scambi = media in dollari delle ultime 63 sedute (serve l'intera finestra nel pannello, che parte dal 4/1/2016: primo segnale il 29/4/2016, prima entrata il 2/5/2016); prezzo = chiusura non corretta del giorno del segnale. Una classe per società: la più scambiata. Prima si prendono le 1.000, poi si applica il 20% estero.
14. F = somma su tutti i membri esteri di quota per (fondo meno SPY) del mese. Fondi: Alpaca «all» (confronto con Yahoo in `controllo_dati.json`); SPY: `dati/SPY.csv`. A parità di F vale il simbolo.

## Esecuzione
15. Apertura = apertura della barra del primo giorno del mese dopo, con lo scarto per lato (le regole lo chiedono: non si usano le aste, quindi niente 0,0043 $ per azione). «Le 100 più scambiate» = le prime 100 delle 1.000 alla data del segnale.
16. Lunghi e SPY a frazioni; corti a quote intere (chiusura non corretta della sera prima, conto della sera prima); zero quote = corto non aperto. Si scambia solo la differenza.
17. Titolo senza apertura quel giorno: se nuovo non si apre, se tenuto si chiude all'ultima chiusura. Titolo che smette di avere barre: resta all'ultimo prezzo fino al ricambio (ottimistico per i lunghi falliti).
18. Contanti: nessun interesse sul saldo del conto né sul ricavato dei corti; l'esame toglie i buoni del Tesoro a tutta la serie.
19. Discesa peggiore: dal massimo precedente del conto, compreso il capitale iniziale.

## Le spese di `stock/README.md`: dove sta ciascuna (`prova.py`)
| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca 0 | nessun addebito |
| Tassa SEC 20,60 $ per milione venduto | funzione `conto`, ogni vendita (anche allo scoperto), valore di oggi su tutti gli anni |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | funzione `conto`, ogni vendita |
| 0,000003 $ per azione del listino (registro degli scambi) | non contata a parte: il README dice che le prove tengono il valore FINRA vecchio, più prudente |
| Scarto 0,02% (100 più scambiate e SPY) e 0,05% (altre) | nel prezzo di ogni scambio; 0,05% sulle chiusure forzate |
| 0,10% fuori seduta, 0 nelle aste, 0,0043 $ con le aste | non si applicano: ordini in seduta all'apertura |
| Prestito dei corti 3% l'anno (su 360) | ogni giorno sul valore dei corti; a parte, solo informazione, con 0% |
| Dividendi | dentro i prezzi corretti «all» (incassati sui lunghi, pagati sui corti); SPY da Yahoo |
| Debito 6,75% l'anno su 360 | sui lunghi oltre il 100% del conto; il ricavato dei corti non lo riduce (a parte, solo informazione, compensato) |
| Margini (lunghi 25%, fondi 30%, corti) e chiusura forzata | controllo a ogni chiusura |
| Frazioni e quote intere | punto 16 |
