# Prova 287: ambiguità chiuse prima di ogni rendimento (31 dicembre 2026, ore 09:50 UTC)

Le regole non citano risultati di altre prove né del 2025-2026. Lettura scelta per ogni punto, la più ovvia.

## Universo e calendario
1. «A fine mese»: l'elenco fatto all'ultima seduta di un mese vale per i segnali (chiusura di T-4) del mese dopo. Primi 1.500 per mediana dei dollari scambiati sui 63 giorni
   (almeno 40 giorni con scambi), fra i titoli con chiusura non corretta sopra 5 $ e una società SEC (`attacca_serie()`). Una serie per società (la più scambiata).
2. Fuori fondi (settori SEC 6221, 6722, 6726 e nomi da fondo), società veicolo (settore 6770 o nome «Acquisition Corp/Co»). I certificati esteri cadono da sé: non depositano 8-K.
3. Il rango 1.500 si conta dopo le esclusioni.

## Data attesa e conti
4. Comunicato = 8-K con la voce 2.02, ora di accettazione portata a New York (file `dati/p184/depositi.parquet`, già in casa: niente scarico dalla SEC). Un 8-K entro 60 giorni
   dal comunicato tenuto prima è un doppione (resta il primo).
5. «Stesso trimestre dell'anno prima»: ogni comunicato tenuto, di data P, dà un evento con T = prima seduta non prima di P + 364 giorni. Se l'anno prima manca, niente evento.
6. «Sbagliata oltre 10 giorni»: giorni di calendario fra T e il primo 8-K 2.02 in [T-45, T+45]; se non ce n'è nessuno e il titolo ha ancora prezzi dopo T+45, conta come errore.
   Si misura sugli eventi nell'universo.
7. «Già uscito prima dell'entrata»: un 8-K 2.02 accettato fra T-45 giorni di calendario e le 16:00 di T-3. L'evento si salta e non entra nei limiti né nella storia.
8. Eventi con T dopo il 31/12/2024: fuori.

## Segnale
9. Azioni scambiate = dollari / chiusura non corretta di `barre_complete` (i dollari sono azioni per prezzo medio del giorno: errore di circa 1%), poi corrette per i soli
   frazionamenti e raggruppamenti dell'elenco di Alpaca (`dati/p285/splits_tutti.json`, tutti i titoli 2016-2024), applicati solo se il prezzo non corretto salta davvero quel giorno.
   Così gli scorpori (che il prezzo corretto confonde) non toccano il volume.
10. Mediana: sedute T-71..T-9 (63), almeno 50 con scambi. «Settimana»: T-8..T-4, tutte e cinque con scambi; altrimenti niente evento.
11. «Ultimi 4 eventi»: gli ultimi 4 eventi validi della società (numero calcolato allo stesso modo, attorno alla loro data attesa), almeno 3, con T precedente; anche quando la
    società non era nell'universo. Deviazione standard con divisore n-1, mai sotto 0,1.
12. «Eventi dei 90 giorni precedenti»: eventi dell'universo già conclusi (uscita avvenuta: reazione o T+10) con l'uscita fra il giorno del segnale meno 90 giorni di calendario e il
    giorno del segnale compreso. Almeno 100, altrimenti niente scambio. Basso: sotto o uguale al 20° percentile; alto: sopra o uguale all'80°.
13. Il conto si misura dal 3 gennaio 2017 al 31 dicembre 2024 (criterio 1): nel 2016 non c'è nessun segnale possibile (servono 3 eventi passati).

## Entrata, uscita, quote
14. Entrata all'asta di chiusura di T-3. Reazione R: primo 8-K 2.02 dopo le 16:00 di T-3; se accettato prima delle 16:00 di una seduta R è quella seduta, altrimenti la seguente.
    Uscita all'asta di chiusura di R, o di T+10 se R manca o è dopo. Senza barra il giorno d'entrata l'evento si perde; senza barra il giorno d'uscita si esce alla prima
    seduta con barra, e se la serie è finita all'ultima chiusura.
