import {useEffect, useRef, useState} from 'react'
import {ApiError, type createApiClient} from './api/client'
import type * as S from './api/schema'
import AgreementBridge from './AgreementBridge'
import './live.css'

type Props = {identity:S.Me; request:ReturnType<typeof createApiClient>; expire:()=>void}
type Snapshot = {
  relationships:S.Relationship[]
  current?:S.Relationship
  change?:S.Change
  transactions:S.Transaction[]
  versions:S.VersionSummary[]
  events:S.AuditEvent[]
}
type Send = <T>(path:string, body:unknown, patch?:boolean)=>Promise<T>
type Run = (work:()=>Promise<void>, refresh?:boolean)=>void
const label=(s:string)=>s.replaceAll('_',' ').toLowerCase().replace(/^./,v=>v.toUpperCase())
const ver=(n:number)=>'V'+String(n).padStart(2,'0')
const detailFields = ['beneficiary_name','bank_name','bank_country','currency','account_number',
  'iban','swift_bic','branch','routing_code'] as const
const offlineReview = import.meta.env.DEV && import.meta.env.VITE_API_BASE_URL==='http://127.0.0.1:8017'
const record=<T,>(data:unknown)=>{
  if(!data || typeof data!=='object' || Array.isArray(data)) throw Error('Invalid response')
  return data as T
}
function binding(r:S.Relationship):S.KeepCurrentCommand {
  return {expected_relationship_revision:r.revision, expected_agreement_epoch:r.agreement_epoch,
    instruction_version_id:r.agreed_version.id, instruction_fingerprint:r.agreed_version.fingerprint}
}

