# Fruit Ninja CV Deluxe

## 1. Visao geral

O **Fruit Ninja CV Deluxe** e um jogo 2D inspirado em Fruit Ninja, controlado por visao computacional. Em vez de mouse, teclado ou controle, o jogador usa a propria mao na webcam.

A ponta do dedo indicador funciona como a lamina. Quando o jogador move o dedo pela tela, o jogo cria um rastro visual e usa esse rastro para detectar cortes nas frutas.

O projeto foi feito em Python com OpenCV, MediaPipe, NumPy e pygame para audio.

## 2. Tecnologias usadas

### Python

Python e a linguagem principal do projeto. Ele organiza a logica do jogo, estados, fisica, renderizacao, sons e integracao com webcam.

Versao-alvo:

```text
Python 3.11
```

### OpenCV

OpenCV e usado para:

- capturar imagem da webcam;
- espelhar a camera horizontalmente;
- redimensionar os frames;
- desenhar textos, linhas, coracoes, HUD e efeitos;
- exibir a janela do jogo em fullscreen;
- fazer alpha blending dos sprites PNG.

Arquivos principais:

```text
vision/camera.py
render/renderer.py
render/sprite_loader.py
main.py
```

### MediaPipe

MediaPipe e usado para detectar a mao do jogador. O jogo usa o landmark `8`, que representa a ponta do dedo indicador.

Esse ponto e convertido para coordenadas da tela e usado como posicao da lamina.

O projeto tem compatibilidade com duas APIs do MediaPipe:

- `mp.solutions`, em versoes antigas;
- `mediapipe.tasks`, em versoes novas.

Arquivo principal:

```text
vision/hand_tracker.py
```

### NumPy

NumPy e usado principalmente para manipulacao de imagens, mascaras, sprites com transparencia e calculos com arrays.

Exemplos de uso:

- criar sprites procedurais;
- criar mascaras de corte das frutas;
- combinar canais BGR + alpha;
- desenhar efeitos com transparencia.

### pygame.mixer

pygame e usado somente para audio. O jogo continua funcionando mesmo se pygame nao estiver instalado ou se o mixer nao abrir.

Sons usados:

- musica de menu;
- som de corte;
- impacto de fruta;
- bomba;
- inicio de rodada;
- troca de UI.

Arquivo principal:

```text
sound/sound_manager.py
```

## 3. Como executar

Instalar dependencias:

```bash
pip install -r requirements.txt
```

Executar:

```bash
python main.py
```

O jogo abre em fullscreen.

## 4. Controles

### Gestos

| Gesto | Acao |
|---|---|
| Uma mao aberta | Inicia o jogo ou avanca para a proxima rodada |
| Dedo indicador em movimento | Corta frutas |
| Dois punhos fechados | Sai do jogo quando estiver no menu |

### Teclado

| Tecla | Acao |
|---|---|
| `S` | Inicia o jogo, usado como fallback |
| `R` | Volta para o menu |
| `M` | Volta para o menu |
| `T` | Troca entre modo Solo e Dupla |
| `Q` | Sai do jogo |

## 5. Estrutura do projeto

```text
main.py

vision/
    camera.py
    hand_tracker.py

engine/
    game_engine.py
    fruit.py
    sliced_fruit.py
    particle.py
    collision.py

render/
    sprite_loader.py
    renderer.py

sound/
    sound_manager.py

assets/
    textures/
    sound/
    UI/
```

## 6. Fluxo principal do jogo

O arquivo `main.py` e o ponto de entrada.

Ele faz:

1. Inicializa camera.
2. Inicializa sprites e engine.
3. Abre janela fullscreen.
4. Carrega MediaPipe e audio em segundo plano para abrir mais rapido.
5. Le frames da webcam.
6. Detecta mao e dedo indicador.
7. Atualiza rastro da lamina.
8. Atualiza estado do jogo.
9. Renderiza cenario, frutas, HUD e menus.
10. Processa teclado.

## 7. Visao computacional

O tracking da mao fica em:

```text
vision/hand_tracker.py
```

O MediaPipe retorna varios pontos da mao chamados landmarks.

O jogo usa especialmente:

```text
landmark 8 = ponta do dedo indicador
```

Esse ponto vira:

```python
x = int(index_tip.x * width)
y = int(index_tip.y * height)
```

O jogo tambem identifica se a mao esta aberta ou fechada. Para isso, compara a posicao das pontas dos dedos com as juntas e com a palma.

Essa deteccao e usada para:

- iniciar com uma mao aberta;
- sair com dois punhos fechados.

## 8. Rastro e corte

O rastro do dedo e uma lista curta de posicoes recentes.

No `main.py`:

```python
trail.append(finger_position)
```

O rastro e limitado para nao ficar longo demais. Isso evita cortar frutas muito distantes com uma cauda antiga.

A colisao fica em:

```text
engine/collision.py
```

Ela usa:

- distancia do ponto atual ate a fruta;
- distancia entre segmento do rastro e centro da fruta.

Segmentos muito longos sao ignorados para evitar cortes falsos quando a camera engasga.

## 9. Fisica das frutas

As frutas ficam em:

```text
engine/fruit.py
```

Cada fruta possui:

- `x`, `y`: posicao;
- `vx`, `vy`: velocidade;
- `gravity`: gravidade;
- `rotation`: rotacao;
- `angular_velocity`: velocidade angular;
- `radius`: raio de colisao;
- `sprite`: imagem.

As frutas surgem de baixo da tela, sobem em arco e depois caem, imitando o comportamento do Fruit Ninja.

## 10. Bomba