15. «Pesi uguali che sommano al lato»: ogni sera il peso di ogni nome aperto su un lato è min(4%, lato/numero di nomi del lato), e tutte le posizioni si riportano a quel peso
    (con le spese del ritocco). Quote calcolate sul conto e sul prezzo della sera prima (noti quando si manda l'ordine).
16. Corti: quote intere (per difetto); chi viene zero non si apre e il suo posto non si ridistribuisce. Comprate: frazioni ammesse (da verificare: Alpaca non accetta ordini d'asta
    frazionari). Anche lo SPY venduto allo scoperto (solo V2) a quote intere; lo SPY comprato a frazioni.
17. Fondo di copertura SPY: in V1 SPY totale = 100% + corte - comprate (effettive); in V2 = corte - comprate; in V3 = 100% + corte.

## Dove sta ogni costo di `stock/README.md` (tutti in `motore.py`, funzione `simula`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | `spese()` sulle vendite di titoli e di SPY |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ | `spese()` |
| 0,0043 $ per azione per lato (aste) | `spese()`, titoli e SPY |
| Scarto 0 nelle aste; accanto, solo informazione, 0,05% sui titoli (0,02% su SPY) | parametro `scarto` |
| Prestito 3% su 360 sui corti, anche SPY corto (accanto: zero) | parametro `prestito` |
| Debito 6,75% su 360 sui lunghi oltre il 100% del conto; il ricavato dei corti non lo riduce | `interesse` |
| Margine minimo ogni giorno (fondi 30%, lunghi 25%, corti 5 $ o 30%; sotto 5 $ 2,50 $ o 100%), chiusura forzata | blocco `margine` |
| Dividendi | prezzi corretti (rendimento totale) per titoli; SPY da Yahoo «Adj Close» |
| Adesioni a operazioni volontarie (100 $) | non si aderisce a nessuna |
| Interesse sui contanti | nessuno incassato; l'esame toglie i buoni del Tesoro (`contanti=`) |
| Titoli difficili da prestare (quota e tasso a lotti di 100) | NON calcolabile sul passato: non esiste il segno di quel giorno; tutti trattati da facili al 3% |
| Scorpori sbagliati di Alpaca | `correggi()` su `c_a` |
| Barre a volume zero | già tolte in `barre_complete` (e si tiene solo dollari > 0) |

18. Aste: prezzo d'asta di chiusura (in casa o scaricato); se manca o dista oltre il 5% dalla chiusura della barra, si usa la barra. Nel segnale rimescolato si usano le stesse regole
    (dove l'asta di quel titolo non è stata scaricata vale la barra).
19. Rimescolato: 500 giri, seme 287+giro; il numero normalizzato si scambia fra gli eventi dell'universo con segnale nello stesso mese; i limiti restano quelli veri di ogni giorno.
    «Passa» = rende più dello SPY con discesa non peggiore.
20. Versioni per lo sconto: V1, V2, V3. Prestito zero, scarto 0,05% e debito compensato dal ricavato dei corti sono solo informazione.

## Controlli sui dati, fatti prima di ogni rendimento (31 dicembre 2026, ore 09:55 UTC)
* Data attesa: 45.127 eventi nell'universo, sbagliati oltre 10 giorni 9,0% (limite 15%): si va avanti.
* 20 eventi a caso nel quinto basso (`casi.py`, seme 287, `casi_287.txt`): **errori di dato 0 su 20**, nessuna correzione. Note: in HIBB i conti sono usciti due settimane dopo la data
  attesa (errore della data attesa, non di dato); AZPN ha cambiato società SEC nel 2023 ma la serie è la stessa; IEP nel periodo di base ha il volume gonfiato da una notizia vera.
* Controllo a mano di media, deviazione e limiti su 3 eventi (`controllo_a_mano.txt`): uguali, usano solo eventi conclusi.
* Salti del prezzo oltre 1,8 volte senza frazionamento nella finestra del segnale: 89 eventi su 36.410 (27 nel basso, 14 nell'alto), lasciati.
