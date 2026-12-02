import React, { useEffect, useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './styles.css';

const Icon = ({ children }) => <span className="icon" aria-hidden="true">{children}</span>;
const ShieldCheck = () => <Icon>✓</Icon>;
const ArrowRight = () => <Icon>→</Icon>;
const Check = () => <Icon>✓</Icon>;
const X = () => <Icon>×</Icon>;
const Send = () => <Icon>↗</Icon>;
const Clock3 = () => <Icon>◷</Icon>;
const FileCheck2 = () => <Icon>✓</Icon>;
const Building2 = () => <Icon>▦</Icon>;
const UserRound = () => <Icon>◉</Icon>;
const RotateCcw = () => <Icon>↻</Icon>;
const Info = () => <Icon>i</Icon>;
const Menu = () => <Icon>☰</Icon>;
const Sun = () => <Icon>☀</Icon>;
const Moon = () => <Icon>◐</Icon>;

const initialV1 = { version: 'V01', beneficiary: 'Bengal Looms Export Ltd. · Sample', bank: 'Demo Commercial Bank A', branch: 'Dhaka Corporate Branch', account: 'Fictional account •••• 4821', swift: 'DEMOBDD1', currency: 'USD' };
const proposedV2 = { ...initialV1, version: 'V02', bank: 'Demo Commercial Bank B', branch: 'Chattogram Corporate Branch', swift: 'DEMOBDD2' };
const roles = [
  { id: 'requester', label: 'Exporter requester', icon: <Building2 /> },
  { id: 'approver', label: 'Separate approver', icon: <ShieldCheck /> },
  { id: 'buyer', label: 'Overseas buyer', icon: <UserRound /> },
];

function now() { return new Intl.DateTimeFormat('en-BD', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date()); }

function ThemeToggle({ theme, onToggle }) {
  return <button className="theme-toggle" onClick={onToggle} aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}><span>{theme === 'light' ? <Moon /> : <Sun />}</span>{theme === 'light' ? 'Dark' : 'Light'}</button>;
}

