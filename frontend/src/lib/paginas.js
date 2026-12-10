/* [id, rotulo, acesso] acesso: 'todos' | 'clientes' (todos, menos vendedor comum) | 'equipe' (vendedor ou admin) | 'admin' */
export const PAGS = [
  ['inicio', 'HOME', 'todos'],
  ['catalogo', 'CATALOGO', 'clientes'],
  ['perguntas', 'PERGUNTAS', 'clientes'],
  ['alugar', 'ALUGUE AQUI', 'clientes'],
  ['clube', 'CLUBE DE SOCIOS', 'clientes'],
  ['recados', 'LIVRO DE VISITAS', 'clientes'],
  ['sobre', 'QUEM SOMOS', 'todos'],
  ['estoque', 'ESTOQUE', 'equipe'],
  ['perguntas-vendedor', 'CAIXA DE PERGUNTAS', 'equipe'],
  ['usuarios', 'USUARIOS', 'admin'],
  ['faixa', 'FAIXA', 'admin'],
  ['entrar', 'ENTRAR', 'todos'],
]

export const ehEquipe = (usuario) =>
  !!(
    usuario &&
    (usuario.vendedor ||
      usuario.admin ||
      usuario.tipo === 'vendedor' ||
      usuario.role === 'vendedor')
  )

/* paginas que qualquer visitante ve; todas as outras (alugar, clube, perguntas, livro de visitas, equipe...) exigem login */
export const PAGINAS_PUBLICAS = ['inicio', 'catalogo', 'sobre', 'entrar']

/* vendedor comum (sem ser admin): so o balcao, nada da area do cliente */
export const soVendedor = (usuario) => !!usuario && !!usuario.vendedor && !usuario.admin

export const PAGINAS_CLIENTE = PAGS.filter(([, , acesso]) => acesso === 'clientes').map(([id]) => id)

export const podeVer = (acesso, usuario) =>
  acesso === 'todos' ||
  (acesso === 'clientes' && !soVendedor(usuario)) ||
  (acesso === 'equipe' && ehEquipe(usuario)) ||
  (acesso === 'admin' && !!usuario?.admin)

export const paginaDaUrl = () => {
  const caminho = window.location.pathname.replace(/^\/+|\/+$/g, '')
  return PAGS.some(([id]) => id === caminho) ? caminho : 'inicio'
}