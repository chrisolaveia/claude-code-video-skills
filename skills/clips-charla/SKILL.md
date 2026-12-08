---
name: clips-charla
description: Convierte una charla, conferencia, clase, panel o pódcast grabado largo en varios clips verticales 9:16 para Reels, Shorts y TikTok, con ffmpeg y Python. Cubre transcripción, elección de momentos, ganchos naturales (y de texto o voz solo cuando falta uno), lista de cortes, encuadre vertical, subtítulos palabra por palabra, revisión de coherencia del mensaje de cada clip y una portada única por clip con quien habla interactuando con el tema. Usar cuando pidan sacar clips, cortes, recortes o shorts de una charla, conferencia, webinar, entrevista o video largo.
---

# Clips de charla

Saca de una grabación larga (20 minutos a 2 horas) varios clips verticales de 15 a 90 segundos, cada uno con **una sola idea** que se entiende sin haber visto la charla. Todos los cortes salen de un archivo de datos (`clips.json`) que lee `scripts/cortar-clips.py`; no hay tiempos escritos dentro del código.

Usa las otras skills del repositorio para lo que ya resuelven: `recap-evento` para transcribir, alinear palabras, limpiar voces y verificar; `portada-vertical` para las reglas de portadas con personas reales. Para un resumen del evento completo con música, usa `recap-evento`; esta skill es para piezas que se sostienen solo con la voz de quien habla.

## Lo primero: qué preguntar

Si existe `perfil-de-marca.md`, léelo. Lo que falte se pregunta una vez, en una sola tanda:

- La grabación de mejor calidad que exista (no la de la transmisión comprimida) y, si hay, el audio directo de la consola o del micrófono.
- Quién habla, cómo se escribe su nombre en pantalla y si **autorizó** el uso de su imagen en clips y portadas.
- Cuántos clips quieren y para qué red. Si no lo saben: de 5 a 10, de 20 a 60 segundos.
- Temas prioritarios y qué no se puede decir ni mostrar: promesas de resultados, montos, datos de clientes, láminas con información interna.
- Colores y fuente de marca para subtítulos, ganchos y portadas.

## Flujo de trabajo

1. **Inventario.** `python ../recap-evento/scripts/inventario.py material/` para ver resolución, fps, rotación y audio. Si la cámara grabó en varios archivos, únelos antes en uno solo (`ffmpeg -f concat`) para que los tiempos de la transcripción sean los de un único archivo.
2. **Transcribe la charla completa** con tiempos por palabra. Extrae el audio y alinéalo con las herramientas de `recap-evento`:

   ```bash
   mkdir -p voces && ffmpeg -i charla.mp4 -vn -ac 1 -ar 48000 voces/charla.wav
   python ../recap-evento/scripts/alinear-palabras.py voces/ palabras.json
   ```

   Si el audio de sala es malo, límpialo antes con `limpiar-voces.py` y pon el resultado en `voice` de `clips.json`; tiene que durar lo mismo que la charla. Lee la transcripción entera antes de elegir: los mejores momentos suelen estar en las respuestas al público y en las historias, no en la introducción.
3. **Elige los momentos** (criterios más abajo) y escribe para cada uno su mensaje en una frase. Muéstrale a la persona la lista de mensajes antes de cortar nada.
4. **Decide el gancho de cada clip.** Primero busca uno natural; solo si no existe, agrega texto o voz (ver "Ganchos").
5. **Escribe `clips.json`** a partir de `assets/clips.ejemplo.json` (esquema más abajo).
6. **Revisa con `python scripts/cortar-clips.py clips.json --plan`.** Avisa si un corte parte una palabra, si el clip termina sin cerrar una frase, si la duración se sale del rango, si falta el mensaje o si dos portadas repiten idea. Muestra el texto completo de cada clip y sus primeros 3 segundos: haz con eso la revisión de coherencia.
7. **Renderiza.** `python scripts/cortar-clips.py clips.json` (o `--solo 03` para uno). Cada clip sale en `out/clips-v1/<id>.mp4`.
8. **Verifica** cada archivo con `python ../recap-evento/scripts/verificar.py out/clips-v1/<id>.mp4` y abre la hoja de cuadros: la cara entera dentro del encuadre, subtítulos sin tapar la boca, gancho legible.
9. **Portadas.** `python scripts/cortar-clips.py clips.json --portadas` deja cuadros reales y una instrucción para el modelo de imagen por clip (ver "Portada única por clip").
10. **Entrega** una tabla con id, mensaje, gancho, duración y portada de cada clip, y di con claridad qué no pudiste juzgar.

## Cómo elegir los momentos

Un buen clip cumple las cuatro:

- **Una idea completa.** Tiene planteamiento y cierre. Si para entenderlo hace falta lo anterior, no sirve o hay que sumar un tramo que lo explique.
- **Se entiende sin la charla.** Sin "como ven en la lámina", "lo que dije antes", "esto de aquí". Si la frase depende de una imagen que no se ve en el recorte, descártala.
- **Tiene energía propia.** Una afirmación que contradice lo esperado, una historia con giro, un error contado en primera persona, un consejo concreto que se puede aplicar hoy, una pregunta del público bien respondida, un momento de humor.
- **Cabe en el tiempo.** 20 a 60 segundos es lo normal. Más de 60 solo si la historia lo sostiene hasta el final.

Para acortar sin perder la idea, un clip puede tener varios tramos (`segments`): quita muletillas, repeticiones y desvíos. Cada salto entre tramos se nota en la imagen; con el encuadre `recorte`, cambia un poco `x` en el tramo siguiente para que el corte parezca un cambio de plano.

## Ganchos

El gancho son los primeros 2 o 3 segundos. Decide qué tipo usa cada clip en este orden:

1. **Natural (preferido).** Una frase de la propia charla que funciona sola: una afirmación fuerte, una pregunta, el inicio de una historia, una cifra con fuente. Formas de conseguirla:
   - Empezar el clip justo en esa frase y quitar el arranque ("bueno, entonces, como les decía…").
   - Reordenar tramos: la conclusión primero y después cómo se llegó a ella. Revisa que el orden nuevo no cambie lo que la persona quiso decir.
2. **Texto en pantalla**, solo si ninguna frase sirve de gancho. Hasta 7 palabras, en la zona superior segura, durante 2 a 3 segundos. Tiene que prometer exactamente lo que el clip entrega; nada que la persona no haya dicho.
3. **Voz**, solo si tampoco basta el texto. Una línea de 2 a 3 segundos grabada por quien publica (o por quien habló, si acepta grabarla). Se oye sobre imágenes de la misma charla. **Nunca se clona ni se imita la voz de quien dio la charla.**

Si un clip no tiene gancho natural y tampoco se le puede poner uno honesto, probablemente no es un buen clip.

## `clips.json`

| Campo | Qué es |
|---|---|
| `meta` | `fps`, `width`, `height`, `out` (carpeta de salida, con versión) |
| `brand` | `font` (ruta a un `.ttf`; si es `null` busca una fuente gruesa del sistema) y `colors` (`highlight`, `ink`) |
| `source` | La grabación de la charla |
| `voice` | Opcional: audio limpio de la charla completa, con el mismo tiempo que `source` |
| `words` | `palabras.json` de la alineación. Sin él no hay subtítulos automáticos ni aviso de cortes a mitad de palabra |
| `limits` | `min` y `max` de duración en segundos para los avisos (15 y 90 por defecto) |
| `frame` | Encuadre por defecto: `mode` (`recorte` o `fondo`), `x` (centro de quien habla, de 0 a 1) y `top` (altura de la charla en modo `fondo`) |
| `captions` | `top`, `height` y `size` de la banda de subtítulos, y `maxWords` por bloque |
| `hookTop` | Altura del texto del gancho (250 por defecto) |
| `clips` | Uno por clip (tabla siguiente) |

Cada clip:

| Campo | Qué es |
|---|---|
| `id` | Nombre del archivo. Con número delante (`03-contexto`) para ordenar y para `--solo` |
| `message` | El mensaje del clip en una frase. Obligatorio: contra él se revisa la coherencia |
| `hook` | `{ "type": "natural" }`, `{ "type": "texto", "text", "seconds" }` o `{ "type": "voz", "file", "text", "at" }`. En `text`, `*…*` destaca y `|` corta línea; `at` es el segundo de la charla que se ve mientras suena la voz |
| `segments` | Lista de `{ in, out }` en segundos de la charla, en el orden en que se verán. Cada tramo puede llevar su propio `frame` |
| `frame` | Encuadre de este clip, si no es el de por defecto |
| `emphasis` | Palabras que van en el color destacado en los subtítulos |
| `captions` | `false` para no poner subtítulos |
| `cover` | `concept` (la idea visual única de la portada), `world`, `palette`, `title` y `frames` (segundos de la charla para sacar los cuadros base) |

## Encuadre vertical

- **`recorte`**: corta una franja 9:16 de la imagen horizontal centrada en `x`. Es el que mejor funciona con una sola persona en un plano medio. Busca `x` mirando la hoja de contacto: 0,5 es el centro, 0,3 un tercio a la izquierda. Si la persona camina por el escenario, divide en tramos con su propio `x`.
- **`fondo`**: la imagen horizontal completa en la franja central y la misma imagen desenfocada de fondo. Para paneles, planos abiertos, láminas que se tienen que ver o cuando la persona sale del recorte.

## Subtítulos

- Siempre, porque la mayoría mira sin sonido. Palabra por palabra en mayúsculas, bloques de hasta 3 palabras que se cortan en cada pausa y en cada signo de puntuación.
- Cada palabra entra con un golpe de escala en el instante en que se dice. Las palabras de `emphasis` van en el color destacado; una o dos por clip, no más.
- Banda en y 1180–1600 de un lienzo de 1080×1920: debajo de la cara y encima de la descripción de la aplicación. Si en un tramo la cara queda baja, sube `captions.top` en ese clip.
- Revisa la ortografía de los nombres propios y los términos técnicos en `palabras.json` antes de renderizar: el transcriptor se equivoca justo en esas palabras.