function Welcome({ onEnter, theme, onThemeToggle }) {
  useEffect(() => {
    const nodes = document.querySelectorAll('.reveal');
    const observer = new IntersectionObserver((entries) => entries.forEach((entry) => entry.target.classList.toggle('is-visible', entry.isIntersecting)), { threshold: .18 });
    nodes.forEach((node) => observer.observe(node));
    return () => observer.disconnect();
  }, []);
  return <main className="welcome-page">
    <div className="welcome-orb orb-one" /><div className="welcome-orb orb-two" /><div className="welcome-grid" />
    <header className="welcome-nav"><div className="welcome-brand"><div className="brand-mark"><ShieldCheck /></div><div><strong>PAYTWIN</strong><span>Instruction integrity layer</span></div></div><div className="welcome-nav-actions"><span className="round-badge">AetherMind 2026 · Round 1</span><ThemeToggle theme={theme} onToggle={onThemeToggle} /></div></header>
    <section className="welcome-hero">
      <div className="welcome-copy">
        <div className="welcome-kicker"><span /> BUILT FOR BANGLADESH'S EXPORT ECONOMY</div>
        <h1>One approved version.<br/><em>Zero payment confusion.</em></h1>
        <p>PAYTWIN gives exporters and overseas buyers a shared record of which payment instruction is current—before money moves.</p>
        <div className="welcome-actions"><button className="launch-btn" onClick={onEnter}><ShieldCheck /> Launch interactive demo</button><div className="trust-note"><span>✓</span><p><strong>Frontend-only prototype</strong><small>Fictional sample data · No payment processing</small></p></div></div>
        <div className="welcome-features"><div><strong>Versioned</strong><span>Instructions</span></div><div><strong>Separated</strong><span>Approval</span></div><div><strong>Verifiable</strong><span>For buyers</span></div></div>
      </div>
      <div className="visual-stage" aria-label="PAYTWIN approval workflow illustration">
        <div className="stage-glow" />
        <div className="float-chip chip-approved"><Check /><span>Approved</span></div>
        <div className="float-chip chip-audit"><Clock3 /><span>Audit recorded</span></div>
        <div className="instruction-card card-back"><div className="card-top"><span>PAYMENT INSTRUCTION</span><b>V01</b></div><div className="fake-line wide"/><div className="fake-line"/><div className="fake-line short"/><div className="card-footer"><span>Superseded</span><small>PAY-001</small></div></div>
        <div className="instruction-card card-front"><div className="card-shine"/><div className="card-top"><span>CURRENT INSTRUCTION</span><b>V02</b></div><div className="bank-mark"><ShieldCheck /></div><h3>Bengal Looms Export</h3><p>Demo Commercial Bank B</p><div className="account-line"><span>SWIFT</span><strong>DEMOBDD2</strong></div><div className="account-line"><span>Currency</span><strong>USD</strong></div><div className="card-footer active"><span><i/> Approved & active</span><small>PAY-001</small></div></div>
        <div className="version-beam"><span>V01</span><i/><i/><i/><span>V02</span></div>
      </div>
    </section>
    <section className="story-section reveal"><div className="story-heading"><p className="welcome-kicker">THE PAYMENT-INSTRUCTION GAP</p><h2>A small bank-detail change can create a very large question.</h2><p>Exporters and overseas buyers often exchange payment instructions across email, documents and messages. PAYTWIN gives both sides one version reference to check before acting.</p></div><div className="problem-visual"><div className="message-card old"><span>Email attachment</span><strong>PAY-001 / V01</strong><small>Which copy is current?</small></div><div className="message-card new"><span>PAYTWIN record</span><strong>PAY-001 / V02</strong><small>Approved by a separate user</small></div></div></section>
    <section className="workflow-section reveal"><div className="section-intro"><p className="welcome-kicker">ONE CONTROLLED JOURNEY</p><h2>From proposed change to buyer confidence.</h2></div><div className="workflow-track"><article><span>Propose</span><h3>Exporter submits V02</h3><p>Changed fields are shown beside the currently approved instruction.</p></article><article><span>Review</span><h3>A separate person decides</h3><p>The requester cannot approve their own change.</p></article><article><span>Verify</span><h3>Buyer checks the version</h3><p>An older transaction version clearly asks for revalidation.</p></article></div></section>
    <section className="principles-section reveal"><div><p className="welcome-kicker">DESIGNED FOR TRUST, NOT HYPE</p><h2>Clear boundaries make the demo stronger.</h2></div><div className="principle-grid"><div><Check /><strong>Human approval</strong><p>A separate approver remains responsible for the decision.</p></div><div><Clock3 /><strong>Readable history</strong><p>Every demo action is recorded with an actor and time.</p></div><div><Info /><strong>Honest scope</strong><p>No bank ownership claim, payment blocking or AI fraud claim.</p></div></div></section>
    <section className="final-cta reveal"><div><p className="welcome-kicker">READY TO SEE THE FLOW?</p><h2>Walk through PAYTWIN in under two minutes.</h2></div><button className="launch-btn" onClick={onEnter}><ShieldCheck /> Open the interactive prototype</button></section>
    <footer className="welcome-footer"><span>Human approval remains mandatory</span><span>Sample data only · No payment processing</span></footer>
  </main>;
}

