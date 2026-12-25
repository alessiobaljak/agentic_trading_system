# Prova 187: risultati (25/12/2026). FERMATA DAI CONTROLLI: nessun rendimento calcolato

**Esito: tre controlli su quattro falliscono (1, 2 e 3). Per le regole ci si ferma.** Non è stato calcolato né guardato alcun rendimento o
segnale; il modello della notte non è stato rifatto, le mensili e i rimescolati non sono stati eseguiti. La V0 non è «passata» né «bocciata»:
la prova non si è potuta giudicare. Niente dopo il 31/12/2024 è stato letto.

## La prova come è scritta, e scala di tempo
Regole in `REGOLE.md` (V0 notte 2018-2024; V1, V2, V3 mensili 2016-2024). «Controlli prima di ogni rendimento (se uno fallisce, ci si ferma)».
Letture scelte prima del calcolo: `AMBIGUITA.md` (30 punti).

## Versioni
| Versione | Rendimento annuo, discesa, contro SPY e base, anni, t, probabilità | Esito |
|---|---|---|
| V0 (notte, 176 V2 + 4 colonne) | non calcolati | non eseguita |
| V1 (mensile, 21 sedute) | non calcolati | non eseguita |
| V2 (mensile, 252-21) | non calcolati | non eseguita |
| V3 (mensile, rincorsa) | non calcolati | non eseguita |

Condizioni 1-5 della V0: **non valutate**. Basi (176 V2, momento del settore, SPY): non calcolate. Rimescolati: non eseguiti.
Registro: `risultati/varianti.csv` (4 righe, «non eseguita»).

## Controllo 1, copertura: FALLITO (la soglia del segnale, in ogni anno)
Quota delle righe in %. «Voce 1» = la società ha un testo usabile nella lista del mese prima (soglia 70); «segnale» = almeno 5 gemelli (soglia 60).

| Anno | partenza: legata | voce 1 | **segnale** | completo: legata | voce 1 | **segnale** |
|---|---|---|---|---|---|---|
| 2016 | 86,7 | 80,0 | **34,0** | - | - | - |
| 2017 | 82,1 | 74,9 | **28,4** | - | - | - |
| 2018 | 83,1 | 75,5 | **28,3** | 84,8 | 75,5 | **27,9** |
| 2019 | 83,1 | 75,2 | **27,2** | 84,4 | 75,3 | **26,5** |
| 2020 | 83,4 | 76,0 | **25,8** | 84,9 | 76,1 | **23,7** |
| 2021 | 82,2 | 73,4 | **25,1** | 83,4 | 73,0 | **23,4** |
| 2022 | 84,1 | 76,0 | **28,8** | 85,2 | 75,4 | **28,6** |
| 2023 | 84,6 | 77,4 | **28,4** | 85,7 | 76,8 | **27,6** |
| 2024 | 85,2 | 77,5 | **27,3** | 86,0 | 77,0 | **27,3** |

* La voce 1 passa nelle due tavole. Nell'universo mensile il 2016 fa 65,8 (sotto 70: in gennaio-marzo manca o è corta la lista); dal 2017 sta fra 70,3 e 76,0.
* Il segnale non arriva alla metà di quanto chiesto. Fallirebbe anche contando solo le righe con il testo (circa 36%).
* Perché: con il 2% delle coppie una società che ha gemelli ne ha in media 25-29, ma molte non ne hanno 5 di un altro settore: le somiglianze
  si ammucchiano dentro lo stesso settore e in pochi gruppi. Nelle righe con testo, circa due su tre restano senza lista.
* File: `risultati/copertura.csv`, `risultati/mesi_partenza.csv`, `risultati/mesi_completo.csv`.

## Controllo 2, estrazione della voce 1: FALLITO (39 giusti su 50, ne servono 45)
* 50 documenti (seme 187) riscaricati: 50 su 50 danno le stesse parole salvate. Lettura a mano in `risultati/campione_voce1.csv` (colonne `giusto`, `difetto`).
* 11 sbagliati. **Difetto di `ricerca/scarica_bilanci.py`** (`parte`, espressioni `INIZIO` e `FINE`): scambia i **rimandi dentro il testo**
  («see Item 1A. Risk Factors», «Item 1. Business - ...») per titoli. La voce si taglia al primo rimando o comincia a metà. Verificato su
  Expedia, Radian e Meritor: subito dopo il taglio il testo dell'attività continua (per Expedia e Radian con la concorrenza).
  In un caso («Item 1.A.») succede il contrario e i rischi restano dentro.
