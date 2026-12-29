# Terminal de bolso

Editor de código com terminal para o celular. A mesma tela funciona em dois modos.

| | Navegador | Linux |
|---|---|---|
| O que precisa | nada, só abrir a página | Termux, Codespaces ou um computador |
| Terminal | comandos básicos simulados | bash de verdade |
| Python | sim, com as bibliotecas feitas para navegador (`pip install`) | completo, `pip` sem limites |
| tkinter, turtle, pygame | não | sim, a janela aparece no app |
| git, npm, apt/pkg | não | sim |

## Professor de Python

Toque em **Aprender** (ou digite `professor`) para abrir um curso do zero: 9 unidades, 27 lições curtas e 9 projetos.
Os exercícios que você erra voltam para revisão nos dias seguintes. O progresso fica no arquivo `.professor.json`.
O conteúdo está em `curso.js`. Depois de mudar algo nele, confira com:

```sh
cd terminal && node -p "JSON.stringify(require('./curso.js'))" | python3 testes/curso.py
```

## Android: tudo no próprio celular

1. Instale o [Termux pelo F-Droid](https://f-droid.org/packages/com.termux/).
2. No Termux:

   ```sh
   pkg install -y git
   git clone https://github.com/admmkt/ADM
   bash ADM/terminal/termux.sh
   ```

3. Abra `http://localhost:8765` no Chrome e digite o código que apareceu no Termux.

Das próximas vezes, basta o último comando. Os arquivos ficam em `~/projeto`.
Bibliotecas que exigem compilação costumam ter pacote pronto no Termux, por exemplo `pkg install python-numpy`.

## iPhone (ou qualquer aparelho): GitHub Codespaces

1. Abra <https://codespaces.new/admmkt/ADM?devcontainer_path=.devcontainer%2Fterminal%2Fdevcontainer.json> e crie o codespace.
2. Quando a instalação terminar, abra a porta 8765 na aba **Portas**.

Deixe a porta como **privada**: o login do GitHub é a única proteção nesse caso. O uso consome a cota da sua conta do GitHub.

## Computador com Linux

```sh
sudo apt install python3-tk python3-venv tigervnc-standalone-server openbox
python3 terminal/servidor.py
```

O servidor só aceita conexões do próprio aparelho. Quem tem o código controla toda a sua conta de usuário,
então não o exponha na internet; para acessar de outro aparelho, use um túnel com login (SSH, Tailscale).
