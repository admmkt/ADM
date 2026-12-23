const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', {
  carregar: () => ipcRenderer.invoke('carregar'),
  salvar: (dados) => ipcRenderer.sendSync('salvar', dados),
  tema: (tema) => ipcRenderer.send('tema', tema),
  fazerCopia: (dados, nome) => ipcRenderer.invoke('fazer-copia', dados, nome),
  abrirCopia: () => ipcRenderer.invoke('abrir-copia'),
  guardarAtuais: (dados) => ipcRenderer.invoke('guardar-atuais', dados),
  guardarChave: (chave) => ipcRenderer.invoke('guardar-chave', chave),
  aprimorar: (itens, tom) => ipcRenderer.invoke('aprimorar', itens, tom),
  copiarPedido: (itens, tom) => ipcRenderer.invoke('copiar-pedido', itens, tom),
  abrirPaginaChave: () => ipcRenderer.invoke('abrir-pagina-chave'),
  buscarCep: (cep) => ipcRenderer.invoke('buscar-cep', cep),
  gerarPdf: (nome) => ipcRenderer.invoke('gerar-pdf', nome),
  imprimir: () => ipcRenderer.invoke('imprimir'),
});
