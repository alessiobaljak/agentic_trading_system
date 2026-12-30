# Prova 335 (idea 380): il flusso degli acquisti a mercato di tutto il mercato, su Bitcoin ed Ether

Scritta da strategy-scout il 30 dicembre 2026, **prima di ogni calcolo di rendimento**. Richiesta del proprietario: «cerca subito strategie che guadagnano quando F5 perde».
Sigla della prova: **FM2**. Famiglia: flusso degli ordini come segnale nel tempo.

## Perché (scritto prima)
Chi compra o vende «a mercato» ha fretta e paga lo scarto per avere subito la moneta. Sommato su tutte le monete, lo squilibrio fra acquisti e vendite dice se sta entrando o uscendo denaro dal mercato intero. I grandi compratori spezzano gli ordini su più giorni, quindi lo squilibrio di una settimana tende a continuare.
Anastasopoulos, Gradojevic, Liu, Maynard e Tsiakas, «Order flow and cryptocurrency returns» (Journal of Financial Markets; letto qui solo da una sintesi di seconda mano: il flusso mondiale spiega parte dei rendimenti e il suo effetto sui prezzi non torna indietro). Il loro risultato è soprattutto fra monete e nello stesso periodo: **usarlo per prevedere Bitcoin ed Ether nel tempo è un'estensione nostra**.
Chi perde dall'altra parte: chi vende contro un compratore che non ha finito. Rispetto a F5: nelle salite di tutto il mercato il flusso è positivo e la regola è comprata; nei crolli il flusso è negativo e la regola è venduta.

