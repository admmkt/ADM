# Melina · sono do bebê

PWA em `www/` + app Android (Capacitor) em `android/`. Origem: https://github.com/w7wtfvsjqp-ctrl/Melina

- Gerar o APK: o workflow **Melina APK** roda a cada push e deixa o arquivo em *Actions → execução → Artifacts*.
- Localmente (Node 24, Java 21, Android SDK): `npm ci && npx cap sync android && cd android && ./gradlew assembleDebug`
- Testes: `npm test` (precisa do Playwright).
- Para publicar só a versão web, copie o conteúdo de `www/`.

## Assinatura

O workflow assina o APK com os segredos `MELINA_KEYSTORE_BASE64` e `MELINA_KEYSTORE_PASSWORD` (alias `melina`).
Sem eles sai um `Melina-TESTE.apk`, que não atualiza por cima. Nunca coloque a chave no repositório; sem ela não há como atualizar o app instalado.