A bomba segue a mesma fisica das frutas.

Quando o jogador corta uma bomba:

- toca som de bomba;
- cria efeito de explosao/particulas;
- termina a rodada atual;
- volta para menu ou tela de resultado, dependendo do modo.

A bomba e desenhada como sprite 2D procedural com transparencia, para evitar problemas com fundo quadrado.

## 11. Frutas e sprites

O jogo usa sprites 2D desenhados proceduralmente em OpenCV, com canal alpha.

Frutas existentes:

- maca;
- laranja;
- melancia;
- limao;
- uva;
- kiwi.

Essa decisao foi tomada porque o `FruitAtlas.png` e um atlas de textura complexo, sem transparencia limpa para cada fruta. Recortar diretamente dele deixava as frutas com fundo estranho e baixa qualidade visual.

Arquivo:

```text
render/sprite_loader.py
```

## 12. Fruta cortada

Quando uma fruta e cortada, o jogo nao duplica duas frutas inteiras.

Ele cria duas metades reais:

- metade esquerda;
- metade direita.

Isso e feito com uma mascara diagonal sobre o sprite original. A borda do corte recebe uma linha clara para parecer polpa cortada.

Arquivo:

```text
render/sprite_loader.py
```

Classe relacionada:

```text
engine/sliced_fruit.py
```

## 13. Particulas e efeitos

O sistema de particulas fica em:

```text
engine/particle.py
```

Ao cortar fruta:

- cria particulas coloridas;
- mostra splashes;
- gera duas metades da fruta.

Ao cortar bomba:

- cria particulas de explosao;
- mostra efeito de bomba;
- finaliza a rodada.

Cada particula possui:

- posicao;
- velocidade;
- gravidade;
- tempo de vida.

## 14. Audio

O audio fica em:

```text
sound/sound_manager.py
```

O sistema usa `pygame.mixer`.

Se o pygame falhar, o jogo continua sem som. Isso evita travar a apresentacao por problema de driver de audio.

Sons usados:

- `MusicMenu.mp3`;
- `AmbArenaClassicLP.mp3` como fallback;
- `BladeRegularSwipeXX.mp3`;
- `FruitImpact...mp3`;
- `BombExplodeGameOver.mp3`;
- `UIGameStart.mp3`;
- sons de UI.

## 15. Modos de jogo

### Modo Solo

O jogador joga uma rodada sozinho.

Ao terminar:

- aparece tela de pontuacao final;
- mostra quantos pontos fez;
- uma mao aberta inicia novamente.

### Modo Dupla

Modo competitivo por turnos.

Fluxo:

1. Jogador 1 joga.
2. O jogo salva a pontuacao do Jogador 1.
3. Jogador 2 joga.
4. O jogo compara as pontuacoes.
5. Aparece a tela de resultado.

O vencedor e quem tiver mais pontos.

## 16. Estados da engine

A engine fica em:

```text
engine/game_engine.py
```

Estados principais:

```text
MENU
COUNTDOWN
RUNNING
DUO_BETWEEN
RESULTS
SOLO_RESULTS
GAME_OVER
```

Esses estados controlam o que esta acontecendo:

- menu;
- contagem regressiva;
- jogo rodando;
- troca de jogador;
- resultado;
- pontuacao solo.

## 17. HUD e telas

O renderer fica em:

```text
render/renderer.py
```

Ele desenha:

- fundo;
- frutas;
- bomba;
- rastro da lamina;
- HUD;
- coracoes de vida;
- menu;
- placar solo;
- placar dupla;
- contagem regressiva;
- resultado.

O HUD mostra:

- score;
- vidas;
- tempo;
- jogador atual no modo dupla.

## 18. Performance

Algumas otimizacoes aplicadas:

- MediaPipe carrega em segundo plano;
- audio carrega em segundo plano;
- `main.py` nao importa MediaPipe diretamente no topo;
- frame rate alvo de 60 FPS;
- fundo redimensionado uma vez so;
- rastro da lamina curto;
- menos particulas por corte;
- metades das frutas ficam em cache;
- webcam tenta usar buffer pequeno.

Isso ajuda o jogo a abrir mais rapido e rodar mais liso.

## 19. Decisoes importantes

### Por que usar MediaPipe?

Porque ele ja fornece deteccao robusta de mao e landmarks. Isso evita criar um detector manual de mao do zero.

### Por que usar landmark 8?

Porque o landmark 8 representa a ponta do dedo indicador, que e intuitivo para simular uma lamina.

### Por que nao usar FBX?

O jogo e 2D e usa OpenCV para renderizacao. Arquivos FBX sao modelos 3D e nao sao necessarios para este projeto.

### Por que criar sprites procedurais?

Porque o atlas original nao tinha recortes limpos com transparencia. Criar sprites 2D diretamente garantiu visual mais consistente e melhor leitura durante a apresentacao.

### Por que modo dupla por turnos?

Porque o projeto usa uma webcam e uma lamina principal. O modo por turnos e mais estavel, evita conflito entre duas maos tentando cortar ao mesmo tempo e permite competicao clara por pontuacao.

## 20. Resumo para apresentacao

Este projeto demonstra:

- captura de webcam com OpenCV;
- deteccao de mao com MediaPipe;
- uso de landmarks para controle por gestos;
- jogo 2D com fisica simples;
- colisao entre rastro e objetos;
- sprites com transparencia;
- particulas;
- audio opcional;
- modos de jogo;
- HUD e menus interativos.

A ideia principal e transformar o corpo do jogador em controle, usando visao computacional para criar uma experiencia interativa parecida com Fruit Ninja.
