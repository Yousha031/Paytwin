import {useEffect,useState} from 'react'
import type {SupabaseClient} from '@supabase/supabase-js'
import type {Identity} from './api/identity'
import type {createApiClient} from './api/client'
import './live.css'

type Receipt={sent:boolean;accepted_at:string;archived:boolean}
type Details={full_name:string;phone:string;company:string;address:string;photo:string}
type Partner={id:string;company:string;organization_type:string}
type Props={identity:Identity;auth:SupabaseClient['auth'];request:ReturnType<typeof createApiClient>;logout:()=>Promise<void>}

export default function Profile({identity,auth,request,logout}:Props){
  const role=identity.organization_type==='BUYER'?'Buyer':'Exporter'
  const [email,setEmail]=useState('')
  const [details,setDetails]=useState<Details>()
  const [receipt,setReceipt]=useState<Receipt|null>(null)
  const [partners,setPartners]=useState<Partner[]>([])
  const [busy,setBusy]=useState(false)
  const [notice,setNotice]=useState('')
  const [security,setSecurity]=useState('')
  useEffect(()=>{
    let active=true
    async function load(){
      const {data}=await auth.getSession()
      if(data.session?.user.id!==identity.id)throw Error()
      if(active)setEmail(data.session.user.email??'')
      const result=await request('/me/profile',v=>v as {details:Details|null;partners:Partner[];receipt:Receipt|null})
      if(!active)return
      setReceipt(result.receipt)
      setPartners(result.partners)
      setDetails(result.details??{full_name:'',phone:'',company:identity.display_name,address:'',photo:''})
    }
    load().catch(()=>{if(active)setNotice('Could not load your profile. Check that the updated server and profile migration are running.')})
    return ()=>{active=false}
  },[auth,identity,request])

  async function archive(){
    if(!receipt)return
    setBusy(true)
    try{
      await request('/me/profile/invitation?archived='+!receipt.archived,v=>v,
        {method:'PATCH',body:{},idempotencyKey:crypto.randomUUID()})
      setReceipt({...receipt,archived:!receipt.archived})
    }catch{setNotice('Could not update the invitation.')}
    finally{setBusy(false)}
  }
  function change(key:keyof Details,value:string){
    setDetails(old=>old && {...old,[key]:value})
    setNotice('')
  }
  async function photo(file:File){
    if(!['image/jpeg','image/png','image/webp'].includes(file.type)||file.size>5000000){
      setNotice('Choose a JPEG, PNG or WebP up to 5 MB.');return
    }
    setBusy(true)
    try{
      const image=await createImageBitmap(file)
      const canvas=document.createElement('canvas')
      canvas.width=canvas.height=240
      const ctx=canvas.getContext('2d')!
      ctx.fillStyle='white'
      ctx.fillRect(0,0,240,240)
      const scale=240/Math.max(image.width,image.height)
      const w=image.width*scale,h=image.height*scale
      ctx.drawImage(image,(240-w)/2,(240-h)/2,w,h)
      image.close()
      change('photo',canvas.toDataURL('image/jpeg',.85))
    }catch{setNotice('Cannot read that image. Choose another file.')}
    finally{setBusy(false)}
  }
  async function save(event:React.FormEvent){
    event.preventDefault()
    setBusy(true)
    try{
      setDetails(await request('/me/profile',v=>v as Details,{method:'PATCH',body:details,idempotencyKey:crypto.randomUUID()}))
      setNotice('Profile saved.')
    }catch{setNotice('Could not save your profile. Check the company name and try again.')}
    finally{setBusy(false)}
  }
  async function password(event:React.FormEvent<HTMLFormElement>){
    event.preventDefault()
    const form=event.currentTarget
    const data=new FormData(form)
    const next=String(data.get('new'))
    if(next!==data.get('confirm')){setSecurity('Passwords do not match.');return}
    setBusy(true)
    try{
      const {error}=await auth.updateUser({password:next})
      if(error){setSecurity(error.message);return}
      form.reset()
      setSecurity('Password updated. Use it the next time you sign in.')
    }catch{setSecurity('Password change failed. Sign in again and retry.')}
    finally{setBusy(false)}
  }
  return <div className="live profile">
    <div className="bar"><a href="#/app">← Back to workspace</a><button disabled={busy} onClick={()=>void logout()}>Sign out</button></div>
    <div className="bar"><div><small>MY ACCOUNT</small><h2>{role} profile</h2><p>{email}</p></div>
      {details?.photo && <img width="88" height="88" alt="Profile photo or company logo" src={details.photo}/>}</div>
    <div className="columns">
      <section><h2>Personal and company details</h2>
        <p>Account role · {role}</p>
        {details && <form onSubmit={save}><fieldset disabled={busy}>
          <label>Full name<input autoComplete="name" maxLength={100} value={details.full_name} onChange={e=>change('full_name',e.target.value)}/></label>
          <label>Phone number<input type="tel" autoComplete="tel" maxLength={40} value={details.phone} onChange={e=>change('phone',e.target.value)}/></label>
          <label>Company name<input required maxLength={150} value={details.company} onChange={e=>change('company',e.target.value)}/></label>
          <p>Your partner can see this name. It does not change agreed payment instructions.</p>
          <label>Company address<textarea maxLength={400} value={details.address} onChange={e=>change('address',e.target.value)}/></label>
          <label>Profile picture or company logo<input type="file" accept="image/jpeg,image/png,image/webp" onChange={e=>{const file=e.target.files?.[0];if(file)void photo(file);e.target.value=''}}/></label>
          {details.photo && <button type="button" onClick={()=>change('photo','')}>Remove image</button>}
          <button>Save profile</button>
        </fieldset></form>}
        <p role="status">{notice}</p>
      </section>
      <div><section><small>BUSINESS PARTNERS</small><h2>Connected {role==='Buyer'?'exporter':'buyer'}</h2>
        {partners.map(p=><p key={p.id}><strong>{p.company}</strong> · Connected</p>)}
        <details><summary>Invitations</summary>
          {receipt ? <>
            <p>{receipt.archived?'Archived':receipt.sent?'Sent by you':'Received by you'} · Accepted {new Date(receipt.accepted_at).toLocaleDateString()}</p>
            <button disabled={busy} onClick={()=>void archive()}>{receipt.archived?'Restore invitation':'Archive invitation'}</button>
          </> : <p>No invitation history for this account.</p>}
          <p>Each account can join one workspace. Once connected, both companies can review the agreement.</p>
          <a href="#/app">View shared agreement</a>
        </details>
      </section>
      <section><h2>Change password</h2>
        <form onSubmit={password}><fieldset disabled={busy}>
          <label>New password<input name="new" type="password" required minLength={12} maxLength={128} autoComplete="new-password" placeholder="At least 12 characters"/></label>
          <label>Confirm password<input name="confirm" type="password" required minLength={12} maxLength={128} autoComplete="new-password"/></label>
          <button>Update password</button>
        </fieldset></form><p role="status">{security}</p>
      </section></div>
    </div>
  </div>
}
