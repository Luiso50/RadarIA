# Radar IA

Landing page de una newsletter semanal sobre herramientas de inteligencia artificial.

Sitio publicado: <https://luiso50.github.io/RadarIA/>.

## Desarrollo local

Es un sitio estático, sin paso de compilación ni dependencias de Node.js. Desde esta carpeta ejecuta:

```powershell
python -m http.server 8000
```

Después abre <http://localhost:8000/>. El formulario de suscripción se carga desde Beehiiv y requiere conexión a internet.

## Publicación

GitHub Pages está configurado para publicar con GitHub Actions. Cada push a `main` ejecuta `.github/workflows/deploy-pages.yml`; también se puede iniciar manualmente desde **Actions > Deploy GitHub Pages > Run workflow**.

## Pendiente antes de captar suscriptores

- Publicar y enlazar un aviso de privacidad que identifique al responsable, incluya un medio de contacto y explique el tratamiento de datos a través de Beehiiv.
- Configurar en Beehiiv el texto del campo de correo en español y añadir allí el enlace al aviso; el formulario está dentro de un iframe externo y no se puede traducir desde `styles.css`.

La página incluye una edición demostrativa para mostrar el formato; no representa un envío real ni un archivo de la newsletter.

## Automatización de ediciones

Radar IA se alimenta con tres automatizaciones de OpenCode (zona horaria `America/New_York`):

| Automatización | Horario | Qué hace |
|---|---|---|
| `Radar IA – borrador semanal` | Lunes 18:00 | Busca noticias y lanzamientos de IA de los últimos 7 días y escribe `ediciones/AAAA-MM-DD.md` con la plantilla de `plantilla-edicion.md`. |
| `Radar IA – revisión, publicación y envío` | Martes 08:00 | Revisa enlaces, genera `ediciones/AAAA-MM-DD-beehiiv.md`, ejecuta `scripts/generar_web.py`, hace push a `main` para GitHub Pages y envía la edición desde Beehiiv con la sesión iniciada. |
| `Radar IA – archivo mensual` | Día 1, 09:00 | Actualiza `ediciones/index.md` con el resumen del mes. |

**Envío:** la automatización del martes publica en la web y envía el correo a «Todos los suscriptores gratuitos» desde la sesión ya iniciada de Beehiiv. Si la sesión caduca o aparece verificación/2FA, se detiene y avisa; no intenta saltarse esos controles. El borrador antiguo «Nueva publicación» del 4 de septiembre no se toca.

Para generar o regenerar las páginas HTML sin esperar a la automatización:

```powershell
python scripts/generar_web.py
```

El archivo `ediciones/index.html` es el archivo público; `ediciones/index.md` es el registro interno. Los borradores `-beehiiv.md` y los `.md` de ediciones no se publican como página (el script genera su versión `.html`).

