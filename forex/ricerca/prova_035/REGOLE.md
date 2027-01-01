# Prova 035 - Dentro la fascia difesa dalla banca centrale: dollaro di Hong Kong e corona danese

Scritte il 1° gennaio 2027, prima di ogni calcolo. Dei prezzi 2015-2024 sono stati contati solo gli ingressi, mai le uscite o i rendimenti.

## Perché dovrebbe funzionare
- Due banche centrali sono **costrette** a comprare e vendere per tenere il cambio in una fascia pubblica. Hong Kong: dollaro di Hong Kong fra 7,75 e 7,85 per dollaro, con l'impegno dell'autorità monetaria a comprare e vendere ai due bordi (dal maggio 2005). Danimarca: euro-corona attorno a 7,46038, fascia ufficiale 2,25%, in pratica tenuta molto più stretta. Chi paga: chi deve convertire proprio quando il prezzo è al bordo, e la banca centrale, che non cerca il guadagno.
- Fonti: Hong Kong Monetary Authority, «How does the LERS work?», https://www.hkma.gov.hk/eng/key-functions/money/linked-exchange-rate-system/how-does-the-lers-work/ ; Danmarks Nationalbank, politica del cambio fisso (https://www.nationalbanken.dk). Idea nostra la regola di scambio.
- Parenti (solo i nomi): forex 2 (ritorno alla media fra valute gemelle), forex 19 (rientro dentro le bande). Domanda diversa: qui il ritorno è garantito da chi difende la fascia, non dalla statistica.
- Dichiarato: le due fasce erano pubbliche prima del 2016 e scelte per questo; chi scrive sa che non si sono rotte. Il rischio vero è proprio la rottura (franco 2015). EURCHF ed EURCZK sono escluse perché il loro limite è finito.

## Dati
`dati.minuti` per EURDKK e USDHKD, dal 2015 (storia) al 31 dicembre 2024. Già scaricati, gratuiti.

## Gruppo deciso prima
EURDKK e USDHKD, e basta: il perché riguarda solo loro. USDDKK è escluso (si muove con euro-dollaro, non ha fascia). Si riporta anche ogni coppia da sola.

## Segnale
- Una volta al giorno, alle **14:00 di Londra** (`Europe/London`, con l'ora legale): p = chiusura dell'ultimo minuto prima delle 14:00, se è di non oltre 30 minuti prima; altrimenti quel giorno non si guarda.
- USDHKD: se p >= 7,8400 si **vende**; se p <= 7,7600 si **compra**.
- EURDKK: centro = mediana dei p dei 250 giorni prima (oggi escluso, almeno 200 valori); d = p / centro - 1. Se d >= +0,15% si **vende**; se d <= -0,15% si **compra**.
- Una sola posizione per coppia.

## Entrata e uscita
- Entrata a mercato al primo prezzo dalle 14:01 di Londra (entro 5 minuti).
- Uscita (guardata alla stessa ora, ordine alle 14:01) quando p è tornato al centro: USDHKD a 7,8000 (venduti: p <= 7,8000; comprati: p >= 7,8000); EURDKK quando d ha cambiato segno o è zero.
- Tempo massimo: 120 giorni di scambio.
- Protezione (ordine a stop sempre attivo): USDHKD a 7,8700 per chi ha venduto e 7,7300 per chi ha comprato; EURDKK a 1% dal prezzo d'entrata. Dopo una protezione o un'uscita per tempo non si rientra finché p non è tornato al centro.
- Se manca il prezzo per uscire: al primo prezzo dopo, contando le notti.

## Quote e leva
2,5 volte il conto per coppia, al massimo 5 in tutto. Si riportano la perdita peggiore dentro il giorno e cosa succederebbe con una rottura della fascia del 5% e del 20% a posizioni piene (a 2,5 volte: -12,5% e -50% per coppia). I giorni 7 ottobre 2016, 3 gennaio 2019 e 5 agosto 2024 si riportano; il 15 gennaio 2015 è fuori dal periodo.

## Spese
`spese.differenza`, `spese.scarto` (per 3 nelle finestre delle notizie), ordini a stop come in `forex/README.md`, `spese.notte` per ogni notte.
**Correzione che decide, per Hong Kong**: il tasso ufficiale di Hong Kong è più alto di quello di mercato quando il cambio sta al bordo debole. Per le posizioni **vendute** di USDHKD si aggiunge un costo di 3% l'anno (3/360 per notte, x3 nella notte tripla) oltre a `spese.notte`. Accanto si riporta il conto senza la correzione.

## Versioni (tre)
| Nome | USDHKD vendi / compra | EURDKK distanza |
|---|---|---|
| **V1, fissata** | 7,8400 / 7,7600 | 0,15% |
| V2 | 7,8450 / 7,7550 | 0,20% |
| V3 | 7,8350 / 7,7650 | 0,10% |

Uscite, protezioni e tempo massimo uguali.

## Casi contati (2016-2024, V1)
Ingressi nella zona (non operazioni: con una posizione già aperta non se ne apre un'altra, quindi le operazioni sono meno): USDHKD 40 (da 0 a 14 l'anno); EURDKK 29 episodi (da 0 a 11 l'anno).

## Il conto a mente
Circa 4 operazioni l'anno su Hong Kong x (0,51% - 0,02% di spese) x 2,5 = +4,9%, meno interessi circa -2,5%; circa 3 l'anno sulla Danimarca x (0,15% - 0,02%) x 2,5 = +1%, meno interessi -0,7%. **Circa +2/3% l'anno.**
Come può chiudere ogni anno: il prezzo non può allontanarsi molto, quindi anche un anno storto perde poco; un anno senza ritorni perde però gli interessi.
Probabilità di passare l'esame: circa 8 su 100 (pochi casi: il t da 3 è il punto debole).

## Controlli prima del calcolo intero
A mano: una vendita e un acquisto di USDHKD, una operazione di EURDKK, le notti con la correzione; controllare su alcuni giorni che la differenza di USDHKD ed EURDKK non abbia salti nei dati.

## Esame
Quello di `forex/README.md` con `esame.esame` sulla serie di V1 (con la correzione): netto positivo, nessun anno 2016-2024 in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le tre versioni.

## Cosa deve succedere nel 2025-2026
Stesso codice, V1: netto positivo con tutte le spese, nessuna protezione toccata, Sharpe almeno la metà di quello 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Rottura o allargamento di una fascia; cambio fermo al bordo per mesi con interessi contro; differenza vera più larga di quella misurata; guadagno per operazione troppo piccolo.