function App() {
  const [entered, setEntered] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [theme, setTheme] = useState(() => localStorage.getItem('paytwin-theme') || 'light');
  const [role, setRole] = useState('requester');
  const [request, setRequest] = useState(null);
  const [notice, setNotice] = useState('');
  const [audit, setAudit] = useState([{ actor: 'System', action: 'Approved instruction created', detail: 'PAY-001 / V01 is active', time: '2 Dec 2026, 9:10 AM' }]);
  const activeVersion = request?.status === 'approved' ? proposedV2 : initialV1;
  const statusLabel = request?.status === 'approved' ? 'V02 approved & active' : request?.status === 'pending' ? 'V01 active · V02 pending' : 'V01 approved & active';
  const changed = useMemo(() => new Set(Object.keys(proposedV2).filter((key) => proposedV2[key] !== initialV1[key])), []);
  const addAudit = (actor, action, detail) => setAudit((items) => [{ actor, action, detail, time: now() }, ...items]);
  const submitChange = () => { setRequest({ status: 'pending', submittedAt: now(), requester: 'Rafi · Export operations' }); setNotice('V02 submitted. Switch to Separate approver to review it.'); addAudit('Requester · Rafi', 'Proposed change submitted', 'PAY-001 / V02 requires separate approval'); };
  const decide = (status) => {
    if (role !== 'approver' || request?.status !== 'pending') return;
    setRequest((current) => ({ ...current, status, decidedAt: now(), approver: 'Nadia · Finance reviewer' }));
    setNotice(status === 'approved' ? 'V02 is now active. V01 is superseded.' : 'V02 was rejected. V01 remains active.');
    addAudit('Approver · Nadia', status === 'approved' ? 'Change approved' : 'Change rejected', status === 'approved' ? 'V02 activated; V01 superseded' : 'V02 rejected; V01 remains active');
  };
  const recordVerification = (transactionRef, transactionVersion, result) => addAudit('Buyer · Demo user', 'Transaction version checked', `${transactionRef}: ${transactionVersion} — ${result}`);
  const reset = () => { setRole('requester'); setRequest(null); setNotice('Demo reset to the original V01 state.'); setAudit([{ actor: 'System', action: 'Approved instruction created', detail: 'PAY-001 / V01 is active', time: '2 Dec 2026, 9:10 AM' }]); };

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem('paytwin-theme', theme);
  }, [theme]);

  const openScreen = (showDashboard) => {
    setEntered(showDashboard);
    window.requestAnimationFrame(() => window.scrollTo({ top: 0, behavior: "instant" }));
  };

  if (!entered) return <Welcome onEnter={() => openScreen(true)} theme={theme} onThemeToggle={() => setTheme((value) => value === 'light' ? 'dark' : 'light')} />;

  return <div className="app-shell drawer-layout">
    {sidebarOpen && <button className="drawer-backdrop" onClick={() => setSidebarOpen(false)} aria-label="Close navigation" />}
    <aside className={`sidebar drawer ${sidebarOpen ? 'open' : ''}`} aria-hidden={!sidebarOpen}>
      <button className="drawer-close" onClick={() => setSidebarOpen(false)} aria-label="Close navigation">×</button>
      <div className="brand"><div className="brand-mark"><ShieldCheck /></div><div><strong>PAYTWIN</strong><span>Secure instruction control</span></div></div>
      <div className="sidebar-label">WORKSPACES</div>
      <nav className="sidebar-nav" aria-label="Choose demo role">{roles.map((item) => <button key={item.id} aria-label={item.label} className={role === item.id ? 'active' : ''} onClick={() => { setRole(item.id); setSidebarOpen(false); }}>{item.icon}<span>{item.label}</span>{role === item.id && <small>Active</small>}</button>)}</nav>
      <div className="sidebar-spacer" />
      <div className="demo-card"><span className="live-dot" /><div><strong>Frontend demo</strong><p>Sample data only</p></div></div>
      <button className="welcome-link" onClick={() => openScreen(false)}>Welcome page</button>
      <button className="reset-btn" onClick={reset}><RotateCcw /> Reset demo</button>
    </aside>
    <div className="workspace">
      <header className="workspace-header"><div className="header-start"><button className="menu-btn" onClick={() => setSidebarOpen(true)} aria-label="Open role menu"><Menu /></button><p>PAYMENT CONTROL / <strong>{role === 'buyer' ? 'BUYER VERIFICATION' : role === 'approver' ? 'APPROVALS' : 'INSTRUCTIONS'}</strong></p></div><div className="header-actions"><ThemeToggle theme={theme} onToggle={() => setTheme((value) => value === 'light' ? 'dark' : 'light')} /><div className="user-chip"><span>{role === 'requester' ? 'R' : role === 'approver' ? 'N' : 'B'}</span><div><strong>{role === 'requester' ? 'Rafi' : role === 'approver' ? 'Nadia' : 'Buyer demo'}</strong><small>{roles.find((item) => item.id === role)?.label}</small></div></div></div></header>
      <main className="container">
        <section className="hero"><div><p className="eyebrow">PAYMENT INSTRUCTION CONTROL</p><h1>{role === 'buyer' ? 'Verify before you pay.' : role === 'approver' ? 'Review pending changes.' : 'Payment instructions.'}</h1><p className="hero-copy">A shared approval record for Bangladeshi exporters and overseas buyers.</p></div><div className="hero-actions"><span className="demo-pill"><span className="live-dot" /> Live demo</span></div></section>
        <section className="metrics"><div className="metric-card"><span>Current version</span><strong>{activeVersion.version}</strong><small>PAY-001</small></div><div className="metric-card"><span>Record status</span><strong className="success-text">Approved</strong><small>Current instruction</small></div><div className="metric-card"><span>Pending changes</span><strong>{request?.status === 'pending' ? '1' : '0'}</strong><small>{request?.status === 'pending' ? 'V02 awaiting review' : 'Nothing to review'}</small></div><div className="metric-card"><span>Audit actions</span><strong>{audit.length}</strong><small>Recorded in this demo</small></div></section>
        {notice && <div className="notice" role="status"><Info /><span>{notice}</span><button onClick={() => setNotice('')} aria-label="Dismiss">×</button></div>}
        {role === 'buyer' ? <BuyerView activeVersion={activeVersion} request={request} onVerify={recordVerification} /> : <ExporterView role={role} request={request} statusLabel={statusLabel} submitChange={submitChange} decide={decide} changed={changed} />}
        <section className="audit-section panel"><div className="section-heading"><div><p className="eyebrow">TRACEABILITY</p><h2>Recent activity</h2></div><span className="muted">{audit.length} recorded action{audit.length === 1 ? '' : 's'}</span></div><div className="audit-list">{audit.map((item, index) => <div className="audit-item" key={`${item.time}-${index}`}><div className="audit-icon"><Clock3 /></div><div><strong>{item.action}</strong><p>{item.detail}</p><span>{item.actor} · {item.time}</span></div></div>)}</div></section>
        <section className="sms-placeholder"><div className="sms-icon"><Send /></div><div><strong>AppLink SMS integration</strong><p>Placeholder only — no SMS has been sent. Connect a real AppLink API after the permitted build phase.</p></div><span className="coming-soon">Not configured</span></section>
        <footer><span>PAYTWIN prototype · Fictional sample data only</span><span>AetherMind 2026 · Round 1</span></footer>
      </main>
    </div>
  </div>;
}

