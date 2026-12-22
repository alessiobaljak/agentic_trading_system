# Prova 143: le offerte di riacquisto con la precedenza ai pacchetti sotto 100 azioni (vantaggio del conto piccolo), regole scritte prima, 22 dicembre 2026

## Perché
Nelle offerte delle società sulle proprie azioni (moduli SC TO-I), se le adesioni sono troppe tutti vengono tagliati in proporzione, ma spesso non chi possiede meno di 100 azioni e le consegna tutte: la SEC lo permette (sec.gov/rules/1996/12/odd-lot-tender-offers-issuers) e i testi lo scrivono («odd lots»). Un fondo grande non può sfruttarlo: è un premio riservato ai piccoli, con attesa di settimane e poco legame con la borsa. Comprende gli scambi di azioni per separare una controllata (per esempio Johnson & Johnson e Kenvue, 2023). Mai provata (la 23 guarda i riacquisti annunciati, la 66 le acquisizioni in contanti). Forum: thecobf.com/forum/topic/8531-odd-lot-tenders.

## Primo passo: controllo dei dati (prima di ogni guadagno)
Elenco di tutti i moduli SC TO-I e SC TO-I/A 2016-2024 dagli indici di EDGAR (www.sec.gov/Archives/edgar/full-index/; documenti immutabili, con data e ora di accettazione: salvati nel loro giorno). Il 22/12 www.sec.gov risponde 200 e la ricerca nel testo trova 1.495 moduli con «odd lot» (comprese le modifiche). Tenere solo azioni quotate in borsa (fuori fondi non quotati e obbligazioni). Leggere dal primo modulo: prezzo o forchetta, scadenza, precedenza ai pacchetti piccoli, condizioni. Controllo a mano di 50 offerte a caso: almeno 90% lette giuste, se no fermarsi. Simbolo preso dal testo, barre chieste ad Alpaca una per una (anche società uscite, trappola 47); contare le offerte senza prezzo (più del 20%: «non misurabile»).

## Regole
* Segnale: primo modulo depositato il giorno d con la precedenza scritta. Si compra all'apertura di d+1 solo se il prezzo è sotto il prezzo minimo dell'offerta di almeno la soglia. 99 azioni per offerta.
* Si consegna accettando il prezzo deciso dalla società: incasso = prezzo finale dichiarato nella modifica dopo la scadenza, pagato 5 sedute dopo la scadenza. Offerta ritirata o condizione non avverata: si vende all'apertura dopo l'annuncio. Proroghe seguite.
* Scambi fra azioni: si compra la società madre, si vendono le azioni ricevute all'apertura del primo giorno in cui sono in conto.
* Spesa di adesione: 100 $ per offerta (Alpaca, docs.alpaca.markets/us/docs/voluntary-corporate-actions). Offerta presa solo se il guadagno al prezzo minimo supera la spesa.
* Conto base 40.000 $; soldi liberi ai contanti nelle V1-V4.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | offerte in contanti, sconto almeno 1% |
| V2 | offerte in contanti, sconto almeno 3% |
| V3 | solo scambi fra azioni (sconto offerto) |
| V4 | V1 e V3 |
| V5 | SPY 100% più V4 (a debito 6,75%) |
| V6 | SSO 40% + SPY 20% (stessa esposizione dello SPY) e 40% libero per V4 |

Accanto (solo informazione): V4 e V5 senza i 100 $ (altro intermediario) e con conto da 10.000 $; guadagno medio per offerta con intervallo. Controllo: stesse società, data d'ingresso spostata di 120 sedute prima. Versione **fissata ora** per il periodo chiuso: **V5**. Prima del demo va verificato che Alpaca trasmetta la precedenza ai pacchetti piccoli (i suoi documenti non lo dicono).

## Periodo, esame, costi, consegne (come le prove 134-139)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, **non ridotto dal ricavato dei corti** (accanto, solo informazione, la versione compensata); corti: prestito 3%, dividendi pagati, niente fondi quotati nei corti sulle società, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
