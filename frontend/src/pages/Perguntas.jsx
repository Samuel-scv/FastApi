import { useEffect, useState } from 'react'
import { Arco, Caixa } from '../components/Caixa'
import { api } from '../lib/api'
import { dataHora } from '../lib/formatar'

const Selo = ({ cor, pisca, children }) => (
  <span className={`inline-block border-2 px-1.5 py-px font-sans text-[10px] font-bold ${pisca ? 'pisca' : ''}`} style={{ borderColor: cor, color: cor }}>{children}</span>
)

/* uma linha do tipo "P:" / "R:", igual as perguntas frequentes do clube */
const Fala = ({ letra, cor, texto, assinatura }) => (
  <div className="flex items-start gap-2">
    <span className="w-6 shrink-0 font-['Comic_Sans_MS',cursive] text-2xl leading-none" style={{ color: cor }}>{letra}</span>
    <div className="min-w-0">
      <p className="text-[15px] break-words">{texto}</p>
      <p className="font-sans text-[11px] text-[#9999dd]">{assinatura}</p>
    </div>
  </div>
)

const Cartao = ({ cor, children }) => (
  <div className="ridge mb-3 border-[3px] bg-[#111144] p-2.5" style={{ borderColor: cor }}>{children}</div>
)

const Recado = ({ aviso }) =>
  aviso.texto ? (
    <p className={`my-2 border-2 p-1.5 font-sans text-xs font-bold ${aviso.erro ? 'border-[#cc0000] bg-[#ffffcc] text-[#990000]' : 'border-verde bg-[#003300] text-verde'}`}>{aviso.texto}</p>
  ) : null

export default function Perguntas({ dados, usuario, ir }) {
  const [produtoId, setProdutoId] = useState('')
  const [publicas, setPublicas] = useState([])
  const [minhas, setMinhas] = useState([])
  const [texto, setTexto] = useState('')
  const [aviso, setAviso] = useState({ texto: '', erro: false })

  const falhar = (e) => setAviso({ texto: e.message, erro: true })
  const titulo = dados.produtos.find((p) => String(p.id) === String(produtoId))?.titulo

  const carregarPublicas = async () => {
    if (!produtoId) return setPublicas([])
    try { setPublicas(await api('GET', `/perguntas/produto/${produtoId}`)) } catch (e) { falhar(e) }
  }
  const carregarMinhas = async () => {
    if (!usuario) return setMinhas([])
    try { setMinhas(await api('GET', '/perguntas/minhas')) } catch (e) { falhar(e) }
  }

  useEffect(() => { carregarPublicas() }, [produtoId])
  useEffect(() => { carregarMinhas() }, [usuario])

  const perguntar = async () => {
    if (!produtoId) return setAviso({ texto: 'Escolha o titulo primeiro, na caixa de cima.', erro: true })
    if (texto.trim().length < 5) return setAviso({ texto: 'A pergunta precisa ter pelo menos 5 caracteres.', erro: true })
    try {
      await api('POST', `/perguntas/produto/${produtoId}`, { texto: texto.trim() })
      setTexto('')
      setAviso({ texto: 'Pergunta enviada! Ela aparece no titulo depois que um vendedor responder.', erro: false })
      await carregarMinhas()
    } catch (e) { falhar(e) }
  }
  const apagar = async (p) => {
    if (!confirm('Apagar esta pergunta?')) return
    try { await api('DELETE', `/perguntas/${p.id}`); setAviso({ texto: 'Pergunta apagada.', erro: false }); await carregarMinhas() } catch (e) { falhar(e) }
  }

  return (
    <>
      <Caixa titulo="Perguntas sobre os titulos">
        <p>Ficou na duvida sobre uma fita? Veja o que outros clientes perguntaram e o que o pessoal do balcao respondeu.</p>
        <label className="rotulo">ESCOLHA O TITULO</label>
        <select className="campo" value={produtoId} onChange={(e) => { setProdutoId(e.target.value); setAviso({ texto: '', erro: false }) }}>
          <option value="">-- escolha --</option>
          {dados.produtos.map((p) => <option key={p.id} value={p.id}>{p.titulo}</option>)}
        </select>
        {produtoId && (
          <div className="mt-4">
            <p className="mb-2 font-sans text-xs text-[#ffff66]">Perguntas respondidas sobre <b className="text-neon">{titulo}</b></p>
            {publicas.length === 0 ? (
              <Cartao cor="#6600cc"><p className="text-center">Ninguem perguntou nada sobre esta fita ainda. Seja o primeiro!</p></Cartao>
            ) : publicas.map((p) => (
              <Cartao key={p.id} cor="#00ffff">
                <Fala letra="P:" cor="#00ffff" texto={p.texto} assinatura={`${p.autor} em ${dataHora(p.criada_em)}`} />
                <div className="mt-2 border-t-2 border-dotted border-ouro pt-2">
                  <Fala letra="R:" cor="#ffcc00" texto={p.resposta} assinatura={`${p.vendedor}, do balcao, em ${dataHora(p.respondida_em)}`} />
                </div>
              </Cartao>
            ))}
          </div>
        )}
      </Caixa>

      <Arco />

      <Caixa titulo="Fazer uma pergunta">
        {usuario ? (
          <>
            <p>Sobre o titulo: <b className="text-neon">{titulo || 'escolha na caixa de cima'}</b></p>
            <label className="rotulo">SUA PERGUNTA (5 a 500 caracteres)</label>
            <textarea className="campo" rows={4} maxLength={500} value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Ex.: Tem a versao dublada? Serve para crianca?" />
            <p className="text-right font-sans text-[11px] text-[#9999dd]">{texto.length}/500</p>
            <p className="mt-2 text-center"><button className="bt bt-grande" onClick={perguntar}>ENVIAR PERGUNTA &gt;&gt;&gt;</button></p>
          </>
        ) : (
          <p>Para perguntar e preciso entrar. <button className="bt" onClick={() => ir('entrar')}>ENTRAR</button></p>
        )}
        <Recado aviso={aviso} />
      </Caixa>

      {usuario && (
        <>
          <Arco />
          <Caixa titulo="Minhas perguntas">
            {minhas.length === 0 ? <p>Voce ainda nao fez perguntas. Escolha um titulo la em cima e mande a primeira!</p> : minhas.map((p) => (
              <Cartao key={p.id} cor={p.status === 'pendente' ? '#ffcc00' : '#00ff66'}>
                <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                  <span className="font-sans text-xs font-bold text-neon">{p.titulo}</span>
                  {p.status === 'pendente' ? <Selo cor="#ffcc00" pisca>AGUARDANDO RESPOSTA</Selo> : <Selo cor="#00ff66">RESPONDIDA</Selo>}
                </div>
                <Fala letra="P:" cor="#00ffff" texto={p.texto} assinatura={dataHora(p.criada_em)} />
                {p.resposta && (
                  <div className="mt-2 border-t-2 border-dotted border-ouro pt-2">
                    <Fala letra="R:" cor="#ffcc00" texto={p.resposta} assinatura={`${p.vendedor}, do balcao`} />
                  </div>
                )}
                {p.status === 'pendente' && <p className="mt-2 text-right"><button className="bt" onClick={() => apagar(p)}>APAGAR</button></p>}
              </Cartao>
            ))}
          </Caixa>
        </>
      )}
    </>
  )
}
