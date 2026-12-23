const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', {
  carregar: () => ipcRenderer.invoke('carregar'),
  salvar: (dados) => ipcRenderer.sendSync('salvar', dados),
  fazerCopia: (dados, nome) => ipcRenderer.invoke('fazer-copia', dados, nome),
  abrirCopia: () => ipcRenderer.invoke('abrir-copia'),
  guardarAtuais: (dados) => ipcRenderer.invoke('guardar-atuais', dados),
  guardarChave: (chave) => ipcRenderer.invoke('guardar-chave', chave),
  aprimorar: (itens) => ipcRenderer.invoke('aprimorar', itens),
  copiarPedido: (itens) => ipcRenderer.invoke('copiar-pedido', itens),
  abrirPaginaChave: () => ipcRenderer.invoke('abrir-pagina-chave'),
  buscarCep: (cep) => ipcRenderer.invoke('buscar-cep', cep),
  gerarPdf: (nome) => ipcRenderer.invoke('gerar-pdf', nome),
  imprimir: () => ipcRenderer.invoke('imprimir'),
});
