# Prova 358. Vendere allo scoperto dopo le consegne dei fondi ai soci. Risultati (2016-2024)

## Riepilogo
**La versione fissata A non passa. Esame intero: no (netto non positivo; t robusto -0,90 sotto 3; probabilità con lo sconto 0,02; anni in perdita 2017, 2018, 2019, 2020, 2023, 2024).** Neanche B e C passano. Il 2025-2026 non si apre.

| Condizione della A | Numero | Soglia | Esito |
|---|---|---|---|
| Rendimento l'anno contro SPY | -3,15% contro 14,41% | più dello SPY | no |
| Discesa più grande contro SPY | -57,5% contro -33,7% | non peggiore | no |
| Probabilità di battere lo SPY (Sharpe) | 0,001 | 0,80 | no |
| Probabilità sulla serie differenza, con lo sconto | 0,004 | 0,80 | no |
| Anni in perdita oltre gli interessi | 6 | 0 | no |
| t robusto | -0,90 | 3 | no |
| Probabilità con lo sconto | 0,024 | 0,80 | no |
| Segnale rimescolato: giri che passano il criterio | 0 su 200 | al massimo 10 | sì |
| A contro la mediana dei giri | -3,15% contro -2,24% (sotto la A il 40% dei giri) | la batte | no |

Con i giorni efficaci tagliati ai giorni veri: t -0,87; probabilità di battere lo SPY 0,001. Non cambia niente.
Nessuna delle quattro informazioni accanto (prestito 0% e 15%, solo titoli oggi facili, debito compensato) cambia l'esito.

## La prova come è scritta
`REGOLE.md`: moduli 4 con righe J e note di consegna ai soci; vendita all'apertura dopo il deposito; A 63 sedute e 20 posti da 5% con copertura IWM; B 20 sedute e 10 posti da 10%; C come A a metà peso con lo SPY al 100% sotto.

## Implementazione
`casi.py` (segnale e filtri), `conto.py` (conto giorno per giorno), `prova.py` (versioni, esame, rimescolato), `AMBIGUITA.md`, `SCARICO.md`, `varianti.csv`. Dati in `stock/ricerca/dati/p358/` (`j/`, `casi.csv`; esiti completi in `tmp/esiti.json` e `tmp/rimescolato.csv`). Nessun salvataggio in git.

## Casi
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Totale |
|---|---|---|---|---|---|---|---|---|---|---|
| Casi | 54 | 73 | 67 | 60 | 79 | 142 | 102 | 60 | 49 | 686 (333 società) |
| Aperture A | 42 | 53 | 47 | 46 | 64 | 71 | 69 | 42 | 35 | 469 |
| Aperture B | 50 | 61 | 59 | 55 | 71 | 91 | 80 | 54 | 41 | 562 |
| Posti medi occupati A (su 20) | 8,3 | 12,8 | 12,6 | 11,1 | 15,0 | 18,6 | 16,5 | 11,6 | 8,7 | |

