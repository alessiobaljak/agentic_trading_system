'use client';

import { useState } from 'react';
import { GIRI, prossimaVolta } from '../../lib/agenti';
import { giornoBreve, oraItaliana } from '../../lib/conti';
import { inAttesa, rispostaDi, salvaRisposta, togliRisposta, useDomande, useRisposteDate, type AreaDomande, type Data, type Domanda } from '../../lib/domande';
import { FraQuanto } from '../dettagli/Cornice';

/**
 * «Domande per te»: quello che aspetta una tua risposta, area per area, con il consiglio e cosa succede se non rispondi. Un tocco salva la risposta su Firebase;
 * la sessione la legge al giro dopo, la mette in pratica e la sposta fra «Le tue ultime risposte». Finché non l'ha letta si può cambiare. Se il salvataggio non
 * riesce, la frase si copia e si incolla in chat. Sotto, i passi che puoi fare solo tu.
 */
function UnaDomanda({ area, d, data: arrivata }: { area: AreaDomande; d: Domanda; data?: Data }) {
  const [inCorso, setInCorso] = useState<string | null>(null);
  const [problema, setProblema] = useState(false);
  const [punti, setPunti] = useState<string | null>(null);   // l'opzione che chiede quale punto cambiare
  // Firebase mostra subito la scelta anche senza rete: è «salvata» solo quando il server ha risposto (C500)
  const data = inCorso == null ? arrivata : undefined;
  const scegli = async (frase: string) => {
    setInCorso(frase);
    setProblema(false);
    try {
      await salvaRisposta(area, d.id, frase);
      setPunti(null);
    } catch {
      setProblema(true);
      await navigator.clipboard?.writeText(frase).catch(() => undefined);
    }
    setInCorso(null);
  };
  return (
    <article className="cr-pannello dm-domanda" data-calma={d.quandoVuoi || data ? '' : undefined}>
      <header><h2>{d.titolo}</h2><span>{data ? `hai risposto il ${oraItaliana(data.ora / 1000)}` : d.quandoVuoi ? 'quando vuoi' : `aspetta dal ${giornoBreve(d.del)}`}</span></header>
      <p>{d.testo}</p>
      {d.punti && <ol>{d.punti.map((p) => <li key={p}>{p}</li>)}</ol>}
      <dl>
        <div><dt>Il mio consiglio</dt><dd>{d.consiglio}</dd></div>
        {!data && <div><dt>Se non rispondi</dt><dd>{d.seNo}</dd></div>}
      </dl>
      <div className="dm-risposte" role="group" aria-label="la tua risposta">
        {d.opzioni.map((o) => {
          const sua = !!data?.scelta.startsWith(o.trim());
          const chiede = o.endsWith(' ') && !!d.punti;
          return (
            <button key={o} type="button" aria-pressed={sua} disabled={inCorso != null} onClick={() => (chiede ? setPunti(punti ? null : o) : void scegli(o.trim()))}>
              {inCorso === o.trim() ? 'Salvo…' : sua ? data!.scelta : chiede ? `${o.trim()}…` : o}
            </button>
          );
        })}
      </div>
      {punti && (
        <div className="dm-quale">
          <span>Quale punto?</span>
          {d.punti!.map((p, i) => <button key={p} type="button" title={p} disabled={inCorso != null} onClick={() => void scegli(`${punti.trim()} ${i + 1}`)}>{i + 1}</button>)}
        </div>
      )}
      {data && (
        <p className="dm-salvata" role="status">
          Salvata. La leggo al prossimo giro, fra <b><FraQuanto calcola={(adesso) => prossimaVolta(GIRI[area][0], adesso)} /></b>. Per farmela leggere subito, scrivimi in chat.
          {' '}<button type="button" onClick={() => void togliRisposta(area, d.id).catch(() => setProblema(true))}>Togli la risposta</button>
        </p>
      )}
      {problema && <p className="dm-problema" role="alert">Non sono riuscito a salvarla: ho copiato la frase, incollala in chat. Se succede sempre, manca la regola di Firebase fra i passi qui sotto.</p>}
    </article>
  );
}

export default function Domande({ area }: { area: AreaDomande }) {
  const { dati, errore } = useDomande();
  const date = useRisposteDate();
  const d = dati[area];
  const altra: AreaDomande = area === 'crypto' ? 'azioni' : 'crypto';
  const n = inAttesa(d, date[area]);
  const diLa = inAttesa(dati[altra], date[altra]);
  if (!d) return <p className="cr-nota">{errore ? 'Non riesco a leggere le domande da GitHub: riprovo da solo fra qualche minuto.' : 'Leggo le domande…'}</p>;
  return (
    <>
      <div className="ag-testa">
        <h1>{n === 0 ? 'Nessuna domanda per te' : n === 1 ? 'Una domanda per te' : `${n} domande per te`}</h1>
        <p>Tocca una risposta: si salva da sola e la leggo io.{diLa > 0 && <> Nelle {altra} {diLa === 1 ? 'ne aspetta' : 'ne aspettano'} <a href={`#${altra}/domande`}>{diLa === 1 ? 'una' : diLa}</a>.</>}</p>
      </div>
      <div className="dm-elenco">{[...d.domande].sort((a, b) => Number(!!a.quandoVuoi || !!rispostaDi(a, date[area])) - Number(!!b.quandoVuoi || !!rispostaDi(b, date[area])))
        .map((x) => <UnaDomanda key={x.id} area={area} d={x} data={rispostaDi(x, date[area])} />)}</div>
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
  const { dati } = useDomande();
  const n = inAttesa(dati[area], useRisposteDate()[area]);
  return n ? <span className="dm-conto" aria-label={`${n} in attesa`}>{n}</span> : null;
}

/** In alto, su ogni pagina: quante domande aspettano in tutto. Porta all'area che si sta guardando, o all'altra se qui non ce ne sono. */
export function AvvisoDomande({ area }: { area: string }) {
  const { dati } = useDomande();
  const date = useRisposteDate();
  const [c, a] = [inAttesa(dati.crypto, date.crypto), inAttesa(dati.azioni, date.azioni)];
  if (!c && !a) return null;
  const dove = area === 'azioni' ? (a ? 'azioni' : 'crypto') : c ? 'crypto' : 'azioni';
  return <a className="dm-avviso" href={`#${dove}/domande`}><b>{c + a}</b><span>{c + a === 1 ? 'domanda per te' : 'domande per te'}</span></a>;
}
