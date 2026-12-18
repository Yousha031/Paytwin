import {useRef, useState, type CSSProperties, type PointerEvent} from 'react'

export default function AgreementBridge({state = 'pending', version = 'V02',reference='PAY-001'}: {state?: 'pending' | 'agreed' | 'revalidation'; version?:string; reference?:string}) {
  const stage = useRef<HTMLDivElement>(null)
  const [angle,setAngle] = useState(0)
  const [paused,setPaused] = useState(false)
  const label = {
    pending:'Instruction review pending. Both companies must review the proposed version.',
    agreed:version + ' agreed by exporter and buyer.',
    revalidation:'Review the current '+version+' instruction before proceeding.',
  }[state]
  function move(event:PointerEvent<HTMLDivElement>) {
    if (event.pointerType !== 'mouse' || matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const bounds = event.currentTarget.getBoundingClientRect()
    event.currentTarget.style.setProperty('--pointer-x', ((event.clientX-bounds.left)/bounds.width*8-4)+'deg')
    event.currentTarget.style.setProperty('--pointer-y', (4-(event.clientY-bounds.top)/bounds.height*8)+'deg')
  }
  function resetPointer() {
    stage.current?.style.setProperty('--pointer-x','0deg')
    stage.current?.style.setProperty('--pointer-y','0deg')
  }
  return <figure className={'agreement-visual dimensional ' + state + (paused ? ' motion-paused' : '')}>
    <div ref={stage} className="agreement-stage" onPointerMove={move} onPointerLeave={resetPointer}
      style={{'--view-angle':angle+'deg'} as CSSProperties}>
      <div className="agreement-platform" aria-hidden="true">
        <div className="platform-grid"/>
        <div className="connection-track"><i/><i/><i/></div>
        <div className="party-tower exporter-tower"><span className="tower-symbol">↗</span><b>Exporter</b><small>Instruction owner</small></div>
        <div className="version-stack"><div className="version-layer"/><div className="version-layer"/>
          <div className="version-face"><small>{reference}</small><strong>{version}</strong><span>{state === 'agreed' ? 'AGREED' : state === 'revalidation' ? 'REVIEW' : 'PENDING'}</span></div>
        </div>
        <div className="party-tower buyer-tower"><span className="tower-symbol">↙</span><b>Buyer</b><small>Payment reviewer</small></div>
      </div>
    </div>
    <figcaption>{label}</figcaption>
    <div className="visual-controls" role="group" aria-label="Agreement visual controls">
      <button aria-label="Rotate visual left" onClick={() => setAngle(Math.max(-16,angle-8))}>↶</button>
      <button aria-label="Reset visual angle" onClick={() => {setAngle(0); resetPointer()}}>Reset view</button>
      <button aria-label="Rotate visual right" onClick={() => setAngle(Math.min(16,angle+8))}>↷</button>
      <button onClick={() => setPaused(!paused)} aria-pressed={paused}>{paused ? 'Resume motion' : 'Pause motion'}</button>
    </div>
  </figure>
}
