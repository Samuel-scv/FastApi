import { useState } from 'react'
import { Caixa } from '../components/Caixa'
import CampoEndereco from '../components/CampoEndereco'
import { entrar, registrar } from '../lib/api'
import { enderecoPreenchido, enderecoVazio, erroEndereco, montarEndereco } from '../lib/endereco'

export default function Auth({ usuario, aoEntrar, aoSair, ir, modoInicial = 'login', aviso = '', voltarPara = 'inicio' }) {
  const [modo, setModo] = useState(modoInicial)
  const [end, setEnd] = useState(enderecoVazio)
  const mudarEnd = (patch) => setEnd((p) => ({ ...p, ...patch }))
  const [f, setF] = useState({ nome: '', email: '', senha: '' })
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })

  const enviar = async () => {
    if (!f.email.trim() || !f.senha) return alert('Preencha e-mail e senha!')
    try {
      if (modo === 'registro') {
        if (!f.nome.trim()) return alert('Preencha o seu nome!')
        if (f.senha.length < 8) return alert('A senha precisa ter pelo menos 8 caracteres.')
        const comEndereco = enderecoPreenchido(end)
        if (comEndereco && erroEndereco(end)) return alert(erroEndereco(end))
        await registrar(f.nome.trim(), f.email.trim(), f.senha, comEndereco ? montarEndereco(end) : null)
      }
      aoEntrar(await entrar(f.email.trim(), f.senha))
      ir(voltarPara)
    } catch (e) { alert(`NAO FOI POSSIVEL ENTRAR:\n${e.message}`) }
  }

  if (usuario) {
    return (
      <Caixa titulo="Sua conta">
        <p>Logado como <b>{usuario.nome}</b> ({usuario.email}) &mdash; {usuario.admin ? 'ADMIN' : usuario.vendedor ? 'VENDEDOR' : 'CLIENTE'}</p>
        <p className="mt-2.5 text-center"><button className="bt bt-grande" onClick={aoSair}>SAIR</button></p>
      </Caixa>
    )
  }

  return (
    <Caixa titulo={modo === 'login' ? 'Entrar' : 'Criar conta'}>
      {aviso && <p className="mb-2 font-bold text-ouro">{aviso}</p>}
      {modo === 'login' ? (
        <p>Entre com o seu e-mail e senha. Ainda nao tem conta? Clique em CRIAR CONTA.</p>
      ) : (
        <p>Crie sua conta de cliente para alugar fitas e acompanhar os pedidos. Contas de vendedor sao liberadas pelo administrador.</p>
      )}

      {modo === 'registro' && (
        <>
          <label className="rotulo">SEU NOME</label>
          <input className="campo" value={f.nome} onChange={set('nome')} />
        </>
      )}

      <label className="rotulo">E-MAIL</label>
      <input className="campo" type="email" value={f.email} onChange={set('email')} />
      <label className="rotulo">SENHA (minimo 8 caracteres)</label>
      <input className="campo" type="password" value={f.senha} onChange={set('senha')} onKeyDown={(e) => e.key === 'Enter' && enviar()} />

      {modo === 'registro' && (
        <>
          <p className="mt-3.5 font-bold text-ouro">ENDERECO (opcional, usado na entrega)</p>
          <CampoEndereco valor={end} mudar={mudarEnd} />
        </>
      )}

      <p className="mt-3.5 text-center">
        <button className="bt bt-grande" onClick={enviar}>{modo === 'login' ? 'ENTRAR' : 'CADASTRAR'} &gt;&gt;&gt;</button>{' '}
        <button className="bt" onClick={() => setModo(modo === 'login' ? 'registro' : 'login')}>{modo === 'login' ? 'CRIAR CONTA' : 'JA TENHO CONTA'}</button>
      </p>
    </Caixa>
  )
}