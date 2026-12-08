# Perfil de marca: entrevista y plantilla

El perfil de marca es el único lugar donde vive la marca. La plantilla, las escenas y las otras skills (`recap-evento`, `portada-vertical`) lo leen; nada de esto se escribe dentro del código.

Se escribe una vez, en `perfil-de-marca.md` en la raíz del proyecto, y se actualiza cuando la persona corrige algo. Ese archivo está en `.gitignore` del repositorio de skills: es de la persona, no se publica.

## Cómo hacer la entrevista

1. **Antes de preguntar, mira lo que ya hay:** logos o fotos en `public/`, guiones, videos anteriores, el sitio web. No preguntes lo que puedas leer.
2. **Una sola tanda.** Todas las preguntas juntas, cada una con un valor propuesto, para que la persona pueda contestar "sí a todo" y corregir solo lo distinto.
3. **Lo que no se sepa queda como `pendiente`,** nunca inventado. Un video no se entrega con datos de marca pendientes en pantalla.
4. **Escribe el perfil con la plantilla de abajo** y muéstralo antes de usarlo.

## Preguntas

**Identidad**
- Nombre como debe aparecer en pantalla (mayúsculas, tildes, abreviaturas).
- Logo oficial: archivo PNG transparente. Nunca se redibuja ni se reemplaza por texto.
- Foto de la persona para el cierre, si la marca es personal.
- Sitio o usuario exacto, letra por letra. Un dominio mal escrito obliga a rehacer el video.

**Audiencia y oferta**
- A quién le habla (una frase).
- Qué ofrece y qué problema resuelve.

**Llamada a la acción**
- Qué tiene que hacer quien mira (escribir una palabra por mensaje, entrar al sitio, inscribirse…).
- Línea ética o de tono para el cierre, si la quiere.

**Estilo**
- Colores en hex de 6 dígitos: fondo, texto, primario, secundario, terciario. Si no tiene, los de la plantilla: `#030712`, `#ffffff`, `#ffd15d`, `#39b8ff`, `#9ee493`.
- Fuente (de preferencia una de Google Fonts, para que renderice igual en cualquier equipo).
- Idioma, variante y tratamiento (tú, vos, usted).
- Un video de referencia que le guste, propio o ajeno.

**Voz y música**
- Prioridad de voz (ver `audio.md`): voz grabada, grabación nueva, clon con consentimiento o voz sintética.
- De dónde sale la música y con qué licencia.

**Límites**
- Qué no se puede prometer ni mostrar. En rubros regulados (salud, finanzas, ingresos, venta directa) anótalo con detalle.
- Avisos obligatorios.
- Testimonios, cifras y personas que tienen permiso para aparecer.

## Plantilla

```markdown
# Perfil de marca: [NOMBRE]

## Identidad
- Nombre en pantalla: [NOMBRE]
- Logo: [ruta, p. ej. public/marca/logo.png]
- Foto de cierre: [ruta o "no usa"]
- Sitio o usuario: [exacto, confirmado letra por letra]

## Audiencia y oferta
- Audiencia: [una frase]
- Oferta: [una frase]

## Llamada a la acción
- Acción: [p. ej. "DM: GUIA"]
- Línea de cierre: [p. ej. "Sin promesas fáciles."]

## Estilo
- Colores: fondo #000000 · texto #ffffff · primario #000000 · secundario #000000 · terciario #000000
- Fuente: [familia]
- Idioma y tratamiento: [p. ej. español neutro, tú]
- Video de referencia aprobado: [ruta o "pendiente"]

## Voz y música
- Prioridad de voz: [1. … 2. …]
- Motores probados y descartados: [motor: motivo]
- Música: [fuente y licencia]

## Límites
- No prometer: [lista]
- Avisos obligatorios: [lista o "ninguno"]
- Personas, testimonios y cifras con permiso: [lista]

## Decisiones
- [fecha] [lo que la persona corrigió dos veces, con el motivo]
```

Nada de claves, contraseñas ni datos personales de clientes en el perfil. Las claves van en variables de entorno.
