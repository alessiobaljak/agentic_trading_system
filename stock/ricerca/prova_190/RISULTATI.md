# Prova 190: comprare dopo che un grande socio ha venduto un blocco con un collocamento

## Riepilogo
**Senza dati: la prova si è fermata prima dei rendimenti.** Le regole chiedono almeno 60 eventi l'anno e 500 in tutto nell'universo. Gli eventi
sono **439** e **7 anni su 9 stanno sotto 60** (solo 2018 con 60 e 2021 con 75 arrivano al minimo). Non è stato calcolato nessun rendimento: né
le 4 versioni, né lo SPY, né l'esame, né i rimescolati. Non si sa quindi se l'idea guadagni o no.

## La prova come è scritta, e scala di tempo
Regole intere in `REGOLE.md`. La frase che ferma: «Copertura minima: almeno 60 eventi l'anno e 500 in tutto nell'universo; almeno 85% degli eventi
con simbolo e prezzo. Sotto: «senza dati», ci si ferma.» Scala: un giorno, eventi, 2016-2024, niente dopo il 31/12/2024.

## Implementazione (nessun salvataggio in git, come richiesto)
| File in `stock/ricerca/prova_190/` | Cosa fa |
|---|---|
| `scarica.py` | elenco dalla ricerca a testo pieno della SEC e testo utile dei documenti |
| `classifica.py` | riconosce i collocamenti di soli soci con sottoscrittore e prezzo |
| `eventi.py` | ora di accettazione, simbolo, prezzi, universo, un evento ogni 5 sedute |
| `controlli.py`, `diagnosi.py` | campioni da leggere, conteggi |
| `conto.py`, `prova.py` | il conto, le 4 versioni, l'esame e i rimescolati: **scritti ma mai eseguiti sui dati** |
| `test_prova190.py` | 6 test brevi, tutti passati (il conto è provato solo su dati finti) |

Dati intermedi (256 MB) in `stock/ricerca/dati/p190/`. Punti non chiari e scelte: `AMBIGUITA.md`.

## Varianti provate
Nessuna eseguita. In `varianti.csv` ci sono le 4 versioni (V0-V3) segnate «NON ESEGUITA: senza dati».

## I controlli, con i numeri
**Documenti.** Ricerca 2016-2024: 8.030 risultati, 8.023 documenti principali, 8.022 scaricati (uno non si scarica: 0001493152-24-036567).
Validi 769; dopo «un evento ogni 5 sedute» 764.

| Perché scartati | Documenti |
|---|---|
| nessun sottoscrittore | 2.949 |
| preliminari (senza prezzo) | 1.641 |
| vende anche la società | 662 |
| privilegiate o ricevute di deposito | 602 |
| obbligazioni | 568 |
| vendite al mercato a poco a poco | 309 |
| nessun socio venditore in copertina | 159 |
| quote di società in accomandita | 133 |
| non dice che la società non riceve i soldi | 119 |
| altro (senza prezzo, non azioni comuni, vendita a termine, fondi) | 111 |

**Controllo 1 (superato).** Letti copertina e passi chiave, non le pagine intere (limite dichiarato).
* 50 validi a caso: **49 buoni** (minimo 45). Il dubbio è Alteryx 2017: la società concede al sottoscrittore un'opzione su azioni nuove sue.
* 30 scartati a caso: **1 era buono** (massimo 3): LifeStance 2024, il prezzo sta in una tabella con un'intestazione non riconosciuta.

**Controllo 2 (copertura: non superata).**
| Anno | Documenti dopo il raggruppamento | Nell'universo | Senza simbolo o prezzi | Fuori universo | Quota con prezzo |
|---|---|---|---|---|---|
| 2016 | 90 | **48** | 11 | 31 | 81% |
| 2017 | 105 | **47** | 12 | 46 | 80% |
| 2018 | 102 | 60 | 10 | 32 | 86% |
| 2019 | 59 | **42** | 5 | 12 | 89% |
| 2020 | 63 | **40** | 5 | 18 | 89% |
| 2021 | 112 | 75 | 12 | 25 | 86% |
| 2022 | 47 | **25** | 2 | 20 | 93% |
| 2023 | 98 | **45** | 10 | 43 | 82% |
| 2024 | 88 | **57** | 9 | 22 | 86% |
| Totale | 764 | **439** (minimo 500) | 76 | 249 | 85,2% (minimo 85%) |

