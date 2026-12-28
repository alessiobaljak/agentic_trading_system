# Prova 210: gli scambi di azioni con lo sconto, comprati negli ultimi giorni, al posto dello SPY (4 versioni)
Regole scritte il 28/12/2026 alle 14:15 UTC dalla sessione principale, prima di ogni calcolo.

## Idea e chi paga
Quando una grande società vuole staccare una controllata offre ai suoi soci uno scambio: per 100 $ di azioni della madre dà circa 107,50 $ di azioni della controllata (sconto 7%), fino a un tetto. Le richieste sono quasi sempre troppe e vengono tagliate in proporzione, **tranne quelle di chi possiede meno di 100 azioni e le consegna tutte**: la SEC lo permette (https://www.sec.gov/rules/1996/12/odd-lot-tender-offers-issuers). I fondi non possono sfruttarlo: 99 azioni per loro sono niente. Paga la madre, che regala lo sconto per far riuscire lo scambio.
È un guadagno scritto nel contratto, non un'abitudine dei prezzi: circa 7% in due settimane, 1-2 volte l'anno.

## Cosa si è già visto (va detto)
La prova 143 ha già misurato i 13 scambi del 2016-2024 comprando **il giorno dopo l'annuncio** e uscendo alla quinta seduta dopo la scadenza (V3: +13,5% medio sull'impegnato, fra 1,4% e 25,7%; McKesson marzo 2020 −35%, 3M 2022 −19%). La V5 (SPY intero **più** offerte a debito) fa 19,1% contro 14,6% ma scende di −39,6% contro −33,7%: non passa. Quindi il 2016-2024 è in parte già visto, e so già che l'offerta McKesson cade nel crollo di marzo 2020.
**Domande nuove**: (a) comprare solo negli ultimi giorni, quando il rapporto è quasi noto e si resta esposti la metà del tempo; (b) usare i soldi dello SPY invece del debito; (c) **gli scambi del 2006-2015, mai guardati**.

## Eventi
1. **2016-2024**: i 13 di `ricerca/prova_143/scambi.csv` (scadenza e rapporto finali già letti e controllati).
2. **2006-2015**, trovati oggi con la ricerca nel testo dei depositi SEC (SC TO-I con «odd-lot»), quelli con i prezzi di tutte e due le società gratis su Yahoo: McDonald's → Chipotle (ottobre 2006), Halliburton → KBR (primavera 2007), MetLife → RGA (agosto 2008), Procter & Gamble → Folgers/J.M. Smucker (novembre 2008), Pfizer → Zoetis (giugno 2013), Danaher → NetScout (luglio 2015), General Electric → Synchrony (novembre 2015). Weyerhaeuser → Tri Pointe (luglio 2014) solo se si trovano i prezzi.
3. **Esclusi perché mancano i prezzi gratis di una delle due** (motivo che non dipende dal guadagno): Viacom/Blockbuster 2004, Weyerhaeuser/Domtar 2007, Loews/Lorillard 2008, Kraft/Ralcorp 2008, Bristol-Myers/Mead Johnson 2009, PPG/Axiall 2013, CBS/Outfront 2014, Dow/Olin 2015, IMS Health/Cognizant 2003, Sara Lee/Coach 2001. Si scrive l'elenco; niente stime.
4. Per ogni offerta si legge nei documenti: data del primo modulo, scadenza prevista a ogni data (proroghe comprese), sconto, tetto del rapporto, precedenza ai pacchetti sotto 100 azioni, rapporto finale. Un'offerta senza la precedenza scritta si esclude.
5. In MetLife e McDonald's le azioni ricevute sono di classe B, senza prezzo gratis: si valutano al prezzo della classe A **meno 5%**; accanto il conto senza queste due.

