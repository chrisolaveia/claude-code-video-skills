# Sistema visual

## Zonas seguras

Las aplicaciones tapan la parte baja del video (descripción, audio, barra de progreso) y el borde derecho (botones). Se usan dos rectángulos a la vez, definidos en `safeZones.ts`:

| Zona | x | y | Uso |
|---|---|---|---|
| Segura social | 104 – 880 | 230 – 1250 | Límite duro para todo texto crítico |
| Marco centrado | 152 – 928 | 230 – 1250 | Posición de los bloques principales |

Ambas miden 776 × 1020 px. La zona social está corrida a la izquierda porque el riel de botones está a la derecha; si se compusiera ahí, el video se vería descentrado. Por eso los bloques grandes se centran en el lienzo (marco centrado) y solo el texto chico y crítico (fuentes, avisos, botones) se mantiene además lejos del borde derecho.

Márgenes resultantes: 230 px arriba, 670 px abajo, 104 px a la izquierda y 200 px a la derecha.

Fuera de las zonas solo va fondo, la línea de acento bajo el marco (y = 1270) y la barra de progreso del borde inferior, que es decorativa.

## Escala de texto

| Elemento | Tamaño | Peso |
|---|---|---|
| Titular de gancho (`hero`) | 118 px, se reduce si una palabra no cabe | 950 |
| Titular mayor (`large`) | 88 px | 950 |
| Titular medio (`medium`) | 64 px | 950 |
| Subtítulo | 32–42 px | 780 |
| Dominio del cierre | hasta 80 px, se reduce si es largo | 950 |
| Píldora de acción | 46 px | 950 |
| Ítems de lista y tarjetas | 36–50 px | 930 |
| Cifra | 58 px | 950 |
| Nodos del diagrama | 24 px | 930 |
| Fuente del dato | 20 px | 700 |

Titulares en mayúsculas, interlineado 0,95, con `textWrap: "balance"` y `overflowWrap: "break-word"`. Nada bajo 20 px: en un teléfono no se lee.

El texto tiene que sentirse nativo de un video vertical y no como una diapositiva: si un titular ocupa menos de un tercio del ancho del marco, está chico.

## Capas de una escena

De atrás hacia adelante:

1. Color de fondo `brand.colors.background`.
2. Video de fondo opcional a 62 % de opacidad, brillo 0,64, con zoom de 1,03 a 1,12 a lo largo de la escena y un leve vaivén cada 58 frames.
3. Degradado vertical del color de fondo (más denso arriba y abajo) para asegurar contraste del texto.
4. Degradado diagonal con primario y secundario en modo `screen`, muy tenue.
5. Grilla técnica de 96 px a 14 % de opacidad, desplazándose hacia abajo.
6. Barrido de luz inclinado que cruza el marco cada 84 frames y línea de acento pulsante bajo el marco.
7. Contenido de la escena.
8. Barra de progreso de 8 px en el borde inferior, con el degradado de marca.

## Movimiento

- Entrada de bloques: `spring` con `damping` 15–18, `stiffness` 118–142, `mass` 0,62–0,75; desplazamiento de 18–40 px y opacidad de 0 a 1 en 10–12 frames.
- Elementos en serie (tarjetas, ítems, nodos): escalonados cada 7–12 frames, empezando 18–30 frames después del título.
- El subtítulo entra 10 frames después del título.
- Sin rebotes exagerados, sin rotaciones, sin transiciones de más de 18 frames.
- Toda animación depende de `useCurrentFrame()`. Nada de animaciones CSS ni `setTimeout`: no se renderizan bien.

## Color

- Fondo oscuro, texto blanco, tres acentos. El acento de cada escena se elige con `accent`; alterna para que dos escenas seguidas no se vean iguales.
- El degradado primario → secundario se reserva para lo más importante de cada escena: la idea nueva en `compare`, el ítem destacado en `list`, el centro del `hub`, la píldora del cierre. Una sola pieza con degradado por escena.
- Sobre degradado el texto va en `ink` (casi negro), nunca en blanco.

## Componentes de la plantilla

| Archivo | Rol |
|---|---|
| `reel.json` | Marca, escenas y tiempos. Única fuente de verdad |
| `reel.ts` | Lee el JSON, calcula inicios y duración total |
| `types.ts` | Tipos de escena y de marca |
| `safeZones.ts` | Constantes de zonas seguras |
| `ReelComposition.tsx` | Audio, secuencias, efectos de transición, barra de progreso |
| `components/Scene.tsx` | Fondo, grilla, acentos y enrutado por tipo de escena |
| `components/AnimatedText.tsx` | Titular y subtítulo con palabras de énfasis |
| `components/StatCard.tsx` | Tarjeta de cifra |
| `components/Hub.tsx` | Diagrama de centro y nodos |
| `components/CTAFinal.tsx` | Cierre |
