'use client';

import { useState } from 'react';
import { ref, serverTimestamp, set } from 'firebase/database';
import { getRtdb } from '../../lib/firebase';
import { nomeMoneta, oraItaliana, pct, soldi, type Confronto, type Fermo, type StatoRamo } from '../../lib/strategie';

/**
 * Le protezioni del conto demo (il proprietario, 1° novembre 2026), spostate il 10 novembre 2026 dalla scheda del paper alla scheda
 * del demo nella prima schermata, con la stessa logica: il pulsante che chiude tutte le posizioni (con la conferma: un click per
 * sbaglio non deve chiudere tutto) e quello che fa ripartire il demo dopo uno stop. Scrivono `true` in
 * /commands/demo_binance_chiudi_tutto e /commands/demo_binance_riparti (il `_meta` con chi e quando le regole di Firebase lo rifiutano:
 * si perde in silenzio, il comando resta valido); il bot li legge a ogni giro e li
 * rimette a false (bot/portafoglio/demo_binance.py, COMANDO_CHIUDI e COMANDO_RIPARTI). Gli allarmi del demo stanno nella riga di
 * stato in cima alla pagina. Il secondo conto demo (20 dicembre 2026) ha gli stessi pulsanti con i suoi comandi:
 * /commands/demo_binance_2_chiudi_tutto e /commands/demo_binance_2_riparti (bot/portafoglio/demo_binance_2.py); ognuno tocca solo il
 * suo conto. Il secondo demo dopo lo stop riparte da solo il lunedì dopo, come il conto vero: da fermo c'è anche «Tieni fermo», che
 * scrive il suo «chiudi tutto» (revisione del 20 dicembre 2026, C428-C430).
 */
const NOME_CONTO: Record<string, string> = { demo_binance: 'demo', demo_binance_2: 'secondo demo' };