## Regole
* **Entrata** (V0): alla chiusura dell'ottava seduta prima della scadenza prevista quel giorno (le azioni devono essere regolate e l'intermediario chiude le adesioni 1-3 giorni prima). Se l'offerta dura meno, alla chiusura della seduta dopo il primo modulo.
* **Si entra solo se conviene ai prezzi di quella chiusura**: valore ricevuto per un'azione della madre = min(tetto, prezzo madre / (1 − sconto) / prezzo controllata) × prezzo controllata; deve superare il prezzo della madre di almeno il 3%.
* **Quanto**: azioni intere della madre, al massimo 99 e al massimo la quota della versione; i soldi vengono dallo SPY, che si ricompra dopo. Nessun debito, nessuna vendita allo scoperto. Due offerte insieme: metà quota per una.
* **Uscita**: rapporto finale × azioni; le azioni ricevute si vendono alla chiusura della quinta seduta dopo la scadenza (come nella 143). Proroga: si resta dentro. Offerta ritirata: si vende la madre alla chiusura del giorno dopo l'annuncio. Dividendi della madre con stacco nel periodo: incassati.
* Resto del tempo: SPY al 100%.

| Versione | Entrata | Quota massima del conto |
|---|---|---|
| **V0 fissata** | 8 sedute prima della scadenza | 100% |
| V1 | 8 sedute prima della scadenza | 50% |
| V2 | la seduta dopo il primo modulo | 100% |
| V3 | 4 sedute prima della scadenza | 100% |

Conto da **10.000 $** all'inizio di ciascuno dei due periodi. Spese: 0,02% per lato su SPY e sulle madri, 0,05% sulle controllate, tassa SEC sulle vendite, **100 $ per ogni adesione** (Alpaca, https://docs.alpaca.markets/us/docs/voluntary-corporate-actions); accanto senza i 100 $ e con un conto da 30.000 $.

## Controlli prima dei rendimenti (se uno fallisce ci si ferma e si scrive)
1. Per ogni offerta del 2006-2015 scadenza, rapporto finale, tetto e precedenza riletti due volte nei documenti, con la frase copiata nel file.
2. Prezzo grezzo di quel giorno: i prezzi di Yahoo sono corretti per i frazionamenti di dopo (Chipotle, GE, Danaher, Pfizer/Viatris…): si rimettono al valore di allora e si controllano con almeno un prezzo citato nel documento SEC (scarto massimo 2%).
3. Almeno 6 offerte utili nel 2006-2015.

## Lettura, scritta prima
Due periodi: 2006-2015 (dal 3/7/2006) e 2016-2024. La **V0** passa solo se valgono tutte:
1. in **tutti e due** i periodi rende più dello SPY;
2. in tutti e due i periodi la discesa peggiore non è superiore a quella dello SPY;
3. guadagno medio per offerta oltre lo SPY degli stessi giorni, dopo tutte le spese, con t almeno 2,5 su tutte le offerte insieme, e almeno due terzi delle offerte sopra lo SPY;
4. probabilità di battere lo SPY con lo sconto almeno 0,80 sui due periodi insieme, **due numeri** (Sharpe sopra quello dello SPY; serie differenza), come in `prova_190/prova.py`, con `n_versioni=10` (queste 4 e le 6 della 143) e `contanti=`;
5. senza le 2 offerte migliori rende ancora più dello SPY in tutti e due i periodi;
6. **è l'offerta, non la società**: 200 giri (seme 210), stesse madri e stesse durate, in date a caso dello stesso anno in cui non c'è l'offerta, comprando e vendendo la madre: la V0 supera il 95° centile in tutti e due i periodi;
7. con la consegna delle azioni alla 3ª o alla 10ª seduta dopo la scadenza le condizioni 1 e 2 valgono ancora.
Le altre versioni si riportano e non sostituiscono la V0. Se fallisce **solo** la discesa del 2016-2024 e solo per McKesson, si scrive, ma la prova resta «non passa».
Accanto, senza peso: guadagno per offerta con e senza il tetto toccato; quanto dello sconto scritto resta davvero (rapporto finale × prezzo della controllata alla scadenza / prezzo della madre all'entrata); esame intero.

## Periodo chiuso
Il 2025-2026 si apre una volta sola, per la V0 con lo stesso codice, solo dopo il PASS scritto di backtest-auditor. La 143 non l'ha aperto.

## Stima (non misura) e cosa la farebbe fallire
Circa 1,4 offerte l'anno × 5-6% netto × quota media 80% = **+5/6 punti l'anno**, probabilità di passare 0,20 (la condizione 2 è la più a rischio, per marzo 2020). Limiti già noti: pochi casi; il conto demo non può provarla, perché le adesioni si fanno solo su un conto vero; il guadagno in dollari è fermo a 99 azioni, quindi vale solo per un conto piccolo.
