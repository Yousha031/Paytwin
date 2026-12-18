import {useState, useRef} from 'react'
import {createClient} from '@supabase/supabase-js'

const env=import.meta.env
const roles=['Exporter','Buyer'] as const
type Role=typeof roles[number]

const clients=new Map<Role,ReturnType<typeof createClient>>()
function temporaryClient(role:Role){
  if(!clients.has(role))clients.set(role,createClient(env.VITE_SUPABASE_URL,env.VITE_SUPABASE_PUBLISHABLE_KEY,{
    auth:{persistSession:false,detectSessionInUrl:false,autoRefreshToken:false,storageKey:'signup-'+role}
  }))
  return clients.get(role)!
}

export default function LocalSignup({back,review}:{back:()=>void;review:boolean}){
  const [busy,setBusy]=useState(false)
  const [status,setStatus]=useState('')
  const [done,setDone]=useState(false)
  const [created,setCreated]=useState<Partial<Record<Role,string>>>({})
  const [show,setShow]=useState(false)
  const form=useRef<HTMLFormElement>(null)
  function credentials(role:Role){
    const data=new FormData(form.current!)
    return {email:String(data.get(role+'Email')).trim().toLowerCase(),password:String(data.get(role+'Password'))}
  }
  async function create(role:Role){
    if(busy)return
    const fields=form.current!.querySelectorAll<HTMLInputElement>('input[data-role="'+role+'"]')
    for(const field of fields)if(!field.reportValidity())return
    const values=credentials(role)
    if(values.email===credentials(role==='Buyer'?'Exporter':'Buyer').email){
      setStatus('Choose a different email for each company.');return
    }
    setBusy(true);setStatus('')
    const auth=temporaryClient(role).auth
    try{
      const {data,error}=await auth.signUp(values)
      if(error){setStatus(error.message || 'Registration failed. Check your details.');return}
      if(data.session)await auth.signOut({scope:'local'})
      setCreated(old=>({...old,[role]:values.email}))
      setStatus(review||data.session ? role+' registered.' :
        'Check the '+role.toLowerCase()+' inbox for a confirmation link. If already verified, continue below.')
    }catch{setStatus('Could not reach the sign-up service. Try again.')}
    finally{setBusy(false)}
  }
  async function link(event:React.FormEvent){
    event.preventDefault()
    if(busy)return
    const accounts={Exporter:credentials('Exporter'),Buyer:credentials('Buyer')}
    if(accounts.Exporter.email===accounts.Buyer.email){
      setStatus('Use two different addresses.');return
    }
    setBusy(true);setStatus('')
    const sessions=[]
    try{
      for(const role of roles){
        const auth=temporaryClient(role).auth
        const {data,error}=await auth.signInWithPassword(accounts[role])
        if(error||!data.session){
          setStatus(role+' sign-in failed. Check the password and verify the email before linking.');return
        }
        sessions.push({auth,token:data.session.access_token})
      }
      const response=await fetch(env.VITE_API_BASE_URL+'/local/signup/pair',{
        method:'POST',redirect:'error',cache:'no-store',signal:AbortSignal.timeout(20000),
        headers:{Authorization:'Bearer '+sessions[0].token,'Content-Type':'application/json'},
        body:JSON.stringify({buyer_token:sessions[1].token})
      })
      if(!response.ok){
        setStatus(response.status===409?'An account already belongs to another workspace. Use two new addresses.':
          'Could not link these accounts. Check both confirmations and the local backend.');return
      }
      form.current?.reset()
      setDone(true)
    }catch{setStatus('Connection interrupted. Retry linking with the same accounts.')}
    finally{
      await Promise.allSettled(sessions.map(s=>s.auth.signOut({scope:'local'})))
      setBusy(false)
    }
  }
  return <section>
    <button type="button" disabled={busy} onClick={back}>← Back to sign in</button>
    <h2>{done?'Your test workspace is ready':'Create test accounts'}</h2>
    {done ? <><p>Both companies share an agreement and two sample invoices. Sign in to each account in a separate tab.</p>
      <button onClick={back}>Sign in to workspace</button></> :
    <form ref={form} onSubmit={link}>
      <p>{review?'Temporary accounts disappear when the review server stops. Use fictional passwords.':
        'Use two unused addresses you control. Confirm both Supabase emails, then return here. Without custom Supabase SMTP, only team addresses can receive confirmation emails.'}</p>
      <fieldset disabled={busy}>
        {roles.map(role=><fieldset key={role} className="signup-role">
          <legend>{role}</legend>
          <label>{role} email<input type="email" name={role+'Email'} data-role={role} required maxLength={254}
            autoComplete="off" onChange={()=>setCreated(old=>({...old,[role]:undefined}))}/></label>
          <label>{role} password<input type={show?'text':'password'} name={role+'Password'} data-role={role}
            autoComplete="new-password" required minLength={12} maxLength={128} placeholder="At least 12 characters"/></label>
          <button type="button" disabled={!!created[role]} onClick={()=>void create(role)}>
            {created[role]?role+' registration submitted':'Sign up '+role.toLowerCase()}</button>
        </fieldset>)}
        <label className="signup-show"><input type="checkbox" checked={show} onChange={e=>setShow(e.target.checked)}/> Show passwords</label>
        <p>If you already registered both accounts, enter their details and skip the sign-up buttons.</p>
        <button type="submit">{busy?'Working…':'Link accounts and create workspace'}</button>
      </fieldset>
      <p role="status">{status}</p>
    </form>}
  </section>
}
