'use client';

import { useState } from 'react';
import { giornoBreve } from '../../lib/conti';
import { inAttesa, useDomande, type AreaDomande, type Domanda } from '../../lib/domande';

/**
 * «Domande per te»: quello che aspetta una tua risposta, area per area, con il consiglio e cosa succede se non rispondi. Una risposta si copia con un tocco e
 * si incolla in chat: la dashboard non scrive niente. Sotto, i passi che puoi fare solo tu e le ultime risposte con quello che ne è seguito.
 */
function Copia({ frase }: { frase: string }) {
  const [fatto, setFatto] = useState(false);
  const aperta = frase.endsWith(' ');
  return (
    <button type="button" className={fatto ? 'copiata' : undefined} onClick={() => {
      navigator.clipboard?.writeText(frase).then(() => { setFatto(true); setTimeout(() => setFatto(false), 3500); }, () => undefined);
    }}>{fatto ? 'Copiata: incollala in chat' : aperta ? `${frase.trim()}…` : frase}</button>
  );
}

function UnaDomanda({ d }: { d: Domanda }) {
  return (
    <article className="cr-pannello dm-domanda" data-calma={d.quandoVuoi ? '' : undefined}>
      <header><h2>{d.titolo}</h2><span>{d.quandoVuoi ? 'quando vuoi' : `aspetta dal ${giornoBreve(d.del)}`}</span></header>
      <p>{d.testo}</p>
      {d.punti && <ol>{d.punti.map((p) => <li key={p}>{p}</li>)}</ol>}
      <dl>
        <div><dt>Il mio consiglio</dt><dd>{d.consiglio}</dd></div>
        <div><dt>Se non rispondi</dt><dd>{d.seNo}</dd></div>
      </dl>
      <div className="dm-risposte">{d.opzioni.map((o) => <Copia key={o} frase={o} />)}</div>
    </article>
  );
}

export default function Domande({ area }: { area: AreaDomande }) {
  const { dati, errore } = useDomande();
  const d = dati[area];
  const altra: AreaDomande = area === 'crypto' ? 'azioni' : 'crypto';
  const n = inAttesa(d);
  const diLa = inAttesa(dati[altra]);
  if (!d) return <p className="cr-nota">{errore ? 'Non riesco a leggere le domande da GitHub: riprovo da solo fra qualche minuto.' : 'Leggo le domande…'}</p>;
  return (
    <>
      <div className="ag-testa">
        <h1>{n === 0 ? 'Nessuna domanda per te' : n === 1 ? 'Una domanda per te' : `${n} domande per te`}</h1>
        <p>Tocca una risposta per copiarla, poi incollala in chat.{diLa > 0 && <> Nelle {altra} {diLa === 1 ? 'ne aspetta' : 'ne aspettano'} <a href={`#${altra}/domande`}>{diLa === 1 ? 'una' : diLa}</a>.</>}</p>
      </div>
      <div className="dm-elenco">{[...d.domande].sort((a, b) => Number(!!a.quandoVuoi) - Number(!!b.quandoVuoi)).map((x) => <UnaDomanda key={x.id} d={x} />)}</div>
      {d.daFare.length > 0 && (
        <section className="cr-pannello">
          <h2>{d.daFareTitolo ?? 'Passi che puoi fare solo tu'}</h2>
          <ul className="dm-passi">
            {d.daFare.map((x) => <li key={x.titolo}><b>{x.titolo}</b><span>{x.dove}</span><span>{x.tempo}</span><span>{x.sblocca}</span></li>)}
          </ul>
        </section>
      )}
      {d.risposte.length > 0 && (
        <section className="cr-pannello">
          <h2>Le tue ultime risposte</h2>
          <ul className="dm-storia">
            {d.risposte.map((r) => <li key={r.titolo + r.del}><small>{giornoBreve(r.del)}</small><div><b>{r.titolo}</b><p>«{r.risposta}»</p><p>{r.fatto}</p></div></li>)}
          </ul>
        </section>
      )}
    </>
  );
}

/** Il numero accanto alla voce del menu. */
export function ContoDomande({ area }: { area: AreaDomande }) {
  const n = inAttesa(useDomande().dati[area]);
  return n ? <span className="dm-conto" aria-label={`${n} in attesa`}>{n}</span> : null;
}

/** In alto, su ogni pagina: quante domande aspettano in tutto. Porta all'area che si sta guardando, o all'altra se qui non ce ne sono. */
export function AvvisoDomande({ area }: { area: string }) {
  const { dati } = useDomande();
  const [c, a] = [inAttesa(dati.crypto), inAttesa(dati.azioni)];
  if (!c && !a) return null;
  const dove = area === 'azioni' ? (a ? 'azioni' : 'crypto') : c ? 'crypto' : 'azioni';
  return <a className="dm-avviso" href={`#${dove}/domande`}><b>{c + a}</b><span>{c + a === 1 ? 'domanda per te' : 'domande per te'}</span></a>;
}
