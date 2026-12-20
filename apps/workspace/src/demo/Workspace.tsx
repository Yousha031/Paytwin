import {useEffect, useRef, useState} from 'react'
import {initialState, transition, type Actor, type Command, type Details} from './model'
import AgreementBridge from '../AgreementBridge'
import {UnderlinedLink} from '../visual/UnderlinedLink'

const labels: Record<keyof Details, string> = {beneficiary:'Beneficiary', bank:'Bank', branch:'Branch', account:'Account', swift:'SWIFT / BIC'}
const fields = Object.keys(labels) as (keyof Details)[]
const routes = [
  ['Dashboard','#/app'], ['Instructions','#/app/instructions'], ['Review email','#/app/review-email'],
  ['Review change','#/app/changes/demo'], ['Transactions','#/app/transactions/demo'],
  ['Notifications','#/app/notifications'], ['Audit history','#/app/audit'],
]

export default function Workspace() {
  const [state, setState] = useState(initialState)
  const [route, setRoute] = useState(location.hash)
  const [drawer, setDrawer] = useState(false)
  const [message, setMessage] = useState('')
  const [mode, setMode] = useState('ready')
  const heading = useRef<HTMLHeadingElement>(null)
  useEffect(() => {
    const update = () => {setRoute(location.hash); setDrawer(false); setMessage(''); setMode('ready')}
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])
  useEffect(() => {heading.current?.focus()}, [route])
  function send(command: Command) {
    try {
      const next = transition(state, command, new Date().toISOString())
      setState(next); setMessage('Demo updated.')
    } catch (error) {setMessage(error instanceof Error ? error.message : 'Action failed.')}
  }
  const title = routes.find(([,path]) => path === route)?.[0] ?? 'Page unavailable'
  const version = 'V' + String(state.active).padStart(2,'0')
  const pending = ['AUTHORIZATION','ACCEPTANCE'].includes(state.phase)
  const proposalVersion = state.phase === 'AGREED' ? state.active : state.active + 1
  return <main>
    <a className="skip-link" href="#workspace-content" onClick={event => {event.preventDefault(); heading.current?.focus()}}>Skip to content</a>
    <header className="workspace-header"><a href="#/app">◈ PAYTWIN</a>
      <button aria-expanded={drawer} aria-controls="workspace-nav" onClick={() => setDrawer(!drawer)}>Menu</button>
    </header>
    {drawer && <nav id="workspace-nav" aria-label="Workspace" onKeyDown={event => {if (event.key === 'Escape') {setDrawer(false); (document.querySelector('.workspace-header button') as HTMLButtonElement)?.focus()}}}>
      {routes.map(([name,href]) => <UnderlinedLink key={href} href={href} current={route === href}>{name}</UnderlinedLink>)}
      <a href="#/">Welcome</a>
    </nav>}
    <aside className="demo-notice">Frontend demo · Fictional data · Changes last until reload
      <label>Demo actor<select value={state.actor} onChange={event => send({type:'actor', actor:event.target.value as Actor})}>
        <option value="requester">Exporter requester</option><option value="approver">Separate exporter approver</option><option value="buyer">Overseas buyer</option>
      </select></label>
    </aside>
    <h1 id="workspace-content" ref={heading} tabIndex={-1}>{title}</h1>
    <p role="status" aria-live="polite">{message}</p>
    {route === '#/app' ? <>
      <label>Preview response state<select value={mode} onChange={event => setMode(event.target.value)}>
        {['ready','loading','empty','error'].map(value => <option key={value}>{value}</option>)}
      </select></label>
      {mode === 'loading' ? <p role="status">Loading relationship…</p> :
        mode === 'error' ? <section role="alert"><p>Relationship could not be loaded.</p><button onClick={() => setMode('ready')}>Retry</button></section> :
        mode === 'empty' ? <section><h2>No relationships</h2><p>Assigned exporter and buyer relationships appear here.</p></section> :
        <div className="grid gap-6 lg:grid-cols-3">
          <section><h2>Needs your action</h2><p>{state.hold ? 'Review hold active' : pending ? 'Instruction change pending' : 'No instruction review pending'}</p>
            <a className="cta" href="#/app/changes/demo">Review change</a><a className="cta" href="#/app/review-email">Propose change</a></section>
          <section><h2>Agreed instruction</h2><p>PAY-001 / {version}</p><AgreementBridge state={pending ? 'pending' : 'agreed'} version={version}/><a href="#/app/instructions">Version history</a></section>
          <section><h2>Transaction review</h2><p>{state.transaction.invoice}</p><p>{state.hold ? 'Review hold' : state.transaction.version !== state.active ? 'Revalidation required' : state.transaction.attestations.length === 2 ? 'Both companies confirmed' : 'Fresh confirmation required'}</p><a className="cta" href="#/app/transactions/demo">Open transaction</a></section>
        </div>}
    </> : route === '#/app/instructions' ? <div className="grid gap-6 lg:grid-cols-2">
      <section><h2>Agreed {version}</h2><dl>{fields.map(field => <div key={field}><dt>{labels[field]}</dt><dd>{state.details[field]}</dd></div>)}</dl></section>
      <section><h2>Version history</h2><p>{version} — Agreed</p>{state.versions.map((details,index) => <details key={index}><summary>V{String(index+1).padStart(2,'0')} — Superseded</summary><dl>{fields.map(field => <div key={field}><dt>{labels[field]}</dt><dd>{details[field]}</dd></div>)}</dl></details>)}<p>Pending state — {state.phase}</p><a href="#/app/changes/demo">Review proposal</a></section>
    </div> : route === '#/app/review-email' ? <Proposal key={state.revision} details={state.details} disabled={state.actor !== 'requester' || pending || state.hold} send={send}/> :
      route === '#/app/changes/demo' ? <section>
        <h2>{state.phase === 'NONE' ? 'No proposed change' : 'Proposed V' + String(proposalVersion).padStart(2,'0')}</h2>
        <p>{state.phase} · Relationship revision {state.revision} · Epoch {state.epoch}</p>
        <p>{state.hold ? 'Review hold active' : 'Review hold clear'}</p>
        {pending && <p>Before approving changed details, reconfirm them using a previously trusted contact number or channel.</p>}
        {state.source && <details><summary>Source evidence</summary><p className="whitespace-pre-wrap">{state.source}</p></details>}
        {state.proposed && <Comparison current={state.phase === 'AGREED' ? state.versions.at(-1) ?? state.details : state.details} proposed={state.proposed}/>}
        <p>Demo fingerprint — DEMO-V{proposalVersion} · Revision {state.revision}</p>
        {state.phase === 'AUTHORIZATION' && state.actor === 'requester' && <p>A separate exporter approver must review your request.</p>}
        {state.phase === 'AUTHORIZATION' && state.actor === 'approver' && <><Confirm text="Authorize proposed version" onConfirm={() => send({type:'decision',decision:'authorize'})}/><Confirm text="Deny proposed version" onConfirm={() => send({type:'decision',decision:'deny'})}/></>}
        {state.phase === 'ACCEPTANCE' && state.actor === 'buyer' && <><Confirm text="Accept proposed version" onConfirm={() => send({type:'decision',decision:'accept'})}/><Confirm text="Reject proposed version" onConfirm={() => send({type:'decision',decision:'reject'})}/></>}
        {pending && <button onClick={() => send({type:'decision',decision:'expire'})}>Simulate server expiry</button>}
        {state.hold && ['REJECTED','EXPIRED'].includes(state.phase) && <>
          <h2>Keep-current recovery</h2><p>Both companies must confirm {version} at epoch {state.epoch}.</p>
          <p>{state.recovery.length} of 2 company confirmations recorded.</p>
          <p>Exporter — {state.recovery.includes('approver') ? 'Confirmed' : 'Confirmation pending'}. Buyer — {state.recovery.includes('buyer') ? 'Confirmed' : 'Confirmation pending'}.</p>
          {state.actor !== 'requester' && !state.recovery.includes(state.actor) && <Confirm text={'Confirm keep ' + version} onConfirm={() => send({type:'recover'})}/>}
        </>}
        <a className="cta" href="#/app/review-email">Review an email</a>
      </section> : route === '#/app/transactions/demo' ? <section>
        <AgreementBridge state={state.hold ? 'pending' : state.transaction.version !== state.active ? 'revalidation' : 'agreed'} version={version}/>
        <h2>{state.transaction.invoice}</h2><p>{state.transaction.amount} {state.transaction.currency} · {state.transaction.payment}</p>
        <p>Selected V{String(state.transaction.version).padStart(2,'0')} · Current {version} · Transaction revision {state.transaction.revision} · Epoch {state.epoch}</p>
        <p>Fingerprint DEMO-V{state.transaction.version}</p>
        <p>{state.hold ? 'REVIEW HOLD' : state.transaction.version !== state.active ? 'REVALIDATION REQUIRED' : state.transaction.attestations.length === 2 ? 'BOTH PARTIES CONFIRMED' : 'AWAITING CONFIRMATIONS'}</p>
        <p>Exporter — {state.transaction.attestations.includes('approver') ? 'Confirmed' : 'Pending'}</p>
        <p>Buyer — {state.transaction.attestations.includes('buyer') ? 'Confirmed' : 'Pending'}</p>
        <TransactionEditor key={state.transaction.revision} transaction={state.transaction} send={send}/>
        <TransactionEditor create transaction={state.transaction} send={send}/>
        {state.savedTransactions.length > 0 && <div><h3>Other transactions</h3>{state.savedTransactions.map(item => <button key={item.invoice} onClick={() => send({type:'select-transaction',invoice:item.invoice})}>{item.invoice}</button>)}</div>}
        {!state.hold && state.transaction.version !== state.active && <Confirm text={'Rebind to ' + version} onConfirm={() => send({type:'rebind'})}/>}
        {!state.hold && state.transaction.version === state.active && state.actor !== 'requester' && !state.transaction.attestations.includes(state.actor) && <Confirm text="Confirm transaction details" onConfirm={() => send({type:'attest'})}/>}
      </section> : route === '#/app/notifications' ? <section>
        <h2>{state.unread.length} unread</h2>
        {state.events.slice(1).reverse().map(event => <article key={event.id} className="event"><h3>{event.text}</h3><p>{state.unread.includes(event.id) ? 'Unread' : 'Read'} · In-app demo event</p><a href="#/app/audit">Open audit history</a>{state.unread.includes(event.id) && <button onClick={() => send({type:'read',id:event.id})}>Mark read</button>}</article>)}
        {state.events.length === 1 && <p>No new notifications.</p>}
        <p>Email integration awaits the backend. Delivery status will distinguish queued, provider accepted, and failed.</p>
      </section> : route === '#/app/audit' ? <section><h2>PAY-001 history</h2>
        <ol>{state.events.map(event => <li className="event" key={event.id}><time>{new Date(event.time).toISOString()}</time><p>{event.actor} — {event.text}</p></li>)}</ol>
      </section> : <section><p>This page is unavailable.</p><a href="#/app">Go to dashboard</a></section>}
    <footer><p>Navigation component adapted from <a href="https://skiper-ui.com">Skiper UI</a>.</p></footer>
  </main>
}

