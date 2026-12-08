# Perfil de marca

El perfil es un archivo `perfil-de-marca.md` en la raíz del proyecto (o junto a la skill). Se escribe una vez, con una entrevista, y de ahí salen el bloque `brand` de `reel.json`, el cierre, la voz y los límites de lo que se puede decir. Sin perfil no hay video.

El perfil de cada persona no se sube a este repositorio: `.gitignore` excluye `/perfil-de-marca.md` de la raíz. Este archivo de `references/` es solo la plantilla.

## Antes de preguntar

Revisa lo que ya hay: logos y fotos en `public/`, guiones, videos anteriores, el sitio web que la persona mencione. No preguntes lo que puedas leer. Con eso, propone un valor para cada pregunta.

## La entrevista

Una sola tanda, con un valor propuesto en cada línea, para que la persona pueda contestar "sí a todo" y corregir solo lo distinto. Si habla otro idioma, traduce las preguntas (hay una versión en inglés al final) pero deja los títulos del perfil en español: la skill y el prompt los buscan por ese nombre.

**Identidad**
1. ¿Nombre de la marca o de la persona, tal como va en pantalla?
2. ¿Logo oficial? Archivo PNG con fondo transparente. ¿Va en el cierre?
3. ¿Foto de la persona para el cierre? De frente, con buena luz y autorizada.
4. ¿Sitio o usuario exacto que va en pantalla? Letra por letra.

**Audiencia y oferta**
5. ¿A quién le habla el video? Oficio, etapa, problema principal.
6. ¿Qué ofrece la marca y qué se gana con eso, dicho sin promesas?

**Llamada a la acción**
7. ¿Qué tiene que hacer quien vea el video? Por ejemplo "DM: GUIA", "Link en el perfil", "Agenda en tumarca.com".
8. ¿Línea de cierre o lema, si hay? Una frase corta.

**Estilo**
9. ¿Colores de marca en hex de 6 dígitos? Fondo, texto, primario, secundario y terciario. Si no hay, se usan los de la plantilla.
10. ¿Fuente? Si no hay, Inter.
11. ¿Idioma, variante y tratamiento? Por ejemplo español de Chile con tú, inglés de Estados Unidos.
12. ¿Un video de referencia que le guste, propio o ajeno?

**Voz y música**
13. ¿Qué voz se usa? Orden recomendado en `audio.md`: voz real ya grabada, grabación nueva, clon de su propia voz con consentimiento, voz sintética solo para maquetas.
14. ¿Música? Fuente y licencia, o "sin música por ahora".

**Límites**
15. ¿Qué no se puede prometer ni insinuar? Ingresos, salud, plazos, resultados.
16. ¿Avisos obligatorios del rubro?
17. ¿Qué pruebas existen con permiso? Cifras con fuente, casos o testimonios autorizados.

## Formato del archivo

```markdown
# Perfil de marca: [nombre]

## Identidad
- Nombre en pantalla: …
- Logo: public/marca/logo.png (en el cierre: sí/no)
- Foto: public/marca/foto.jpg
- Sitio: … (confirmado letra por letra)

## Audiencia y oferta
- Audiencia: …
- Oferta: …

## Llamada a la acción
- CTA: …
- Lema: …

## Estilo
- Colores: fondo #030712 · texto #ffffff · primario #ffd15d · secundario #39b8ff · terciario #9ee493
- Fuente: …
- Idioma y tratamiento: …
- Referencia: …

## Voz y música
- Prioridad de voz: …
- Motores probados y descartados: … (motivo)
- Música: … (fuente y licencia)

## Límites
- No se promete: …
- Avisos obligatorios: …
- Pruebas con permiso: …

## Video de referencia aprobado
- (se completa cuando la persona aprueba el primer video)

## Decisiones
- (correcciones que la persona hizo dos veces, con el motivo)
```

## Del perfil a `reel.json`

| Perfil | `reel.json` |
|---|---|
| Nombre en pantalla | `brand.name` |
| Sitio | `brand.site` |
| CTA | `brand.ctaLine` |
| Lema | `brand.tagline` |
| Fuente | `brand.font` |
| Colores | `brand.colors` (`ink` es el texto sobre la píldora de color; si no hay, usa uno casi negro) |
| Logo y foto | `brand.assets.logo` y `brand.assets.photo`, rutas relativas a `public/` |

## Reglas

- Nada de claves, contraseñas ni datos personales de clientes.
- El sitio se copia exactamente como la persona lo confirmó. Un dominio mal escrito obliga a rehacer el video.
- Todos los colores en hex de 6 dígitos (`#rrggbb`); el validador rechaza otros formatos.
- Si el rubro tiene restricciones (salud, finanzas, ingresos, venta directa), van en "Límites" y se respetan en todo guion.

## Versión en inglés de las preguntas

Para hacer la entrevista en inglés. Las respuestas pueden quedar en inglés; los títulos del perfil, en español.

**Identity**
1. Name of the brand or person, exactly as it should appear on screen?
2. Official logo? PNG file with a transparent background. Should it appear on the closing card?
3. Photo of the person for the closing card? Front-facing, well lit and authorized.
4. Exact website or handle to show on screen? Letter by letter.

**Audience and offer**
5. Who is the video talking to? Trade, stage, main problem.
6. What does the brand offer and what does the viewer gain, said without promises?

**Call to action**
7. What should the viewer do? For example "DM: GUIDE", "Link in bio", "Book at yourbrand.com".
8. Closing line or tagline, if any? One short sentence.

**Style**
9. Brand colors in 6-digit hex? Background, text, primary, secondary and tertiary. If none, the template's are used.
10. Font? If none, Inter.
11. Language, variant and form of address? For example US English, Chilean Spanish with "tú".
12. A reference video you like, yours or someone else's?

**Voice and music**
13. Which voice? Recommended order in `audio.md`: existing recordings of your voice, a new recording, a clone of your own voice with consent, a synthetic voice for drafts only.
14. Music? Source and license, or "no music for now".

**Limits**
15. What must never be promised or implied? Income, health, timelines, results.
16. Mandatory disclaimers for your industry?
17. What proof do you have permission to use? Sourced figures, cases or authorized testimonials.
