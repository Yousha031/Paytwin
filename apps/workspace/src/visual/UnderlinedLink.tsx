import type {ReactNode} from 'react'

// Adapted from Skiper UI skiper40 / Link000. See THIRD_PARTY_NOTICES.md.
export function UnderlinedLink({href, children, current}: {href:string; children:ReactNode; current?:boolean}) {
  return <a href={href} aria-current={current ? 'page' : undefined}
    className="relative inline-flex before:pointer-events-none before:absolute before:bottom-0 before:left-0 before:h-px before:w-full before:origin-right before:scale-x-0 before:bg-current before:transition-transform before:duration-200 hover:before:origin-left hover:before:scale-x-100 focus-visible:before:scale-x-100">
    {children}
  </a>
}
