# La notte fra azioni (176) sul secondo conto demo: pronta, NON accesa

**25 dicembre 2026.** Il proprietario: «metti la strategia su uno dei due conti alpaca non ne apro un terzo». Codice scritto e approvato dal revisore
(`stock/revisioni/2026-12-25-demo-notte.md`, seconda revisione). Prima di accenderla ho misurato quanto costa: sul demo le aste non esistono e la strategia **perde**
(da −0,08% a −0,26% a titolo per notte, `stock/STATO.md`, 25/12). Consiglio dato in chat: non accenderla. Si accende solo se lui lo conferma.

| File | Cosa fa |
|---|---|
| `decidi.py` | sceglie i 25 da comprare e i 25 da vendere; nessun ordine |
| `esegui.py` | gli ordini, lo stato, i conti di ogni notte, la misura contro le aste ufficiali |
| `avvia.py` | lancio da systemd, allarmi, pagina in dashboard (`/azioni/demo_notte`) |
| `macchina/` | unità di systemd, installatore, elenco dei file |

## Accenderla (il proprietario, solo dopo il suo sì)
```bash
cd /root/agentic_trading_system && git pull
sudo bash stock/demo_notte/macchina/installa_notte.sh
sudo systemctl start trading-stock-notte-prova.service; journalctl -u trading-stock-notte-prova -n 12 --no-pager
```
Se finisce con «PROVA, TUTTO A POSTO»:
`sudo systemctl enable --now trading-stock-notte-prepara.timer trading-stock-notte-entra.timer trading-stock-notte-esci.timer`

## Se qualcosa non va
| Cosa | Come |
|---|---|
| fermare le entrate (le uscite vanno avanti) | `sudo touch /var/lib/trading-stock-notte/FERMO` |
| spegnerla | aspettare che sia uscita (dopo le 10:30 di New York), poi `sudo systemctl disable --now` sui tre timer |
| allarme «titoli che lo stato non conosce» (una fusione, uno scorporo) | venderli a mano dalla pagina di Alpaca, mai SPY e IEF; la notte dopo riparte da sola |
| allarme «entrato e sparito dal conto» o «entrate … uscite …» | dirlo alla sessione: il valore della parte va corretto a mano |
| entrate ferme sotto 8.000 $ (−20%) | è voluto: si decide insieme |

Ogni gennaio serve il modello dell'anno nuovo (`python3 -m stock.ricerca.prova_176.insieme anni <anno>`), poi si rilancia l'installatore: senza, l'entrata si ferma e lo dice.
Non contati: i dividendi staccati nella notte (il conto demo non risulta che li paghi).
