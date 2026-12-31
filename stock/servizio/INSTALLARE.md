# Il servizio delle azioni sulla macchina: i passi del proprietario

Cosa fa (versione 1): ogni 5 minuti legge il **conto demo** di Alpaca (valore, posizioni, ordini del giorno, borsa aperta o chiusa) e lo
scrive in dashboard sotto `/azioni`, con il battito. **Non manda ordini.** Non tocca niente delle crypto.

## Prima (5 minuti, dal telefono o dal computer)
1. **Alpaca** → conto *Paper Trading* → «API Keys» → «Generate New Keys». Tieni aperta la pagina: servono «API Key ID» e «Secret Key».
2. **Firebase** (console del progetto della dashboard) → Impostazioni del progetto → Account di servizio → «Genera nuova chiave privata».
   Scarica il file JSON e chiamalo `azioni-service-account.json` (un nome che il repository esclude sempre); tienilo **fuori** dalla
   cartella del repository, per esempio in `/root/`. È una chiave **solo per le azioni**: non usare quella del bot delle crypto.
   [Detto onestamente: una chiave di servizio di Firebase può scrivere in tutto il database; la separazione è nel codice, che scrive solo
   sotto `/azioni`, e nel fatto che ogni chiave si può cancellare da sola.]

## Sulla macchina (dalla cartella del repository, dopo `git pull`)
```bash
sudo bash stock/servizio/installa.sh   # chiede le chiavi di Alpaca (non si vedono), dove sta il file Firebase e l'indirizzo del database
                                       # poi cancella l'originale del file Firebase con il comando che stampa
                                       # (e cancella anche la copia scaricata sul telefono o sul computer)
sudo systemctl start trading-stock.service                    # un giro di prova
journalctl -u trading-stock -n 20 --no-pager                  # deve finire con «giro finito, esito 0»
```
Poi, se il giro di prova è andato bene e mi dai l'ok:
```bash
sudo systemctl enable --now trading-stock.timer
```
Per spegnerlo: `sudo systemctl disable --now trading-stock.timer`.

## Aggiornare il codice
Il servizio esegue la copia in `/opt/trading-stock/codice`, non il repository: un cambio arriva sulla macchina solo quando rilanci
`sudo bash stock/servizio/installa.sh` (le chiavi non vengono richieste di nuovo). Così gira solo la versione che hai approvato.

## Dove stanno le cose
| Cosa | Dove | Chi la legge |
|---|---|---|
| chiavi Alpaca demo | `/etc/trading-stock/alpaca.env` (root, 600) | solo systemd, che le passa al servizio |
| chiave Firebase azioni | `/etc/trading-stock/azioni-service-account.json` (root, 600) | idem |
| indirizzo del database | `/etc/trading-stock/servizio.conf` | il servizio |
| codice | `/opt/trading-stock/codice/` | il servizio |
| ultimo giro | `/var/lib/trading-stock/ultimo_giro.json` | la cassetta delle richieste delle azioni |

## Versione 2: la regola sul VIX sul conto demo (13 dicembre 2026)
Il proprietario: «la regola VIX va in alpaca o paper ora». Il codice (`strategia_vix.py`) manda **un solo tipo di ordine**: SPY a mercato
all'asta di chiusura, al più una volta al giorno, fra 20 e 12 minuti prima della chiusura, solo sul conto demo. È **spenta finché non la
accendi tu**:
```bash
cd /root/agentic_trading_system && git pull
sudo bash stock/servizio/installa.sh                                   # copia anche strategia_vix.py
echo 'STRATEGIA_VIX=accesa' | sudo tee -a /etc/trading-stock/servizio.conf
```
Il servizio la legge al giro dopo (ogni 5 minuti). Per fermarla subito, senza toccare altro: `sudo touch /var/lib/trading-stock/FERMA`
(nessun ordine nuovo; si riparte con `sudo rm /var/lib/trading-stock/FERMA`). Per spegnerla del tutto: togli la riga `STRATEGIA_VIX=accesa` (non oggi: dal 31/12/2026 vale la sezione in fondo).
Il conto demo deve avere solo la posizione su SPY di questa regola: con altre posizioni la regola si ferma e scrive un allarme.
Prima di accendere, un giro di prova con l'interruttore: `sudo touch /var/lib/trading-stock/FERMA`, poi
`sudo systemctl start trading-stock.service` nella finestra delle 15:40-15:48 di New York: in dashboard deve comparire l'allarme «regola VIX
ferma: interruttore FERMA presente». La regola compra solo quando il segnale si accende e vende tutto quando si spegne (come la prova 34):
niente ribilanciamenti ogni giorno. Un ordine già accettato si cancella dalla pagina del conto demo di Alpaca. Spegnendo la regola le quote
di SPY restano: si vendono dalla pagina di Alpaca o lasciando che la regola le venda quando il segnale si spegne.

## Versione con la cassa da 10.000 $ (18 dicembre 2026)
Il proprietario: «ognuno usi 10k al massimo», poi «10k è la base di partenza, ovvio che il valore salirà o sarà diverso giorno per
giorno». La regola sul VIX ha una **cassa sua** che nasce a 10.000 $ (`CASSA_INIZIALE` in cima a `strategia_vix.py`) e segue i suoi
guadagni e le sue perdite: all'entrata compra le quote intere che stanno nella cassa (al massimo il valore del conto), all'uscita vende
tutto e la cassa diventa cassa + guadagno realizzato, letto dalle esecuzioni vere di Alpaca. Mentre è dentro non vende e non compra
niente, come la prova 34. La cassa sta in `/var/lib/trading-stock/vix_cassa.json` e si vede in dashboard nello stato della regola.
Al primo giro dopo l'installazione, se il segnale è «dentro», le 42 quote di oggi (circa 29.000 $) scendono con una sola vendita a
quelle della cassa (circa 14); se è «fuori», vende tutto come prima. Se dopo il primo giro la cassa manca o non si legge, la regola non
manda ordini e scrive un allarme (non riparte da 10.000 $ da sola); anche quote sul conto diverse da quelle della cassa (per esempio un
acquisto a mano) fermano la regola con un allarme. Si reinstalla come le volte prima:
`cd /root/agentic_trading_system && git pull && sudo bash stock/servizio/installa.sh` (le chiavi non vengono richieste di nuovo).

## Regola spenta dal proprietario (31 dicembre 2026)
«Sì, togli dalla stock tutte quelle con anni in perdita»: nel codice c'è `CHIUSA = "2026-12-31"` (`strategia_vix.py`). La regola non compra più e, se ha quote, le vende tutte fra 20 e 12 minuti prima della chiusura del
primo giorno di borsa dopo l'installazione. **La vendita la fa il servizio**: il timer e la riga `STRATEGIA_VIX=accesa` restano, e non si crea il file `FERMA`, finché la dashboard (Archivio, «Spente da te», riquadro «I conti demo») non dice «in contanti» per tutti e due. Togliere quella riga
prima della vendita lascerebbe le quote sul conto. Si installa insieme al secondo demo, fuori dalle 21:25-21:55 ora svizzera:
```bash
cd /root/agentic_trading_system && git pull
sudo bash stock/servizio/installa.sh
sudo bash stock/demo2/macchina/installa_demo2.sh
sudo systemctl start trading-stock-demo2-prova.service; journalctl -u trading-stock-demo2-prova -n 25 --no-pager
```
