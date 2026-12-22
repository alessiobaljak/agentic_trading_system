# Prova 149: biotecnologie che valgono in borsa meno della cassa, risultati (22 dicembre 2026)

## Riepilogo
**Non passa.** Nessuna delle 6 varianti passa l'esame né il criterio del proprietario. La versione fissata (V1) rende +19,4% l'anno
contro +15,2% dello SPY, ma con discesa -50,7% contro -33,7%, t robusto 1,88 (serve 3), 2018 e 2022 non positivi
e probabilità di battere lo SPY 0,41 (serve 0,80). Il periodo chiuso **non si apre** e non è stato toccato.

## La prova come è scritta e scala di tempo
Da `REGOLE.md`: «All'ultima seduta del mese: valore di borsa (prezzo grezzo × azioni) sotto 0,75 volte (cassa + investimenti − passività)
dell'ultimo bilancio depositato da non più di 120 giorni; prezzo almeno 1 $; volume medio di 20 giorni almeno 200.000 $. Ingresso all'apertura
dopo, tenuta 252 sedute o fino all'uscita dalla borsa; una posizione per società; peso min(3%, quota della parte / n). Costi 0,05% di
commissione e 0,25% di scarto per lato.» Decisione mensile, conto giornaliero, sviluppo fino al 31/12/2024.

## Controllo dei dati (prima dei rendimenti, `VERIFICA.md`)
1.020 società legate al simbolo e confermate sui prezzi; copertura 93,0% (uscite 89,1%), sopra la soglia dell'80%.

## Tabella per variante
| Variante | Operazioni | Rendimento annuo sul conto | Discesa peggiore | Sharpe oltre i contanti | t robusto | Anni non positivi (oltre i contanti) | Probabilità di battere lo SPY | Costi annui | Esame | Criterio del proprietario |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 (fissata): SSO 50% + paniere | 333 | +19,4% | -50,7% | 0,69 | 1,88 | 2018, 2022 | 0,41 | 0,54% | non passa | no |
| V2: paniere coperto con XBI corto | 333 | +5,4% | -32,3% | 0,27 | 0,65 | 2016, 2018, 2021, 2022 | 0,11 | 2,26% | non passa | no |
| V3: solo paniere | 333 | +11,0% | -50,3% | 0,47 | 1,13 | 2018, 2021, 2022 | 0,23 | 0,77% | non passa | no |
| V4: V1 con soglia 0,5 | 147 | +16,6% | -42,2% | 0,68 | 1,97 | 2018, 2022 | 0,39 | 0,33% | non passa | no |
| V5: V1 con tenuta 126 | 430 | +20,3% | -49,2% | 0,73 | 2,02 | 2018, 2022 | 0,45 | 0,65% | non passa | no |
| V6: controllo, 1-2 volte la cassa | 940 | +15,2% | -50,5% | 0,55 | 1,55 | 2018, 2022 | 0,27 | 0,63% | non passa | no |
| accanto: V1, -50% sulle uscite sotto 1 $ | 333 | +19,1% | -50,7% | 0,68 | 1,86 | 2018, 2022 | 0,40 | 0,54% | non passa | no |
| accanto: V1, scarto 0,50% per lato | 333 | +18,8% | -50,8% | 0,67 | 1,84 | 2018, 2022 | 0,39 | 0,98% | non passa | no |
| SPY, stessi giorni (2245 sedute, 1/2/2016-31/12/2024) | | +15,2% | -33,7% | 0,77 | | | | | | |

L'esame è su rendimenti oltre i contanti (`prova_001/esame.py`). La probabilità che non sia fortuna contro zero di V1 è 0,97: il conto
guadagna, ma non batte lo SPY per unità di rischio (0,69 contro 0,77).

