# Editor de Contratos

App de desktop (Windows) para preencher o contrato de fornecimento e prestação de serviços e gerar o PDF.

```bash
npm install
npm start      # abre o app
npm test       # testes
npm run dist   # gera dist/Editor-de-Contratos.exe
```

- `src/modelo.js`: texto do contrato, campos variáveis e conferência.
- `src/redator.js`: "Aprimorar escrita" sem internet, por regras (vocabulário, gramática, contexto entre itens e 5 tons).
- `ia.js`: opção "Melhorar com IA", com a API do Claude. A chave é informada no app por quem usa e fica cifrada no computador; nunca vai no código nem na cópia de segurança.
- `src/app.css` e `src/fontes/`: identidade visual da Pires Softwares em vidro, com seletor Preto/Branco. A fonte Pires Trilha tem direitos reservados e não vai para o repositório; copie `PiresTrilha-Bold.woff2` para `src/fontes/` antes de gerar o `.exe`. Sem ela, os títulos usam a Chakra Petch.
- `src/paginas.js`: divisão em folhas A4 (a prévia e o PDF usam as mesmas folhas).
- `empresa.local.json` (opcional, fora do repositório): dados da empresa que já vêm preenchidos no `.exe`.
  Chaves: `nome`, `cnpj`, `telefone`, `email`, `endereco`, `bairro`, `cidade`, `uf`. Sem ele, o app pede os dados na primeira abertura.

A busca de endereço usa o ViaCEP (ou o BrasilAPI, se o primeiro falhar) e envia somente o CEP.

Os contratos ficam só no computador, em `%APPDATA%\Editor de Contratos\contratos.json`. A tela inicial tem botões para fazer e restaurar cópia de segurança.
