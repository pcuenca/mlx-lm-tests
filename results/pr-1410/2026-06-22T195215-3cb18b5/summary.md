# Test Results: PR #1410

- **PR:** [pcuenca/mlx-lm#1410](https://github.com/pcuenca/mlx-lm/pull/1410)
- **Branch:** `glm-moe-dsa-indexer-sharing`
- **Commit:** [`3cb18b51892a7800678923116f5b4920a7666208`](https://github.com/pcuenca/mlx-lm/commit/3cb18b51892a7800678923116f5b4920a7666208)
- **Model type:** `glm_moe_dsa`
- **Timestamp:** 2026-06-22T18:01:04+00:00

## Numerical comparison (transformers vs MLX)

| Variant | Max diff | Mean diff | <0.01 | <0.1 | Top-1 | Top-5 | Top-10 |
|---|---|---|---|---|---|---|---|
| [`zai-org/GLM-5.2-FP8`](#zai-orgglm-52-fp8) | 5.742188 | 0.480688 | 1.47% | 13.74% | True | 4/5 | 8/10 |

## Layer-by-layer comparison

| Variant | Worst layer | Diverged | Post-norm | Logits rel | Logits max diff |
|---|---|---|---|---|---|
| [`zai-org/GLM-5.2-FP8`](#zai-orgglm-52-fp8) | layer 76 (32.93%) | 75 | 8.70% | 20.88% | 5.7422 |

## zai-org/GLM-5.2-FP8

### dtype — PASS

<details><summary>stdout</summary>

````text
{
  "output_dtype": "mlx.core.bfloat16",
  "expected_dtype": "mlx.core.bfloat16",
  "match": true
}
````
</details>

### generate — ran

<details><summary>stdout</summary>

````text
==========
1.  **Deconstruct the Request:**
    *   **Topic:** Transformer neural network.
    *   **Task:** Explain how it processes a sentence.
    *   **Format:** Step-by-step.
    *   **Target Audience:** Someone asking for an explanation (needs to be clear, accessible but technically accurate, avoiding overly dense math while keeping the core concepts).

2.  **Initial Brainstorming & Core Concepts:**
    *   What are the key components of a Transformer?
        *   Input (Sentence) -> Tokenization.
        *   Embeddings (Word to vector).
        *   Positional Encoding (Because there's no recurrence/convolution).
        *   Self-Attention (The magic ingredient: Query, Key, Value).
        *   Multi-Head Attention (Looking at different relationships).
        *   Feed-Forward Network (Processing per token).
        *   Residual connections & Layer Normalization (Stable training).
        *   Encoder vs
==========
Prompt: 27 tokens, 4.575 tokens-per-sec
Generation: 200 tokens, 20.221 tokens-per-sec
Peak memory: 395.211 GB
````
</details>

### layers — ran

<details><summary>stdout</summary>

````text
Model: mlx-community/GLM-5.2-mxfp4
Prompt: 'The quick brown fox jumps over the lazy dog. This sentence contains every letter of the English alphabet at least once and has been used as a typing exercise for over a century. In the world of computing, pangrams like this one serve a practical purpose beyond mere amusement. They help test fonts, keyboards, and text rendering systems by exercising the full range of characters that a system must support. Similar sentences'
trust_remote_code: False
reference_from: /Users/pedro/code/bailing_hybrid/mlx-lm-tests/work/pr-1410/3cb18b5/references/zai-org--GLM-5.2-FP8/numerical.safetensors
Token count: 80 (from reference)
Reference metadata: {'model': '/raid/pedro/models/zai-org/GLM-5.2-FP8', 'num_hidden_layers': '78', 'tp_plan': 'auto', 'quantization': 'FineGrainedFP8Config(dequantize=False)', 'compute_dtype': 'bfloat16', 'transformers_version': '5.13.0.dev0', 'torch_version': '2.12.0+cu130', 'generated_at': '2026-06-22T15:43:06+00:00', 'prompt': 'The quick brown fox jumps over the lazy dog. This sentence contains every letter of the English alphabet at least once and has been used as a typing exercise for over a century. In the world of computing, pangrams like this one serve a practical purpose beyond mere amusement. They help test fonts, keyboards, and text rendering systems by exercising the full range of characters that a system must support. Similar sentences', 'experts_implementation': 'grouped_mm', 'world_size': '8'}
Loading MLX model...

Collected 79 transformers states, 79 MLX states (transformers dtype=bfloat16, MLX dtype=bfloat16)

pos          max diff  mean diff    max |T|  max |MLX|   rel diff  status
-------------------------------------------------------------------------
layer 0        0.0205     0.0007       0.18       0.16    11.60%  DIVERGED
layer 1        0.0225     0.0006       0.24       0.22     9.47%  warn
layer 2        0.0234     0.0006       0.27       0.25     8.57%  warn
layer 3        0.0415     0.0006       0.27       0.24    15.62%  DIVERGED
layer 4        0.0527     0.0007       0.26       0.23    20.45%  DIVERGED
layer 5        0.0674     0.0008       0.41       0.39    16.43%  DIVERGED
layer 6        0.7500     0.0011       4.75       4.00    15.79%  DIVERGED
layer 7        0.9375     0.0013       5.94       5.00    15.79%  DIVERGED
layer 8        7.3750     0.0030      37.00      29.62    19.93%  DIVERGED
layer 9       10.5000     0.0140      81.50      71.00    12.88%  DIVERGED
layer 10      11.0000     0.0146      83.50      72.50    13.17%  DIVERGED
layer 11      11.0000     0.0151      84.00      73.00    13.10%  DIVERGED
layer 12      11.5000     0.0157      87.50      76.00    13.14%  DIVERGED
layer 13      12.0000     0.0162      88.50      76.50    13.56%  DIVERGED
layer 14      13.0000     0.0170      92.00      79.00    14.13%  DIVERGED
layer 15      13.0000     0.0177      92.00      79.00    14.13%  DIVERGED
layer 16      13.0000     0.0183      92.50      79.50    14.05%  DIVERGED
layer 17      13.0000     0.0192      94.00      81.00    13.83%  DIVERGED
layer 18      13.0000     0.0205      94.50      81.50    13.76%  DIVERGED
layer 19      13.0000     0.0216      94.50      81.50    13.76%  DIVERGED
layer 20      13.0000     0.0233      94.00      81.00    13.83%  DIVERGED
layer 21      13.0000     0.0249      94.00      81.00    13.83%  DIVERGED
layer 22      15.5000     0.0268     107.50      92.00    14.42%  DIVERGED
layer 23      20.5000     0.0294     136.00     115.50    15.07%  DIVERGED
layer 24      22.0000     0.0310     145.00     123.00    15.17%  DIVERGED
layer 25      23.0000     0.0327     154.00     131.00    14.94%  DIVERGED
layer 26      23.0000     0.0347     154.00     131.00    14.94%  DIVERGED
layer 27      21.0000     0.0364     149.00     128.00    14.09%  DIVERGED
layer 28      22.0000     0.0386     154.00     132.00    14.29%  DIVERGED
layer 29      27.0000     0.0482     192.00     165.00    14.06%  DIVERGED
layer 30      26.0000     0.0518     193.00     167.00    13.47%  DIVERGED
layer 31      26.0000     0.0562     198.00     172.00    13.13%  DIVERGED
layer 32      27.0000     0.0605     201.00     174.00    13.43%  DIVERGED
layer 33      27.0000     0.0658     206.00     179.00    13.11%  DIVERGED
layer 34      28.0000     0.0702     209.00     181.00    13.40%  DIVERGED
layer 35      29.0000     0.0759     215.00     186.00    13.49%  DIVERGED
layer 36      29.0000     0.0818     217.00     188.00    13.36%  DIVERGED
layer 37      29.0000     0.0878     221.00     192.00    13.12%  DIVERGED
layer 38      29.0000     0.0932     221.00     192.00    13.12%  DIVERGED
layer 39      29.0000     0.0983     221.00     192.00    13.12%  DIVERGED
layer 40      29.0000     0.1051     222.00     193.00    13.06%  DIVERGED
layer 41      29.0000     0.1100     222.00     193.00    13.06%  DIVERGED
layer 42      29.0000     0.1152     222.00     193.00    13.06%  DIVERGED
layer 43      29.0000     0.1234     222.00     193.00    13.06%  DIVERGED
layer 44      29.0000     0.1287     221.00     192.00    13.12%  DIVERGED
layer 45      29.0000     0.1347     223.00     194.00    13.00%  DIVERGED
layer 46      29.0000     0.1406     222.00     193.00    13.06%  DIVERGED
layer 47      28.0000     0.1480     221.00     193.00    12.67%  DIVERGED
layer 48      28.0000     0.1564     219.00     191.00    12.79%  DIVERGED
layer 49      28.0000     0.1645     218.00     190.00    12.84%  DIVERGED
layer 50      28.0000     0.1751     215.00     187.00    13.02%  DIVERGED
layer 51      27.0000     0.1821     216.00     189.00    12.50%  DIVERGED
layer 52      27.0000     0.1911     217.00     190.00    12.44%  DIVERGED
layer 53      28.0000     0.1967     215.00     187.00    13.02%  DIVERGED
layer 54      28.0000     0.2056     217.00     189.00    12.90%  DIVERGED
layer 55      27.0000     0.2154     216.00     189.00    12.50%  DIVERGED
layer 56      27.0000     0.2233     211.00     184.00    12.80%  DIVERGED
layer 57      26.0000     0.2301     209.00     183.00    12.44%  DIVERGED
layer 58      26.0000     0.2429     210.00     184.00    12.38%  DIVERGED
layer 59      24.0000     0.2556     207.00     183.00    11.59%  DIVERGED
layer 60      24.0000     0.2741     204.00     180.00    11.76%  DIVERGED
layer 61      24.0000     0.2939     204.00     180.00    11.76%  DIVERGED
layer 62      24.0000     0.3094     203.00     179.00    11.82%  DIVERGED
layer 63      27.4375     0.3229     202.00     177.00    13.58%  DIVERGED
layer 64      27.0000     0.3360     201.00     175.00    13.43%  DIVERGED
layer 65      27.3750     0.3507     197.00     171.00    13.90%  DIVERGED
layer 66      27.2500     0.3665     195.00     169.00    13.97%  DIVERGED
layer 67      25.0000     0.3809     193.00     168.00    12.95%  DIVERGED
layer 68      25.0000     0.3907     186.00     161.00    13.44%  DIVERGED
layer 69      23.0000     0.4057     158.00     135.00    14.56%  DIVERGED
layer 70      13.5000     0.4244     112.50      99.00    12.00%  DIVERGED
layer 71      14.0000     0.4465     101.00      92.50    13.86%  DIVERGED
layer 72      15.0000     0.4673      95.50      88.00    15.71%  DIVERGED
layer 73      18.5000     0.4870      87.00      82.00    21.26%  DIVERGED
layer 74      17.1250     0.5114      82.50      78.00    20.76%  DIVERGED
layer 75      66.0000     0.5587     217.00     151.00    30.41%  DIVERGED
layer 76      82.0000     0.5890     249.00     167.00    32.93%  DIVERGED
post-norm      5.0000     0.2442      57.50      55.00     8.70%  warn
logits         5.7422     0.4807      27.50      26.38    20.88%  DIVERGED

First significant divergence at layer 0 (>10% of signal magnitude).
````
</details>

### long_sequence — ran

<details><summary>stdout</summary>

````text
==========
The user wants a Space Invaders game in a single HTML file. Let me design something that goes well beyond a basic implementation - I want this to feel like a polished arcade experience with strong visual identity.

Let me think about the design:

**Visual Identity:**
- Retro arcade aesthetic but elevated - not just green on black
- Neon palette: deep space background with magenta/cyan/amber accents
- CRT scanline effect for authenticity
- Glowing elements via shadowBlur
- Star field parallax background
- Particle explosions

**Color palette:**
- Background: deep space black with subtle nebula
- Player: cyan with glow
- Enemies: gradient of magenta to amber based on row
- Bullets: bright yellow/white
- UI: amber/orange retro

**Gameplay features:**
- Multiple enemy rows with different point values
- Enemies move side to side, descend when hitting edge
- Enemy bullets fire randomly
- Player has 3 lives
- Score, high score (localStorage)
- Wave progression - speed increases
- Barriers/shields that degrade
- Game over and win states
- Start screen with instructions
- Pause functionality

**Controls:**
- Arrow keys / A,D to move
- Space to shoot
- P to pause
- Enter to start/restart

**Visual effects:**
- Particle explosions on enemy death
- Screen shake on player hit
- Star field background with parallax
- CRT scanlines overlay
- Glow effects on everything
- Animated title screen

Let me code this up. I'll use Canvas for the game rendering and HTML/CSS for the UI overlays.

Let me structure the code:

1. HTML structure with canvas and overlay UI
2. CSS for the retro arcade look with CRT effects
3. JavaScript game engine

Key technical details:
- Use requestAnimationFrame for game loop
- Fixed timestep for game logic
- Object pools for bullets and particles
- Star field with multiple layers
- Sound effects using Web Audio API (synthesized, no external files)

Let me write this out carefully. I want to make sure:
- The game is fully playable
- The visuals are striking
- The code is clean and well-organized
- No external dependencies needed (just fonts from Google)

Font choice: I'll use "Press Start 2P" for the retro arcade feel, but I need to be careful - the instructions say avoid overused fonts. "Press Start 2P" is thematically perfect for a Space Invaders game, so it's justified. I'll pair it with something else for body text if needed, but actually for this game the retro font is the right call.

Wait, the instructions say "Avoid overused fonts (Inter, Roboto, Arial, system-ui) as primary identity font." Press Start 2P is not in that list and is thematically appropriate. I'll use it.

Let me design the game more carefully:

**Enemy formation:**
- 5 rows x 11 columns = 55 enemies (classic Space Invaders)
- Top row: 30 points (magenta)
- Middle 2 rows: 20 points (purple)
- Bottom 2 rows: 10 points (cyan)
- Enemies move as a group, descend at edges

**Player:**
- Triangle/ship shape
- Moves left/right
- Shoots one bullet at a time (classic behavior)
- 3 lives

**Barriers:**
- 4 barriers between player and enemies
- Destructible pixel by pixel

**Mystery ship:**
- Occasionally flies across top for bonus points

Let me code this now. I'll make it really polished.

```javascript
// Game states
const STATE = {
  MENU: 'menu',
  PLAYING: 'playing',
  PAUSED: 'paused',
  GAMEOVER: 'gameover',
  WAVECLEAR: 'waveclear'
};
```

I need to be careful about:
- Canvas sizing and responsiveness
- Input handling
- Game balance
- Visual polish

Let me write the full code now. I'll aim for around 800-1000 lines of well-structured code.

For the visual style, I'm thinking:
- Dark navy/black background with subtle nebula gradient
- Stars in 3 layers with different speeds
- Player ship: cyan with glow
- Enemies: pixelated sprites drawn with rectangles
- Bullets: bright trails
- Explosions: particle bursts with color matching enemy
- UI: amber/orange retro text with glow
- CRT scanlines overlay (subtle)
- Vignette effect

Let me start writing the code:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>NEON INVADERS // Space Defender</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=VT323&display=swap" rel="stylesheet">
<style>
  /* CSS here */
</style>
</head>
<body>
  <!-- HTML structure -->
  <script>
    // Game code
  </script>
</body>
</html>
```

Let me think about the layout:
- Full screen canvas centered
- HUD on top: SCORE | WAVE | LIVES | HIGH
- Overlay screens for menu, game over, pause
- Footer with controls hint

For the canvas, I'll use a fixed internal resolution (e.g., 800x900) and scale to fit. This keeps the game logic simple.

Actually, let me use a more flexible approach - the canvas will be sized to its container, and the game logic will work in canvas coordinates.

Let me think about the enemy sprites. I'll draw them with pixel art using small rectangles. Each enemy type has a different shape:

Type 1 (top row, 30 pts - magenta):
```
. . X X . .
. X X X X .
X X X X X X
X X . . X X
. X . . X .
. X . . X .
```

Type 2 (middle rows, 20 pts - purple):
```
. . X . . .
. . X X . .
. X X X X .
X X X X X X
X . X X . X
X . . . . X
```

Type 3 (bottom rows, 10 pts - cyan):
```
. . X X . .
X X X X X X
X X X X X X
X . X X . X
X X X X X X
. . X X . .
. X . . X .
. X . . X .
```

Actually, I'll simplify and use 2 frames of animation for each enemy (legs in/out).

For the player ship:
```
. . X . .
. X X X .
X X X X X
X X X X X
```

For the mystery ship (UFO):
```
. . X X X X . .
. X X X X X X .
X X X X X X X X
X . X X X X . X
. . . X X . . .
```

OK let me just write the code now. I'll be thorough.

For sound, I'll use Web Audio API to synthesize:
- Shoot sound (square wave, quick decay)
- Explosion (noise burst with lowpass)
- Player hit (descending tone)
- UFO sound (oscillating frequency)
- Wave clear (ascending arpeggio)

Let me write the full implementation now.

I need to be careful about:
1. The game loop timing
2. Enemy movement (classic Space Invaders movement - all move together, when edge hit, descend and reverse)
3. Enemy shooting (random enemies in bottom row of each column shoot)
4. Collision detection
5. Barrier destruction (pixel-level)

For barriers, I'll use a 2D grid of pixels for each barrier. When a bullet hits, it destroys pixels in a small radius.

Let me start coding:

```javascript
// Constants
const CANVAS_WIDTH = 800;
const CANVAS_HEIGHT = 900;
const PLAYER_WIDTH = 40;
const PLAYER_HEIGHT = 24;
const PLAYER_SPEED = 6;
const PLAYER_Y = CANVAS_HEIGHT - 80;
const BULLET_WIDTH = 4;
const BULLET_HEIGHT = 16;
const BULLET_SPEED = 10;
const ENEMY_WIDTH = 36;
const ENEMY_HEIGHT = 24;
const ENEMY_SPACING_X = 16;
const ENEMY_SPACING_Y = 20;
const ENEMY_ROWS = 5;
const ENEMY_COLS = 11;
const ENEMY_START_X = 80;
const ENEMY_START_Y = 120;
const ENEMY_DESCEND = 20;
const ENEMY_BASE_SPEED = 0.5;
```

Hmm, let me think about the enemy movement more carefully. In classic Space Invaders:
- All enemies move together left/right
- When the rightmost enemy hits the right wall, all enemies descend and start moving left
- When the leftmost enemy hits the left wall, all enemies descend and start moving right
- Speed increases as enemies are killed (fewer enemies = faster)

I'll implement this. The speed multiplier will be: `1 + (1 - aliveEnemies/totalEnemies) * 3` or something like that.

For enemy shooting: every frame, with some probability, pick a random enemy that's at the bottom of its column (no enemy below it in the same column) and have it shoot.

For the UFO/mystery ship: every 25-45 seconds, a UFO flies across the top. Worth 50-300 points (random).

For barriers: 4 barriers, each 8x5 pixels of destructible blocks. Each block is 4x4 pixels. When a bullet hits, destroy blocks in a small radius.

Actually, let me simplify the barriers - I'll use a grid of "pixels" for each barrier, and when a bullet hits, destroy a small area.

Let me write the full code now. I'll aim for a polished, complete implementation.

One more thing - I want to add:
- Screen shake on player hit
- Flash effect when player is hit
- Wave clear bonus
- Increasing difficulty per wave

Let me also add a "How to Play" section in the menu.

OK, writing the code now. I'll structure it as:

1. HTML structure
2. CSS (CRT effect, layout, overlays)
3. JavaScript:
   - Constants
   - Game state
   - Input handling
   - Star field
   - Particle system
   - Sound system
   - Enemy logic
   - Player logic
   - Bullet logic
   - Barrier logic
   - UFO logic
   - Collision detection
   - Render functions
   - Game loop
   - UI updates

Let me write it all out now.

For the visual style, I want:
- Deep space background with subtle nebula
- 3 layers of stars at different speeds
- CRT scanlines (subtle, not too strong)
- Vignette
- Glow on all bright elements
- Pixel-perfect rendering for sprites

Let me also add a "wave" indicator that shows when you clear all enemies in a wave - the next wave starts with enemies lower and faster.

For the menu screen, I want:
- Big animated title "NEON INVADERS"
- Subtitle
- "PRESS ENTER TO START" pulsing
- Controls listed
- High score display

For game over:
- "GAME OVER" 
- Final score
- High score (with "NEW HIGH SCORE!" if applicable)
- "PRESS ENTER TO RESTART"

For pause:
- "PAUSED"
- "PRESS P TO RESUME"

Let me write this all out now. I'll be thorough and make it really polished.

Actually, I realize I should think about the canvas size more carefully. 800x900 might be too tall for some screens. Let me make it responsive - the canvas will scale to fit the viewport while maintaining aspect ratio.

I'll use CSS to handle the scaling, and the canvas internal resolution stays fixed at 800x900.

Let me also add touch controls for mobile - virtual buttons for left, right, shoot. Actually, for a Space Invaders game, keyboard is the primary input. I'll add touch as a bonus.

OK, let me write the code now. I'll make it really good.

Here's my plan for the code structure:

```javascript
// === CONSTANTS ===
// === GAME STATE ===
// === INPUT ===
// === AUDIO ===
// === STARFIELD ===
// === PARTICLES ===
// === ENTITIES ===
//   - Player
//   - Enemies
//   - Bullets
//   - Barriers
//   - UFO
// === COLLISION ===
// === RENDER ===
// === GAME LOOP ===
// === UI ===
// === INIT ===
```

Let me write it all out now. I want this to be a really impressive implementation.

For the enemy sprites, I'll define them as 2D arrays of 0s and 1s. Each enemy type has 2 animation frames.

For the player ship, I'll define it as a 2D array too.

For the UFO, similar.

Let me also add a "hit flash" effect when enemies are destroyed - a brief white flash.

For the player death: explosion particles, screen shake, brief pause, then respawn (if lives remaining) or game over.

OK, writing now. Let me be comprehensive.

I'll also add:
- Combo system? No, keep it classic.
- Power-ups? No, keep it classic.
- Multiple weapon types? No, keep it classic.

The classic feel is what makes Space Invaders great. I'll just polish the visuals and feel.

Let me write the code:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>NEON INVADERS // Arcade Defense</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=VT323&display=swap" rel="stylesheet">
<style>
:root {
  --bg: #050511;
  --bg-deep: #02020a;
  --fg: #e8f4ff;
  --muted: #6b7a99;
  --accent: #ff2e88;
  --accent-2: #00f0ff;
  --accent-3: #ffb800;
  --danger: #ff3838;
  --border: rgba(0, 240, 255, 0.2);
}

* { margin: 0; padding: 0; box-sizing: border-box; }

html, body {
  width: 100%;
  height: 100%;
  background: var(--bg-deep);
  color: var(--fg);
  font-family: 'VT323', monospace;
  overflow: hidden;
  user-select: none;
}

body {
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

/* Background nebula */
body::before {
  content: '';
  position: fixed;
  inset: 0;
  background: 
    radial-gradient(ellipse at 20% 30%, rgba(255, 46, 136, 0.15), transparent 50%),
    radial-gradient(ellipse at 80% 70%, rgba(0, 240, 255, 0.1), transparent 50%),
    radial-gradient(ellipse at 50% 50%, rgba(255, 184, 0, 0.05), transparent 70%);
  pointer-events: none;
  z-index: 0;
}

#game-container {
  position: relative;
  width: 800px;
  height: 900px;
  max-width: 100vw;
  max-height: 100vh;
  aspect-ratio: 800 / 900;
}

#game-canvas {
  display: block;
  width: 100%;
  height: 100%;
  background: var(--bg);
  image-rendering: pixelated;
  image-rendering: crisp-edges;
}

/* CRT scanlines */
#game-container::after {
  content: '';
  position: absolute;
  inset: 0;
  background: repeating-linear-gradient(
    0deg,
    rgba(0, 0, 0, 0) 0px,
    rgba(0, 0, 0, 0) 2px,
    rgba(0, 0, 0, 0.15) 3px,
    rgba(0, 0, 0, 0) 4px
  );
  pointer-events: none;
  z-index: 10;
  mix-blend-mode: multiply;
}

/* Vignette */
#game-container::before {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at center, transparent 60%, rgba(0,0,0,0.6) 100%);
  pointer-events: none;
  z-index: 9;
}

/* HUD */
.hud {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  padding: 16px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-family: 'Press Start 2P', monospace;
  font-size: 14px;
  color: var(--accent-2);
  text-shadow: 0 0 8px var(--accent-2);
  z-index: 5;
  pointer-events: none;
}

.hud-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.hud-label {
  font-size: 9px;
  color: var(--muted);
  text-shadow: none;
}

.hud-value {
  font-size: 16px;
  color: var(--accent-3);
  text-shadow: 0 0 10px var(--accent-3);
}

.hud-value.danger {
  color: var(--danger);
  text-shadow: 0 0 10px var(--danger);
}

.lives {
  display: flex;
  gap: 4px;
}

.life-icon {
  width: 16px;
  height: 12px;
  background: var(--accent-2);
  clip-path: polygon(50% 0, 100% 60%, 100% 100%, 0 100%, 0 60%);
  filter: drop-shadow(0 0 4px var(--accent-2));
}

/* Overlays */
.overlay {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(2, 2, 10, 0.85);
  backdrop-filter: blur(4px);
  z-index: 20;
  text-align: center;
  padding: 40px;
}

.overlay.hidden {
  display: none;
}

.overlay h
==========
Prompt: 25 tokens, 4.157 tokens-per-sec
Generation: 4096 tokens, 18.749 tokens-per-sec
Peak memory: 395.548 GB
````
</details>

### predictions — ran

<details><summary>stdout</summary>

````text
=== TRANSFORMERS vs MLX COMPARISON ===
Model: mlx-community/GLM-5.2-mxfp4
Prompt: 'The quick brown fox jumps over the lazy dog. This sentence contains every letter of the English alphabet at least once and has been used as a typing exercise for over a century. In the world of computing, pangrams like this one serve a practical purpose beyond mere amusement. They help test fonts, keyboards, and text rendering systems by exercising the full range of characters that a system must support. Similar sentences'
trust_remote_code: False
reference_from: /Users/pedro/code/bailing_hybrid/mlx-lm-tests/work/pr-1410/3cb18b5/references/zai-org--GLM-5.2-FP8/numerical.safetensors

Loaded reference: 80 tokens, logits shape (1, 80, 154880)
Reference metadata: {'num_hidden_layers': '78', 'compute_dtype': 'bfloat16', 'prompt': 'The quick brown fox jumps over the lazy dog. This sentence contains every letter of the English alphabet at least once and has been used as a typing exercise for over a century. In the world of computing, pangrams like this one serve a practical purpose beyond mere amusement. They help test fonts, keyboards, and text rendering systems by exercising the full range of characters that a system must support. Similar sentences', 'tp_plan': 'auto', 'torch_version': '2.12.0+cu130', 'world_size': '8', 'generated_at': '2026-06-22T15:43:06+00:00', 'transformers_version': '5.13.0.dev0', 'experts_implementation': 'grouped_mm', 'model': '/raid/pedro/models/zai-org/GLM-5.2-FP8', 'quantization': 'FineGrainedFP8Config(dequantize=False)'}
Loading MLX model...

Tokens (HF):  [785, 3974, 13867, 38627, 34041, 916, 279, 15666, 5562, 13, 1096, 11646, 5610, 1449, 6524, 315, 279, 6364, 27695, 518, 3245, 3055, 323, 702, 1012, 1483, 438, 264, 19459, 10153, 369, 916, 264, 9291, 13, 758, 279, 1879, 315, 24162, 11, 96063, 93904, 1075, 419, 825, 8682, 264, 14964, 7428, 7797, 17499, 60937, 13, 2379, 1492, 1273, 32823, 11, 69778, 11, 323, 1467, 20852, 5942, 553, 50152, 279, 2480, 2088, 315, 5766, 429, 264, 1849, 1969, 1824, 13, 21426, 22809]
Tokens (MLX): [785, 3974, 13867, 38627, 34041, 916, 279, 15666, 5562, 13, 1096, 11646, 5610, 1449, 6524, 315, 279, 6364, 27695, 518, 3245, 3055, 323, 702, 1012, 1483, 438, 264, 19459, 10153, 369, 916, 264, 9291, 13, 758, 279, 1879, 315, 24162, 11, 96063, 93904, 1075, 419, 825, 8682, 264, 14964, 7428, 7797, 17499, 60937, 13, 2379, 1492, 1273, 32823, 11, 69778, 11, 323, 1467, 20852, 5942, 553, 50152, 279, 2480, 2088, 315, 5766, 429, 264, 1849, 1969, 1824, 13, 21426, 22809]

============================================================
NUMERICAL COMPARISON
============================================================

Shape - HF: (1, 80, 154880), MLX: (1, 80, 154880)

HF logits  - min: -23.5000, max: 27.5000, mean: 1.0392, std: 2.5287
MLX logits - min: -21.3750, max: 26.3750, mean: 0.9786, std: 2.4313

Absolute diff - min: 0.000000, max: 5.742188, mean: 0.480688
Relative diff - min: 0.000000, max: 941033.937500, mean: 2.764733

Tolerance checks (% of values within threshold):
  < 0.001: 0.73%
  < 0.01: 1.47%
  < 0.1: 13.74%
  < 1.0: 89.71%

============================================================
TOP 10 PREDICTIONS (last token)
============================================================

Rank   HF Token   HF Text              HF Prob    MLX Token  MLX Text             MLX Prob  
------------------------------------------------------------------------------------------------
1      3000       ' exist'             0.905744   3000       ' exist'             0.784484  
2      614        ' have'              0.045094   614        ' have'              0.154474  
3      304        ' in'                0.030993   304        ' in'                0.034468  
4      646        ' can'               0.005386   4994       ' appear'            0.011190  
5      525        ' are'               0.004194   525        ' are'               0.005990  
6      4994       ' appear'            0.002883   646        ' can'               0.002203  
7      1033       ' were'              0.001061   323        ' and'               0.001041  
8      11         ','                  0.000568   448        ' with'              0.000811  
9      1083       ' also'              0.000442   1033       ' were'              0.000557  
10     323        ' and'               0.000209   8481       ' containing'        0.000383  

============================================================
OVERLAP ANALYSIS
============================================================

Top-1 match: True
  HF:  3000 (' exist')
  MLX: 3000 (' exist')

Top-5 overlap: 4/5
  HF:  [np.int64(3000), np.int64(614), np.int64(304), np.int64(646), np.int64(525)]
  MLX: [np.int64(3000), np.int64(614), np.int64(304), np.int64(4994), np.int64(525)]

Top-10 overlap: 8/10

============================================================
SUMMARY
============================================================
SUCCESS: Predictions match well
````
</details>

## Notes

GLM-5.2 (~750B MoE, MLA + DeepSeek Sparse Attention). This PR adds the GLM-5.2 novelty: a per-layer DSA indexer schedule with cross-layer top-k sharing (config.indexer_types — "full" layers run their own indexer; "shared" layers reuse the previous full layer's top-k). Things the fixed battery may not cover:
- Converted from the FP8 checkpoint (e4m3, 128x128 block, weight_scale_inv).
  mlx-lm dequantizes FP8 -> bf16 on load (deepseek_v32.sanitize), then quantizes
  to mxfp4. The MLX model is ~368 GB and fits a single 512 GB machine despite the
  ~1500 GB unquantized (bf16) figure above; memory_gb is the unquantized estimate.

- The DSA indexer only sparsifies once the sequence exceeds index_topk=2048, so
  the numerical/per-layer comparison MUST use a >2048-token sequence to exercise
  the sharing path. Short prompts test only the dense path and will look fine even
  if the sparse path is wrong.

- RoPE caveat for the CUDA reference (important): GLM-5.2's indexer uses
  INTERLEAVED RoPE (config indexer_rope_interleave: true; mlx traditional=True,
  which this PR keeps). Current upstream transformers' glm_moe_dsa indexer appears
  to use half-split RoPE (apply_rotary_pos_emb) — a likely regression. If the CUDA
  reference runs stock transformers, a >2048-token comparison may show a SPURIOUS
  mismatch where MLX is correct and the reference is wrong. Verify the reference's
  indexer RoPE before treating a long-context divergence as an MLX bug. MLX was
  validated here via a 16384-token generation that stayed fully coherent.

