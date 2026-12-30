# Prova 249: ambiguità chiuse prima di ogni rendimento

Scritte il 30 dicembre 2026 alle 18:17 UTC, prima di scaricare i dati nuovi e prima di calcolare un solo rendimento. Di ognuna si è presa la lettura più ovvia; nessuna alternativa viene calcolata (salvo le voci «per informazione» già scritte nelle regole).

## Dati e universo
1. **Simboli.** Si parte da `simboli_noti()`. Con le barre mensili (grezze) di tutti si tengono i simboli entrati almeno una volta nei primi 1.800 per scambi di un mese; di questi si prendono le barre giornaliere grezze e corrette (quelle già in `dati/` se ci sono, le altre scaricate in `dati/p249/`). Barre a volume zero buttate.
2. **Scambi.** Media di (volume grezzo x chiusura grezza) sulle ultime 63 sedute, chi non ha la barra conta zero; serve la barra del giorno del segnale e chiusura grezza almeno 5 $.
3. **Primo segnale** alla fine del primo mese con 63 sedute di dati Alpaca (aprile 2016, entrata a maggio 2016). Prima il conto è solo SPY, dal 4 gennaio 2016. Ultimo segnale fine novembre 2024; posizioni valutate alla chiusura del 31 dicembre 2024.
4. **Società.** Fuori i fondi quotati (riconosciuti dal nome, come in `dati_comuni.universo_mensile`). La società si prende da `legame.attacca()`; due classi della stessa società contano una volta (la più scambiata). Chi non ha società riconosciuta resta fra le 1.000 come «senza dato».
5. **Settore.** SIC dell'ultimo bilancio depositato fino al giorno del segnale in `dati/conti/` (se non c'è ancora, il primo noto); se non è noto la società resta.
6. **Bilanci.** `LongTermDebtCurrent` e `Assets` (dollari) dall'interfaccia «company facts», con la data di deposito del documento. Usabili i valori depositati fino al giorno del segnale compreso (l'ordine parte la mattina dopo). Si prende la data di bilancio più recente che ha tutte e due le voci; di quella, il deposito più recente.
7. **«Più vecchio di 200 giorni»** si conta dalla data di chiusura del bilancio al giorno del segnale.
8. **Punteggio zero** conta come dato presente (copertura), non entra fra i bassi.
9. **Bassi.** Fra le società con punteggio maggiore di zero, il decimo col punteggio più basso; di quelle le 20 più scambiate. **Alti:** le 20 col punteggio più alto (parità: la più scambiata).
10. **Luce del credito.** Chiusure corrette per i dividendi di Yahoo di HYG e IEF dal 2015; media delle ultime 126 sedute compresa quella del segnale.

## Ordini, quote, spese
11. **Corti e prestabilità.** «Corti solo sui titoli prestabili» si applica prima della classifica: gli alti sono i 20 col punteggio più alto fra i prestabili, così il corto è di 20 titoli come scritto. Prestabile = società ancora quotata con «facile_prestito» vero nell'elenco di oggi; le società non più attive o fuori elenco restano (prestito 3%). È una distorsione: il segno è quello di oggi.
12. **«Senza le società uscite dalla borsa»** (informazione): i loro posti corti restano vuoti.
13. **Ribilanciamento** all'asta d'apertura della prima seduta di ogni mese: SPY al 100% del conto, ogni lungo al 2,5%, ogni corto al 2,5% in quote intere (prezzo grezzo d'asta). Si scambia solo la differenza. Se la luce si spegne si chiudono le gambe all'asta d'apertura.
14. **Prezzo d'asta** ufficiale di Alpaca; se manca, apertura della barra; se il titolo non ha più barre, ultima chiusura (uscita dalla borsa a metà mese: il valore resta fermo fino al ribilanciamento). Un buco di oltre 10 sedute chiude la serie (il simbolo può essere di un'altra società).
15. **Segnale rimescolato:** si mescolano i punteggi fra le società dello stesso mese che hanno il dato; tutto il resto uguale. Semi da 249000 a 249099.
16. **Esame.** Le due probabilità: (a) `confronto_spy.probabilita_di_battere_lo_spy` di `esame(..., contanti=)`; (b) lo sconto per 3 versioni sulla serie differenza strategia meno SPY (senza `contanti=`, perché si cancellano nella differenza). Esame intero: `giudizio(esame(x, spy, contanti, sharpe_versioni, 3))`.
17. **Criterio 1:** rendimento composto più alto dello SPY comprato e tenuto sugli stessi giorni e discesa massima (chiusure) non più profonda. SPY dal file `dati/SPY.csv` (rendimento totale Yahoo).

## Dove sta ogni costo di `stock/README.md`
| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca 0 | nessuna |
| Tassa SEC 20,60 $ per milione venduto | ogni vendita, anni tutti |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | ogni vendita |
| Registro degli scambi 0,000003 $ per azione | ogni acquisto e vendita |
| Aste 0,0043 $ per azione per lato | ogni acquisto e vendita |
| Scarto e slittamento | le regole scrivono 0,05% per lato: su tutto, SPY e IWM compresi (più prudente dello 0 delle aste) |
| Prestito 3% l'anno | sul valore dei corti, giorni di calendario su 360; accanto, per informazione, prestito zero |
| Dividendi | dentro i prezzi corretti (chi è lungo li incassa, chi è corto li paga); lo SPY da Yahoo |
| Debito 6,75% l'anno su 360 | sui lunghi (SPY compreso) oltre il 100% del conto; il ricavato dei corti non lo riduce; accanto, per informazione, compensato |
| Margine | ogni chiusura: corti sotto 5 $ il più alto fra 2,50 $ a quota e 100% del valore; da 5 $ il più alto fra 5 $ e 30%; lunghi 25%, SPY e IWM 30%; sotto il minimo si chiudono le gambe alla chiusura |
| Corti sulle società | fuori i fondi quotati; segno di prestabilità |
| Interessi sui contanti | nessuno sul ricavato dei corti né sulla cassa |
| Quote intere | sui corti; i posti che non si aprono con il 2,5% si contano |

I lunghi sono a quote frazionarie (Alpaca non accetta frazioni negli ordini d'asta: non verificato sul conto).

## Aggiunte scritte alle 20:29 UTC del 30 dicembre 2026 (nessun rendimento calcolato, né prima né dopo)
Scelte di costruzione dell'universo fatte durante la preparazione, guardando solo nomi, prezzi e scambi; la 18 e la 19 e la 20 erano nel codice prima di contare la copertura.

18. **Fondi quotati.** L'elenco in `dati/titoli_alpaca.csv` non ha le borse ARCA e BATS, quindi EEM, HYG, GLD e simili entravano fra le «società». Letto in sola lettura l'elenco completo di Alpaca (`dati/p249/attivita_tutte.csv`); si toglie per nome solo chi non ha numero SEC o settore.
19. **Società tolte per errore** dal filtro largo sul nome (per esempio American Vanguard, Ultra Clean, Ultralife, Ultragenyx): scaricate e rimesse.
20. **Stessa serie sotto due simboli** (nome vecchio e nuovo, per esempio FB e META): stesso prezzo grezzo e scambi entro l'1% nel giorno del segnale; resta quello con la società riconosciuta, e si fa prima di togliere i settori.

**Esito del primo passo:** 325,5 società con il dato in media su 1.000, sotto le 500 delle regole. La prova si ferma: le voci 3 e da 11 a 17 non sono mai state usate per un calcolo.