export default function LiveWorkspace({identity,request,expire}:Props){
  const [data,setData]=useState<Snapshot>()
  const [inbox,setInbox]=useState<S.NotificationPage>()
  const [tab,setTab]=useState('Agreement')
  const [error,setError]=useState('')
  const [busy,setBusy]=useState(false)
  const [offline,setOffline]=useState(false)
  const lock=useRef(false)
  const generation=useRef(0)
  const keys=useRef(new Map<string,string>())
  const r=data?.current
  const root='/relationships/'+r?.id
  const get=<T,>(path:string)=>request(path,record<T>,undefined,AbortSignal.timeout(15000))
  async function pages<T>(path:string){
    const items:T[]=[]
    let cursor:string|null=null
    const seen=new Set<string>()
    do {
      const page:{items:T[];next_cursor:string|null}=await get(path+'?limit=100'+(cursor?'&cursor='+encodeURIComponent(cursor):''))
      items.push(...page.items)
      cursor=page.next_cursor
      if(cursor && seen.has(cursor)) throw Error('Repeated cursor')
      if(cursor) seen.add(cursor)
    } while(cursor)
    return items
  }
  const send:Send=async <T,>(path:string,body:unknown,patch=false)=>{
    const signature=JSON.stringify([path,body])
    const idempotencyKey=keys.current.get(signature)??crypto.randomUUID()
    keys.current.set(signature,idempotencyKey)
    const result=await request(path,record<T>,{method:patch?'PATCH':'POST',body,idempotencyKey},AbortSignal.timeout(45000))
    keys.current.delete(signature)
    return result
  }
  async function load(id?:string){
    const ticket=++generation.current
    const relationships=await pages<S.Relationship>('/relationships')
    const current=id?relationships.find(v=>v.id===id):relationships[0]
    if(id && !current) throw new ApiError(403,'ACCESS','Relationship unavailable')
    const path='/relationships/'+current?.id
    const [transactions,versions,events,change,notes]=await Promise.all([
      current?pages<S.Transaction>(path+'/transactions'):[],
      current?pages<S.VersionSummary>(path+'/versions'):[],
      current?pages<S.AuditEvent>(path+'/audit'):[],
      current?.pending_change?get<S.Change>('/changes/'+current.pending_change):undefined,
      get<S.NotificationPage>('/notifications')
    ])
    if(ticket!==generation.current) return
    setData({relationships,current,transactions,versions,events,change})
    setInbox(notes)
    setOffline(false)
  }
  const run:Run=async(work,refresh=true)=>{
    if(lock.current) return
    lock.current=true
    setBusy(true)
    setError('')
    try{
      await work()
      if(refresh) await load(r?.id)
    }catch(e){
      if(e instanceof ApiError && (e.status===401 || e.status===403)){expire();return}
      const fields=e instanceof ApiError?Object.keys(e.fieldErrors).join(', '):''
      setError(e instanceof ApiError ? label(e.code)+'. '+e.message+' '+fields :
        'Could not verify the result. Refresh before trying again.')
    }finally{lock.current=false;setBusy(false)}
  }
  useEffect(()=>{
    run(()=>load(),false)
    let stopped=false, timer:number, failures=0
    async function poll(){
      if(stopped || document.hidden || lock.current) return
      const ticket=generation.current
      try{
        const next=await get<S.NotificationPage>('/notifications')
        if(stopped || ticket!==generation.current || lock.current) return
        setInbox(old=>old && old.items.length>next.items.length && old.items[0]?.id===next.items[0]?.id
          ? {...next,items:[...next.items,...old.items.slice(next.items.length)],next_cursor:old.next_cursor}:next)
        failures=0
        setOffline(false)
      }catch(e){
        if(stopped) return
        if(e instanceof ApiError && [401,403].includes(e.status)) return expire()
        failures++
        setOffline(true)
      }
    }
    function schedule(){
      clearTimeout(timer)
      timer=window.setTimeout(async()=>{await poll();if(!stopped)schedule()},Math.min(4000*2**failures,60000))
    }
    function focus(){void poll();schedule()}
    schedule()
    document.addEventListener('visibilitychange',focus)
    return ()=>{stopped=true;generation.current++;clearTimeout(timer);document.removeEventListener('visibilitychange',focus)}
  },[])
  const c=data?.change
  const v=r?.agreed_version
  return <div className="live">
    <div className="bar"><div><small>{identity.organization_type} · COMPANY WORKSPACE</small>
      <h2>{identity.display_name}</h2></div><div><a className="cta" href={'#/app/profile/'+identity.organization_type.toLowerCase()}>My profile</a> <a href="#/login">Manage session</a></div></div>
    <div className="bar">
      <nav>{['Agreement','Transactions','History','Inbox','Audit'].map(t=>
        <button key={t} aria-pressed={tab===t} onClick={()=>setTab(t)} disabled={busy}>{t}{t==='Inbox'?' · '+(inbox?.unread_count??0):''}</button>)}</nav>
      <button disabled={busy} onClick={()=>run(()=>load(r?.id),false)}>Refresh</button>
    </div>
    {error && <p role="alert">{error}</p>}
    {offline && <p role="status">Inbox updates paused. Retrying automatically.</p>}
    {busy && <p aria-live="polite">Updating workspace…</p>}
    {data && !r && <p>Your account has no shared relationships yet.</p>}
    {data && data.relationships.length>1 && <label>Relationship<select disabled={busy} value={r?.id}
      onChange={e=>{const id=e.target.value;run(()=>load(id),false)}}>
      {data.relationships.map(item=><option key={item.id} value={item.id}>{item.agreed_version.canonical_details.beneficiary_name} · {item.id}</option>)}
    </select></label>}
    <fieldset disabled={busy}>
    {r && v && <div key={r.id}>
      <p><b>{v.canonical_details.beneficiary_name}</b> · {ver(v.version_no)} · Epoch {r.agreement_epoch} · Revision {r.revision}</p>
      {r.review_hold && <div role="alert"><p>Review hold · {label(r.hold_reason??'Review required')}. Payment confirmation is paused.</p>
        <p>If the change was rejected or expired, both companies must freshly confirm keeping the agreed version at this agreement epoch. Check with the other company if its confirmation is pending. After recovery, review affected transactions again and submit fresh confirmations.</p>
      </div>}
      {tab==='Agreement' && <div className="columns">
        <section><small>CURRENT AGREEMENT</small><h2>{v.canonical_details.bank_name}</h2>
          <AgreementBridge reference="CURRENT" version={ver(v.version_no)} state={r.review_hold?'revalidation':c?'pending':'agreed'}/>
          <Fields details={v.canonical_details}/><p>Fingerprint <code>{v.fingerprint}</code></p>
          {r.allowed_actions.includes('keep_current') && <button onClick={()=>run(async()=>{
            await send(root+'/keep-current-confirmations',binding(r))
          })}>Confirm keeping {ver(v.version_no)}</button>}
        </section>
        {c ? <section><small>{label(c.source)}</small><h2>{label(c.status)}</h2>
          <p>Proposed {ver(c.proposed_version.version_no)} · Expires {new Date(c.expires_at).toLocaleString()}</p>
          <Changes diff={c.diff}/><code>{c.proposed_version.fingerprint}</code>
          {c.allowed_actions.length > 0 && <p>Before approving or accepting changed details, reconfirm them using a previously trusted contact number or channel. Confirm with someone authorized at the company and record the outcome in your own verification process.</p>}
          {c.decisions.map(d=><p key={d.created_at}>{label(d.decision)} · {new Date(d.created_at).toLocaleString()}</p>)}
          <p>Email · {c.notification_summary.queued} queued · {c.notification_summary.provider_accepted} accepted by provider · {c.notification_summary.failed} failed</p>
          {c.allowed_actions.map(action=><button key={action} onClick={()=>run(async()=>{
            await send('/changes/'+c.id+'/'+action,{expected_relationship_revision:r.revision,expected_request_revision:c.revision,
              proposed_version_id:c.proposed_version.id,proposed_fingerprint:c.proposed_version.fingerprint} satisfies S.ChangeCommand)
          })}>{label(action)}</button>)}
        </section> : r.allowed_actions.includes('create_change') &&
          <Proposal key={r.revision} r={r} run={run} send={send} buyer={identity.organization_type==='BUYER'}/>}
      </div>}
      {tab==='Transactions' && <>
        {r.allowed_actions.includes('create_transaction') && <details><summary>New transaction</summary>
          <Invoice r={r} run={run} send={send}/></details>}
        {data.transactions.length===0 && <p>No invoices yet.</p>}
        <div className="columns">{data.transactions.map(t=><section key={t.id+':'+t.revision}>
          <small>{label(t.payment_state)} · {ver(t.instruction_version.version_no)}</small>
          <h2>{t.invoice_ref}</h2><strong>{t.currency} {t.amount}</strong>
          <p>{label(t.validation.status)} · Revision {t.revision}</p>
          <p>{t.validation.reasons.map(label).join(' · ')}</p>
          <details><summary>Bound instructions and attestations</summary>
            <Fields details={t.instruction_version.canonical_details}/><code>{t.instruction_version.fingerprint}</code>
            {t.attestations.map(a=><p key={a.created_at+a.organization_id}>{a.organization_id===r.buyer_org_id?'Buyer':'Exporter'} · Epoch {a.agreement_epoch} · Revision {a.transaction_revision}</p>)}
          </details>
          {t.allowed_actions.includes('edit') && <details><summary>Edit invoice</summary><Invoice r={r} t={t} run={run} send={send}/></details>}
          {t.allowed_actions.filter(a=>a!=='edit').map(a=><button key={a} onClick={()=>run(async()=>{
            const path='/transactions/'+t.id+'/'
            if(a==='attest'||a==='rebind') await send(path+(a==='attest'?'attestations':'rebind'),
              {...binding(r),expected_transaction_revision:t.revision} satisfies S.TransactionCommand)
            else if(a==='report_initiated'||a==='report_paid') await send(path+'payment-state',{
              expected_transaction_revision:t.revision,expected_relationship_revision:r.revision,
              payment_state:a==='report_initiated'?'INITIATED':'PAID_REPORTED'} satisfies S.PaymentCommand)
          })}>{label(a)}</button>)}
        </section>)}</div>
      </>}
      {tab==='History' && <section><h2>Instruction history</h2>{data.versions.map(item=>
        <details key={item.id}><summary>{ver(item.version_no)} · {label(item.status)} · {item.masked_details.bank_name}</summary>
          <Fields details={item.masked_details}/><code>{item.fingerprint}</code>
          {[...item.authorizations,...item.agreements].map(e=><p key={e.created_at+e.actor_id}>{label(e.decision)} · {new Date(e.created_at).toLocaleString()}</p>)}
        </details>)}</section>}
      {tab==='Audit' && <section><h2>Audit trail</h2>{data.events.map(e=><p key={e.id}><b>{label(e.action)}</b> · {new Date(e.created_at).toLocaleString()}<br/>Reference {e.entity_ref}</p>)}</section>}
    </div>}
    {tab==='Inbox' && inbox && <section><h2>Notifications</h2>
      {!inbox.items.length && <p>No notifications yet.</p>}
      {inbox.items.map(n=><div className="bar" key={n.id}><p><b>{label(n.type)}</b> · {new Date(n.created_at).toLocaleString()}<br/>
        Email · {label(n.delivery_status)} · {n.entity_ref}</p>
        {!n.read_at && <button onClick={()=>run(async()=>{await send('/notifications/'+n.id,{read:'READ'},true)})}>Mark read</button>}</div>)}
      {inbox.next_cursor && <button onClick={()=>run(async()=>{
        const next=await get<S.NotificationPage>('/notifications?cursor='+encodeURIComponent(inbox.next_cursor!))
        setInbox({...next,items:[...inbox.items,...next.items]})
      },false)}>Older notifications</button>}
    </section>}
    </fieldset>
  </div>
}