## Revisión de coherencia, clip por clip

Con la salida de `--plan` delante, cada clip responde que sí a todo:

- ¿El texto completo comunica el `message`, y solo ese?
- ¿Se entiende sin haber visto la charla? ¿Hay alguna referencia a algo que no está en el clip?
- ¿Los primeros 3 segundos funcionan como gancho, o el gancho agregado promete exactamente lo que el clip entrega?
- ¿La última frase cierra la idea? Si el plan avisa que termina sin punto, escúchalo o amplía el tramo.
- ¿Los tramos unidos siguen diciendo lo que la persona quiso decir? Un recorte que cambia el sentido de una frase no se publica.
- ¿Respeta los límites de la marca y de quien habló?

Si alguna respuesta es no, corrige el tramo o descarta el clip antes de renderizar.

## Portada única por clip

Cada clip lleva una portada distinta en la que **quien habla interactúa con el tema del clip**: sostiene, empuja, rompe, abre o mira un objeto que resume la idea. El plan avisa si dos clips repiten `cover.concept`.

1. Escribe en `cover.concept` una acción concreta con un objeto concreto: "rompe un manual gigante de instrucciones", no "portada sobre instrucciones". Ninguna idea se repite en la serie.
2. `--portadas` deja en `out/clips-v1/portadas/<id>/` cuadros reales del clip e `instruccion.txt`. Elige el cuadro con la cara más nítida y de frente, con los ojos abiertos.
3. Sigue `portada-vertical`: el modelo **edita** ese cuadro real conservando el rostro; no genera a la persona desde cero. Agrega, si hay, una foto de frente autorizada como apoyo.
4. Titular de 3 a 6 palabras, el gancho del clip o una versión más corta. Lo importante al centro, porque la cuadrícula del perfil recorta a 4:5 o 1:1.
5. Abre cada portada: ortografía y tildes, manos, rostro, que el objeto se entienda de un vistazo. Si lleva logo, se reemplaza por el oficial con `../portada-vertical/scripts/reemplazar-logo.py`.
6. Pon las portadas de la serie lado a lado: tienen que verse de la misma familia (colores, tipografía) y distintas entre sí.

## Ajustes de ffmpeg que usa el script

| Parte | Ajuste |
|---|---|
| Corte | `-ss` antes de `-i` con recodificación: preciso al cuadro y rápido en archivos largos |
| Encuadre `recorte` | `scale=-2:1920,crop=1080:1920:x=…` |
| Encuadre `fondo` | `gblur=sigma=40` y `eq=brightness=-0.12` de fondo, la charla a 1080 de ancho encima |
| Uniones | Fundido de audio de 30 ms a la entrada y 50 ms a la salida de cada tramo para que no haya chasquidos |
| Voz | `highpass=80`, realce suave en 3 kHz, compresor 3:1 y `loudnorm=I=-14:TP=-1.5` |
| Video | H.264 High, `crf 20`, `preset medium`, máximo 6 Mb/s, 30 fps, `yuv420p`, `+faststart` |
| Audio | AAC 192 kb/s, 48 kHz, estéreo |

## Trampas conocidas

- **Un modelo de lenguaje no puede escuchar.** El tono, la ironía y si una frase suena natural al cortarla los valida la persona. Dilo en cada entrega.
- La ironía y las bromas se pierden fuera de contexto. Si un clip depende de que se note el tono, márcalo para que la persona lo escuche antes de publicarlo.
- Muchas instalaciones de ffmpeg no traen `drawtext` ni `libass`. Por eso los textos se dibujan con Pillow y se superponen.
- Si la grabación es de 25 fps y la red pide 30, el script convierte con `fps=30`; si notas saltos en movimientos rápidos, cambia `meta.fps` a 25.
- La transmisión comprimida de una plataforma suele tener el audio desfasado unos cuadros. Si los subtítulos llegan tarde, revisa el desfase con una palmada o una consonante fuerte antes de culpar a la alineación.
- Las láminas proyectadas pueden tener datos internos o de terceros. Mira la hoja de cuadros antes de publicar un clip en modo `fondo`.
- Guarda dentro del proyecto todo archivo que la persona suba al chat. Las carpetas temporales se borran.

## Lo que nunca se hace

- Unir tramos de modo que la persona parezca decir algo que no dijo.
- Clonar o imitar la voz de quien dio la charla, ni generar su rostro desde cero para la portada.
- Usar la imagen de alguien sin su autorización, incluido el público que aparece en cámara.
- Poner en pantalla promesas de resultados, montos o datos que la charla no respalda.
- Pisar una versión entregada. Sube el número en `meta.out`.
