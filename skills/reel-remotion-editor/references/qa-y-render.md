# QA y render

## 1. Validar los datos

```bash
node scripts/check-reel.mjs
```

Detiene el trabajo si hay: etiquetas internas en texto visible, colores mal escritos, archivos que no existen, cifras sin fuente, tipos sin sus campos o un video que no termina en cierre. Avisa de: locución sobre 3 palabras por segundo, títulos largos, palabras de énfasis que no calzan, escenas de más de 12 s y marca con valores de ejemplo.

## 2. Cuadros de QA

```bash
node scripts/qa.mjs stills
```

Genera `out/qa/NN-id.png`, un cuadro por escena tomado al 70 % de su duración (con las animaciones ya asentadas) y con las guías dibujadas: rojo para la zona segura social, celeste para el marco centrado. Se renderizan en serie a propósito; en paralelo chocan en la caché de Remotion.

Abre **cada** imagen y revisa:

- [ ] Todo el texto está dentro de las guías. Nada bajo la línea inferior.
- [ ] La masa visual está centrada, no cargada a un lado.
- [ ] Ningún texto se corta, se solapa ni se sale de su tarjeta.
- [ ] El titular se lee de un vistazo, sin viudas de una sílaba.
- [ ] Las palabras de énfasis están en color.
- [ ] No hay identificadores, etiquetas ni texto de ejemplo.
- [ ] El contraste se sostiene sobre el video de fondo.
- [ ] El cierre muestra foto, logo, sitio bien escrito, acción y línea ética.

Si algo falla, corrige `reel.json` (o el componente) y vuelve a generar solo ese cuadro:

```bash
npx remotion still MiReel out/qa/revision.png --frame=255 --props='{"showGuides":true}' --overwrite
```

Para revisar una entrada en movimiento, toma además un cuadro 8 frames después del inicio de la escena.

## 3. Render final

```bash
npx remotion render MiReel out/final/MiReel_V1_descripcion.mp4 --codec=h264
```

Nombre: `Tema_V<número>_<qué cambió>.mp4`. Nunca se sobrescribe una versión entregada; cada corrección sube el número.

## 4. Verificar el archivo

```bash
node scripts/qa.mjs probe out/final/MiReel_V1_descripcion.mp4
```

Confirma 1080×1920, H.264, 30 fps, AAC estéreo, duración de video igual a la suma de escenas y audio a menos de 0,5 s del video. Luego mira el video completo una vez, con sonido, en un teléfono.

## 5. Registro

Agrega al README del proyecto:

```markdown
## MiReel V1 — AAAA-MM-DD
- Render: `npx remotion render MiReel out/final/MiReel_V1_descripcion.mp4 --codec=h264`
- Salida: out/final/MiReel_V1_descripcion.mp4 (72,0 s)
- Voz: voz-v2.mp3 · Música: pista y licencia
- Cambios: qué se corrigió respecto de la versión anterior
- QA: out/qa/
```

## Al entregar

Si el MP4 pesa más de 30 MB y hay que enviarlo por mensajería, entrega además una copia liviana: `ffmpeg -i final.mp4 -c:v libx264 -crf 23 -maxrate 3400k -bufsize 6800k -c:a aac -b:a 128k final-ligero.mp4`.

Di qué se hizo, la ruta del MP4, la duración, qué pasó la verificación y qué queda a criterio de la persona (por ejemplo, una prueba social que falta reemplazar). Si algo no se pudo verificar, dilo.