Parenti (solo nomi): 300 (flusso a pronti fra le monete), 9 (acquisti aggressivi fra monete), 254 (previsione da 14 indicatori su Bitcoin ed Ether), 133 (primo flusso di ogni quarto d'ora).
La domanda diversa: **un solo numero per tutto il mercato, nel tempo, su due monete grandi**.

## Dati
* 2021-2024: `research.src.vault.pannello_sviluppo()`, `taker_buy_quote_volume` e `quote_volume` di **tutti i contratti perpetui** (lo studio usa i mercati a pronti: differenza dichiarata). Nessuno scarico.
* 2018-2020 (secondo controllo): candele giornaliere a pronti di Binance (`data.binance.vision`, `data/spot/monthly/klines/`), colonne 8 (volume in valuta di scambio) e 11 (acquisti a mercato in valuta di scambio), per la coppia `BTCUSDT` e le coppie in Bitcoin delle 274 monete della 332, **dal 2017-10 al 2020-12, al massimo circa 9.000 file mensili piccoli**.
  Li scarica la sessione principale (lo scarico della 332 non ha tenuto la colonna degli acquisti, da verificare). Il secondo controllo si fa quando ci sono; la prova 2021-2024 non li aspetta.

## Segnale
* Universo: tutte le monete del pannello comprese Bitcoin ed Ether, escluse le chiavi di `non_monete`, le monete stabili e i contratti su indici.
* `F(d) = somma(2 × acquisti a mercato - volume) / somma(volume)` del giorno d, in dollari (fra -1 e +1).
* `m(d)` = media di F negli ultimi k giorni; `z(d) = (m(d) - media di m negli ultimi 90 giorni) / deviazione standard di m negli ultimi 90 giorni`. I primi 90 giorni del 2021 servono solo a riempire la finestra (o si prendono da fine 2020 se il pannello li ha). Perché 90 giorni: un trimestre, toglie il livello medio degli acquisti che cambia con gli anni.
* Posizione: +1 se `z > 0,5`, -1 se `z < -0,5`, **altrimenti resta com'era**. Perché la fascia: senza, il segno gira di continuo e le spese mangiano tutto; 0,5 deviazioni lascia fuori circa il 40% centrale dei casi.

Tre varianti fisse:
* **A**: k = 1 giorno, deciso ogni giorno.
* **B**: k = 7 giorni, deciso ogni giorno.
* **C**: k = 7 giorni, deciso solo sulla chiusura della domenica.

## Esecuzione, capitale, costi
* Bitcoin 50% ed Ether 50% del conto, tutti e due nel verso della posizione (esposizione 100%). Ordini a mercato all'apertura del giorno d+1; pesi riportati ogni lunedì.
* Conto da 1.000 USDT; minimi 100 USDT Bitcoin, 20 Ether (da controllare). Aggiustamenti sotto il minimo saltati e contati.
* Costi: 0,05% a mercato, scarto 0,01%, funding vero. Nel 2018-2020 funding zero e accanto i costi «di allora» (0,10% e 0,05% di scarto).

## Quanti casi (contati il 30 dicembre, senza rendimenti)
Giorni comprato / venduto e cambi:

| anno | A | B | C |
|---|---|---|---|
| 2021 | 171/194, 35 | 159/206, 13 | 146/219, 7 |
| 2022 | 213/152, 82 | 189/176, 12 | 239/126, 8 |
| 2023 | 162/203, 89 | 171/194, 25 | 182/183, 9 |
| 2024 | 179/187, 95 | 178/188, 27 | 185/181, 19 |

(contati con `z` calcolato dove la finestra c'è; il ricercatore li ricontrolla dopo aver fissato l'inizio.)

## Controlli scritti prima
1. **Una barra di ritardo** (apertura di d+2).
2. **Il motivo è il flusso?** Stesse regole (medie su k giorni, `z` a 90, fascia 0,5) con al posto di F il rendimento medio giornaliero di Bitcoin ed Ether: se il prezzo da solo fa uguale o meglio, il flusso non aggiunge niente. Si riporta la quota di giorni con la stessa posizione.
3. **Il caso**: 200 spostamenti circolari della posizione dentro ogni anno (seme 380), percentile del netto vero.
4. Netto senza le 5 giornate migliori; netto del solo lato comprato e del solo lato venduto.
5. **Quando crolla il mercato**: peggiore giorno, settimana, calo massimo, anche ai prezzi peggiori; le due monete vanno insieme (è una scommessa sola, va scritto); margine usato.

## Esame
* Da sola: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, serie settimanale 2021-2024.
* Come compagna: 80% base e 20% strategia ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `research/programma7/trecentocinquesima.py`, basi lette come in `research/programma7/trecentodiciottesima.py`. Rendimento medio nelle settimane in cui F5 perde più del 5%, meno del 5% e nelle altre.
* Prima di proporre il periodo chiuso la variante promossa deve avere netto positivo sul 2018-2020. Il 2025-2026 resta chiuso.

## Cosa si consegna
Per variante e per anno: netto, lordo, spese, funding, cambi, durata media, quota vinte, vincita e perdita medie, perdite peggiori, i cinque controlli, i due esami. Codice `research/programma7/trecentotrentacinquesima.py`, risultati in `risultati_trecentotrentacinquesima/`.

## Aggiunto dalla sessione principale prima di ogni calcolo
* **I tre gruppi di settimane**: F5 sotto −5%, da −5% a sotto 0, da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Se nel primo gruppo la strategia non guadagna in media, come compagna è un no.
* **Il 2018-2020** si calcola nello stesso giro del 2021-2024 e si riporta accanto, con i costi di allora: una variante con il netto negativo su quegli anni non va verso il periodo chiuso, qualunque sia il resto.
* **Il periodo chiuso**: si apre solo se una variante passa (da sola, o come compagna di almeno una base), ha il 2018-2020 positivo e il revisore dà PASS; stesso codice, una volta sola, la variante con il guadagno di Sharpe più alto. Passa se il netto della strategia da sola è positivo nel 2025 e nel 2026 e, come compagna, se la miscela batte in Sharpe la base da sola e
  la base con il 20% di Bitcoin, con discesa non peggiore della base.
* **Buco del 2022** (backlog P72): pannello com'è; se una variante passa, o manca un solo criterio con una base, si rifà con i giorni pieni prima della revisione.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste. Cancello: la tabella dei casi torna esatta.

1. **Segnale**: finestra di 90 valori con il giorno d, deviazione campionaria; deviazione zero o finestra incompleta = nessun cambio; prima del primo superamento posizione zero; riscaldamento con il 2020, stato portato al 4 gennaio 2021. La C guarda solo lo `z` della domenica.
2. **Universo**: colonne di `non_monete` tolte per intero; rapporto delle somme sulle monete con il dato quel giorno.
3. **Minimi**: 50 USDT Bitcoin e 20 Ether (i valori veri del 6 novembre 2026), quantità arrotondata in giù al passo di 0,001.
4. **Conto**: metà e metà del capitale del momento a ogni cambio e il lunedì, quantità ferme gli altri giorni; funding del pannello sul valore all'apertura; settimana = conto all'apertura del lunedì dopo; 1.000 USDT all'inizio di ognuno dei due periodi. Ritardo = tutto un giorno dopo.
5. **Controlli**: spostamenti sulle posizioni tenute, uno per anno per giro (la C a settimane intere); riferimento sul prezzo = media su k giorni della media dei rendimenti di Bitcoin ed Ether; lato solo comprato o venduto con l'altro fermo; senza le 5 giornate migliori.
6. **Compagna**: media nelle settimane in cui F5 perde più del 5% sopra zero, altrimenti no per tutte e tre le basi.
7. **2018-2020**: tutti i file da agosto 2017 (`research/data/p335`, scaricati: elenco in `trecentotrentacinquesima_scarico.json`, 283 coppie), esclusioni e prezzi della 332, stessi minimi; decide il conto con i costi di allora. Si controllano le impronte; se la finestra non basta all'inizio del 2018, i giorni senza segnale restano fermi e si contano.
8. **Buco del 2022**: se serve rifare, i giorni pieni li dà la sessione principale.
