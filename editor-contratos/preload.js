const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', {
  carregar: () => ipcRenderer.invoke('carregar'),
  salvar: (dados) => ipcRenderer.sendSync('salvar', dados),
  buscarCep: (cep) => ipcRenderer.invoke('buscar-cep', cep),
  gerarPdf: (nome) => ipcRenderer.invoke('gerar-pdf', nome),
  imprimir: () => ipcRenderer.invoke('imprimir'),
});