function Fields({details}:{details:S.Details|S.MaskedDetails}){
  return <dl>{detailFields.filter(k=>details[k]).map(k=>
    <div key={k}><dt>{label(k)}</dt><dd>{details[k]}</dd></div>)}</dl>
}
function Changes({diff}:{diff:S.Diff[]}){
  return <dl>{diff.map(d=><div key={d.field}><dt>{label(d.field)}</dt>
    <dd><del>{d.before??'Empty'}</del> → <strong>{d.after??'Empty'}</strong></dd></div>)}</dl>
}

type Editor={r:S.Relationship;run:Run;send:Send}
function Invoice({r,t,run,send}:Editor & {t?:S.Transaction}){
  return <form onSubmit={e=>{
    e.preventDefault()
    const form=e.currentTarget, fields=new FormData(form)
    const invoice={amount:String(fields.get('amount')),invoice_ref:String(fields.get('invoice')),currency:r.agreed_version.canonical_details.currency}
    run(async()=>{
      if(t) await send('/transactions/'+t.id,{...invoice,expected_transaction_revision:t.revision} satisfies S.EditTransaction,true)
      else await send('/transactions',{...invoice,relationship_id:r.id,expected_relationship_revision:r.revision,
        instruction_version_id:r.agreed_version.id} satisfies S.CreateTransaction)
      form.reset()
    })
  }}>
    <label>Invoice reference<input required name="invoice" defaultValue={t?.invoice_ref}/></label>
    <label>Amount ({r.agreed_version.canonical_details.currency})<input required name="amount" inputMode="decimal" defaultValue={t?.amount}/></label>
    <button>{t?'Save invoice':'Create transaction'}</button>
  </form>
}

