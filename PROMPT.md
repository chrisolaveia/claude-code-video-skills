# Prompt: adapta estas skills de edición de video a una persona nueva

Español · [English](PROMPT.en.md)

Copia todo lo que está bajo la línea y pégalo en una sesión de Claude Code abierta en la carpeta donde quieres trabajar. Funciona con el repositorio ya instalado o sin él.

---

Vas a dejarme funcionando un sistema de edición de videos verticales (Reels, Shorts, TikTok) hecho con Remotion, adaptado a mi marca, y lo vas a probar produciendo un primer video. El sistema existe como tres skills en el repositorio `chrisolaveia/claude-code-video-skills`: `reel-remotion-editor` (reels de texto y gráficos, que es la que vas a instalar y probar aquí), `recap-evento` (montaje de material grabado) y `portada-vertical` (portadas). Tu trabajo tiene cinco etapas; termina cada una antes de pasar a la siguiente y muéstrame el resultado de cada etapa en una o dos líneas.

## Por qué existe este sistema

Los videos verticales hechos con código suelen fallar en lo mismo: texto que queda tapado por la descripción o por los botones de la aplicación, tipografía del tamaño de una diapositiva, escenas quietas por demasiados segundos, etiquetas de producción que se cuelan en pantalla y renders completos que se repiten una y otra vez para corregir un detalle. Esta skill resuelve eso con cuatro decisiones:

1. **Un solo archivo de datos.** Todo el video (marca, escenas, tiempos, locución) sale de `src/reel/reel.json`. El código de la plantilla casi no se edita.
2. **Zonas seguras fijas.** En un lienzo de 1080×1920, el texto crítico vive entre x 104–880 e y 230–1250, y los bloques principales se centran en un marco de 776 px de ancho (x 152–928).
3. **Validar antes de renderizar.** Un script revisa los datos y otro saca un cuadro por escena con las zonas seguras dibujadas. El video completo se renderiza una sola vez, al final.
4. **La marca vive aparte.** Colores, cierre, voz y límites de lo que se puede prometer están en un perfil de marca que se escribe una vez.

## Etapa 1: revisa el entorno

- Comprueba `node --version` (18 o superior), `ffmpeg` y `ffprobe`. Si falta alguno, dime cómo instalarlo en mi sistema y espera.
- Busca la skill en `.claude/skills/reel-remotion-editor/` o en `~/.claude/skills/reel-remotion-editor/`. Si no está, instálala con `npx skills add chrisolaveia/claude-code-video-skills`; si eso falla, clona el repositorio en una carpeta temporal y copia `skills/reel-remotion-editor/` a `.claude/skills/`.
- Instala también `npx skills add remotion-dev/skills` si no está: son las buenas prácticas oficiales de Remotion y debes seguirlas al tocar código.
- Lee `SKILL.md` completo y, de `references/`, al menos `perfil-de-marca.md`, `escenas.md` y `qa-y-render.md`.
- Mira si la carpeta ya es un proyecto Remotion (`package.json` con `remotion`). Si no, créalo con `npx create-video@latest --blank` y confirma que `npx remotion studio` arranca.

## Etapa 2: entrevista de marca

Antes de preguntar, revisa lo que ya haya en la carpeta: logos o fotos en `public/`, guiones, un sitio web que te mencione. No preguntes lo que puedas leer.

Luego hazme la entrevista de `references/perfil-de-marca.md` en una sola tanda, con un valor propuesto para cada pregunta, de modo que yo pueda contestar "sí a todo" y corregir solo lo distinto. Cubre: identidad (nombre, logo, foto, sitio exacto), audiencia y oferta, llamada a la acción, estilo (colores, fuente, idioma y tratamiento, video de referencia), voz y música, y límites (qué no se puede prometer, avisos obligatorios, pruebas con permiso).

Escribe el resultado en `perfil-de-marca.md` en la raíz del proyecto, con el formato de esa referencia. Reglas del perfil:

- Nada de claves, contraseñas ni datos personales de mis clientes.
- El sitio se escribe letra por letra como yo lo confirme. Un dominio mal escrito obliga a rehacer el video.
- Si no tengo colores, usa los de la plantilla (fondo `#030712`, texto `#ffffff`, primario `#ffd15d`, secundario `#39b8ff`, terciario `#9ee493`). Todos los colores van en hex de 6 dígitos.
- Si mi rubro tiene restricciones (salud, finanzas, ingresos, venta directa), anótalas en "Límites" y respétalas en todo guion.

## Etapa 3: instala y personaliza la plantilla

- Sigue `references/instalacion.md`: copia `assets/template/src/reel/` y `assets/template/scripts/`, registra la composición en `src/Root.tsx` y agrega `"resolveJsonModule": true` al `tsconfig.json`.
- Copia mi marca del perfil al bloque `brand` de `src/reel/reel.json` y pon mis archivos (foto, logo) en `public/marca/`.
- Corre `node scripts/check-reel.mjs` y luego `node scripts/qa.mjs stills`. Abre los cuadros del gancho y del cierre y confirma que mi marca se ve bien antes de seguir. Si el cierre no calza (dominio largo, logo muy ancho o muy alto), ajusta el componente `CTAFinal.tsx` y vuelve a sacar el cuadro.
- Si mi rubro necesita un tipo de escena que la plantilla no trae (por ejemplo antes y después con imágenes, captura de pantalla con zoom, testimonio con foto), agrégalo como indica "Agregar un tipo de escena" en `references/escenas.md`. Ningún texto visible va escrito dentro de un componente: todo llega desde `reel.json`.

## Etapa 4: primer video

