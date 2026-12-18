export default function AgreementBridge({state = 'pending', version = 'V02'}: {state?: 'pending' | 'agreed' | 'revalidation'; version?:string}) {
  const label = {
    pending:'V02 proposed. Exporter review complete. Buyer review pending.',
    agreed:version + ' agreed by exporter and buyer.',
    revalidation:'V01 superseded. Review the current V02 instruction.',
  }[state]
  return <figure className={'agreement-visual ' + state}>
    <div className="bridge" aria-hidden="true"><b>Exporter</b><strong>{state === 'revalidation' ? 'V01' : version}</strong><b>Buyer</b></div>
    <figcaption>{label}</figcaption>
  </figure>
}
