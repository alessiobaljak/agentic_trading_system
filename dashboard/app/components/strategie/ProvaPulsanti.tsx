'use client';

import { useState } from 'react';
import { ref, runTransaction } from 'firebase/database';
import { getRtdb } from '../../lib/firebase';

/**
 * La prova dei pulsanti d'emergenza (20 dicembre 2026; il 12 novembre si era scoperto che i pulsanti del demo erano rifiutati da
 * Firebase dal giorno in cui erano nati: «un pulsante d'emergenza va provato fino in fondo, regole pubblicate comprese»). Scrive
 * `false` nei comandi «chiudi tutto» e «riparti» dei due conti demo e nel «chiudi tutto» del conto vero: per il bot `false` vuol dire
 * «niente da fare» (bot/portafoglio/demo_binance.py `_comando`, conto_vero.py). La scrittura è una transazione che scrive solo se il
 * comando è assente o già falso: un comando premuto e non ancora eseguito (qualunque valore vero) resta com'è, e la riga lo dice.
 * Se Firebase accetta la scrittura, le regole pubblicate permettono quel pulsante; se la rifiuta, dice «permesso negato».
 * Revisione: reviews/reports/2026-12-20-prova-pulsanti.md (C435-C439).
 */
const PROVE: { conto: string; pulsanti: { nome: string; percorso: string }[]; seResta: string }[] = [
  {
    conto: 'G1 demo',
    pulsanti: [{ nome: '«Chiudi tutto»', percorso: 'commands/demo_binance_chiudi_tutto' },
      { nome: '«Riparti»', percorso: 'commands/demo_binance_riparti' }],
    seResta: 'il bot lo esegue al prossimo giro',
  },
  {
    conto: 'F5 tetto 50% demo',
    pulsanti: [{ nome: '«Chiudi tutto»', percorso: 'commands/demo_binance_2_chiudi_tutto' },
      { nome: '«Riparti»', percorso: 'commands/demo_binance_2_riparti' }],
    seResta: 'il bot lo esegue al prossimo giro (o quando il conto è vuoto, se è bloccato)',
  },
  {
    conto: 'Conto vero (solo «Chiudi tutto»)',
    pulsanti: [{ nome: '«Chiudi tutto»', percorso: 'commands/conto_vero_chiudi_tutto' }],
    seResta: 'alla prima accensione il conto vero chiude tutto e resta fermo fino al «riparti»',
  },
];

type Esito = { conto: string; segno: '✓' | '✗' | '•'; testo: string };

const ATTESA_MS = 15000;

/** La transazione con un'attesa massima: senza collegamento non resta «in corso» per sempre. */
function conAttesa<T>(p: Promise<T>): Promise<T> {
  return Promise.race([
    p,
    new Promise<T>((_, no) => setTimeout(() => no(new Error('nessuna risposta da Firebase in 15 secondi')), ATTESA_MS)),
  ]);
}

export default function ProvaPulsanti() {
  const [esiti, setEsiti] = useState<Esito[] | null>(null);
  const [inCorso, setInCorso] = useState(false);

  const prova = async () => {
    setInCorso(true);
    const out: Esito[] = [];
    for (const p of PROVE) {
      const accettati: string[] = [];
      const fermi: string[] = [];
      let rifiuto: string | null = null;
      for (const b of p.pulsanti) {
        try {
          // `undefined` annulla la transazione: si scrive il falso solo dove non c'è niente o c'è già il falso
          const r = await conAttesa(runTransaction(ref(getRtdb(), b.percorso),
            (adesso) => (adesso === null || adesso === false ? false : undefined)));
          if (r.committed) accettati.push(b.nome);
          else fermi.push(b.nome);
        } catch (e) {
          const msg = e instanceof Error ? e.message : String(e);
          rifiuto = b.nome + ': ' + (/permission/i.test(msg) ? 'permesso negato da Firebase' : 'prova non riuscita (' + msg + ')');
          break;
        }
      }
      if (rifiuto) out.push({ conto: p.conto, segno: '✗', testo: rifiuto });
      else if (fermi.length) {
        out.push({
          conto: p.conto, segno: '•',
          testo: (accettati.length ? accettati.join(' e ') + ': Firebase lo accetta. ' : '') + fermi.join(' e ')
            + ': non provato, c\'è un comando premuto e non ancora eseguito; ' + p.seResta + '.',
        });
      } else out.push({ conto: p.conto, segno: '✓', testo: accettati.join(' e ') + ': Firebase li accetta.' });
    }
    setEsiti(out);
    setInCorso(false);
  };

  return (
    <div className="cr-comandi" style={{ marginTop: 12 }}>
      <p className="cr-riga">
        <b>Prova dei pulsanti d&apos;emergenza:</b> controlla che Firebase accetti i pulsanti «Chiudi tutto» e «Riparti». Non chiude
        niente e non tocca i conti. Da rifare dopo ogni pubblicazione delle regole di Firebase.
      </p>
      <button className="btn" disabled={inCorso} onClick={prova}>{inCorso ? 'Prova in corso…' : 'Prova i pulsanti'}</button>
      {esiti && (
        <ul className="cr-riga" style={{ margin: '8px 0 0', paddingLeft: 18 }}>
          {esiti.map((x) => (
            <li key={x.conto}>
              <span aria-hidden="true">{x.segno}</span> <b>{x.conto}</b>: {x.testo}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
