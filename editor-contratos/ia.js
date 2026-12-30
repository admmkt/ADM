/* Aprimoramento da descrição do serviço com a API do Claude. */
const Anthropic = require('@anthropic-ai/sdk');

const MODELO = 'claude-opus-5-6';

const REGRAS = `Você revisa descrições de serviço para contratos de uma serralheria brasileira (coberturas, galpões, toldos, portões, estruturas metálicas). Quem escreve é o prestador, de forma rápida e informal. Reescreva em português correto, claro e técnico, no tom pedido.

O texto tem valor de contrato, então o conteúdo não pode mudar:
- Mantenha todas as medidas, quantidades, espessuras, materiais, marcas, cores e acabamentos do original, com os mesmos valores.
- Não acrescente materiais, serviços, prazos, garantias, normas ou medidas que o original não traz.
- Se algo estiver ambíguo ou faltando, mantenha como está no texto e aponte nas observações.
- Mantenha {medidas} exatamente assim onde aparecer: é um campo preenchido pelo programa.

Escrita:
- Um item para cada elemento do serviço, em frases completas que terminam com ponto final. Junte ou separe itens quando isso deixar a leitura mais clara.
- Padronize as medidas: espaço antes da unidade, vírgula decimal, "5.000 x 2.500 mm", polegadas como 1/4".
- Corrija ortografia, concordância e pontuação.

Exemplo de original:
1 vaga de garagem .
Testeiras galvanizadas em volta da vaga nas medidas de 5.000x2.500 nas médias da testeira são, 20x70x300x130x100x30mm espessura da chapa 1.5mm
Colunas em tubo quadrado de 80x80mm chapa 2,0mm
Serão chumbados no chão, 4 sapatas de 150x150mm x 1/4 de espessura
Com 4 bengalas cada, com 600mm, para chumbar no chão.
Cobertura com telhas forro/ thermo-acústica com pintura eletrostática amadeirado.
Pintura das estruturas será marrom tabaco, esmalte sintético suvinil.

Exemplo de resultado (tom formal):
Execução de cobertura para 1 vaga de garagem.
Fornecimento e instalação de testeiras em chapa galvanizada com espessura de 1,5 mm, em todo o perímetro da vaga, nas dimensões de 5.000 x 2.500 mm. Perfil da testeira com dobras de 20 x 70 x 300 x 130 x 100 x 30 mm.
Colunas de sustentação em tubo quadrado de 80 x 80 mm, com parede de 2,0 mm de espessura.
Fixação das colunas ao piso por meio de 4 sapatas metálicas de 150 x 150 mm, com 1/4" de espessura.
Cada sapata contará com 4 bengalas de ancoragem de 600 mm de comprimento, chumbadas no piso.
Cobertura em telhas termoacústicas tipo forro, com pintura eletrostática em acabamento amadeirado.
Pintura das estruturas metálicas em esmalte sintético Suvinil, na cor marrom tabaco.`;

const FORMATO = {
  type: 'json_schema',
  schema: {
    type: 'object',
    additionalProperties: false,
    required: ['itens', 'observacoes'],
    properties: {
      itens: {
        type: 'array',
        items: {
          type: 'object',
          additionalProperties: false,
          required: ['tipo', 'texto'],
          properties: {
            tipo: { type: 'string', enum: ['item', 'titulo'], description: 'titulo é um subtítulo curto que apresenta os itens seguintes' },
            texto: { type: 'string' },
          },
        },
      },
      observacoes: { type: 'array', items: { type: 'string' }, description: 'Dúvidas curtas que o prestador precisa conferir. Vazio se não houver.' },
    },
  },
};

const TONS = [
  'mais formal: linguagem jurídica e impessoal, em frases completas com "A CONTRATADA" como sujeito',
  'formal: linguagem técnica de contrato, como no exemplo',
  'neutro: técnico e direto, sem formalidade nem gíria',
  'informal: linguagem simples do dia a dia, com "vamos fazer", sem perder a precisão',
  'mais informal: como uma conversa com o cliente, com "a gente vai fazer", sem gírias e com a gramática correta',
];

const comoTexto = (itens) => itens.map((i) => (i.tipo === 'titulo' ? `[subtítulo] ${i.texto}` : i.texto)).join('\n\n');

/* Pedido para colar no claude.ai, sem precisar de chave. */
const pedido = (itens, tom) => `${REGRAS}\n\nTom: ${TONS[tom - 1]}.\n\nResponda somente com o texto final, sem comentários nem marcadores, com uma linha em branco entre os itens. Se houver dúvidas, faça antes de escrever o resultado.\n\nDescrição para reescrever:\n\n${itens.map((i) => i.texto).join('\n\n')}`;

const valida = (r) => r && Array.isArray(r.itens) && r.itens.length > 0 && Array.isArray(r.observacoes)
  && r.itens.every((i) => ['item', 'titulo'].includes(i.tipo) && typeof i.texto === 'string' && i.texto.trim())
  && r.observacoes.every((o) => typeof o === 'string');

async function aprimorar(chave, itens, tom) {
  // No PWA o pedido sai do navegador de quem usa, com a chave que a própria pessoa informou.
  const cliente = new Anthropic({ apiKey: chave, authToken: null, timeout: 90_000, maxRetries: 1, dangerouslyAllowBrowser: true });
  try {
    const r = await cliente.beta.messages.create({
      model: MODELO,
      max_tokens: 16000,
      system: REGRAS,
      output_config: { effort: 'medium', format: FORMATO },
      betas: ['server-side-fallback-2026-07-01'],
      fallbacks: 'default',
      messages: [{ role: 'user', content: `Tom: ${TONS[tom - 1]}.\n\nReescreva esta descrição:\n\n${comoTexto(itens)}` }],
    });
    if (r.stop_reason !== 'end_turn') return { erro: 'A IA não conseguiu concluir o texto. Tente de novo.' };
    const saida = JSON.parse(r.content.filter((b) => b.type === 'text').map((b) => b.text).join(''));
    if (!valida(saida)) return { erro: 'A resposta da IA veio incompleta. Tente de novo.' };
    return { itens: saida.itens.map((i) => ({ tipo: i.tipo, texto: i.texto.trim() })), observacoes: saida.observacoes };
  } catch (e) {
    console.error('Aprimorar escrita:', e.message);
    if (e instanceof Anthropic.AuthenticationError || e instanceof Anthropic.PermissionDeniedError) return { erro: 'A chave não foi aceita. Confira se ela foi copiada inteira e se ainda está ativa.', chave: true };
    if (e instanceof Anthropic.RateLimitError) return { erro: 'Muitos pedidos seguidos. Espere um minuto e tente de novo.' };
    if (e instanceof Anthropic.BadRequestError) return { erro: `O serviço recusou o pedido. Se a mensagem falar em crédito, adicione saldo na conta da API.\n\n${e.message}` };
    if (e instanceof Anthropic.APIConnectionError) return { erro: 'Sem resposta do serviço. Confira a internet e tente de novo.' };
    if (e instanceof Anthropic.APIError) return { erro: 'O serviço está com problema agora. Tente de novo em alguns minutos.' };
    return { erro: 'A resposta da IA veio incompleta. Tente de novo.' };
  }
}

module.exports = { aprimorar, pedido };
