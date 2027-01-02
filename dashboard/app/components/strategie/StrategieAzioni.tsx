'use client';

import { useAdesso } from '../../lib/conti';
import { giornoBreve, oraItaliana, type TipoScheda } from '../comuni';
import { TestaScheda } from '../comuni/SchedaBase';
import QuadroAzioni from '../quadro/QuadroAzioni';
import { AvvisoGiro } from '../stock/SecondoDemo';
import { STRATEGIE_AZIONI, parteDi, useStrategieAzioni } from '../stock/elenco';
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
  const uno = STRATEGIE_AZIONI.find((s) => s.pagina === 'demo1');
  const v = tutte.azioni?.strategie?.vix_premio;
  const demo = tutte.azioni?.demo;
  const alle = (iso?: string) => (iso && Number.isFinite(Date.parse(iso)) ? oraItaliana(Date.parse(iso) / 1000) : '—');
  return (
    <>
      <QuadroAzioni />

      <h2 className="cr-gruppo-titolo">La prova degli ordini <span>una scheda per strategia: dicono se gli ordini partono bene, non quanto si guadagna; poi il conto vero</span></h2>
      {STRATEGIE_AZIONI.some((s) => s.conto2) && <AvvisoGiro dati={tutte.demo2} adesso={adesso} />}
      <div className="cr-griglia-veri">
        {uno && <Conto nome={uno.nome} colore={uno.colore} tipo="demo" link="#azioni/dettagli/demo1">
          <span><b>{v?.quote_attuali ? `Tiene ${v.quote_attuali.toLocaleString('it-IT')} quote di SPY` : 'In contanti'}</b></span>
          {v?.ora && <span>Ultima decisione {oraItaliana(v.ora)}{v.giorno_segnale ? `: ${v.acceso ? 'dentro' : 'fuori'}` : ''}</span>}
          {demo && <span>La borsa è {demo.mercato_aperto ? `aperta, chiude il ${alle(demo.prossima_chiusura)}` : `chiusa, apre il ${alle(demo.prossima_apertura)}`}</span>}
        </Conto>}
        {STRATEGIE_AZIONI.filter((s) => s.conto2).map((s) => {
          const p = parteDi(s, tutte.demo2);
          return (
            <Conto key={s.ramo} nome={s.nome} colore={s.colore} tipo="demo" link={`#azioni/dettagli/${s.pagina}`}>
              <span><b>{p?.dentro ? `Tiene ${p.quote.toLocaleString('it-IT', { maximumFractionDigits: 2 })} quote di ${p.simbolo}` : p?.fondo ? `Soldi fermi in ${p.fondo.simbolo}, rende come i titoli di Stato a 3 mesi` : 'In contanti'}</b></span>
              {p && <span>{p.prossima.testo}</span>}
            </Conto>
          );
        })}
        <Conto nome="Conto vero" colore="var(--serie-7)" tipo="vero">
          <span className="cr-spento"><span className="dot" aria-hidden="true" />Non c&apos;è ancora</span>
          <span>Le azioni lavorano solo sui conti demo e nel paper. Parte solo se lo chiedi tu, in modo esplicito.</span>
        </Conto>
      </div>
    </>
  );
}
