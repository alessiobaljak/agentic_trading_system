# Prova 147: una quota prima di un raggruppamento che arrotonda all'intero. Risultati (28 dicembre 2026, periodo 2016-2024)

## Riepilogo
**Massimo possibile, non un guadagno atteso** (nessun documento dice che l'intermediario dia l'azione intera; il demo non lo fa).
La versione fissata, V5, vale **51 $ l'anno su 10.000 $ = 0,51 punti sopra lo SPY**: sotto 1 punto. Per la regola di lettura scritta prima, **l'idea si chiude**. Anche V1, la più generosa, resta sotto (91 $, 0,91 punti). Su 40.000 $: V5 0,13 punti, V1 0,23.

## La prova come è scritta (citata)
«Si compra **1 quota** in asta di chiusura dell'ultimo giorno prima dell'efficacia; si vende la quota ricevuta all'apertura della 5ª seduta dopo. Costo: 2% per lato [...] nessuna commissione.» «Il modulo deve essere depositato almeno un giorno intero prima dell'ultimo giorno utile.» Lettura: «sotto 1 punto l'anno in più dello SPY (100 $ l'anno su 10.000 $) nella V5 l'idea si chiude per sempre.» Scala di tempo: a eventi.

## Implementazione
`scarica.py` (ricerca e documenti), `eventi.py` (lettura, `eventi.csv`), `controllo50.py`, `scarica_prezzi.py`, `prova.py` (controllo e conti), `diagnosi.py`, `test_prova147.py`. Nessun commit fatto.