## Anno per anno
| Anno (rendimento del conto) | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | +18,9% | +68,0% | -24,2% | +76,8% | +23,7% | +22,0% | -32,7% | +36,1% | +30,5% |
| V2 | -1,6% | +22,7% | -15,6% | +40,3% | -0,8% | -1,9% | -8,7% | +13,8% | +10,4% |
| V3 | +1,7% | +41,6% | -16,0% | +58,8% | +24,5% | -4,5% | -22,4% | +24,0% | +15,7% |
| V4 | +17,6% | +32,8% | -6,2% | +31,0% | +27,4% | +20,1% | -12,0% | +30,8% | +16,3% |
| V5 | +19,7% | +52,0% | -13,1% | +73,2% | +28,2% | +18,1% | -34,3% | +42,8% | +33,7% |
| V6 | +27,5% | +55,1% | -24,9% | +62,5% | +36,4% | +15,5% | -39,0% | +25,4% | +21,3% |
| SPY | +17,9% | +21,7% | -4,6% | +31,2% | +18,3% | +28,7% | -18,2% | +26,2% | +24,9% |

## Solo 2022-2024 (informazione; è il periodo con molti casi)
| Variante | Annuo 2022-2024 | SPY | Discesa | SPY | Sharpe oltre i contanti | t robusto | Probabilità di battere lo SPY |
|---|---|---|---|---|---|---|---|
| V1 | +6,2% | +8,9% | -41,7% | -24,5% | 0,22 | 0,36 | 0,42 |
| V2 | +4,7% | +8,9% | -30,5% | -24,5% | 0,13 | 0,20 | 0,37 |
| V3 | +3,7% | +8,9% | -39,2% | -24,5% | 0,15 | 0,22 | 0,38 |
| V4 | +10,3% | +8,9% | -27,8% | -24,5% | 0,34 | 0,59 | 0,50 |
| V5 | +7,9% | +8,9% | -41,6% | -24,5% | 0,27 | 0,44 | 0,45 |
| V6 | -2,5% | +8,9% | -46,1% | -24,5% | -0,06 | -0,10 | 0,24 |

Anche nel periodo favorevole alla regola V1 sta sotto lo SPY. Solo V4 rende di più dello SPY (+10,3%), con discesa peggiore e t 0,59.

## Altre misure
| Variante | Beta | Media nei giorni con SPY sotto -2% (SPY -3,1%) | Posizioni medie / massime | Quota media in azioni | Titolo più grande | Operazioni: media / mediana |
|---|---|---|---|---|---|---|
| V1 | 1,41 | -4,5% | 33,33 / 112 | +41,0% | +9,7% | +22,5% / -10,4% |
| V2 | 0,03 | -0,2% | 33,33 / 112 | +60,9% | +11,9% | +22,5% / -10,4% |
| V3 | 0,62 | -2,1% | 33,33 / 112 | +60,6% | +11,9% | +22,5% / -10,4% |
| V4 | 1,20 | -3,9% | 14,41 / 59 | +24,5% | +10,1% | +28,4% / -16,5% |
| V5 | 1,35 | -4,3% | 22,83 / 87 | +33,7% | +10,7% | +14,8% / -9,7% |
| V6 | 1,53 | -4,8% | 97,89 / 221 | +48,4% | +8,9% | +2,0% / -28,0% |

Correlazione di V1 con le promosse: 13: -0,01, 20: 0,41, 50: 0,56, 56: 0,70, 88: 0,03, 96: 0,55, 116: 0,80.
Segnali: fino al 2021 solo 30-62 società-mese l'anno sotto 0,75 (paniere piccolo per sei anni su nove); 389 nel 2022, 262 nel 2023, 242 nel 2024.
V1 investe in media il +41,0% in azioni, non il 50%. 23 uscite dalla borsa su 333 operazioni. La mediana di un'operazione è negativa
(-10,4%) e la media positiva (+22,5%): il guadagno viene da pochi grandi rialzi.

## Implementazione
`scarica.py` (SEC), `lega.py` (simboli e prezzi), `copertura.py`, `segnali.py`, `frazionamenti.py`, `prova.py`, `verifiche_prova149.py`
(15 passate, 0 fallite) e gli script di controllo `controllo_*.py`. Codice non salvato in git (non richiesto a chi esegue). Nessun caso casuale.

