'use client';

import { Pannello, Riquadro, giornoBreve, oraItaliana, soldi } from '../comuni';
import type { Azioni } from './dati';

/**
 * I pannelli del primo conto demo di Alpaca nella pagina Dettagli (12 dicembre 2026; stesso aspetto delle crypto dal 24): la regola sul VIX con
 * il suo ultimo segnale, le posizioni, gli ordini del giorno e il conto intero, come li legge il servizio sulla macchina ogni 5 minuti.
 */
const quanti = (x: number | null | undefined) => (x == null ? '—' : x.toLocaleString('it-IT', { maximumFractionDigits: 4 }));
const STATO: Record<string, string> = { filled: 'eseguito', new: 'in attesa', accepted: 'in attesa', partially_filled: 'in parte', canceled: 'annullato', expired: 'scaduto', rejected: 'rifiutato' };
const virgola = (x: number | undefined, cifre: number) => (x == null ? '—' : x.toFixed(cifre).replace('.', ','));
const segno = (x: number | null | undefined) => (x == null || Math.abs(x) < 0.005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu');

function oraNY(iso?: string): string {
  if (!iso) return '—';
  const t = Date.parse(iso);
  return Number.isFinite(t) ? oraItaliana(Math.floor(t / 1000)) : '—';
}

export default function ContoDemo({ dati }: { dati: Azioni | null }) {
  const demo = dati?.demo;
  if (!demo) return null;
  const valuta = !demo.valuta || demo.valuta === 'USD' ? '$' : demo.valuta;
  const posizioni = Object.values(demo.posizioni ?? {});
  const ordini = Object.values(demo.ordini_oggi ?? {}).sort((a, b) => String(b.creato).localeCompare(String(a.creato)));
  const v = dati?.strategie?.vix_premio;

  return (
    <>
      <Pannello titolo="Ultima decisione" destra={v?.ora ? oraItaliana(v.ora) : null}
        info="Decide ogni giorno di borsa verso le 15:40 di New York (21:40 in Italia): nello SPY oppure fuori.">
        {!v ? <p className="cr-nota">Nessun giro ancora: la regola decide ogni giorno di borsa verso le 15:40 di New York (21:40 in Italia).</p> : v.giorno_segnale ? (
          <div className="cr-riquadri">
            <Riquadro nome="Segnale" valore={v.acceso ? 'acceso' : 'spento'} sotto={`${v.acceso ? 'comprati SPY' : 'fuori'}, chiusure del ${giornoBreve(v.giorno_segnale)}`} />
            <Riquadro nome="VIX" valore={virgola(v.vix, 2)} sotto={v.fonte_vix ? `da ${v.fonte_vix}` : null} />
            <Riquadro nome="Premio" valore={virgola(v.premio, 1)} />
            <Riquadro nome="Quote di SPY" valore={quanti(v.quote_attuali ?? 0)} />
            {v.ordine && <Riquadro nome="Ordine a mercato" valore={`${v.ordine.lato === 'buy' ? 'compra' : 'vendi'} ${quanti(v.ordine.quantita)}`} sotto={STATO[v.ordine.stato ?? ''] ?? v.ordine.stato} />}
          </div>
        ) : <p className="cr-nota">Ultimo giro {v.giorno}: {v.nota ?? '—'}</p>}
      </Pannello>

      <Pannello titolo="Posizioni" destra={<b>{posizioni.length}</b>}>
        {posizioni.length === 0 ? <p className="cr-nota">Nessuna posizione aperta.</p> : (
          <div className="cr-scorre">
            <table className="cr-tabella">
              <thead><tr><th>Azione</th><th>Lato</th><th>Quantità</th><th>Valore</th><th>Guadagno</th></tr></thead>
              <tbody>
                {posizioni.map((p) => (
                  <tr key={p.simbolo}>
                    <td>{p.simbolo}</td><td>{p.lato === 'short' ? 'venduta' : 'comprata'}</td><td>{quanti(p.quantita)}</td>
                    <td>{soldi(p.valore ?? null, valuta)}</td><td className={segno(p.guadagno)}>{soldi(p.guadagno ?? null, valuta)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Pannello>

      <Pannello titolo="Ordini di oggi" destra={<b>{ordini.length}</b>}>
        {ordini.length === 0 ? <p className="cr-nota">Nessun ordine oggi.</p> : (
          <div className="cr-scorre">
            <table className="cr-tabella">
              <thead><tr><th>Ora</th><th>Azione</th><th>Lato</th><th>Quantità</th><th>Prezzo</th><th>Stato</th></tr></thead>
              <tbody>
                {ordini.map((o, i) => (
                  <tr key={`${o.creato}-${i}`}>
                    <td>{oraNY(o.creato)}</td><td>{o.simbolo}</td><td>{o.lato === 'sell' ? 'vendita' : 'acquisto'}</td>
                    <td>{quanti(o.eseguita ?? 0)} di {quanti(o.quantita)}</td><td>{soldi(o.prezzo_medio ?? null, valuta)}</td><td>{STATO[o.stato ?? ''] ?? o.stato}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Pannello>
      <Pannello titolo="Il conto demo" info={`Il conto intero su Alpaca: la regola usa solo la sua cassa da 10.000 $, il resto è fermo in contanti. Fonte: ${demo.fonte ?? 'Alpaca, conto demo'}. Le ore sono italiane.`}>
        <div className="cr-riquadri">
          <Riquadro nome="Conto intero" valore={soldi(demo.valore ?? null, valuta)} />
          <Riquadro nome="Contanti" valore={soldi(demo.contanti ?? null, valuta)} />
          <Riquadro nome="Borsa" valore={demo.mercato_aperto ? 'aperta' : 'chiusa'}
            sotto={demo.mercato_aperto ? `chiude ${oraNY(demo.prossima_chiusura)}` : `apre ${oraNY(demo.prossima_apertura)}`} />
        </div>
      </Pannello>
    </>
  );
}
