# Audio

## Prioridad de voz

El orden lo fija el perfil de marca. El recomendado:

1. **Voz real ya grabada** de la persona (talleres, clases, videos anteriores), recortada en frases limpias.
2. **Grabación nueva** de la persona cuando la frase exacta importa.
3. **Clon de voz** de la persona, con su consentimiento explícito y solo de su propia voz.
4. **Voz sintética genérica**, solo para maquetas.

Nunca clones la voz de un tercero. Anota en el perfil qué motores se probaron y se descartaron, con el motivo, para no repetir la prueba.

## Locución con un servicio de texto a voz

Las claves van en variables de entorno, nunca en archivos del proyecto:

```bash
export TTS_API_KEY="..."
export TTS_VOICE_ID="..."
node scripts/voiceover-script.mjs > out/guion-locucion.txt
```

`voiceover-script.mjs` junta el campo `voiceover` de todas las escenas, un párrafo por escena. Pasa ese texto al servicio que use la persona y guarda el resultado en `public/` con nombre versionado (`voz-v2.mp3`); luego apunta `brand.assets.voiceover` a ese archivo.

Indicaciones de tono para el motor o para quien grabe: variante del idioma que diga el perfil, cálido, sobrio, con autoridad, sin tono de locutor de anuncio ni de reclutamiento.

## Limpieza y ritmo

```bash
# Acelerar 8 % sin cambiar el tono
ffmpeg -i voz.wav -filter:a "atempo=1.08" voz-rapida.wav

# Quitar silencios de más de 0,4 s
ffmpeg -i voz.wav -af "silenceremove=stop_periods=-1:stop_duration=0.4:stop_threshold=-40dB" voz-limpia.wav

# Normalizar a sonoridad de redes
ffmpeg -i voz.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11" voz-normalizada.wav
```

Después de cualquier cambio de duración en la voz hay que reajustar las duraciones de las escenas (ver `escenas.md`).

## Música

- Sostiene el ánimo sin competir con la voz. Para tono documental: ambiente moderno, sutil, levemente inspirador. Para piezas de ritmo rápido: 100–130 BPM.
- Volumen: `musicVolume` 0,2 con la voz en 1. Si la música tiene mucha energía en frecuencias medias, baja a 0,12–0,15.
- Solo música con licencia de uso comercial. Anota la fuente y la licencia en el README del proyecto.
- Nada que suene a lujo, cripto o euforia de ventas.

## Efectos

- Impacto suave en el frame 0, a volumen 0,18.
- Barrido suave en cada cambio de escena, a volumen 0,05. Se dispara solo si `sfxWhoosh` tiene ruta.
- Los efectos se sienten más de lo que se oyen. Si se notan, están fuertes.

## Si la música se genera

Pide: instrumental, sin voces ni coros, el estilo, el tempo exacto (120 bpm calza con cortes cada medio segundo), golpe desde el primer segundo, crecimiento y cierre limpio, y una duración algo mayor que la del video. Después comprueba el tempo y pásale un transcriptor para confirmar que no trae voces.

## Lo que un modelo no puede juzgar

Un modelo de lenguaje no escucha. Puede medir sonoridad, duración y tempo, y puede transcribir el audio final para confirmar que cada frase se entiende, pero si la música gusta, si los efectos molestan o si la voz suena natural lo decide la persona. Dilo en cada entrega en vez de afirmar que el audio quedó bien.

## Mezcla final

El MP4 debe salir con AAC estéreo y una duración de audio a menos de medio segundo de la del video. Escucha el resultado en un teléfono, con parlante y con audífonos: la voz se entiende completa en ambos.
