const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', {
  carregar: () => ipcRenderer.invoke('carregar'),
  salvar: (dados) => ipcRenderer.sendSync('salvar', dados),
  gerarPdf: (nome) => ipcRenderer.invoke('gerar-pdf', nome),
  imprimir: () => ipcRenderer.invoke('imprimir'),
});
