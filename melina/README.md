# Melina · sono do bebê

PWA em `www/` + app Android (Capacitor) em `android/`. Origem: https://github.com/w7wtfvsjqp-ctrl/Melina

- Gerar o APK: o workflow **Melina APK** roda a cada push e deixa o arquivo em *Actions → execução → Artifacts*.
- Localmente (Node 24, Java 21, Android SDK): `npm ci && npx cap sync android && cd android && ./gradlew assembleDebug`
- Testes: `npm test` (precisa do Playwright).
- Para publicar só a versão web, copie o conteúdo de `www/`.
