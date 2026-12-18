import {motion, useReducedMotion} from 'framer-motion'

// Adapted Letter variants from VengeanceUI flip-fade-text. Runs once.
export default function HeadingEntrance({text}: {text:string}) {
  const reduced = useReducedMotion()
  return <span>
    <span className="sr-only">{text}</span>
    <span aria-hidden="true">{Array.from(text).map((char,index) =>
      <motion.span key={index} style={{display:'inline-block',whiteSpace:'pre',transformStyle:'preserve-3d'}}
        initial={reduced ? false : {rotateX:90,y:12,opacity:0}}
        animate={{rotateX:0,y:0,opacity:1}}
        transition={{duration:reduced ? 0 : .2, delay:reduced ? 0 : Math.min(index * .008,.16)}}>
        {char}
      </motion.span>
    )}</span>
  </span>
}
