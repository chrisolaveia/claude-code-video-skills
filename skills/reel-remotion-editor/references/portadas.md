# Portadas

Se usa cuando piden la imagen de portada del reel o el texto para generarla con un modelo de imágenes.

Si la portada lleva personas reales y existe un afiche o pieza gráfica de base, usa la skill `portada-vertical`: editar una pieza existente conserva los rostros, y generar una escena desde cero casi nunca los acierta. El logo siempre se monta después desde el archivo oficial.

## Requisitos

- Vertical, 1080×1920. Lo importante va en el centro: la cuadrícula del perfil recorta la portada a 4:5 o 1:1.
- Titular de 3 a 6 palabras, el mismo gancho del video o una versión más corta.
- Una señal humana fuerte: retrato de la persona cuando haya foto autorizada.
- Mismos colores y tono que el video.
- Sin subtítulos chicos, texto denso, capturas de pantalla ni interfaz falsa de ninguna plataforma.
- Sin símbolos de dinero ni señales de lujo.

## Plantilla de instrucción

Rellena lo que está entre corchetes con el perfil de marca:

```text
Crea una portada vertical de 1080x1920 para un video corto de redes sociales.

Tema del video:
[tema]

Texto grande en la portada:
"[gancho de 3 a 6 palabras]"

Dirección visual:
Fondo oscuro, cinematográfico y moderno, con atmósfera de [mundo del tema].
Acentos sutiles en [color primario] y [color secundario], iluminación elegante,
alto contraste y profundidad. Integra el retrato adjunto como protagonista:
profesional, confiable y cercano, sin tapar el texto. El rostro se ve natural,
nítido y bien iluminado.

Composición:
Texto grande, blanco, centrado y muy legible. Aire arriba y abajo para que no
lo tape la interfaz de la aplicación. Nada de texto en el tercio inferior.
Jerarquía clara: rostro, titular y señales sutiles del tema.

Estilo:
Documental sobrio y profesional. Sin estética de gurú, sin dinero, autos ni
lujo, sin logos inventados, sin texto pequeño adicional, sin marcas de agua.
```

## Portada desde Remotion

Si se prefiere una portada exacta y repetible, se exporta un cuadro del gancho sin guías:

```bash
npx remotion still MiReel out/portada.png --frame=60 --overwrite
```
