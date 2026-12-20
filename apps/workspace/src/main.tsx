import React, {lazy, Suspense, useCallback, useEffect,useState,useRef} from 'react'
import {createRoot} from 'react-dom/client'
import {createClient} from '@supabase/supabase-js'
import {ApiError, createApiClient} from './api/client'
import {decodeIdentity, type Identity} from './api/identity'
import AgreementBridge from './AgreementBridge'
import '@fontsource/dm-sans/latin-400.css'
import '@fontsource/dm-sans/latin-600.css'
import './style.css'

const env = import.meta.env
const LocalSignup = import.meta.env.DEV && env.VITE_LOCAL_SIGNUP==='on' ? lazy(()=>import('./LocalSignup')) : null
const shared = import.meta.env.DEV && env.VITE_LOCAL_SERVICES === 'shared'
if (shared && !location.hash) history.replaceState(null,'','#/login')
const localReview = import.meta.env.DEV && env.VITE_SUPABASE_PUBLISHABLE_KEY === 'local-review-only'
const client = env.VITE_SUPABASE_URL && env.VITE_SUPABASE_PUBLISHABLE_KEY
  ? createClient(env.VITE_SUPABASE_URL,env.VITE_SUPABASE_PUBLISHABLE_KEY,
      {auth:{persistSession:false,detectSessionInUrl:false}})
  : null
const api = env.VITE_API_BASE_URL?.replace(/\/+$/,'')
const ready = client && api && /^(https:\/\/|http:\/\/(localhost|127\.0\.0\.1)(:\d+)?(\/|$))/.test(api)
const DemoWorkspace = import.meta.env.DEV && !shared ? lazy(() => import('./demo/Workspace')) : null
const HeadingEntrance = lazy(() => import('./visual/HeadingEntrance'))
const Profile = lazy(()=>import('./Profile'))
const LiveWorkspace = lazy(() => import('./LiveWorkspace'))
const liveRequest = ready && client && api ? createApiClient(api, async () =>
  (await client.auth.getSession()).data.session?.access_token ?? null) : null

function Login({onIdentity}: {onIdentity:(value:Identity|null)=>void}){
  const [pending,setPending]=useState<{email:string;token:string}>()
  const [signup,setSignup]=useState(false)
  const [status,setStatus]=useState('')
  const [busy,setBusy]=useState(false)
  const [visible,setVisible]=useState(false)
  const lock=useRef(false)
  const [access,setAccess]=useState<'signed-out' | 'verified' | 'denied'>('signed-out')
  const [identity,setIdentity]=useState<Identity | null>(null)
  const sessionRevision = useRef(0)
  useEffect(()=>{
    const listener=client?.auth.onAuthStateChange(event=>{
      if (event === 'SIGNED_OUT') {
        sessionRevision.current++
        setIdentity(null)
        onIdentity(null)
        setAccess(current => current === 'verified' ? 'signed-out' : current)
      }
    })
    return ()=>listener?.data.subscription.unsubscribe()
  },[])

  async function endSession() {
    if (!client) return true
    try {
      const {error} = await client.auth.signOut({scope:'local'})
      return !error
    } catch {
      return false
    }
  }

  async function signOut() {
    if (lock.current) return
    lock.current = true
    setBusy(true)
    const cleared = await endSession()
    setIdentity(null)
    onIdentity(null)
    setAccess('signed-out')
    setStatus(cleared ? 'You signed out.' : 'Sign-out could not be confirmed. Reload this page to clear the local session.')
    lock.current = false
    setBusy(false)
  }

  async function submit(event:React.FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(!client || !ready || lock.current) return
    lock.current=true
    setBusy(true)
    setStatus('')
    const form=event.currentTarget
    const fields=new FormData(form)
    form.reset()
    setVisible(false)
    const revision = sessionRevision.current
    let message='Sign-in failed. Check your details and try again.'
    try{
      const {data,error}=await client.auth.signInWithPassword({
        email:String(fields.get('email')).trim(),password:String(fields.get('password'))
      })
      if(error || !data.session) throw Error()
      message='Could not reach the workspace. Try again later.'
      const token = data.session.access_token
      const request = createApiClient(api, async () => token)
      const profile = await request('/me', decodeIdentity, undefined, AbortSignal.timeout(10000))
      if (sessionRevision.current !== revision) {
        setStatus('Your session ended. Please sign in again.')
        return
      }
      setIdentity(profile)
      onIdentity(profile)
      setAccess('verified')
    }catch(error){
      if (LocalSignup && error instanceof ApiError && error.status===403 && sessionRevision.current===revision){
        const {data}=await client.auth.getSession()
        if(data.session){
          setPending({email:data.session.user.email || String(fields.get('email')),token:data.session.access_token})
          setSignup(true)
          return
        }
      }
      if (error instanceof ApiError && error.status === 403) message='This account has no workspace access.'
      if (error instanceof ApiError && error.status === 401) message='Please sign in again.'
      const cleared = await endSession()
      setAccess(cleared && error instanceof ApiError && error.status === 403 ? 'denied' : 'signed-out')
      setStatus(cleared ? message : message + ' Reload this page to clear the local session.')
    }finally{
      lock.current=false
      setBusy(false)
    }
  }
  if(signup && LocalSignup) return <Suspense fallback={<p>Loading registration…</p>}>
    <LocalSignup review={localReview} pending={pending} back={()=>{
      if(pending){setPending(undefined);void signOut()}
      setSignup(false);setStatus('');setVisible(false)}}/>
  </Suspense>
  return <section><a href="#/">← Overview</a>
    <h2>{access === 'verified' ? 'Signed in' : access === 'denied' ? 'Workspace access denied' : 'Company sign-in'}</h2>
    {access === 'verified' && identity ? <>
      <p><strong>{identity.display_name}</strong></p>
      <p>{identity.organization_type === 'EXPORTER' ? 'Exporter workspace' : 'Buyer workspace'}</p>
      <a className="cta" href="#/app">Open workspace</a>
      <button disabled={busy} onClick={() => void signOut()}>{busy ? 'Signing out…' : 'Sign out'}</button></> :
    access === 'denied' ? <><p role="alert">{status}</p>
      <button onClick={() => {setAccess('signed-out'); setStatus('')}}>Use a different account</button></> :
    <form onSubmit={submit}>
      <p>{shared ? 'Use your exporter or buyer email and the PayTwin password you created. Your Gmail password is separate.' : 'Use your assigned exporter or buyer test account.'}</p>
      {!ready && <p role="status">Sign-in paused until the workspace API and Supabase settings are configured.</p>}
      <label>Email<input type="email" name="email" autoComplete="username" required/></label>
      <label htmlFor="login-password">Password</label>
      <div className="password-entry">
        <input id="login-password" type={visible?'text':'password'} name="password" autoComplete="current-password" required/>
        <button type="button" aria-controls="login-password" aria-label={visible?'Hide password':'Show password'}
          onClick={()=>setVisible(!visible)}>{visible?'Hide':'Show'}</button>
      </div>
      <p role="alert">{status}</p>
      <button disabled={!ready||busy}>{busy?'Signing in…':'Sign in'}</button>
      {LocalSignup && <button type="button" className="signup-link" disabled={busy}
        onClick={()=>setSignup(true)}>Sign up or manage invitations</button>}
    </form>}
  </section>
}