## Varianti provate
Sei dichiarate (V1-V6) più due letture accanto decise prima (`AMBIGUITA.md`, punto 19). Registro `varianti.csv`: 16 righe, perché le 8 sono state
calcolate due volte (vedi sotto). Nessuna variante nuova.

## Variante migliore e vicine
Nessuna passa. La più alta è V5 (tenuta 126: +20,3%, t 2,02, probabilità 0,45), vicina a V1. Il controllo V6 (società non a sconto)
rende +15,2% contro +19,4% di V1: lo sconto sulla cassa aiuta, ma non abbastanza. Coperto con XBI (V2) il paniere rende
+5,4% l'anno con Sharpe 0,27: il grosso del risultato di V1 è il mercato con la leva (beta 1,41).

## Correzione fatta DOPO aver visto i numeri
Il primo calcolo dava V1 +24,0% l'anno (t 2,31, probabilità 0,52; V2 +10,5%, V3 +17,4%, V4 +18,1%, V5 +24,8%, V6 +16,9%). Guardando le
operazioni più grandi è emerso un guadagno falso (AVRO +3.468%): **le barre di Alpaca chieste col simbolo vecchio non applicano il
raggruppamento registrato sotto il simbolo nuovo** (AVRO→TECX 12:1, NLNK→LUMO 9:1, RPHM→OKUR 10:1, ABIO→ORKA 12:1), e altri mancano del tutto.
Corretto in `frazionamenti.py` (9 dalle azioni societarie di Alpaca, 18 salti della notte di almeno 2,5 volte senza volumi, annullati;
`risultati/raggruppamenti_corretti.csv`). Il rendimento scende, l'esito non cambia. I file del primo calcolo sono in `risultati/primo_calcolo/`.
Il controllo dei prezzi scritto in `VERIFICA.md` prima del calcolo non aveva visto il difetto.

## Anomalie e possibili errori di dati
1. **Grave, riguarda altre prove**: barre Alpaca con `asof` o col simbolo vecchio senza il raggruppamento del giorno del cambio di nome (sopra).
   Le prove che usano `adjustment=all/split` per simbolo, o l'archivio della 134, vanno controllate.
2. La rettifica «all» di Alpaca è proporzionale: un dividendo straordinario gonfia il rendimento (PharmAthene 6/2/2017: +159% contro +19%).
3. Le azioni dei moduli sono a volte in unità sbagliate; il flottante dichiarato a volte è 1.000 o 1.000.000 volte il vero.
4. Residuo possibile: raggruppamenti non registrati con salto sotto 2,5 volte o in un giorno di volumi alti.
5. Il criterio dei volumi può annullare un salto vero con pochi scambi (nessun caso noto).

## Limiti
Valore di borsa sulle azioni dell'ultima copertina (aumenti di capitale, fusioni inverse e «warrant prefinanziati» fanno sembrare più a sconto);
cassa vecchia fino a circa 7 mesi; fuori le società estere con 20-F; diritti condizionati dopo le fusioni non contati; dopo l'uscita dalla borsa il
prezzo si ferma all'ultima seduta (−50% su quelle sotto 1 $ cambia V1 di 0,3 punti l'anno).

## Varianti non previste che proporrei (non eseguite)
1. Controllo «SSO 50% + contanti» senza paniere, per misurare quanto aggiunge il paniere.
2. Nessun'altra: con t sotto 2,1 non ci sono ritocchi da cercare.

## Domande aperte
1. Vuole la sessione principale far controllare il difetto dei raggruppamenti (anomalia 1) nelle prove già promosse che usano azioni singole?

## Letture delle regole
Elenco intero in `AMBIGUITA.md` (1-19 scritte prima dei dati dei prezzi; 20-24 dopo il controllo dei dati e prima dei rendimenti; 25 dopo).
