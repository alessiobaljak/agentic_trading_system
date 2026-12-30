# Prova 255: ambiguità chiuse prima di ogni rendimento

Scritte il 30 dicembre 2026 alle 21:16 UTC, prima di scaricare i dati nuovi e prima di calcolare un solo rendimento. Di ognuna si è presa la lettura più ovvia; nessuna alternativa viene calcolata (salvo le voci «per informazione» già scritte nelle regole). Le regole citano solo conteggi di copertura, nessun rendimento.

## Universo (quello già costruito per la 249, riusato senza cambiamenti: `dati/p249/universo.parquet`, matrici `m_*`, barre giornaliere)
1. Si parte da `simboli_noti()`; candidati i primi 1.800 per scambi di un mese. Scambi = media di (volume grezzo x chiusura grezza) su 63 sedute; prezzo grezzo di almeno 5 $ il giorno del segnale.
2. Fondi quotati tolti per nome con l'elenco completo di Alpaca (anche ARCA e BATS); chi ha numero SEC e settore non si toglie per il nome. Stessa serie sotto due simboli (FB e META) e due classi della stessa società contano una volta.
3. Società da `legame.attacca()`; SIC dell'ultimo bilancio depositato fino al giorno del segnale (se manca, il primo noto). Chi non ha società riconosciuta resta fra le 1.000 «senza dato».
4. Primo segnale fine aprile 2016 (63 sedute Alpaca), ultimo fine novembre 2024; il conto parte il 4 gennaio 2016 in solo SPY e si chiude il 31 dicembre 2024.

## Il dato del debito (la sola cosa nuova)
5. Fonte: «company facts» di EDGAR, solo unità USD, tutti i moduli, solo valori depositati entro il 31 dicembre 2024. Si scarica il file unico di tutte le società (`companyfacts.zip`, la stessa fonte, una sola richiesta); se non si può, una società alla volta ogni 2 secondi.
6. «Dal giorno dopo la data di deposito»: al segnale del giorno g si usa solo ciò che è depositato **prima** di g (la 249 usava anche il giorno g: qui la regola lo scrive diversamente).
7. «Vale 200 (400) giorni dal deposito»: giorni di calendario dal deposito in cui il valore in vigore per quel periodo è comparso la prima volta. Un deposito successivo con lo **stesso** valore (confronti) non rinfresca; con un valore diverso è una correzione e vale dalla sua data. In più la fine del periodo non più vecchia di 270 (470) giorni, contati al giorno del segnale.
8. «Il periodo di bilancio più recente»: fra i periodi della voce che hanno anche `Assets` alla stessa data di fine (depositato prima di g). Se quel periodo non è più valido per età, la voce non vale e si passa alla successiva: non si torna a un periodo più vecchio.
9. `Assets`: l'ultimo valore depositato prima di g per la stessa data di fine; deve essere maggiore di zero. Un debito negativo è un errore di compilazione: scartato, contato. Un punteggio oltre 1 non si filtra (le regole non lo dicono): si conta e si guarda.
10. Copertura: media, sui mesi di segnale (aprile 2016 - novembre 2024), delle società su 1.000 con il punteggio. Età del dato = giorni dalla fine del periodo (e, accanto, dal deposito).

## Segnale, ordini, spese (come la 249)
11. «Corti solo sui prestabili» si applica prima della classifica: alti = i 20 punteggi più alti fra i prestabili (segno di Alpaca di **oggi**, distorsione; le società non più attive restano). Parità: la più scambiata.
12. Bassi: il decimo col punteggio più basso fra quelli maggiori di zero, di quelli le 20 più scambiate. Punteggio zero conta nella copertura.
13. Luce: HYG/IEF, chiusure corrette di Yahoo (file già in `dati/p249/`), media di 126 sedute compresa quella del segnale.
14. Ribilanciamento all'asta d'apertura della prima seduta del mese, si scambia solo la differenza; corti in quote intere, lunghi frazionari (che Alpaca accetti frazioni sugli ordini «opg» non è verificato). Se manca l'asta, apertura della barra; se non ha più barre, ultima chiusura; un buco di oltre 10 sedute chiude la serie.
15. «Senza le società uscite dalla borsa» (informazione): i loro posti corti restano vuoti.
16. Rimescolato: punteggi mescolati fra le società coperte dello stesso mese, semi da 255000 a 255099.
17. Esame: le due probabilità sono (a) `probabilita_di_battere_lo_spy` di `esame(..., contanti=)` e (b) lo sconto per 3 versioni sulla serie strategia meno SPY. Accanto, con i giorni efficaci mai sopra i giorni veri. Criterio 1: rendimento composto più alto di SPY (file `dati/SPY.csv`, Yahoo) sugli stessi giorni e discesa massima non più profonda.

## Dove sta ogni costo di `stock/README.md` (in `prova.py`, funzione `corri`)
| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca 0 | nessuna riga (zero) |
| Tassa SEC 20,60 $ per milione venduto | `scambia`, ogni vendita |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `scambia`, ogni vendita |
| Registro degli scambi 0,000003 $ per azione | `scambia`, ogni ordine |
| Aste 0,0043 $ per azione per lato | `scambia`, ogni ordine |
| Scarto e slittamento | `scambia`: 0,05% per lato su tutto, SPY e IWM compresi (come scritto nelle regole, più prudente dello 0 delle aste) |
| Prestito 3% l'anno | ogni giorno sul valore dei corti, giorni di calendario su 360; accanto, informazione, prestito zero |
| Dividendi | dentro i prezzi corretti (lungo incassa, corto paga); SPY da Yahoo |
| Debito 6,75% l'anno su 360 | lunghi (SPY compreso) oltre il 100% del conto; il ricavato dei corti non lo riduce; accanto, informazione, compensato |
| Margine | ogni chiusura: corti sotto 5 $ il più alto fra 2,50 $ a quota e 100%; da 5 $ il più alto fra 5 $ e 30%; lunghi 25%, SPY e IWM 30%; sotto il minimo si chiudono le gambe |
| Conto mai sotto zero | controllo che ferma il calcolo |
| Corti sulle società | fuori i fondi quotati; segno di prestabilità |
| Interessi sui contanti | nessuno |
| Quote intere | sui corti; i posti non apribili con il 2,5% di 10.000 $ si contano |

## Limiti ereditati dai dati della 249
18. Le barre e le aste sono chieste senza `asof` (il README lo chiede per i titoli usciti dalla borsa): la serie è quella che Alpaca dà oggi sotto quel simbolo; la società si decide con `legame` alla data. Da dire nel rapporto.