function App(){
  const [route,setRoute]=useState(location.hash)
  const [identity,setIdentity]=useState<Identity|null>(null)
  const [sessionRequired,setSessionRequired]=useState(location.hash === '#/login')
  const updateIdentity = useCallback((value:Identity|null) => {
    setIdentity(value)
    setSessionRequired(true)
  }, [])
  useEffect(()=>{
    const change=()=>setRoute(location.hash)
    window.addEventListener('hashchange',change)
    return ()=>window.removeEventListener('hashchange',change)
  },[])
  if (DemoWorkspace && (route.startsWith('#/app') || route === '#/demo') && !identity && !sessionRequired) {
    return <Suspense fallback={<main><p role="status">Loading demo…</p></main>}><DemoWorkspace/></Suspense>
  }
  const workspace = route.startsWith('#/app')
  const profilePath = '#/app/profile/'+identity?.organization_type.toLowerCase()
  return <main><header>◈ PAYTWIN {localReview && <small>· LOCAL REVIEW · FICTIONAL DATA</small>}
    {shared && <div className="shared-session"><small>Shared Supabase · Local mail worker {env.VITE_MAIL_WORKER==='on'?'on':'off'}</small>
      <a href="#/login" target="_blank" rel="noopener noreferrer">Sign in as the other company ↗</a></div>}
    </header>
    {workspace && identity && liveRequest && <Suspense fallback={<p>Loading workspace…</p>}>
      {route===profilePath && client ?
        <Profile key={identity.id} identity={identity} auth={client.auth} request={liveRequest}
          logout={async()=>{await client.auth.signOut({scope:'local'});updateIdentity(null);location.hash='#/login'}}/> :
      <LiveWorkspace key={identity.id} identity={identity} request={liveRequest}
        expire={() => {updateIdentity(null); void client?.auth.signOut({scope:'local'}); location.hash='#/login'}}/>}
    </Suspense>}
    <div hidden={workspace && !!identity} className="grid items-center gap-12 lg:grid-cols-2">
      <article><small>EXPORTER & BUYER WORKSPACE</small>
        <h1><Suspense fallback="Which version did both sides agree to?"><HeadingEntrance text="Which version did both sides agree to?"/></Suspense></h1>
        <p>A new email can change bank details while an invoice still points to the old version. Compare the change and check which transactions need another review.</p>
        {route!=='#/login' && <a className="cta" href="#/login">Sign in to workspace →</a>}
        {DemoWorkspace && <a className="cta" href="#/app" onClick={() => {if (!identity) setSessionRequired(false)}}>Explore frontend demo</a>}
      </article>
      <div hidden={route !== '#/login'}><Login onIdentity={updateIdentity}/></div>
      {workspace ? <section><h2>Sign in to continue</h2>
        <p>Your session is required to access company records.</p>
        <a className="cta" href="#/login">Sign in</a>
      </section> : route!=='#/login' && <section className="example">
        <small>EXAMPLE AGREEMENT · PAY-001</small>
        <AgreementBridge/>
        <h2>Waiting for buyer review</h2>
        <p>V01 remains the agreed version. The exporter has proposed V02.</p>
      </section>}
    </div></main>
}
const root = createRoot(document.getElementById('root')!)
if (import.meta.env.DEV && import.meta.env.VITE_API_MODE === 'fixtures') {
  void import('./FixturePanel').then(({default: FixturePanel}) => root.render(<FixturePanel/>))
} else {
  root.render(<App/>)
}
