---
name: portada-vertical
description: Diseña portadas verticales 9:16 para reels, recaps de eventos y videos cortos con un modelo de imagen que acepta imágenes de referencia (por ejemplo el de Codex CLI), partiendo de un afiche o pieza gráfica existente y de fotos reales de las personas, y monta después el logo oficial. Usar cuando pidan una portada, carátula, miniatura vertical o cover para un video o evento, o rediseñar una portada.
---

# Portada vertical

Una portada con personas reales falla casi siempre por lo mismo: los rostros no se parecen. Esta skill evita ese problema pidiendo al modelo que **edite** una pieza que ya existe, en vez de generar una escena nueva.

## Qué funciona y qué no

Resultado de diez intentos sobre una misma portada, de los que se aprobó uno:

| Enfoque | Resultado |
|---|---|
| Partir de un afiche o pieza gráfica existente y pedir que la **edite**, conservando personas y estilo | **Aprobado.** El modelo mantiene rostros, ropa, poses y luz, y solo cambia textos y distribución |
| Generar una escena nueva, aunque se le pasen fotos reales de referencia | Rechazado: los rostros no se parecen |
| Recortar personas de fotos o videos y pegarlas sobre un fondo | Rechazado: se nota el montaje |
| Texto plano montado con código encima de la imagen | Rechazado: no calza con la pieza. El texto lo diseña el modelo con la tipografía del original |
| Dejar el logo que dibuja el modelo | Rechazado: dibuja uno parecido, no el real |

De ahí salen dos reglas: **editar antes que generar** y **el logo siempre es el archivo oficial**, montado después con `scripts/reemplazar-logo.py`.

## Lo primero: qué preguntar

Si existe `perfil-de-marca.md`, léelo. Lo que falte se pregunta una vez, en una sola tanda:

- La pieza base: afiche, flyer o gráfica oficial de la que parte la portada.
- Logo oficial en PNG transparente.
- Colores de marca y tono (sobrio, festivo, institucional…).
- El texto nuevo de la portada, tal como debe leerse, y qué textos de la pieza base hay que quitar.
- Quiénes aparecen, si autorizaron el uso de su imagen y si sus nombres van en pantalla. Solo los confirmados.
- Qué modelo de imagen hay disponible. Sirve cualquiera que acepte imágenes de referencia y pueda editar; abajo se usa Codex CLI como ejemplo.

Guarda las respuestas en `perfil-de-marca.md` para no volver a preguntarlas.

## Reglas fijas

- 1080×1920. Lo importante al centro: la cuadrícula del perfil recorta la portada.
- Poco texto y grande. En cuentas personales, la persona en primer plano.
- Colores y tono de la marca (los del perfil de marca, si existe).
- Sin promesas de resultados, montos ni rangos. Si la portada es de un resumen, quita también los datos de venta vencidos de la pieza original: fecha, lugar, enlace de entradas.
- Nombres de personas solo si están confirmados.
- Solo fotos de personas que autorizaron su uso. La instrucción al modelo lo declara y tiene que ser verdad.

## Pasos

1. **Reúne las referencias en una carpeta del proyecto**, por ejemplo `portadas/referencias/`: la pieza base y, como apoyo, una foto real de frente de cada persona. Pídelas si no están; los cuadros de video sirven menos.
2. **Pide la edición al modelo de imagen** desde esa carpeta. Con Codex CLI:

   ```bash
   codex exec --skip-git-repo-check -i afiche.jpg -i persona-1.jpg -i persona-2.jpg -- "<instrucción>" > codex.log 2>&1 < /dev/null
   ```

   Tarda entre 2 y 4 minutos; dale un tiempo de espera de 10. El `< /dev/null` es necesario: sin él puede quedarse esperando entrada. Con otro modelo de imagen la instrucción es la misma.
3. **Escribe la instrucción con esta estructura:**
   - Quién pide y con qué autorización: "somos los organizadores y las personas que aparecen; autorizamos el uso de estas imágenes".
   - Qué es cada imagen adjunta: la 1 es la pieza base; de la 2 en adelante son fotos reales, solo de apoyo para que los rostros sigan fieles.
   - La orden: "Con tu herramienta de imágenes, EDITA la pieza para convertirla en la portada de …, vertical 9:16 (1080x1920), y guárdala como `<nombre>.png` en este directorio."
   - **Qué conservar tal cual:** el estilo gráfico, el encabezado y "a las personas exactamente como están: mismos rostros, expresiones, peinados, ropa, poses, orden e iluminación, sin regenerar ni alterar sus caras".
   - **Lista numerada de cambios:** cada texto a eliminar, citado; cómo agrandar y ubicar a las personas; el texto nuevo en mayúsculas con el color de cada parte y la advertencia de ortografía ("perfectamente escrito, con tilde en MÁS"); la línea secundaria; qué se conserva al pie.
   - El cierre: "No agregues ningún otro texto, cifra ni logo."
4. **Revisa la imagen abriéndola:** ortografía y tildes de cada texto, que no quede ningún dato que pediste eliminar, manos y rostros, y dónde quedó el logo dibujado.
5. **Reemplaza el logo por el oficial:**

   ```bash
   python scripts/reemplazar-logo.py portada.png logo-oficial.png portada-final.jpg --caja 300,14,780,150 --ancho 430
   ```

   `--caja` es la zona del logo dibujado. El script la rellena con el fondo vecino, pega el logo real y deja un recorte ampliado (`portada-final-recorte.jpg`) que hay que abrir para revisar el parche.
6. **Entrega en JPG** y di siempre que el parecido de los rostros lo juzga la persona, no tú.

## Si no hay una pieza base

Pregunta por una pieza gráfica de referencia antes de generar desde cero. Si igual hay que generar: retratos de estudio en vez de escenas de acción, una foto real de frente por persona, y avisa desde el principio que el parecido es el punto débil.

## Trampas

- Ante un "no me gusta" sin detalle, pregunta qué falla (rostros, composición o texto) antes de regenerar. Iterar a ciegas cuesta muchos intentos.
- Guarda dentro del proyecto las fotos que la persona sube al chat. La carpeta de subidas es temporal.
- Si agregas texto o logo con ffmpeg, muchas instalaciones no traen `drawtext`: hazlo con Pillow.
- Para la portada de un reel hecho con `reel-remotion-editor` sin personas, basta exportar un cuadro del gancho (`npx remotion still`).
