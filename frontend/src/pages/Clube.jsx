import { useEffect, useRef, useState } from 'react'
import { Caixa } from '../components/Caixa'
import { Preco } from '../components/Etiquetas'
import { api } from '../lib/api'
import { dataBR, dinheiro } from '../lib/formatar'

export default function Clube({ dados, recarregar, usuario }) {
  const [meu, setMeu] = useState(null) /* cadastro de cliente ligado a conta: mostra o plano atual */
  const [escolhido, setEscolhido] = useState(null) /* plano em que a pessoa clicou ASSINAR AGORA */
  const [fone, setFone] = useState('')
  const formRef = useRef(null)

  useEffect(() => {
    api('GET', '/meu-plano').then((c) => { setMeu(c); if (c?.telefone) setFone(c.telefone) }).catch(() => {})
  }, [])
  useEffect(() => { if (escolhido) formRef.current?.scrollIntoView?.({ behavior: 'smooth' }) }, [escolhido])

  const planoAtual = meu?.plano_id ? dados.planos.find((p) => p.id === meu.plano_id) : null
  const ativo = (p) => meu?.plano_id === p.id && meu?.plano_status === 'ativo'

  const confirmar = async () => {
    if (!escolhido || !fone.trim()) return alert('Todos os dados devem ser preenchidos para assinar o clube.')
    try {
      const c = await api('POST', '/meu-plano', { plano_id: escolhido.id, telefone: fone.trim() })
      setMeu(c)
      setEscolhido(null)
      await recarregar()
      alert(`Bem vindo novo membro!\n\n${c.nome} agora e socio do ${escolhido.nome}.\nCarteirinha valida ate ${dataBR(c.plano_vencimento)}.\nA mensalidade de ${dinheiro(escolhido.preco_mensal)} e paga no balcao.`)
    } catch (e) { alert(`NAO FOI POSSIVEL ASSINAR:\n${e.message}`) }
  }
  const cores = ['#999999', '#ffcc00', '#66ffff']
  return (
    <>
      <Caixa titulo="Clube de socios Galaxia">
        <p>Vire socio e tenha mais prazo e menos multa! A carteirinha e feita na hora, e gratis.</p>
        {planoAtual && (
          <p className="font-bold text-ouro">
            {meu.plano_status === 'ativo' ? `Voce e socio do plano ${planoAtual.nome}. Carteirinha valida ate ${dataBR(meu.plano_vencimento)}.` : `Seu plano ${planoAtual.nome} venceu em ${dataBR(meu.plano_vencimento)}. Renove no balcao ou assine de novo.`}
          </p>
        )}
        <div className="grid grid-cols-[repeat(auto-fit,minmax(200px,1fr))] gap-3.5">
          {dados.planos.map((p, i) => (
            <div key={p.id} className="ridge border-[3px] bg-[#111144] p-2 text-center" style={{ borderColor: cores[i % 3] }}>
              <div className="flex h-[110px] items-center justify-center border-2 border-black font-sans text-[15px] font-bold" style={{ color: cores[i % 3], background: `linear-gradient(180deg,#333,${cores[i % 3]}44 50%,#333)` }}>{p.nome}</div>
              <p><Preco v={p.preco_mensal} /><br /><span className="text-xs">por mes</span></p>
              <p className="text-[13px]">{p.beneficios}</p>
              <p><b>{p.limite_mensal}</b> fitas inclusas no mes</p>
              <button className="bt" disabled={ativo(p)} onClick={() => setEscolhido(p)}>{ativo(p) ? 'SEU PLANO' : 'ASSINAR AGORA'}</button>
            </div>
          ))}
        </div>
      </Caixa>
      {escolhido && (
        <div ref={formRef}>
          <Caixa titulo={`Assinar o plano ${escolhido.nome}`}>
            <p>Confirme seus dados. A assinatura fica ligada a sua conta. Todos os campos sao obrigatorios.</p>
            <label className="rotulo">SEU NOME COMPLETO</label><input className="campo" value={usuario?.nome || ''} disabled />
            <label className="rotulo">TELEFONE</label><input className="campo" value={fone} onChange={(e) => setFone(e.target.value)} placeholder="(018) 000-0000" />
            <p className="mt-3.5 text-center">
              <button className="bt bt-grande" onClick={confirmar}>CONFIRMAR ASSINATURA &gt;&gt;&gt;</button>{' '}
              <button className="bt" onClick={() => setEscolhido(null)}>CANCELAR</button>
            </p>
          </Caixa>
        </div>
      )}
      <Caixa titulo="Perguntas mais frequentes">
        <p className="mb-2"><b>P: E se eu atrasar a devolucao?</b><br />R: Cobramos multa por dia e por fita. Enquanto houver fita atrasada, a conta fica bloqueada para novas locacoes.</p>
        <p className="mb-2"><b>P: Posso comprar a fita em vez de alugar?</b><br />R: Pode! Fale com o seu Jorge no balcao. A fita sai do estoque na hora.</p>
        <p><b>P: Voces tem DVD?</b><br />R: Estamos estudando. Por enquanto so VHS e algumas fitas em Betamax no fundo da loja.</p>
      </Caixa>
    </>
  )
}