function Confirm({text,onConfirm}: {text:string; onConfirm:()=>void}) {
  const [open,setOpen] = useState(false)
  return <div className="confirmation">
    <button onClick={() => setOpen(!open)} aria-expanded={open}>{text}</button>
    {open && <div role="group" aria-label={text}><p>Review the exact version, revision and epoch shown above before confirming.</p>
      <button onClick={() => {setOpen(false); onConfirm()}}>Confirm</button><button onClick={() => setOpen(false)}>Cancel</button></div>}
  </div>
}
function Comparison({current,proposed}: {current:Details; proposed:Details}) {
  return <div className="table-scroll" tabIndex={0} role="region" aria-label="Scrollable instruction comparison"><table><caption>Instruction comparison</caption><thead><tr><th>Field</th><th>Agreed</th><th>Proposed</th><th>Change</th></tr></thead><tbody>
    {fields.map(field => <tr key={field} className={current[field] !== proposed[field] ? 'bg-amber-100' : ''}><th>{labels[field]}</th><td>{current[field]}</td><td>{proposed[field]}</td><td>{current[field] === proposed[field] ? 'Unchanged' : 'Changed'}</td></tr>)}
  </tbody></table></div>
}
function Proposal({details, disabled, send}: {details:Details; disabled:boolean; send:(command:Command)=>void}) {
  const [draft,setDraft] = useState(details)
  const [source,setSource] = useState('Fictional sample email. Change bank to Fictional Bank B. Confirm the remaining fields with the exporter.')
  const [reviewed,setReviewed] = useState(false)
  return <section><h2>Source email and reviewed details</h2><label>Source email<textarea value={source} maxLength={10000} onChange={event => {setSource(event.target.value); setReviewed(false)}}/></label>
    <p>Manual entry is available while AI extraction is unconfigured. Keep source text alongside your corrections for review.</p>
    <form onSubmit={event => {event.preventDefault(); if(reviewed) send({type:'propose',details:draft,source})}}>
      {fields.map(field => <label key={field}>{labels[field]}<input required maxLength={200} value={draft[field]} onChange={event => {setDraft({...draft,[field]:event.target.value}); setReviewed(false)}}/></label>)}
      <Comparison current={details} proposed={draft}/>
      <label className="check"><input type="checkbox" checked={reviewed} onChange={event => setReviewed(event.target.checked)}/>I reviewed these details against the source.</label>
      <button disabled={disabled || !reviewed || !source.trim()}>Submit demo proposal</button>
      {disabled && <p>Switch to the demo requester and resolve the existing review before proposing another change.</p>}
    </form></section>
}
function TransactionEditor({transaction,send,create = false}: {transaction:ReturnType<typeof initialState>['transaction']; send:(command:Command)=>void; create?:boolean}) {
  return <details><summary>{create ? 'New transaction' : 'Edit transaction'}</summary><form onSubmit={event => {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    send({type:create ? 'create-transaction' : 'transaction', invoice:String(data.get('invoice')), amount:String(data.get('amount')), currency:String(data.get('currency'))})
  }}>
    <label>Invoice<input name="invoice" defaultValue={create ? '' : transaction.invoice} required maxLength={100}/></label>
    <label>Amount<input name="amount" defaultValue={create ? '' : transaction.amount} required inputMode="decimal" pattern="[0-9]{1,12}(\.[0-9]{1,2})?"/></label>
    <label>Currency<select name="currency" defaultValue={transaction.currency}>{['USD','EUR','GBP'].map(value => <option key={value}>{value}</option>)}</select></label>
    <button>{create ? 'Create demo transaction' : 'Save demo transaction'}</button>
  </form></details>
}