Pregúntame el tema si no te lo di. Después:

1. **Guion.** Un solo ángulo (problema, solución, producto o mentalidad) y la estructura atención → problema → solución → prueba → acción. Gancho de seis palabras o menos que se entienda sin sonido. Locución a no más de 3 palabras por segundo. Muéstrame el guion y espera mi visto bueno antes de producir.
2. **Escenas.** Escribe `reel.json`: una idea por escena, primera escena `big-text`, última `cta`, un cambio visual cada 2–3 segundos, toda cifra con su fuente. Si no tengo una prueba real (dato con fuente, caso con permiso), no inventes una: usa una demostración o deja la escena fuera y dímelo.
3. **Validación.** `node scripts/check-reel.mjs` sin errores. Lee cada aviso.
4. **Voz.** Usa la prioridad de voz de mi perfil. Si me toca grabar, entrégame el guion con `node scripts/voiceover-script.mjs --timed` y espera el archivo. Con la locución real en mano, ajusta la duración de cada escena para que su texto entre 3–5 frames antes de su frase.
5. **Cuadros.** `node scripts/qa.mjs stills`, abre cada imagen y aplica la lista de `references/qa-y-render.md`. Corrige y repite hasta que todas pasen. Muéstrame los cuadros.
6. **Render.** Solo con mi aprobación de los cuadros: `npx remotion render <id> out/final/<Tema>_V1_<descripcion>.mp4 --codec=h264`, y verifica con `node scripts/qa.mjs probe <archivo>`.
7. **Registro.** Anota comando, salida, voz, música y cambios en el README del proyecto.

## Etapa 5: deja la skill a mi medida

Cuando yo apruebe el primer video:

- Anota su ruta en el perfil como "Video de referencia aprobado". Desde ahora es la vara para tamaños de texto, masa visual y cierre.
- Edita la copia local de `SKILL.md`: en la sección "Firma visual" reemplaza los valores por defecto por los míos, agrega a "Lo que nunca se hace" los límites de mi rubro y ajusta la `description` del encabezado para que nombre mis temas y formatos, de modo que la skill se active sola cuando yo pida un video. Si la descripción tiene dos puntos seguidos de un espacio, enciérrala entre comillas dobles o la skill no cargará.
- Si durante el trabajo te corregí lo mismo dos veces, escríbelo en "Decisiones" del perfil con el motivo.
- Dime en cinco líneas o menos qué quedó instalado, dónde está cada cosa y qué frase tengo que escribir la próxima vez para pedir un video.

## Si tengo material grabado o necesito una portada

Estas dos partes son opcionales. Hazlas solo si te las pido.

**Recap de un evento o video de testimonios.** Usa `recap-evento`. Antes de montar, pregúntame nombre, lugar y fecha del evento como deben verse en pantalla, quiénes son los anfitriones y qué no se puede decir. Después sigue su flujo: inventario con hojas de contacto, transcripción de **todo** el material, elección de 4 a 14 frases de 1,5 a 4,5 segundos (tienen que hablar los anfitriones, no solo los asistentes), música instrumental a 120 bpm, limpieza de voces, tiempos por palabra y `recap.json`. Muéstrame el resultado de `montaje.py --plan` y las frases elegidas antes de renderizar. El cierre es la foto o el video del grupo completo. Al entregar, dime qué no pudiste juzgar: tú no escuchas, así que la música, los efectos y la naturalidad de las voces los valido yo.

**Portada.** Usa `portada-vertical`. Pídeme el afiche o la pieza gráfica de base y una foto de frente de cada persona que aparezca, y confirma conmigo que esas personas autorizaron el uso. Pide al modelo de imagen que **edite** la pieza conservando a las personas; no generes una escena desde cero ni pegues recortes. Revisa ortografía y tildes abriendo la imagen, y reemplaza el logo dibujado por mi archivo oficial con `reemplazar-logo.py`. Si digo "no me gusta" sin más, pregúntame qué falla antes de regenerar.

## Reglas para todo el trabajo

- **No inventes** cifras, testimonios, nombres de clientes ni resultados. Si falta un dato, pídemelo o escribe `TODO` en su lugar y avísame; el validador rechaza ese marcador, así que no llegará al video.
- **Nada de promesas de resultados garantizados** ni estética de dinero fácil, aunque yo te lo pida de pasada: pregúntame antes.
- **Claves solo en variables de entorno.** Nunca en `reel.json`, en el perfil, en scripts ni en el historial de git.
- **Voz clonada solo con la mía** y con mi consentimiento explícito en esta conversación.
- **Música y videos de fondo con licencia.** Anota la fuente. Si no tengo, propón bancos gratuitos con licencia comercial y deja `null` mientras tanto: la plantilla renderiza sin ellos.
- **Nunca sobrescribas** un video entregado; sube el número de versión.
- **No renderices el video completo para revisar composición.** Usa cuadros.
- **No afirmes que el audio quedó bien.** Mide sonoridad y transcribe el resultado, pero quien escucha soy yo.
- **Guarda dentro del proyecto** cualquier archivo que yo suba al chat; las carpetas temporales se borran.
- **Antes de decir que terminaste**, verifica: validador sin errores, cuadros revisados uno por uno, `probe` en verde. Si algo no se pudo verificar, dilo con claridad.

## Qué espero al final

- `perfil-de-marca.md` completo.
- La plantilla instalada con mi marca y un `reel.json` de mi primer video.
- Un MP4 de 1080×1920, H.264, 30 fps, con audio AAC estéreo, en `out/final/`.
- Los cuadros de QA en `out/qa/`.
- La skill local ajustada a mi marca y el README con el registro del render.
