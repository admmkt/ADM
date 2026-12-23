# Câmera OBS

Usa a câmera do celular no OBS pelo Wi-Fi, com baixa latência (WebRTC). O vídeo vai direto do celular para o PC, sem passar pela internet.

## Usar

1. **Windows:** abra `CameraOBS.exe` (não precisa instalar nada). O arquivo não tem assinatura digital, então o SmartScreen pode avisar: **Mais informações > Executar assim mesmo**.
   **Mac/Linux, ou pelo código:** instale o [Node.js LTS](https://nodejs.org) e rode `npm install && npm start` (no Windows, `iniciar.bat`).
2. Se o firewall perguntar, permita em redes privadas (porta TCP 8443).
3. No iPhone, no mesmo Wi-Fi, leia o QR code e abra no **Safari**. O aviso de certificado é esperado, pois ele é gerado no seu PC: toque em **Mostrar Detalhes > visitar este site**.
4. Toque em **Iniciar câmera** e permita o acesso.
5. No OBS, adicione uma fonte **Navegador**: URL `http://localhost:8088`, largura 1920, altura 1080, marque **Usar FPS personalizado** e coloque 60.

Mantenha o Safari aberto na tela: o iOS corta a câmera em segundo plano.

## Opções da URL no OBS

| Opção | Efeito |
|---|---|
| `?buffer=100` | Espera 100 ms a mais; use se a imagem engasgar |
| `?preencher=1` | Corta as bordas para preencher o quadro |
| `?espelhar=1` | Espelha a imagem |

Combine com `&`: `http://localhost:8088/?buffer=100&espelhar=1`.

## Observações

- O link do QR code contém uma chave de acesso. Para trocá-la, apague a pasta `%LOCALAPPDATA%\CameraOBS` (no `.exe`) ou `.dados` (pelo código).
- Se o IP do PC mudar, leia o QR code novo.
- Portas: variáveis `PORTA_CELULAR` (8443) e `PORTA_OBS` (8088).

## Gerar o .exe

`npm install && npm run exe` cria `dist/CameraOBS.exe` (Windows x64) a partir do Node.js oficial, conferido por SHA-256. Funciona em qualquer sistema. Por ter mais de 80 MB, o arquivo não fica no repositório.
