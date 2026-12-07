---
name: reel-remotion-editor
description: "Crea, edita, renderiza y revisa videos verticales (Reels, Shorts, TikTok) en Remotion con un sistema de edición fijo: zona segura centrada, tipografía grande, fondo oscuro con motion graphics sobrios, cierre con llamada a la acción, mezcla de voz y música, QA por cuadros y exportes versionados. Usar cuando se pida un reel, short, TikTok o video vertical hecho con código, cuando haya que corregir uno existente (textos tapados por la interfaz, ritmo lento, audio desbalanceado) o cuando se quiera adaptar este sistema a una marca nueva."
---

# Editor de reels en Remotion

Esta skill produce videos verticales de 1080×1920 a 30 fps a partir de un solo archivo de datos (`reel.json`). El código de la plantilla casi no se toca: se edita el archivo de datos, se valida, se revisan cuadros sueltos y recién entonces se renderiza el video.

Para montar material grabado (eventos, testimonios) usa `recap-evento`, y para portadas con personas, `portada-vertical`.

Trabaja con dos compañeras, si están instaladas: `remotion-best-practices` (de `remotion-dev/skills`) al tocar código Remotion, y la skill de guion o de marca que tenga la persona. Esta skill decide cómo se ve y cómo se produce el video; el guion decide qué se dice.

## Antes de empezar

1. Busca el perfil de marca en `perfil-de-marca.md` (junto a esta skill o en la raíz del proyecto). Si no existe, haz la entrevista de `references/perfil-de-marca.md` y escríbelo. Sin perfil no hay video: los colores, el cierre y los límites de lo que se puede prometer salen de ahí.
2. Busca la plantilla en el proyecto (`src/reel/reel.json`). Si no está, instálala desde `assets/template/` siguiendo `references/instalacion.md`.

## Flujo de trabajo

1. **Guion.** Define un solo ángulo y la estructura atención → problema → solución → prueba → acción. Reglas y límites de palabras en `references/guion-y-ritmo.md`.
2. **Escenas.** Escribe `src/reel/reel.json`: una escena por idea, con tipo visual, título, palabras de énfasis, duración en frames y texto de locución. Esquema y tipos en `references/escenas.md`.
3. **Validación.** Corre `node scripts/check-reel.mjs`. Corrige todos los errores y lee cada aviso antes de seguir.
4. **Audio.** Consigue la locución según la prioridad de voz del perfil y ajusta la duración de cada escena a la locución real, no al revés. Detalle en `references/audio.md`.
5. **Cuadros de QA.** Corre `node scripts/qa.mjs stills` y abre cada imagen. Corrige y repite hasta que todas pasen la lista de `references/qa-y-render.md`.
6. **Render.** Exporta el MP4 con nombre versionado y verifícalo con `node scripts/qa.mjs probe <archivo>`.
7. **Registro.** Anota en el README del proyecto el comando de render, la ruta de salida y lo que cambió respecto de la versión anterior.

No renderices el video completo para "ver cómo queda". Un cuadro tarda segundos y el video minutos: todo problema de composición se detecta en los cuadros.

## Lo que nunca se hace

- Mostrar en pantalla identificadores de escena, etiquetas de producción (`hook`, `cta`, `b-roll`), instrucciones o texto pendiente.
- Poner títulos, subtítulos, cierre, logos, avisos o fuentes en la franja inferior de la interfaz ni en el riel derecho de botones.
- Dejar una escena sin cambio visual por más de 3 segundos.
- Inventar cifras, testimonios o resultados. Toda cifra lleva su fuente en pantalla; si no hay fuente, no hay cifra.
- Prometer o insinuar resultados garantizados, ni usar estética de dinero fácil (billetes, autos, lujo).
- Guardar claves de API en archivos del proyecto. Van en variables de entorno.
- Sobrescribir un video ya entregado. Cada entrega tiene su versión.

## Firma visual

Valores por defecto. El perfil de marca puede cambiar colores, fuente y cierre; la composición y las escalas se mantienen.

- **Lienzo:** 1080×1920, 30 fps, H.264 + AAC estéreo.
- **Tono:** sobrio, cinematográfico, documental. Fondo oscuro con video o movimiento abstracto, degradado encima, grilla técnica tenue y un barrido de luz.
- **Tipografía:** sans de peso alto, titulares en mayúsculas, blanco con una o dos palabras en color de acento.
- **Composición:** masa visual centrada en un marco de 776 px de ancho, aire arriba y abajo, nada crítico bajo y = 1250.
- **Movimiento:** entradas con resorte corto (12–18 frames), sin rebotes largos; cada 2–3 segundos entra algo nuevo.
- **Cierre:** foto, logo, sitio, llamada a la acción en una píldora con degradado y una línea ética.

Medidas exactas, escalas de texto y componentes en `references/sistema-visual.md`.

## Referencias

| Archivo | Cuándo leerlo |
|---|---|
| `references/perfil-de-marca.md` | Primera vez con una persona o marca nueva |
| `references/instalacion.md` | El proyecto no tiene la plantilla |
| `references/guion-y-ritmo.md` | Al escribir o revisar el guion |
| `references/escenas.md` | Al escribir `reel.json` o agregar un tipo de escena |
| `references/sistema-visual.md` | Al tocar componentes, tamaños o posiciones |
| `references/audio.md` | Al generar locución, elegir música o mezclar |
| `references/qa-y-render.md` | Antes de cada render y de cada entrega |
| `references/portadas.md` | Cuando pidan la portada del reel |
