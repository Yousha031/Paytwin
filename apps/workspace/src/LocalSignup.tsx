import {useState} from 'react'
import {createClient} from '@supabase/supabase-js'

const env=import.meta.env
const {auth}=createClient(env.VITE_SUPABASE_URL,env.VITE_SUPABASE_PUBLISHABLE_KEY,{
  auth:{persistSession:false,detectSessionInUrl:false,autoRefreshToken:false,storageKey:'signup'}
})

export default function LocalSignup({back,review,pending}:{back:()=>void;review:boolean;pending?:{email:string;token:string}}){
  const [role,setRole]=useState<'Exporter'|'Buyer'>()
  const [existing,setExisting]=useState(false)
  const [token,setToken]=useState(pending?.token ?? '')
  const [email,setEmail]=useState(pending?.email ?? '')
  const [accept,setAccept]=useState(false)
  const [code,setCode]=useState('')
  const [busy,setBusy]=useState(false)
  const [status,setStatus]=useState('')
  const [done,setDone]=useState(false)
  const partner=role==='Exporter'?'Buyer':'Exporter'

  async function revoke(){
    setBusy(true)
    try{
      const res=await fetch(env.VITE_API_BASE_URL+'/local/signup/invitations/revoke',{
        method:'POST',redirect:'error',headers:{Authorization:'Bearer '+token}})
      if(!res.ok)throw Error()
      setCode('')
      setStatus('No outgoing invitation is active.')
    }catch{setStatus('Could not cancel the invitation. Please try again.')}
    finally{setBusy(false)}
  }
  async function submit(event:React.FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(busy || !role)return
    const fields=new FormData(event.currentTarget)
    setBusy(true)
    setStatus('')
    try{
      if(!token){
        const credentials={email:email.trim(),password:String(fields.get('password'))}
        if(!existing){
          const {data,error}=await auth.signUp(credentials)
          if(error){setStatus(error.message);return}
          setExisting(true)
          if(!review && !data.session){
            setStatus('Confirm your email, then sign in here to continue.')
            return
          }
          if(data.session){setToken(data.session.access_token);return}
        }
        const {data,error}=await auth.signInWithPassword(credentials)
        if(error || !data.session){setStatus('Check your email and password and confirm your account.');return}
        setToken(data.session.access_token)
        return
      }
      const response=await fetch(env.VITE_API_BASE_URL+'/local/signup/invitations',{
        method:'POST',redirect:'error',cache:'no-store',signal:AbortSignal.timeout(20000),
        headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},
        body:JSON.stringify({role,partner:fields.get('partner'),code:accept?fields.get('code'):undefined})
      })
      const result=await response.json()
      if(!response.ok){
        if(response.status===404){
          setStatus('Invitations are unavailable on this server. Restart the updated Paytwin launcher. Restarting review mode deletes temporary accounts and data.')
          return
        }
        if(response.status===401){setStatus('Your session expired. Return to sign in.');return}
        setStatus(typeof result.detail==='string'?result.detail:'Check your invitation details and try again.')
      }else if(accept){
        setDone(true)
        setToken('')
        if(!pending)void auth.signOut({scope:'local'})
      }else setCode(result.code)
    }catch{setStatus('Connection interrupted. Please try again.')}
    finally{setBusy(false)}
  }

  return <section>
    <button type="button" disabled={busy} onClick={()=>{if(token && !pending)void auth.signOut({scope:'local'});back()}}>Back to sign in</button>
    {done ? <><h2>Your workspace is ready</h2><p>Both companies can now sign in and open the shared workspace.</p>
      <button onClick={back}>Sign in to workspace</button></> :
    !role ? <><h2>{pending?'Connect your workspace':'Choose your role'}</h2>
      {pending ? <><p>Signed in as {email}. This account has no active workspace access.</p>
        <p>Choose your role to create or accept an invitation. If your partner already accepted, return to sign in again.</p></> :
        <p>Create your own account or return to manage an invitation.</p>}
      <div className="signup-role">
        <button onClick={()=>setRole('Exporter')}>Exporter</button>
        <button onClick={()=>setRole('Buyer')}>Buyer</button>
      </div></> :
    <form onSubmit={submit}>
      <h2>{role} {token?'invitations':existing?'sign in':'sign up'}</h2>
      <fieldset disabled={busy} className="signup-role">
        {!token ? <>
          {review && <p>Use fictional credentials. Review accounts disappear when the server stops.</p>}
          <label>Your email<input type="email" autoComplete="email" required maxLength={254} value={email} onChange={e=>setEmail(e.target.value)}/></label>
          <label>Your password<input name="password" type="password" autoComplete={existing?'current-password':'new-password'} required minLength={12} maxLength={128} placeholder="At least 12 characters"/></label>
          <button>{existing?'Continue to invitations':'Sign up as '+role.toLowerCase()}</button>
          <button type="button" onClick={()=>{setExisting(!existing);setStatus('')}}>{existing?'Create an account':'Already registered? Sign in'}</button>
          <button type="button" onClick={()=>{setRole(undefined);setStatus('')}}>Change role</button>
        </> : code ? <>
          <label>Invitation code<input readOnly value={code} onFocus={e=>e.target.select()}/></label>
          <p>Share this code and your email ({email}) privately with the {partner.toLowerCase()}. They have 24 hours to choose their role and accept. No email was sent.</p>
          <button type="button" onClick={()=>setCode('')}>Manage invitations</button>
        </> : <>
          <p>Signed in as {email}</p>
          <button type="button" onClick={()=>{setRole(undefined);setStatus('');setAccept(false)}}>Change role</button>
          <label>{partner} email<input key={String(accept)} type="email" name="partner" required maxLength={254} autoComplete="off"/></label>
          {accept ? <label>Invitation code<input name="code" required minLength={16} maxLength={100} autoComplete="off"/></label>
            : <p>Create a code to share privately. A new code replaces your previous invitation.</p>}
          <button>{accept?'Accept invitation':'Create invitation'}</button>
          <button type="button" onClick={()=>{setAccept(!accept);setStatus('')}}>{accept?'Invite instead':'I have an invitation code'}</button>
        </>}
        {token && !accept && <button type="button" onClick={()=>void revoke()}>Cancel outgoing invitation</button>}
      </fieldset>
      <p role="status">{busy?'Working…':status}</p>
    </form>}
  </section>
}