function Proposal({r,run,send,buyer}:Editor & {buyer:boolean}){
  const [email,setEmail]=useState('')
  const [source,setSource]=useState<S.Extraction>()
  const [review,setReview]=useState<S.ExtractionReview>()
  const [preview,setPreview]=useState<S.InstructionPreview>()
  const [fields,setFields]=useState<S.ReviewedInput>(r.agreed_version.canonical_details)
  const path='/relationships/'+r.id
  const base={expected_relationship_revision:r.revision,base_version_id:r.agreed_version.id}
  return <section>
    <small>{buyer?'BUYER REPORT':'EXPORTER PROPOSAL'}</small>
    <h2>Review new instructions</h2>
    <details open={!!source}><summary>Extract from email</summary>
      <label>Original email<textarea maxLength={20000} readOnly={!!source} value={email} onChange={e=>setEmail(e.target.value)}/></label>
      {!source && <><p>{offlineReview ? 'Groq is offline in local review. You can test manual correction with fictional text.' : 'Use fictional details only. Extraction sends this text to Groq.'}</p>
        <button disabled={!email.trim()} onClick={()=>run(async()=>{
          const result=await send<S.Extraction>('/extractions',{email_text:email,relationship_id:r.id})
          setSource(result)
          setPreview(undefined)
          setFields({...result.fields,schema_version:'1'})
        },false)}>Extract fields</button></>}
      {source && <>
        <p>{label(source.status)} · Verify every field before submitting.</p>
        <p>{[...source.missing_fields,...source.ambiguities].map(label).join(' · ')}</p>
        {source.evidence.map((e,i)=><p key={i}><b>{label(e.field)}</b> “{e.quote}”</p>)}
        <button onClick={()=>{setSource(undefined);setPreview(undefined);setReview(undefined);setFields(r.agreed_version.canonical_details)}}>Start over</button>
      </>}
    </details>
    {detailFields.map(k=>{
      return <label key={k}>{label(k)}<input value={fields[k]??''} readOnly={!!review} onChange={e=>{
        setFields({...fields,[k]:e.target.value||null});setPreview(undefined)
      }}/></label>
    })}
    <button onClick={()=>run(async()=>{
      setPreview(await send<S.InstructionPreview>(path+'/instruction-preview',{...base,reviewed_fields:fields}))
    },false)}>Preview changes</button>
    {preview && <>
      <Changes diff={preview.diff}/>
      {!preview.complete && <p role="alert">Check required fields · {preview.missing_fields.join(', ')}</p>}
      {preview.complete && !preview.changed_field_count && <p>No changes to submit.</p>}
      {preview.complete && preview.changed_field_count>0 && <>
        <code>{preview.fingerprint}</code>
        {source && !review ? <button onClick={()=>run(async()=>{
          setReview(await send<S.ExtractionReview>('/extractions/'+source.id+'/review',{reviewed_fields:fields}))
        },false)}>Save reviewed fields</button> : <>
          {review && <p>Corrected fields · {review.corrected_fields.map(label).join(', ')||'None'}</p>}
          <button onClick={()=>run(async()=>{
            await send(path+'/changes',{...base,reviewed_fields:fields,extraction_run_id:source?.id??null})
          })}>{buyer?'Report change':'Submit proposal'}</button>
        </>}
      </>}
    </>}
  </section>
}
