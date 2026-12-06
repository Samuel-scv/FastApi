import { useState } from 'react'
import { buscarCep } from '../lib/api'

/* valor = { cep, rua, numero, complemento, bairro, cidade }; mudar({ campo: valor }) junta no estado do pai */
export default function CampoEndereco({ valor, mudar }) {
  const [msg, setMsg] = useState('')
  const set = (k) => (e) => mudar({ [k]: e.target.value })

  /* CEP: mascara 00000-000 e busca automatica ao completar os 8 digitos */
  const mudarCep = async (e) => {
    const d = e.target.value.replace(/\D/g, '').slice(0, 8)
    mudar({ cep: d.length > 5 ? `${d.slice(0, 5)}-${d.slice(5)}` : d })
    setMsg('')
    if (d.length !== 8) return
    setMsg('Buscando CEP...')
    try {
      const r = await buscarCep(d)
      if (!r) return setMsg('CEP nao encontrado. Preencha o endereco na mao.')
      const achou = {}
      if (r.rua) achou.rua = r.rua
      if (r.bairro) achou.bairro = r.bairro
      if (r.cidade) achou.cidade = r.cidade
      mudar(achou)
      setMsg(r.rua ? 'Endereco encontrado. Falta so o numero.' : 'CEP geral da cidade. Preencha rua e bairro.')
    } catch { setMsg('Nao deu para buscar o CEP agora. Preencha o endereco na mao.') }
  }

  return (
    <>
      <label className="rotulo">CEP</label><input className="campo" value={valor.cep} onChange={mudarCep} inputMode="numeric" placeholder="00000-000" />
      {msg && <p className="text-xs text-[#ccc]">{msg}</p>}
      <label className="rotulo">RUA</label><input className="campo" value={valor.rua} onChange={set('rua')} />
      <label className="rotulo">NUMERO</label><input className="campo" value={valor.numero} onChange={set('numero')} placeholder="S/N se nao tiver" />
      <label className="rotulo">COMPLEMENTO (opcional)</label><input className="campo" value={valor.complemento} onChange={set('complemento')} />
      <label className="rotulo">BAIRRO</label><input className="campo" value={valor.bairro} onChange={set('bairro')} />
      <label className="rotulo">CIDADE</label><input className="campo" value={valor.cidade} onChange={set('cidade')} placeholder="Pelotas-RS" />
    </>
  )
}
