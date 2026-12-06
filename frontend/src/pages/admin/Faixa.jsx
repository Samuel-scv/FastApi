import { useEffect, useState } from 'react'
import AvisoEquipe from '../../components/AvisoEquipe'
import { Aviso, Secao } from '../../components/Secao'
import { api } from '../../lib/api'

export default function Faixa({ usuario, ir, faixa, aoSalvar }) {
  const [texto, setTexto] = useState('')
  const [ativa, setAtiva] = useState(true)
  const [ocupado, setOcupado] = useState(false)
  const [aviso, setAviso] = useState({ texto: '', erro: false })
  const admin = !!usuario?.admin

  useEffect(() => { if (faixa) { setTexto(faixa.texto); setAtiva(faixa.ativa) } }, [faixa])

  if (!admin) return <AvisoEquipe usuario={usuario} ir={ir} admin />

  const salvar = async () => {
    setOcupado(true)
    try {
      aoSalvar(await api('PUT', '/config/faixa', { texto, ativa }))
      setAviso({ texto: 'Faixa salva.', erro: false })
    } catch (e) { setAviso({ texto: e.message, erro: true }) }
    setOcupado(false)
  }

  return (
    <Secao titulo="Faixa do topo">
      <p className="mb-2">Texto da faixa vermelha que rola no topo do site. Desmarque a opcao para esconder a faixa.</p>
      <Aviso aviso={aviso} />
      <label className="mb-2 block">
        <input type="checkbox" checked={ativa} onChange={(e) => setAtiva(e.target.checked)} /> Mostrar a faixa no site
      </label>
      <textarea
        className="s-campo w-full"
        rows={3}
        maxLength={300}
        value={texto}
        disabled={!ativa}
        onChange={(e) => setTexto(e.target.value)}
      />
      <p className="mb-2 text-xs text-[#aaa]">{texto.length}/300 caracteres</p>
      <button className="s-bt" disabled={ocupado || (ativa && !texto.trim())} onClick={salvar}>Salvar</button>
    </Secao>
  )
}
