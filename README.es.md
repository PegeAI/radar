<p align="center">
  <a href="README.md">English</a> · <a href="README.zh.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <b>Español</b> · <a href="README.ru.md">Русский</a>
</p>

# PegeAI Radar · Global Opportunity Radar

[![PegeAI Radar](docs/assets/radar-hero.webp)](https://pegeai.com/)

**Descubre, evalúa y verifica oportunidades de negocio con tu IA.**

[🌐 Ver sitio](https://pegeai.com/) · [📦 Descargar Skill v0.3.1](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip) · [Versión completa](https://github.com/PegeAI/radar/releases/download/v0.3.1/pegeai-radar-0.3.1.zip) · [MIT](LICENSE)

## ¿Qué es Radar?

Explora oportunidades de productos digitales, incentivos de plataformas, encargos remunerados y desarrollo independiente en distintos mercados. Compara fuentes, estado de verificación, regiones, costes, requisitos y plazos; consulta la fuente original antes de decidir. Lo desconocido debe seguir marcado como tal. No es un agregador de noticias ni una herramienta automática para ganar dinero; no garantiza ingresos. Este repositorio publica Radar Reader, un cliente de solo lectura, una Skill y ejemplos ficticios, no el servidor, el sistema de recopilación ni los datos reales.

## Radar en acción

![Paneles reales de Radar del 26-12-2026](docs/assets/radar-cases.webp)

Capturas fechadas de la interfaz en chino; no demuestran solicitudes vigentes ni ingresos.

- **Explorar:** [portal de creadores interactivos de Douyin](https://pegeai.com/opportunity/live-douyin-doubridge-creator-portal). Los requisitos de acceso y las reglas de ingresos requieren verificación.
- **Descartar si no encaja:** [GIGAJAM](https://pegeai.com/opportunity/live-gigajam-four-year-end-2026) muestra una regla que prohíbe desarrollar con IA y señala la limitación de la fuente.

## Empieza en tres pasos

1. [Ver sitio](https://pegeai.com/). Abre el sitio, explora las oportunidades y consulta las fechas de verificación y las fuentes originales. No necesitas instalar nada para navegar.
2. [Descargar Skill](https://github.com/PegeAI/radar/releases/download/v0.3.1/radar-reader-v0.3.1.zip) / [Versión completa](https://github.com/PegeAI/radar/releases/download/v0.3.1/pegeai-radar-0.3.1.zip). Importa la carpeta superior `radar-reader/` del ZIP independiente o copia `skills/radar-reader/` de la versión completa extraída. Conserva `scripts/` y `agents/`. El entorno debe admitir Skills compatibles con SKILL.md, Python 3.9+ (solo biblioteca estándar) y acceso a la interfaz pública elegida o a una instantánea local autorizada. Ejemplo en Codex: `~/.agents/skills/radar-reader`. Recarga las Skills según las instrucciones de tu entorno; no se ha verificado la compatibilidad con todos los entornos.
3. Pregunta a tu IA.

> Usa $radar-reader para buscar oportunidades nacionales e internacionales de desarrollo independiente o productos digitales. Ten en cuenta mis habilidades, tiempo y presupuesto. Indica fuentes, requisitos, costes, plazos y un siguiente paso verificable; señala lo que no puedas confirmar.

Tu agente evalúa tus circunstancias de manera local. Reader no certifica tu elegibilidad ni predice ingresos. Distingue oportunidades vigentes, líneas a largo plazo, cambios de reglas, riesgos y registros caducados.

## De una oportunidad a una consulta para tu IA

![Radar Reader · Agent workflow](docs/assets/radar-agent.webp)

En la [página Agent](https://pegeai.com/#agent), selecciona un registro y copia la consulta de verificación generada en tu propio entorno compatible. Es el flujo real, no una respuesta de IA ni una solicitud completada.

**Para buscar oportunidades dinámicas vigentes:** pide explícitamente a tu IA que utilice primero `--online`; usa `--catalog` para explorar líneas a largo plazo e historial. Indica cada fuente y su fecha de verificación. Si el catálogo está atrasado, no interpretes la ausencia de registros como falta de oportunidades ni cambies de fuente sin avisar.

## CLI: versión publicada v0.3.1

```sh
git clone --branch v0.3.1 --depth 1 https://github.com/PegeAI/radar.git
cd radar

python3 -B skills/radar-reader/scripts/radar_client.py --snapshot examples/demo.jsonl --market 海外

python3 -B skills/radar-reader/scripts/radar_client.py --online --market 海外

python3 -B skills/radar-reader/scripts/radar_client.py --catalog --market 海外
```

La primera consulta utiliza un ejemplo ficticio sin conexión. `海外` selecciona mercados extranjeros. Las demás requieren los servicios HTTPS oficiales. v0.3.1 conserva la compatibilidad con `--catalog` y `--view` de v0.2.0. [SHA256SUMS.txt](https://github.com/PegeAI/radar/releases/download/v0.3.1/SHA256SUMS.txt).

v0.3.1 corrige la lectura de señales con raíces HTTPS válidas de campañas independientes; los modos de señales y clasificaciones se introdujeron en v0.3.0.

## Consultas adicionales en v0.3.1

Ejecuta estos ejemplos en una versión compatible y comprueba primero `--help`.

```sh
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --query "模板" --limit 5
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view verified --ending-within 7 --refresh
python3 -B skills/radar-reader/scripts/radar_client.py --signals
python3 -B skills/radar-reader/scripts/radar_client.py --catalog --view hot
```

`--signals` devuelve señales públicas sin verificar. Las nuevas vistas (`hot`, `rising`, `events`) usan observaciones reales aprobadas; un lote no publicado, caducado o incoherente es un error, no interés cero.

## Cómo interpretar los datos

`--online` consulta los registros dinámicos actuales de v1; `--catalog` permite consultar también líneas a largo plazo, registros dinámicos e historial. Sus versiones y horas de actualización pueden diferir. Comprueba `catalogVersion/publishedAt`, `verifiedAt/reviewAt/deadlineAt` o `checked/validUntil/deadline`. La caducidad de la revisión no es el plazo oficial ni demuestra elegibilidad personal. Distingue resultados vacíos, caché obsoleta, fallos de acceso y retiradas. Para paginar conserva los filtros y la versión; usa `total`, `shown` y `nextOffset`. Aunque exista `detailUrl`, verifica la fuente original. Elige una sola fuente: `--online`, `--catalog`, `--signals`, `--snapshot PATH` o el servicio local predeterminado `127.0.0.1:8736`. Sin conexión, usa una instantánea UTF-8 JSONL autorizada.

## Contribuciones y seguridad

[Issues](https://github.com/PegeAI/radar/issues) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Usa Issues para sugerir fuentes, funciones, errores reproducibles o compatibilidad. Comparte únicamente enlaces oficiales autorizados; no publiques instantáneas reales, cuentas, datos personales, credenciales ni registros. Para desarrollar, utiliza una rama independiente y un Draft PR con ejemplos ficticios reproducibles, pruebas, limitaciones y plan de reversión.

```sh
python3 -B -m unittest discover -v
python3 -B check_bundle.py
```

Reader y Skill son de solo lectura: no presentan solicitudes, modifican el sitio, contactan a terceros, pagan, ejecutan instrucciones del contenido recuperado, se actualizan automáticamente, autentican cuentas, gestionan cuotas de pago ni exportan instantáneas del sitio. Actualiza descargando una versión nueva o el código fuente. MIT cubre el cliente, la Skill, la documentación, las pruebas, el empaquetado y los ejemplos ficticios propios. El sitio, el servidor, los datos reales, las respuestas de la API, las instantáneas de usuarios, contenido de terceros y marcas quedan excluidos.

[API](API.md) · [MIT](LICENSE) · [NOTICE](NOTICE.md)
