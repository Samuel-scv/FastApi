/* endereco em campos separados na tela; no banco vai como um texto so */
export const enderecoVazio = { cep: '', rua: '', numero: '', complemento: '', bairro: '', cidade: '' }

export const enderecoPreenchido = (v) => Object.values(v).some((x) => x.trim())

export function erroEndereco(v) {
  if (v.cep.replace(/\D/g, '').length !== 8) return 'Informe o CEP com 8 numeros.'
  if (!v.rua.trim() || !v.numero.trim() || !v.cidade.trim()) return 'Preencha rua, numero e cidade. (Sem numero? Escreva S/N.)'
  return ''
}

/* objeto que a API recebe (o backend guarda em colunas: cep, rua, numero, complemento, bairro, cidade) */
export const montarEndereco = (v) => ({
  cep: v.cep.trim(), rua: v.rua.trim(), numero: v.numero.trim(),
  complemento: v.complemento.trim(), bairro: v.bairro.trim(), cidade: v.cidade.trim(),
})

/* endereco da API -> texto para mostrar */
export function textoEndereco(e) {
  if (!e) return ''
  return [
    [e.rua, e.numero].filter(Boolean).join(', ') + (e.complemento ? ` - ${e.complemento}` : ''),
    e.bairro, e.cidade, e.cep && `CEP ${e.cep}`,
  ].filter(Boolean).join(', ')
}

/* so endereco com CEP serve para entrega; os antigos, so com cidade, nao */
export const enderecoUtil = (e) => !!e?.cep