function ExporterView({ role, request, statusLabel, submitChange, decide, changed }) {
  const activeData = request?.status === 'approved' ? proposedV2 : initialV1;
  const isRequester = role === 'requester';
  return <>
    <div className="role-context"><strong>{isRequester ? 'Exporter requester view' : 'Independent approver view'}</strong><span>{isRequester ? 'Can propose changes · Cannot approve own request' : 'Can review and decide · Cannot create the request'}</span></div>
    <section className="dashboard-grid">
      <div className="panel current-panel"><div className="panel-top"><div><p className="eyebrow">CURRENT APPROVED INSTRUCTION</p><h2>PAY-001 <span>/ {activeData.version}</span></h2></div><StatusPill label={statusLabel} tone={request?.status === 'pending' ? 'warning' : 'success'} /></div><p className="panel-caption">This is the version an overseas buyer should match against their transaction.</p><Details data={activeData} /></div>
      <div className="panel action-panel"><p className="eyebrow">{isRequester ? 'REQUESTER WORKFLOW' : 'APPROVER WORKFLOW'}</p><h2>{isRequester ? 'Propose V02' : 'Review V02'}</h2>
        {isRequester && !request && <><p className="panel-caption">The sample change updates the bank, branch and SWIFT code. A different user must approve it.</p><div className="requester"><UserRound /><div><span>Signed in as requester</span><strong>Rafi · Export operations</strong></div><span className="role-tag">Cannot approve</span></div><button className="primary-btn" onClick={submitChange}>Submit proposed V02 <ArrowRight /></button></>}
        {isRequester && request?.status === 'pending' && <><div className="pending-box"><Clock3 /><div><strong>Waiting for Nadia’s approval</strong><span>Submitted {request.submittedAt}</span></div></div><div className="permission-note"><ShieldCheck /><span>Approval controls are hidden from the requester. Switch to <strong>Separate approver</strong> above.</span></div></>}
        {!isRequester && !request && <div className="empty-state"><Clock3 /><strong>No request to review</strong><span>Switch to Exporter requester and submit V02 first.</span></div>}
        {!isRequester && request?.status === 'pending' && <><p className="panel-caption">Rafi submitted V02. Compare all highlighted fields before making a decision.</p><div className="approver-box"><div className="approver-head"><div><p className="eyebrow">SIGNED IN AS</p><strong>Nadia · Finance reviewer</strong></div><span className="separate-badge"><ShieldCheck /> Separate user</span></div><div className="button-row"><button className="approve-btn" onClick={() => decide('approved')}><Check /> Approve V02</button><button className="reject-btn" onClick={() => decide('rejected')}><X /> Reject V02</button></div></div></>}
        {request?.status === 'approved' && <ResultBox tone="success" title="V02 is active" text="V01 is superseded. Buyers using V01 must revalidate." />}
        {request?.status === 'rejected' && <ResultBox tone="reject" title="V02 was rejected" text="V01 remains the only approved version." />}
      </div>
    </section>
    {request && <section className="panel compare-panel"><div className="panel-top"><div><p className="eyebrow">VERSION COMPARISON</p><h2>V01 compared with V02</h2></div><span className="change-count">3 changed fields</span></div><div className="compare-grid"><CompareColumn label={`V01 · ${request.status === 'approved' ? 'Superseded' : 'Current'}`} data={initialV1} changed={changed} /><div className="compare-arrow"><ArrowRight /></div><CompareColumn label={`V02 · ${request.status[0].toUpperCase()}${request.status.slice(1)}`} data={proposedV2} changed={changed} highlight /></div><div className="legend"><span className="legend-swatch" /> Highlighted fields changed in V02</div></section>}
  </>;
}