export default function ComandiDemo({ ramo, stato, fermo, confronto, bloccato = false }: {
  /** il ramo del conto demo: i comandi sono /commands/<ramo>_chiudi_tutto e /commands/<ramo>_riparti */
  ramo: 'demo_binance' | 'demo_binance_2';
  stato: StatoRamo | null;
  fermo: Fermo | null;
  confronto: Confronto | null;
  /** il secondo demo alla prima accensione con il conto non vuoto (allarme `conto_non_vuoto`): niente ordini, nemmeno «chiudi tutto» */
  bloccato?: boolean;
}) {
  const conto = NOME_CONTO[ramo];
  const comandoChiudi = ramo === 'demo_binance_2' ? 'commands/demo_binance_2_chiudi_tutto' : 'commands/demo_binance_chiudi_tutto';
  const comandoRiparti = ramo === 'demo_binance_2' ? 'commands/demo_binance_2_riparti' : 'commands/demo_binance_riparti';
  const [conferma, setConferma] = useState(false);
  const [invio, setInvio] = useState<string | null>(null);
  const [errore, setErrore] = useState<string | null>(null);

  const manda = async (percorso: string, nomeComando: string) => {
    setErrore(null);
    try {
      await set(ref(getRtdb(), percorso), true);
      await set(ref(getRtdb(), `${percorso}_meta`), { da: 'dashboard', ora: serverTimestamp() }).catch(() => undefined);
      setInvio(bloccato
        ? `${nomeComando}: inviato; il conto non è vuoto alla prima accensione, il bot lo esegue quando il conto è vuoto`
        : `${nomeComando}: inviato, il bot lo esegue entro un minuto`);
      setConferma(false);
    } catch (e) {
      setErrore(e instanceof Error ? e.message : 'Invio non riuscito.');
    }
  };
  const dif = confronto?.differenze ?? [];
  // il secondo demo: dopo lo stop riparte da solo, ma non sotto il 65% del capitale di partenza né dopo un pulsante premuto da fermo
  // (bot/portafoglio/demo_binance_2.py, _ripartenza_da_sola_dovuta e il controllo del «riparti»)
  const capitale = Number(stato?.capitale_iniziale ?? 0);
  const sottoPavimento = capitale > 0 && stato?.equity != null && Number(stato.equity) < 0.65 * capitale;
  const daSolo = ramo === 'demo_binance_2' && !!fermo && String(fermo.motivo ?? '').startsWith('stop sul conto')
    && !fermo.pulsante && !fermo.ripartenza_da_sola_rifiutata && !sottoPavimento;

  return (
    <div className="cr-comandi">
      {stato?.stop_a != null && (
        <p className="cr-riga">
          <b>Stop sul conto:</b> si chiude tutto sotto <b>{soldi(stato.stop_a, 'USDT')}</b> (il più alto fra −35% dal massimo e il 65%
          del capitale di partenza; ora {pct(stato.dal_massimo)} dal massimo).
        </p>
      )}
      {confronto && (
        <p className="cr-riga">
          <b>Posizioni vere contro volute</b> ({oraItaliana(confronto.ora)}):{' '}
          {dif.length === 0 ? 'nessuna moneta con uno scarto oltre il 2% del conto'
            : <b>{dif.map((x) => `${nomeMoneta(x.simbolo)} ${pct(x.scarto, 1)}`).join(', ')}</b>}.
        </p>
      )}
      {fermo ? (
        <div className="cr-fermo">
          <p className="cr-riga" style={{ margin: 0 }}>
            <b>{conto === 'demo' ? 'Demo fermo' : 'Secondo demo fermo'}</b> dal {oraItaliana(fermo.ora)}: {fermo.motivo} ({fermo.chiuse ?? 0} posizioni chiuse).
          </p>
          {ramo === 'demo_binance_2' && (daSolo ? (
            <>
              <p className="cr-riga">
                Dopo lo stop <b>riparte da solo</b> dal giorno dopo (a conto vuoto e sopra il 65% del capitale) e compra alla prima
                decisione di F5 dopo il giorno dello stop (il lunedì dopo). Con «Riparti» esce subito dal fermo, ma compra lo stesso il
                lunedì dopo.
              </p>
              <button className="btn" onClick={() => manda(comandoChiudi, 'Tieni fermo: il conto non riparte da solo')}>
                Tieni fermo (non ripartire da solo)
              </button>
            </>
          ) : (
            <p className="cr-riga">
              Non riparte da solo.{sottoPavimento
                ? ' È sotto il 65% del capitale di partenza: per farlo ripartire serve prima un capitale nuovo (chiedilo in chat), poi «Riparti».'
                : ' Per farlo ripartire: «Riparti», a conto vuoto e sopra il 65% del capitale; compra alla prossima decisione del lunedì.'}
            </p>
          ))}
          <button className="btn" onClick={() => manda(comandoRiparti, 'Riparti')}>Riparti</button>
        </div>
      ) : bloccato && !conferma ? (
        <>
          <p className="cr-riga">
            Alla prima accensione il conto non è vuoto: il bot non manda ordini, nemmeno «chiudi tutto», finché il conto non è vuoto.
          </p>
          <button className="btn btn-danger" onClick={() => setConferma(true)}>Chiudi tutto sul {conto}</button>
        </>
      ) : !conferma ? (
        <button className="btn btn-danger" onClick={() => setConferma(true)}>Chiudi tutto sul {conto}</button>
      ) : (
        <div className="cr-conferma" role="alertdialog" aria-label="conferma chiudi tutto">
          <p className="cr-riga" style={{ margin: 0 }}>
            {bloccato ? (
              <>Confermi? Le posizioni che ci sono adesso <b>non si chiudono</b> (non sono del bot); quando il conto sarà vuoto il secondo
              demo resta fermo finché non premi «Riparti», e il primo acquisto slitta.</>
            ) : (
              <>Confermi? Chiude <b>tutte le posizioni</b> del {conto === 'demo' ? 'conto demo' : 'secondo conto demo'} a mercato e lo
              ferma finché non premi «Riparti».</>
            )}
          </p>
          <div className="cr-pulsanti">
            <button className="btn" onClick={() => setConferma(false)}>Annulla</button>
            <button className="btn btn-danger" onClick={() => manda(comandoChiudi, 'Chiudi tutto')}>
              Sì, chiudi tutto
            </button>
          </div>
        </div>
      )}
      {invio && <p className="cr-riga muted">{invio}</p>}
      {errore && <div className="warn">{errore}</div>}
    </div>
  );
}