Fuori universo: 231 per scambi sotto 10 milioni, 18 per prezzo sotto 5 $. Blocchi grandi (V3): 378 documenti.
Distanza fra data del prezzo di vendita e accettazione (letta in 438 eventi su 439), in giorni di calendario: -1: 1; 0: 10; 1: 114; 2: 249; 3: 4;
4: 53; 5: 7. Di solito quindi il documento arriva due giorni dopo il prezzo.

**Controllo 3.** Entrate con la chiusura dopo l'ora di accettazione: 439 su 439 (59 nello stesso giorno). Ultima entrata 13/12/2024. Nessun
documento né prezzo dal 2025 è entrato.

## Il «senza dati» regge?
| Conteggio nell'universo | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | Totale |
|---|---|---|---|---|---|---|---|---|---|---|
| Regole applicate | 48 | 47 | 60 | 42 | 40 | 75 | 25 | 45 | 57 | 439 |
| Più la frase «underwriters» (991 documenti in più, 2 validi) | 48 | 47 | 60 | 42 | 40 | 76 | 25 | 45 | 57 | 440 |
| Caso generoso: anche 763 scartati con un socio venditore e un prezzo da 5 $ | 72 | 76 | 81 | 76 | 79 | 118 | **38** | 69 | 89 | 698 |

* La scelta di cercare «underwriter» al singolare non cambia niente.
* Il caso generoso **non è la prova**: mette dentro emissioni della società, rivendite senza sottoscrittore e titoli non ordinari. Anche così il
  2022 resta a 38, sotto 60. Non è un tetto matematico: i documenti con il prezzo non leggibile e quelli fuori dalle due frasi non ci sono.

## Risultati per versione, variante migliore, SPY, rimescolati, condizioni della V0
Non calcolati (fermata prima dei rendimenti). Nessun numero di operazioni e nessun guadagno per operazione.

## Anomalie e possibili errori nei dati
1. **Simbolo riusato: Alpaca dà la storia del proprietario di oggi.** `COR` oggi è Cencora, non CoreSite: i collocamenti di CoreSite hanno i prezzi
   di un'altra società (certo nel 2018 e nel 2020: vendita a 111,91 contro chiusura 81,83). `WTW` oggi è Willis Towers Watson, non Weight Watchers
   (69 contro 155,37). Almeno 4 eventi su 439. Il legame con i moduli 3/4/5 è usato anche da altre prove (184, 70 bis, 72 bis): **da controllare
   dove si usa**. Il confronto fra prezzo di vendita e chiusura precedente li trova solo quando i due prezzi sono lontani.
2. Chiusura prima del documento contro prezzo di vendita: fuori da 0,85-1,15 in 6 eventi su 439 (mediana 0,99).
3. Il riconoscimento dei documenti è fatto con schemi di testo: ha errori (1 su 30 negli scartati, con un campione così piccolo l'incertezza è larga).

## Varianti non previste che proporrei (non eseguite)
Sono prove nuove, con regole nuove da scrivere prima; nessun rendimento è stato guardato, quindi il periodo chiuso resta intatto.
* Abbassare i minimi di copertura (per esempio 400 in tutto e nessun minimo per anno), dicendo prima che gli anni magri contano poco.
* Universo più largo (scambi da 5 milioni invece di 10): recupererebbe parte dei 231 esclusi, con spese più alte sui titoli sottili.
* Fonte che arriva prima del prospetto (annuncio del prezzo con il modello 8-K o il comunicato), per non entrare due giorni dopo il prezzo.

## Domande aperte
1. La prova resta «senza dati», o si vogliono regole nuove con minimi più bassi?
2. Il simbolo riusato va messo fra le trappole e controllato nelle prove che usano i moduli 3/4/5?

## Letture delle regole scelte
Elenco completo in `AMBIGUITA.md` (punti 1-28).