function BuyerView({ activeVersion, request, onVerify }) {
  const [transactionRef, setTransactionRef] = useState('INV-2026-1048');
  const [transactionVersion, setTransactionVersion] = useState('V01');
  const [verification, setVerification] = useState(null);
  const verify = (event) => {
    event.preventDefault();
    const cleanRef = transactionRef.trim();
    let result;
    if (!cleanRef) result = { tone: 'danger', title: 'Transaction reference required', text: 'Enter an invoice or transaction reference before checking.' };
    else if (transactionVersion === 'UNKNOWN') result = { tone: 'danger', title: 'Unable to verify this transaction', text: 'The transaction does not contain a recognized PAYTWIN version. Ask the exporter for a versioned instruction.' };
    else if (transactionVersion !== activeVersion.version) result = { tone: 'warning', title: 'Revalidation required', text: `This transaction refers to ${transactionVersion}, but the current approved instruction is ${activeVersion.version}. Ask the exporter to reconfirm the current details.` };
    else if (request?.status === 'pending') result = { tone: 'warning', title: 'Version matches, but a change is pending', text: `${transactionVersion} is still active, but V02 is awaiting approval. Recheck immediately before payment.` };
    else result = { tone: 'success', title: 'Current version confirmed', text: `${transactionVersion} matches the current approved instruction for PAY-001.` };
    setVerification(result);
    if (cleanRef) onVerify(cleanRef, transactionVersion, result.title);
  };
  return <section className="buyer-layout">
    <div className="panel buyer-card"><div className="buyer-header"><div className="verified-icon"><ShieldCheck /></div><div><p className="eyebrow">BUYER VERIFICATION</p><h2>Check a transaction</h2><span className="verified-text">Compare its version with the approved PAYTWIN record</span></div></div>
      <form className="verification-form" onSubmit={verify}><label>Transaction or invoice reference<input value={transactionRef} onChange={(event) => setTransactionRef(event.target.value)} placeholder="Example: INV-2026-1048" /></label><label>Version shown on the transaction<select value={transactionVersion} onChange={(event) => setTransactionVersion(event.target.value)}><option value="V01">V01</option><option value="V02">V02</option><option value="UNKNOWN">No version shown</option></select></label><button className="primary-btn" type="submit"><ShieldCheck /> Verify transaction version</button></form>
      {verification ? <div className={`verification-banner ${verification.tone}-banner`} role="status"><div className="banner-dot" /><div><strong>{verification.title}</strong><span>{verification.text}</span></div></div> : <div className="verification-prompt"><Info /><span>Enter the version printed on the payment request, then verify it.</span></div>}
      <div className="current-record"><div><span>Current approved record</span><strong>PAY-001 / {activeVersion.version}</strong></div><StatusPill label="Approved & active" tone="success" /></div><Details data={activeVersion} />
    </div>
    <div className="panel how-card"><p className="eyebrow">BUYER DECISION GUIDE</p><h2>How to read the result</h2><div className="decision-item success-mini"><Check /><div><strong>Current version confirmed</strong><p>The transaction and active record match.</p></div></div><div className="decision-item warning-mini"><Clock3 /><div><strong>Revalidation required</strong><p>The transaction uses an older or pending version.</p></div></div><div className="decision-item danger-mini"><X /><div><strong>Unable to verify</strong><p>No recognized version appears on the transaction.</p></div></div><p className="disclaimer"><Info /> Demo only: PAYTWIN does not block payments, verify bank ownership or claim that a transaction is fraud-free.</p></div>
  </section>;
}