## Eventi
* 5.035 documenti; 693 società con la clausola; per 111 nessun raggruppamento eseguito trovato.
* 773 eventi (società e raggruppamento): 261 tenuti, 512 scartati.
* Scartati dal testo: modulo non depositato in tempo 480 (di cui 240 depositati proprio l'ultimo giorno utile, 132 il giorno di efficacia, 105 dopo); clausola di un altro raggruppamento 17; rapporto non letto 13; contanti al posto delle frazioni 2.
* Scartati ai prezzi: senza prezzo 32; fuori borsa 22; salto non visto 7; vendita oltre il 2024: 2. **Comprati 198.**

| Gruppo (V1, 10.000 $) | Eventi | $ l'anno | Mediana per evento |
|---|---|---|---|
| il testo non dice a che livello si arrotonda | 196 | 90,8 | 3,01 $ |
| titolare effettivo | 2 | 0,5 | 2,21 $ |
| solo depositari | scartati (nessuno arriva ai prezzi) | - | - |

Il guadagno sta quasi tutto dove il testo non dice niente, cioè dove è meno sicuro che il cliente riceva l'azione.

## Dollari per anno di vendita (netti, conto 10.000 $)
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Eventi | 11 | 8 | 6 | 17 | 9 | 3 | 15 | 38 | 91 |
| V1 | 45 | 21 | 58 | 68 | 51 | 13 | 48 | 174 | 344 |
| V5 | 33 | 5 | 32 | 54 | 22 | 13 | 19 | 110 | 176 |

Nel 2016-2024 il guadagno non sta sparendo: cresce col numero dei raggruppamenti. Solo il 2024 supera 100 $ anche nella V5 (e il 2023 per poco). Il 2025 in poi non è stato guardato.

## Versioni (5, più il conto accanto; `varianti.csv`, 10 righe)
| V | Eventi | $ l'anno | Punti (10.000) | Punti (40.000) | Composto meno SPY (10.000) | Mediana $ | t | Prob. batte SPY | Esame | Criterio del proprietario |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 | 198 | 91 | 0,91 | 0,23 | +0,48 | 2,96 | 2,56 | 0,53 | non passa | sì |
| V2 | 198 | 91 | 0,91 (contro contanti) | 0,23 | -11,67 | 2,96 | 7,58 | 1,00 | passa | no |
| V3 | 65 | 53 | 0,53 | 0,13 | +0,29 | 6,27 | 2,53 | 0,52 | non passa | no |
| V4 | 198 | 85 | 0,85 | 0,21 | +0,45 | 2,87 | 2,55 | 0,53 | non passa | sì |
| **V5** | 198 | **51** | **0,51** | **0,13** | +0,28 | 1,05 | 2,53 | 0,52 | non passa | no (discesa peggiore solo ai decimali) |

* V2 (contanti più eventi) «passa» l'esame perché è una serie quasi piatta con piccoli guadagni: rende 2,8% l'anno contro 14,5% dello SPY. Non cambia la lettura.
* V1, V3, V4, V5 sono di fatto lo SPY: beta 1,000, discesa -33,8% contro -33,8%, anni non positivi 2018 e 2022.
* Punti = dollari medi l'anno (tolti gli interessi, 1,2 $ in nove anni) sul conto iniziale. La differenza di rendimento composto è più piccola perché il conto cresce con lo SPY e i dollari no.

## Accanto
* V1: rendimento 14,95% contro 14,47%; 2018 -4,6%, 2020 +18,8%, 2022 -18,0%. V5: -4,8%, +18,5%, -18,1% (SPY -5,0%, +18,5%, -18,2%).
* Nei 83 giorni con SPY sotto -2%: come lo SPY (-3,08%). V2: +0,01%.
* Correlazione di V5 con le promosse: 13 -0,01; 20 0,50; 50 0,65; 56 0,83; 88 0,02; 96 0,65; 116 0,93 (è quella dello SPY).

## Da dove viene il guadagno
* Prezzo medio pagato 0,47 $ a quota (massimo 11,66 $); totale 822 $ in nove anni.
* I 5 eventi migliori (ALT 26 $, HOLO 21 $, VTL 16 $, FGF 16 $, MDR 15 $) fanno l'11% del totale in V1 e il 18% in V5; senza di loro V1 81 $ l'anno, V5 42 $.
* Eventi in guadagno: 100% in V1 (con l'azione intera si perde solo se il prezzo scende più di N volte; il controllo del salto aiuta), 67% in V5.

## Problemi
**Bloccanti**: nessuno.

**Alti**
1. «Massimo possibile» vale solo **dentro le regole scritte**: 480 eventi sono scartati perché la clausola in un 8-K o 6-K arriva troppo tardi (240 proprio l'ultimo giorno utile). Chi leggesse anche le deleghe per l'assemblea (DEF 14A) o i depositi della mattina dell'ultimo giorno avrebbe forse molti più eventi, e la V5 potrebbe superare 1 punto. Non calcolato: sarebbe una versione nuova.
2. Che l'intermediario dia l'azione intera non è provato per nessun intermediario; il testo tace sul livello in 196 eventi su 198.
3. 16,5% di eventi senza prezzo o con dato sbagliato (limite 20%).

## Non verificato
Documenti interi oltre ai pezzi salvati; date di efficacia di Alpaca contro una seconda fonte; che data e rapporto presi da Alpaca fossero pubblici prima dell'acquisto quando il modulo non li dice; corrispondenza simbolo-società con `asof`; la classificazione «fuori borsa»; che a 2% per lato si compri e venda davvero in quei titoli (scarto fra acquisto e vendita, asta di chiusura); i buchi di volume zero; nessuna revisione indipendente.

## Varianti che proporrei (non eseguite)
Nessuna da eseguire ora: la regola di lettura chiude l'idea. Se il proprietario volesse riaprirla, l'unica domanda con un perché è il punto Alto 1 (clausola nota dalle deleghe), da scrivere come prova nuova.

## Domande aperte
1. «Si chiude per sempre» con il punto Alto 1: la sessione principale accetta la chiusura sulle regole come sono scritte?
2. L'aggiunta alle regole porta l'ora 20:15 UTC ma l'orologio della macchina, quando è cominciato il lavoro, segnava le 19:58 del 28/12: va controllata l'ora scritta.

## Letture scelte
Tutte in `AMBIGUITA.md` (1-18). Le due che pesano di più: data di deposito strettamente prima dell'ultimo giorno utile (4; con una seduta in più di anticipo resterebbero 135 eventi su 198); controllo del salto nei prezzi (18).
