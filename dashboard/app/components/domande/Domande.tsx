'use client';

import { useId, useState } from 'react';
import { giornoBreve } from '../../lib/conti';
import { aperte, rispostaDi, RISPOSTA_MASSIMA, salvaRisposta, togliRisposta, useDomande, useRisposteDate, type AreaDomande, type Data, type Domanda } from '../../lib/domande';

/**
 * «Domande»: solo quelle che aspettano una risposta (il proprietario, 31 dicembre 2026: «non capisco quali sono domande, cosa è passato cosa è presente [...] io voglio vedere solo le domande aperte e per ogni
 * domanda devi poter anche prevedere un campo libero di testo»). Per ognuna: la domanda, il consiglio, le risposte pronte e un campo per scrivere con parole sue. Data la risposta, la domanda sparisce; resta una
 * riga con «Cambia» finché la sessione non l'ha letta. Il passato e i passi da fare stanno in Archivio (Passato). Il numero del menu, quello in alto e le schede in pagina contano la stessa cosa.
 */
function UnaDomanda({ area, d, numero, di }: { area: AreaDomande; d: Domanda; numero: number; di: number }) {
  const [inCorso, setInCorso] = useState(false);
  const [problema, setProblema] = useState(false);
  const [testo, setTesto] = useState('');
  const campo = useId();
  const invia = async (frase: string) => {
    if (!frase.trim()) return;
    setInCorso(true);
    setProblema(false);
    try {
      await salvaRisposta(area, d.id, frase);
    } catch {
      setProblema(true);
      await navigator.clipboard?.writeText(frase).catch(() => undefined);
    }
    setInCorso(false);
  };
  return (
    <article className="cr-pannello dm-domanda" data-calma={d.quandoVuoi ? '' : undefined}>
      <header>
        {(di > 1 || d.quandoVuoi) && <span>{[di > 1 && `Domanda ${numero} di ${di}`, d.quandoVuoi && 'senza fretta'].filter(Boolean).join(', ')}</span>}
        <h2>{d.titolo}</h2>
      </header>
      <p>{d.testo}</p>
      {d.punti && <details className="dm-punti"><summary>Leggi i {d.punti.length} punti</summary><ol>{d.punti.map((p) => <li key={p}>{p}</li>)}</ol></details>}
      <p className="dm-consiglio"><b>Il mio consiglio:</b> {d.consiglio}</p>
      <div className="dm-risposte" role="group" aria-label="risposte pronte">
        {d.opzioni.filter((o) => !o.endsWith(' ')).map((o) => <button key={o} type="button" disabled={inCorso} onClick={() => void invia(o)}>{o}</button>)}
      </div>
      <form className="dm-libera" onSubmit={(e) => { e.preventDefault(); void invia(testo); }}>
        <label htmlFor={campo}>Oppure scrivi la tua risposta</label>
        <textarea id={campo} rows={2} maxLength={RISPOSTA_MASSIMA} value={testo} onChange={(e) => setTesto(e.target.value)} placeholder="Con parole tue" />
        <button type="submit" disabled={inCorso || !testo.trim()}>{inCorso ? 'Invio…' : 'Invia'}</button>
        <small>Niente chiavi o password: le risposte finiscono nel repository, che è pubblico.</small>
      </form>
      <small className="dm-seno">Se non rispondi: {d.seNo}</small>
      {problema && <p className="dm-problema" role="alert">Non sono riuscito a salvarla: ho copiato la risposta, incollala in chat.</p>}
    </article>
  );
}

function Inviata({ area, d, data }: { area: AreaDomande; d: Domanda; data: Data }) {
  return (
    <li>
      <span><b>{d.titolo}</b> Hai risposto: «{data.scelta}»</span>
      <button type="button" onClick={() => void togliRisposta(area, d.id).catch(() => undefined)}>Cambia</button>
    </li>
  );
}

export default function Domande({ area }: { area: AreaDomande }) {
  const { dati, errore } = useDomande();
  const date = useRisposteDate()[area];
  const d = dati[area];
  if (!d) return <p className="cr-nota">{errore ? 'Non riesco a leggere le domande da GitHub: riprovo da solo fra qualche minuto.' : 'Leggo le domande…'}</p>;
  const daDare = aperte(d, date);
  const inviate = d.domande.flatMap((x) => { const r = rispostaDi(x, date); return r ? [{ x, r }] : []; });
  return (
    <>
      <div className="ag-testa">
        <h1>{daDare.length === 0 ? 'Nessuna domanda aperta' : daDare.length === 1 ? 'Una domanda aperta' : `${daDare.length} domande aperte`}</h1>
        <p>{daDare.length === 0 ? 'Quando mi serve una tua risposta, la trovi qui.' : 'Tocca una risposta pronta o scrivi la tua: la leggo io, non serve copiarla in chat.'}</p>
      </div>
      <div className="dm-elenco">{daDare.map((x, i) => <UnaDomanda key={x.id} area={area} d={x} numero={i + 1} di={daDare.length} />)}</div>
      {inviate.length > 0 && (
        <section className="dm-inviate">
          <h2>Risposte inviate, le leggo al prossimo giro</h2>
          <ul>{inviate.map(({ x, r }) => <Inviata key={x.id} area={area} d={x} data={r} />)}</ul>
        </section>
      )}
    </>
  );
}

/** In Archivio: le risposte già messe in pratica e i passi che può fare solo il proprietario. */
export function Passato({ area }: { area: AreaDomande }) {
  const d = useDomande().dati[area];
  if (!d || (!d.risposte.length && !d.daFare.length)) return null;
  return (
    <div className="dm-passato">
      {d.risposte.length > 0 && (
        <details className="cr-pannello">
          <summary>Le tue risposte, e cosa ne è seguito <span>{d.risposte.length}</span></summary>
          <ul className="dm-storia">
            {d.risposte.map((r) => <li key={r.titolo + r.del}><small>{giornoBreve(r.del)}</small><div><b>{r.titolo}</b><p>«{r.risposta}»</p><p>{r.fatto}</p></div></li>)}
          </ul>
        </details>
      )}
      {d.daFare.length > 0 && (
        <details className="cr-pannello">
          <summary>{d.daFareTitolo ?? 'Passi che puoi fare solo tu'} <span>{d.daFare.length}</span></summary>
          <ul className="dm-passi">
            {d.daFare.map((x) => <li key={x.titolo}><b>{x.titolo}</b><span>{x.dove}</span><span>{x.tempo}</span><span>{x.sblocca}</span></li>)}
          </ul>
        </details>
      )}
    </div>
  );
}

const useAperte = (area: AreaDomande) => aperte(useDomande().dati[area], useRisposteDate()[area]).length;

/** Il numero accanto alla voce del menu e accanto al nome dell'area: le domande aperte di quell'area, le stesse che si vedono in pagina. */
export function ContoDomande({ area }: { area: AreaDomande }) {
  const n = useAperte(area);
  return n ? <span className="dm-conto" aria-label={n === 1 ? 'una domanda aperta' : `${n} domande aperte`}>{n}</span> : null;
}

/** In alto: le domande aperte dell'area che si sta guardando. Le altre si vedono dal numero accanto al nome della loro area. */
export function AvvisoDomande({ area }: { area: AreaDomande }) {
  const n = useAperte(area);
  if (!n) return null;
  return <a className="dm-avviso" href={`#${area}/domande`}><b>{n}</b><span>{n === 1 ? 'domanda aperta' : 'domande aperte'}</span></a>;
}