Minimo di casi rispettato (350 in tutto, 25 l'anno). Chi ha scritto le regole aveva 54, 64, 144, 57 nei suoi quattro anni; qui 54, 60, 142, 60: la differenza viene dai punti 2, 3 e 6 delle ambiguità e dal calcolo dei filtri.
**Controllo del suo codice**: nessun filtro usa dati successivi al deposito, tranne l'ordine dei doppioni (poteva tenere il deposito più tardo; corretto). Il legame serie-società di `legame_tutte.parquet` è costruito su tutto il periodo (tipo: forte 575, confermato 82, solo simbolo 29). Il suo codice scartava la sola nota con parole escluse invece del modulo (13 casi in più). I 31 simboli del modulo diversi da quelli della serie sono quasi tutti cambi di nome.

**Dieci casi nuovi letti a mano** (nessuno dei venti già letti): BGC 2016 (Cantor ai soci), ACIA 2018 (Matrix), AVROBIO 2019 (SV Life Sciences), PagerDuty 2019 (Accel), Astronics 2020 (società a responsabilità limitata ai suoi membri), UiPath 2021 (Accel), Procore 2023 due volte e 2024 (ICONIQ), Samsara 2023 (General Catalyst). **Dieci su dieci sono consegne ai soci.** Cantor e Astronics non sono fondi di capitale di rischio; Procore di ICONIQ torna in tre casi.

## Risultati per versione
| | A (fissata) | B | C | SPY stessi giorni |
|---|---|---|---|---|
| Operazioni | 469 | 562 | 469 | |
| Rendimento l'anno | -3,15% | 6,25% | 10,52% | 14,41% |
| Discesa più grande | -57,5% | -23,7% | -36,5% | -33,7% |
| Sharpe su 252 giorni (oltre i contanti) | -0,15 (-0,29) | 0,50 (0,36) | 0,63 (0,53) | 0,84 (0,73) |
| Mesi in guadagno su cento | 50,9 | 57,4 | 60,2 | 71,3 |
| t robusto (con giorni veri) | -0,90 (-0,87) | 1,14 (1,07) | 1,84 (1,57) | |
| Probabilità con lo sconto | 0,02 | 0,49 | 0,68 | |
| Probabilità di battere lo SPY / sulla differenza | 0,001 / 0,004 | 0,12 / 0,06 | 0,23 / 0,03 | |
| Conto finale da 10.000 $ | 7.503 | 17.245 | 24.555 | |
| Scarto, tasse, prestito, debito ($) | 407, 11, 1.282, 0 | 1.478, 40, 1.691, 0 | 400, 11, 1.256, 2.836 | |
| Interessi incassati ($) | 673 | 1.665 | 0 | |
| Venduto medio / massimo | 60% / 106% | 46% / 105% | 30% / 49% | |
| Comprato più venduto massimo | 210% | 209% | 201% | |
| Posti pieni / già aperta / calo 10% / limite 200% | 39 / 158 / 4 / 15 | 46 / 58 / 4 / 16 | 44 / 154 / 3 / 16 | |

Chiusure forzate per margine: nessuna. Il massimo sopra il 200% viene dai prezzi su posizioni già aperte.

## Per anno (guadagno del conto, %)
| Anno | A | B | C | SPY | Contanti |
|---|---|---|---|---|---|
| 2016 | 4,7 | 13,1 | 14,7 | 12,0 | 0,3 |
| 2017 | -14,6 | 2,9 | 10,2 | 21,7 | 0,9 |
| 2018 | -11,4 | -5,1 | -12,0 | -4,6 | 2,0 |
| 2019 | -6,2 | -5,5 | 24,9 | 31,2 | 2,1 |
| 2020 | -33,1 | -1,6 | -4,4 | 18,3 | 0,4 |
| 2021 | 31,9 | 52,1 | 44,3 | 28,7 | 0,1 |
| 2022 | 37,1 | 22,1 | -6,0 | -18,2 | 2,0 |
| 2023 | -2,6 | -5,7 | 21,5 | 26,2 | 5,2 |
| 2024 | -14,3 | -4,2 | 12,2 | 24,9 | 5,1 |

**Anni in perdita contati col guadagno composto oltre gli interessi**: A gli stessi 6; **B sono 5, non 4** (si aggiunge il 2020); **C sono 3, non 2** (si aggiunge il 2020).

## Accanto, senza decidere
Scarto del titolo dal fondo IWM per caso aperto della A (negativo = il titolo scende di più):

| Sedute dopo l'entrata | casi | media | mediana | errore tipico |
|---|---|---|---|---|
| 1 | 469 | -0,10% | -0,09% | 0,14 |
| 1-5 | 469 | -0,43% | -0,51% | 0,35 |
| 6-20 | 465 | -1,12% | -1,50% | 0,64 |
| 21-63 | 459 | +1,94% | -0,86% | 1,34 |

Media del titolo nelle operazioni della A +2,45%, mediana -1,05%, in calo il 51%. Le perdite maggiori: ARVN +280% (ott 2020 - gen 2021), RKLB +179%, RBRK +128%.

## Sensibilità (informazione, non versioni)
| | annuo | discesa | t | anni in perdita |
|---|---|---|---|---|
| A prestito 0% / 15% | -1,40 / -9,87 | -54 / -68 | -0,5 / -2,5 | 6 / 7 |
| A solo facili oggi (317 operazioni) | -4,33 | -51 | -1,7 | 5 |
| B prestito 0% / 15% | 7,88 / 0,68 | -20 / -38 | 1,5 / -0,1 | 4 / 6 |
| B solo facili oggi (374) | -0,35 | -31 | -0,5 | 6 |
| C prestito 0% / 15% | 11,42 / 6,70 | -36 / -37 | 2,0 / 1,2 | 2 / 3 |
| C solo facili oggi (318) | 10,25 | -35 | 1,8 | 2 |
| C debito compensato | 12,66 | -36 | 2,2 | 2 |

Segnale rimescolato (A): 200 giri, mediana -2,24% l'anno (5% più basso -7,84, 95% 2,85), discesa mediana -47%. I giri aprono di più (554 posizioni contro 469, venduto medio 72% contro 60%), perché ogni caso, anche ripetuto, riceve una società diversa: il confronto con la mediana non è a parità di esposizione. Sacco per caso: mediana 499 società.

## Anomalie e possibili errori
* Nessun errore trovato nei motori o negli strumenti comuni. Nessun comando fermato.
* Entrata e uscita sui prezzi delle barre giornaliere, non sulle aste ufficiali.
* 6 posizioni della A chiuse prima del tempo (serie finita o senza barre): chi passa fuori borsa non ha il prezzo d'uscita. 10 aperte a fine 2024, valutate alla chiusura.
* Lo scarico copre tutti i 36 trimestri 2016-2024: nessuno è mancato.
* Il codice non è stato rivisto da altri.

## Versioni provate
Tre (A, B, C), una volta sola ciascuna, registrate in `varianti.csv` con 12 righe di sola informazione e 1 del segnale rimescolato (16 righe).

## Versioni non previste che proporrei
Nessuna: qualunque ritocco scelto ora nascerebbe da questi numeri.

## Domande aperte
1. Il punto 1 del segnale, «distribut», «partners» o «members»: si è seguito il codice (distribut e uno fra partners e members: 686 casi). Alla lettera sarebbero circa 772 casi. La lettura larga non è stata eseguita: va bene così?

## Non verificato
Prestito vero e disponibilità dei titoli di allora; prezzi d'asta; completezza delle cedole di Alpaca (controllata solo su tre titoli, due con cedole); la data del primo 424B4 può essere di un aumento di capitale; solo 30 casi letti a mano su 686.

## Letture delle regole
Tutte in `AMBIGUITA.md` (chiuse alle 02:42 UTC, la 23 alle 02:45, prima di ogni rendimento).

## Fatti per la scheda
* Gli archivi trimestrali dei moduli 3, 4 e 5 della SEC (2016-2024) si scaricano in pochi minuti a 1 richiesta ogni 2 secondi, e gli indici trimestrali `full-index/.../master.gz` danno la data di ogni 424B4 dal 1994.
* Nei moduli 4 la stessa consegna in natura è spesso ripetuta da più moduli, anche in giorni diversi: i doppioni vanno tolti ordinando per data di deposito, non per numero del deposito.
