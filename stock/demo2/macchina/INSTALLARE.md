# Il secondo conto demo sulla macchina: i passi

Oggi il giro delle cinque strategie parte dentro la sessione di Claude: se la sessione è ferma, nessuno compra né vende. Qui passa alla macchina, con
lo stesso programma (`stock/demo2/esegui.py`, non cambiato), le stesse regole e lo stesso conto demo. Soldi finti.

## Prima, la sessione (a giro del giorno finito)
1. Spegne il lavoro automatico delle 15:32 di New York.
2. Salva nel repository l'ultimo stato e il file `stock/demo2/FERMO`: da quel momento il giro dentro la sessione non può più ordinare.
   L'installatore si rifiuta di partire se quel file non c'è.

## Poi, il proprietario (5-10 minuti)
Servono le due chiavi del **secondo** conto demo: su Alpaca, *Paper Trading*, il conto da circa 100.000 $ con 82 quote di SPY (non quello da circa 30.000 $,
che è della regola sul VIX e ha già le sue chiavi sulla macchina). La chiave segreta Alpaca la mostra solo quando la crea: se non è stata salvata si
rigenera («Regenerate» nella scheda delle chiavi di quel conto; mai «Reset» del conto). Quelle vecchie smettono di funzionare, quindi le nuove vanno messe
in due posti: qui sulla macchina e nell'ambiente cloud (Network secrets, le due voci `paper-api.alpaca.markets` e `data.alpaca.markets`, la stessa coppia).
Dalla macchina:
```bash
cd /root/agentic_trading_system && git pull
sudo bash stock/demo2/macchina/installa_demo2.sh
sudo systemctl start trading-stock-demo2-prova.service; journalctl -u trading-stock-demo2-prova -n 25 --no-pager
```
L'installazione chiede le due chiavi (non si vedono mentre si scrivono) e dura qualche minuto. La prova non manda ordini: controlla che le chiavi siano del
conto giusto, che le quote tornino con lo stato e che la macchina raggiunga tutte le fonti dei dati. Deve finire con **«PROVA, TUTTO A POSTO»**. Se dice
«PROVA, PROBLEMI», non accendere e copia la riga alla sessione. (Una «Nota, normale fuori orario» va bene: la mattina la chiusura di ieri può non
esserci ancora.) Poi si prova l'allarme, si toglie con un giro fuori orario, che non ordina, e si accende:
```bash
sudo systemctl start trading-stock-demo2-allarme.service     # in dashboard, Azioni: deve comparire un allarme del secondo demo
sudo systemctl start trading-stock-demo2.service             # l'allarme deve sparire
sudo systemctl enable --now trading-stock-demo2.timer        # accende
```

## Quando gira
Ore di New York, dal lunedì al venerdì: 15:33 e 15:43; 12:33 e 12:43 servono nei giorni in cui la borsa chiude alle 13:00. Al primo orario, se manca un
dato o c'è un blocco, non ordina e lascia il giro al secondo, che va avanti con quello che c'è: una strategia senza il suo dato tiene le sue quote.
Fuori dalla finestra di 5-30 minuti dalla chiusura non ordina mai. Un giro fatto non si ripete, e l'ordine del giorno ha un nome unico su Alpaca,
quindi non parte due volte.

## Quando qualcosa non va
Un allarme in dashboard (prima pagina delle Azioni e «Secondo demo»): giro bloccato, ordine non partito o rifiutato, strategia ferma, stato che non torna
con il conto, giorno saltato, programma caduto. Se la macchina è spenta del tutto, la pagina avvisa da sola che il giro atteso non risulta.

## Fermare
| Cosa | Comando |
|---|---|
| nessun ordine, neanche vendite | `sudo touch /var/lib/trading-stock-demo2/FERMO` (si riparte con `sudo rm` sullo stesso file) |
| spegnere del tutto | `sudo systemctl disable --now trading-stock-demo2.timer` |

Le quote restano sul conto e si possono vendere dalla pagina di Alpaca.

## Se le quote non tornano
Dopo una vendita a mano su Alpaca, o un ordine eseguito a metà, la somma delle cinque parti non è più la posizione vera: ogni giro si blocca, per tutti e
due i fondi, e l'allarme dice «le parti hanno … quote, il conto …». È voluto: i conti delle parti sarebbero sbagliati. Per ripartire:
1. dare alla sessione i due file (i comandi di «Tornare alla sessione», qui sotto);
2. la sessione legge gli ordini veri del conto, corregge le parti interessate e salva lo stato corretto nel repository;
3. sulla macchina, i passi di «Ripassare alla macchina».

## Aggiornare
La macchina esegue la copia in `/opt/trading-stock-demo2/attuale`, non il repository: un cambio arriva solo rilanciando `installa_demo2.sh`, che mette codice
e librerie in una cartella nuova e ci passa solo se il controllo riesce. Chiavi e stato non si toccano. Quale versione gira: la prima riga di ogni
giro in `journalctl -u trading-stock-demo2`, e il file `attuale/codice/VERSIONE`.
Per cambiare le chiavi: cancellare il file delle chiavi del secondo conto in `/etc/trading-stock/` e rilanciare l'installatore.

## Dove stanno le cose
| Cosa | Dove |
|---|---|
| chiavi del secondo conto | un file di root in `/etc/trading-stock/` (permessi 600), passato da systemd al solo servizio |
| stato e giornale (nessun segreto, leggibili) | `/var/lib/trading-stock-demo2/` |
| esito dell'ultimo giro in orario | `/var/lib/trading-stock-demo2/ultimo_esito.json`, e in dashboard (`/azioni/demo2`) |

## Tornare alla sessione
```bash
sudo systemctl disable --now trading-stock-demo2.timer
cat /var/lib/trading-stock-demo2/stato.json          # da copiare alla sessione
cat /var/lib/trading-stock-demo2/giornale.csv        # da copiare alla sessione
```
La sessione li mette nel repository, controlla che le quote tornino con il conto, toglie `stock/demo2/FERMO` e riaccende il suo lavoro automatico. Mai le due
cose accese insieme.

## Ripassare alla macchina (dopo un ritorno alla sessione)
L'installatore si ferma se il repository ha giri più nuovi della macchina. A timer spento e con `stock/demo2/FERMO` di nuovo nel repository:
```bash
sudo mv /var/lib/trading-stock-demo2 /var/lib/trading-stock-demo2.vecchio-$(date +%F)     # si conserva, non si cancella
sudo bash stock/demo2/macchina/installa_demo2.sh
```
Poi gli stessi passi della prima volta: la prova («PROVA, TUTTO A POSTO»), il giro fuori orario e di nuovo l'accensione del timer.
