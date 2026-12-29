# Personagem 3D com rig

Altura 1,70 m, pés em z=0, frente em -Y (Blender). Cerca de 1,12 milhão de triângulos.

| Arquivo | Uso |
|---|---|
| `personagem-rig.blend` | Blender, com IK, alvo do olhar e controles |
| `personagem-rig.glb` | Web, Three.js, Unity, Godot |
| `personagem-rig.fbx` | Unreal, Maya, Cinema 4D (ligar `texturas/rugosidade_4k.png` à mão no material) |

## Rosto
52 expressões ARKit (`eyeBlinkLeft`, `jawOpen`, `mouthSmileLeft`...) e 15 visemas de fala (`viseme_aa`, `viseme_O`...) na malha `Cabeca`.
No GLB e no FBX, aplique os `eyeLook*` também na malha `Olhos`; no `.blend` isso já é automático.

## Corpo
55 ossos de deformação, com dedos, mandíbula e olhos. No `.blend`, o osso `root` tem as propriedades `IK_pernas`, `IK_bracos` e `seguir_alvo` (0 desligado, 1 ligado).
Controles: `ik_foot`, `ik_hand`, `polo_joelho`, `polo_cotovelo`, `alvo_olhar`.

## Origem
Geometria reconstruída da imagem com TripoSG (licença MIT). Costas e laterais são inferidas, pois não aparecem na imagem.