* Con una lettura larga (sbagliati solo quelli che cominciano a metà o comprendono i rischi: 5) sarebbero 45: la lettura scritta prima chiede
  inizio e fine giusti, quindi 39.
* Lo stesso metodo estrae le parti R e D per la prova 25 bis: **va controllato anche lì** (non l'ho fatto).
* Voci 1 non trovate per anno (2015-2024): 3,8 3,6 3,6 3,5 3,6 3,3 3,2 2,9 3,1 3,0 % (`risultati/voci_mancanti.csv`).

## Controllo 3, buon senso sui gemelli a fine 2019: FALLITO (5 liste sensate su 20, ne servono 15)
| Società | Gemelli | Primi 5 | Sensata |
|---|---|---|---|
| MSFT | 7 | F5, IBM, Vonage, Insight, Equinix | sì |
| NVDA | 5 | Adobe, Microsoft, Oracle, Cadence, Synopsys | sì |
| JPM | 22 | Goldman, Raymond James, American Express, Stifel, Ameriprise | sì |
| UNH | 16 | CVS, DaVita, HCA, Addus, Labcorp | sì |
| PFE | 11 | CVS, Cigna, Boston Scientific, Insulet, Carlyle | sì, al limite |
| V | 32 | Capital One, Evolent, Bank of America, Travelers, Apollo | no |
| WMT | 47 | Nu Skin, Assurant, Evolent, NetApp, Danaher | no |
| KO | 46 | Clorox, Danaher, NetApp, Milacron, Sailpoint | no |
| AAPL, AMZN, TSLA, NFLX, XOM, HD, DIS, BA, CAT, DAL | 0 | nessuno di un altro settore | no |
| GOOGL, FB | - | simbolo non legato a una società | no |

* Senza il settore di mezzo, per molte società note non resta nessuno: i loro simili hanno lo stesso codice. Quando ne restano in quantità (Walmart,
  Coca-Cola) sembrano legati da parole generiche.
* Il legame simbolo - società della 184 non riconosce le rinominate (Facebook ha oggi il simbolo META nelle barre) né Alphabet classe A: difetto già
  dichiarato dalle regole della 184.
* File: `risultati/controllo_liste_2019.csv`.

## Controllo 4, settore: passa
Fra le coppie sopra soglia, lo stesso codice a due cifre è il 44,3% (partenza) e 46,5% (completo) contro 5,1% e 5,4% fra tutte le coppie: 8,7 volte il caso.
Le parole riconoscono l'attività; il problema è cosa resta dopo aver tolto il settore. File: `risultati/controllo_settori.csv`.

## Cosa non è stato fatto
Il «primo passo» della V0 (rifare la V2 e ritrovare le previsioni), le 4 colonne, i modelli, le ceste mensili, le basi, le correlazioni per rango,
l'esame, i rimescolati. `scarica_aste.py` non è stato usato.

## Implementazione
`gemelli.py` (liste di fine mese), `controlli.py` (1, 3, 4), `campione.py` (2), `test_prova187.py` (3 prove, eseguite: 3 passate, fra cui il coseno
dei gemelli di JPMorgan rifatto a mano). Intermedi in `dati/p187/` (15 MB). Commit: non letto (storia di git bloccata); niente commit fatti.

## Varianti non previste che proporrei (non eseguite, servirebbe una prova nuova con regole scritte prima)
1. Prima di ogni altra cosa, correggere l'estrazione della voce 1 (la sessione principale: titoli veri contro rimandi) e riscaricare i testi.
   Da sola difficilmente porta il segnale dal 27% al 60% (stima, non verificata).
2. Gemelli con la soglia calcolata società per società (per esempio i 20 più simili fuori settore), invece di una quota unica di coppie.
3. Tenere dentro anche i gemelli dello stesso settore a due cifre (è lo studio originale, che usa tutti i vicini), con la base di settore accanto.
La 2 e la 3 nascono dopo aver visto la copertura (non i rendimenti): va scritto nel registro.

## Domande aperte
* La 187 si chiude come «non eseguibile come è scritta» o la sessione principale vuole una 187 bis con regole nuove?
* Chi corregge `scarica_bilanci.py`, e la 25 bis usa testi estratti con lo stesso difetto?
