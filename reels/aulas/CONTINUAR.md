# Como fazer um vídeo novo com a equipe Pires film

Repositório público: desenhos (`recortes/r-*.png`), vozes de referência, modelos e áudios ficam FORA dele.
Os recortes e as vozes estão na página privada "Elenco Pires Film" (`recortes/*.png` e `vozes/*.wav`; "nina" é o id interno da Clara).

`TRAB` = pasta de trabalho fora do repositório.

## Ambientes (Python 3.13, `uv venv`)
- Cenário 3D: `bpy==5.2.6 scikit-image scipy opencv-python-headless pillow fonttools brotli`
- Rig e montagem: `numpy scipy opencv-python-headless pillow fonttools brotli`
- Voz: `voxcpm==2.0.3 torch==2.6.0 torchaudio==2.6.0 transformers==4.57.3 soundfile librosa`; modelo `openbmb/VoxCPM2` do Hugging Face (4,7 GB; usar `HF_HUB_DISABLE_XET=1`)
- Conferir fala: `sherpa-onnx` + `sherpa-onnx-whisper-small` (GitHub k2-fsa/sherpa-onnx, versão asr-models) em `$TRAB/asr`

`download.pytorch.org` é bloqueado: o torch vem do PyPI. Instalar em etapas e apagar o cache; o disco é limitado.

## Passos
1. `roteiros.py`: falas do vídeo em `R` e professor em `PROF`.
2. `vozes/falas.py modelo pasta_vozes pasta_falas 2`: grava as falas (retoma se cair; dois processos quase enchem 15 GB de memória). Acertar pronúncias em `JEITO`.
3. `voz.py pasta_falas reel`: junta as falas e gera o movimento da boca.
4. `filmes.py`/`leva*.py`: planos, câmera, atores e textos. `cenarios.py`: cenários. `efeitos.py`: telão e gráficos.
5. `RECORTES=pasta filma_rig.sh reel $TRAB/rg pasta_malhas python_blender python_comp`: filma, monta e mixa. A pasta de malhas só serve aos atores antigos; com o rig pode ser uma pasta vazia.
6. Copiar o final para `$TRAB/ok/` e rodar `ferramentas/conf.py` (folha de contato, quadros parados, volume), `ferramentas/boca.py` (sincronia) e `ferramentas/ouve.py` (transcrição das falas).

Rodar trabalhos longos com `setsid nohup`. Cada reel de 35 s leva cerca de 15 min para atores e montagem, fora o cenário e as vozes.

## Vídeos do app Rota Segura (`rota-segura`, `rota-motorista`)
Decupagem, celulares e vultos em `rota.py`; telas do app em `telas/` (`node telas/gera.js pasta_das_fontes logo.svg`, medidas e textos do aplicativo 1.4.3). `medo=` no ator baixa os cantos da boca e franze a testa. Sem as malhas antigas, `duble.py` faz a sombra e o reflexo.
As vozes ficam cerca de 4x mais lentas se o Blender rodar junto: gravar primeiro, filmar depois.
