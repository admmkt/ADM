# Uma voz para cada personagem (proposta, aguardando aprovação)

1. `1-inventa.py`: Qwen3-TTS VoiceDesign (Apache 2.0) cria um timbre a partir da descrição. O sotaque sai europeu, por isso só o timbre é usado.
2. `2-fala-brasileira.py`: Kokoro (Apache 2.0) fala o texto com fonemas do português do Brasil, misturando duas vozes por personagem.
3. `3-timbre.py`: Chatterbox VC (MIT) põe o timbre do personagem sobre a fala brasileira.

Todas as vozes são sintéticas; nenhuma copia uma pessoa. Modelos e áudios ficam fora do repositório. O passo 2 lê as falas do `cria.py` (passo 1).