function StatusPill({ label, tone }) { return <span className={`status-pill ${tone}`}><span /> {label}</span>; }
function ResultBox({ tone, title, text }) { return <div className={`result-box ${tone}-box`}>{tone === 'success' ? <Check /> : <X />}<div><strong>{title}</strong><span>{text}</span></div></div>; }
function Details({ data }) { return <div className="details">{[['beneficiary', 'Beneficiary'], ['bank', 'Bank'], ['branch', 'Branch'], ['account', 'Account'], ['swift', 'SWIFT / BIC'], ['currency', 'Currency']].map(([key, label]) => <div className="detail-row" key={key}><span>{label}</span><strong>{data[key]}</strong></div>)}</div>; }
function CompareColumn({ label, data, changed, highlight }) { return <div className={`compare-col ${highlight ? 'proposed' : ''}`}><div className="compare-label">{label}</div>{[['beneficiary', 'Beneficiary'], ['bank', 'Bank'], ['branch', 'Branch'], ['account', 'Account'], ['swift', 'SWIFT / BIC'], ['currency', 'Currency']].map(([key, fieldLabel]) => <div className={`compare-row ${highlight && changed.has(key) ? 'changed' : ''}`} key={key}><span>{fieldLabel}</span><strong>{data[key]}</strong></div>)}</div>; }

createRoot(document.getElementById('root')).render(<App />);
