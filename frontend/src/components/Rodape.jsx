export default function Rodape({ visitas, onConfigApi }) {
  return (
    <footer className="border-t-[3px] border-double border-ouro bg-azul px-3 pt-4 pb-3 text-center font-sans text-xs text-[#ccc]">
      <div className="mb-4 flex flex-wrap items-center justify-center gap-2.5">
        <span>Voce e o visitante numero</span>
        <span className="inset border-[3px] border-[#888] bg-black px-2.5 py-1 font-mono text-[19px] leading-none tracking-[4px] text-[#00ff00]">{String(visitas).padStart(6, '0')}</span>
      </div>
      <p className="mb-1.5">(C) 1998 Video Locadora Galaxia &mdash; Rua das Fitas, 42 &mdash; Fone: (018) 622-1998</p>
      <a className="cursor-pointer text-neon underline" onClick={onConfigApi}>[config da API]</a>
    </footer>
  )
}
