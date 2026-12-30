'use client';

import { useAdesso } from '../../lib/conti';
import { giornoBreve, oraItaliana, type TipoScheda } from '../comuni';
import { TestaScheda } from '../comuni/SchedaBase';
import QuadroAzioni from '../quadro/QuadroAzioni';
import { AvvisoGiro } from '../stock/SecondoDemo';
import { STRATEGIE_AZIONI, useStrategieAzioni } from '../stock/elenco';
import type { CSSProperties, ReactNode } from 'react';

/**
 * La prima schermata delle azioni, speculare a quella crypto (Strategie.tsx, 30 dicembre 2026): in cima il quadro con i numeri di tutte, sotto i conti con
 * ordini veri con quello che la classifica non dice. Il resto di ogni strategia sta in Dettagli.
 */
function Conto({ nome, colore, tipo, link, children }: { nome: string; colore: string; tipo: TipoScheda; link?: string; children: ReactNode }) {
  return (
    <article className="cr-scheda" data-tipo={tipo} style={{ '--colore-scheda': colore } as CSSProperties}>
      <TestaScheda nome={nome} colore={colore} tipo={tipo} />
      <div className="cr-righe">
        {children}
        {link && <a className="cr-vai" href={link} aria-label={`dettagli di ${nome}`}>Dettagli ›</a>}
      </div>
    </article>
  );
}

export default function StrategieAzioni() {
  const adesso = useAdesso();
  const tutte = useStrategieAzioni(adesso);
  const [uno, due, notte] = ['demo1', 'demo2', 'demo176'].map((p) => STRATEGIE_AZIONI.find((s) => s.pagina === p)!);
  const v = tutte.azioni?.strategie?.vix_premio;
  const demo = tutte.azioni?.demo;
  const n = tutte.azioni?.demo_notte;
  const aperte = tutte.demo2.parti.filter((p) => !p.chiusa || p.dentro);
  const dentro = aperte.filter((p) => p.dentro);
  const alle = (iso?: string) => (iso && Number.isFinite(Date.parse(iso)) ? oraItaliana(Date.parse(iso) / 1000) : '—');
  return (
    <>
      <QuadroAzioni />

      <h2 className="cr-gruppo-titolo">I conti con ordini veri <span>due conti demo di Alpaca con soldi finti, e il conto vero</span></h2>
      <AvvisoGiro dati={tutte.demo2} adesso={adesso} />
      <div className="cr-griglia-veri quattro">
        <Conto nome={uno.nome} colore={uno.colore} tipo="demo" link="#azioni/dettagli/demo1">
          <span><b>{v?.quote_attuali ? `Tiene ${v.quote_attuali.toLocaleString('it-IT')} quote di SPY` : 'In contanti'}</b></span>
          {v?.ora && <span>Ultima decisione {oraItaliana(v.ora)}{v.giorno_segnale ? `: ${v.acceso ? 'dentro' : 'fuori'}` : ''}</span>}
          {demo && <span>La borsa è {demo.mercato_aperto ? `aperta, chiude il ${alle(demo.prossima_chiusura)}` : `chiusa, apre il ${alle(demo.prossima_apertura)}`}</span>}
        </Conto>
        <Conto nome={due.nome} colore={due.colore} tipo="demo" link="#azioni/dettagli/demo2">
          <span><b>{dentro.length} strategie su {aperte.length} investite</b></span>
          <span>{dentro.length ? `Dentro: ${dentro.map((p) => `${p.numero} ${p.nome} (${p.simbolo})`).join(', ')}` : 'Tutte fuori, in contanti'}</span>
          <span>Prossimo giro {giornoBreve(tutte.demo2.prossimo_giro.slice(0, 10))}</span>
        </Conto>
        <Conto nome={notte.nome} colore={notte.colore} tipo="demo" link={n ? '#azioni/dettagli/demo176' : undefined}>
          {n ? (
            <>
              <span><b>{n.in_mano ? `${n.in_mano.comprati} azioni comprate, ${n.in_mano.venduti} vendute` : 'In contanti'}</b></span>
              <span>Notti in guadagno {n.buone ?? 0} su {n.quante ?? 0}</span>
            </>
          ) : <><span className="cr-spento"><span className="dot" aria-hidden="true" />Spenta</span><span>Sul conto demo gli ordini costano più di quanto guadagna una notte. Si decide insieme.</span></>}
        </Conto>
        <Conto nome="Conto vero" colore="var(--serie-7)" tipo="vero">
          <span className="cr-spento"><span className="dot" aria-hidden="true" />Non c&apos;è ancora</span>
          <span>Le azioni lavorano solo sui due conti demo e nel paper. Parte solo se lo chiedi tu, in modo esplicito.</span>
        </Conto>
      </div>
    </>
  );
}
