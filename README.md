<img src="https://raw.githubusercontent.com/MagcDEV/indec-mcp/main/docs/img/icon.png" alt="" width="72" align="right">

# INDEC en tu asistente de IA

<!-- mcp-name: io.github.MagcDEV/indec-mcp -->

**Preguntale a Claude, ChatGPT o Cursor por la inflación, los salarios, la pobreza, las exportaciones o la población de Argentina, y te responde con los datos oficiales del INDEC.**
Sin registrarte, sin token y sin instalar nada: pegás una URL y listo.

![Demo: se agrega el servidor y se pregunta cuánto se exportó a China](https://raw.githubusercontent.com/MagcDEV/indec-mcp/main/docs/img/demo.gif)

> Servicio **no oficial**, no afiliado al INDEC. Los datos son del INDEC (Catálogo API-INDEC). Fuente: INDEC.

---

## Empezá en 1 minuto

![Tres pasos: copiar la URL, agregarla como conector, preguntar](https://raw.githubusercontent.com/MagcDEV/indec-mcp/main/docs/img/conectar.png)

Esta es la única URL que necesitás:

```
https://indec-mcp-214653042568.us-central1.run.app/mcp
```

Elegí tu aplicación:

<details open>
<summary><b>Claude Code</b> (terminal)</summary>

```bash
claude mcp add --transport http indec https://indec-mcp-214653042568.us-central1.run.app/mcp
```

Agregá `--scope user` para tenerlo en todos tus proyectos. Después abrí `claude` y preguntá.
</details>

<details>
<summary><b>Claude</b> (claude.ai o la app de escritorio)</summary>

1. Andá a **Configuración → Conectores** y elegí **Agregar conector personalizado**.
2. Nombre: `INDEC`. URL: `https://indec-mcp-214653042568.us-central1.run.app/mcp`. No requiere autenticación.
3. En un chat nuevo, activá el conector **INDEC** y preguntá.

*Los conectores personalizados pueden depender de tu plan.*
</details>

<details>
<summary><b>ChatGPT</b></summary>

Con el **modo desarrollador** activado, creá un conector o app nueva de tipo servidor MCP con la URL `https://indec-mcp-214653042568.us-central1.run.app/mcp`, sin autenticación. Después activalo en el chat.

*La disponibilidad depende de tu plan y del menú de ChatGPT, que cambia seguido.*
</details>

<details>
<summary><b>Cursor</b></summary>

En `~/.cursor/mcp.json` (para todos tus proyectos) o en `.cursor/mcp.json` (solo uno):

```json
{
  "mcpServers": {
    "indec": { "url": "https://indec-mcp-214653042568.us-central1.run.app/mcp" }
  }
}
```
</details>

<details>
<summary><b>VS Code</b> (GitHub Copilot)</summary>

En `.vscode/mcp.json`:

```json
{
  "servers": {
    "indec": { "type": "http", "url": "https://indec-mcp-214653042568.us-central1.run.app/mcp" }
  }
}
```
</details>

<details>
<summary><b>Otra aplicación</b></summary>

Sirve cualquier cliente MCP que acepte servidores remotos por **Streamable HTTP**: usá la URL de arriba, sin autenticación.
</details>

<details>
<summary><b>En tu computadora</b> (sin depender del servidor)</summary>

Si preferís que las consultas corran en tu máquina, instalá [uv](https://docs.astral.sh/uv/) y usá el paquete [`indec-mcp`](https://pypi.org/project/indec-mcp/). Tampoco necesitás token:

```bash
claude mcp add indec -- uvx indec-mcp
```

En Claude Desktop, Cursor u otra aplicación:

```json
{
  "mcpServers": {
    "indec": { "command": "uvx", "args": ["indec-mcp"] }
  }
}
```

La primera vez descarga una copia de los datos (unos 12 MB) y después la actualiza sola, cada 6 horas como máximo. Las consultas se hacen en tu computadora. ¿Tenés tu propio token del INDEC y querés descargar todo directamente de la API? Mirá [docs/development.md](https://github.com/MagcDEV/indec-mcp/blob/main/docs/development.md#run-it-locally).
</details>

---

## Qué le podés preguntar

| Tema | Por ejemplo |
|---|---|
| **Inflación** | "¿Cuánto fue la inflación del último mes? ¿Y la núcleo?" · "¿Cómo viene alimentos en el NOA comparado con GBA?" |
| **Salarios** | "¿Los salarios le ganaron a la inflación desde enero de 2024?" · "¿Y los del sector público?" |
| **Canasta básica y crianza** | "¿Cuánto necesita una familia tipo para no ser pobre?" · "¿Cuánto cuesta criar a un chico de 2 años?" |
| **Pobreza y empleo** | "¿Cómo evolucionó la pobreza desde 2016?" · "¿Cuál es la desocupación hoy?" |
| **Actividad e industria** | "¿Está creciendo la economía según el EMAE?" · "¿Cómo viene la producción industrial? ¿Y la automotriz?" · "¿Cuánto creció la producción de petróleo?" |
| **Precios mayoristas y construcción** | "¿Cuánto subieron los precios mayoristas este año?" · "¿Le ganó el costo de la mano de obra en la construcción a los salarios?" |
| **Comercio exterior** | "¿Cuánto le exportamos a China en 2025 y qué productos?" · "¿Cuánto importamos en bienes de capital por año?" |
| **Población** | "¿Cuánta gente vive en Córdoba?" · "¿Cuál es el departamento más poblado de Mendoza?" |
| **Lo que quieras** | Redeterminación de obras públicas, supermercados, centros de compras, cruces entre datasets y más: el asistente puede consultar los 24 datasets con SQL |

En los clientes que muestran *prompts* MCP también tenés atajos listos: **informe de inflación**, **panorama económico**, **evolución de la pobreza**, **comercio con un país** y **salario real**.

## Ejemplos reales

Respuestas sin editar, generadas con Claude Code conectado a este servidor ([transcripciones](https://github.com/MagcDEV/indec-mcp/blob/main/docs/img/demos.json)):

![Salarios vs. inflación desde 2024](https://raw.githubusercontent.com/MagcDEV/indec-mcp/main/docs/img/demo-1.png)

<details>
<summary>Más ejemplos: exportaciones a China · población e inflación de Córdoba</summary>

![Exportaciones a China en 2025](https://raw.githubusercontent.com/MagcDEV/indec-mcp/main/docs/img/demo-2.png)

![Población de Córdoba e inflación regional](https://raw.githubusercontent.com/MagcDEV/indec-mcp/main/docs/img/demo-3.png)
</details>

---

## Por qué usar este servidor

- **Es el más simple de usar.** Una URL y listo: no hace falta registrarse en el INDEC, pedir ni renovar un token, ni instalar Node o Python.
- **Responde con cuidado.** Le indica al asistente que cite "Fuente: INDEC" con el período de cada cifra, que avise cuando un dato es provisorio y que use las variaciones que publica el INDEC en lugar de calcularlas. Si el asistente calcula algo (por ejemplo, el salario real), tiene que decirlo.
- **No esconde los huecos.** En comercio exterior, parte de las filas de detalle son confidenciales por secreto estadístico (en los meses recientes, cerca de la mitad). El servidor informa siempre cuántas son, así el asistente no presenta una suma parcial como si fuera el total.
- **Es rápido y estable.** Trabaja sobre una copia de todos los datos que se actualiza cada día, así que no depende de que la API del INDEC (todavía en beta) esté funcionando en ese momento.
- **Cuida al INDEC.** Haya los usuarios que haya, la API del INDEC recibe solo unas 2.000 consultas por día, las de la actualización diaria.
- **Es código abierto** ([MIT](https://github.com/MagcDEV/indec-mcp/blob/main/LICENSE)), y podés correrlo vos mismo ([docs/development.md](https://github.com/MagcDEV/indec-mcp/blob/main/docs/development.md)).

### Otras opciones

| | Este servidor | [indec-mcp de SantinoSpingola](https://github.com/SantinoSpingola/indec-mcp) | [OpenArg](https://openarg.org/) |
|---|---|---|---|
| Cómo se usa | Pegás una URL, o `uvx indec-mcp` en tu computadora | Se instala en tu computadora (Node) | Chat web, API y MCP |
| Registro o token | **No hace falta** | Token propio del INDEC | Clave de OpenArg |
| Uso gratis | 2.000 consultas por día | Lo que permita el INDEC | 200 consultas y 10 preguntas por mes |
| Cobertura | INDEC, en profundidad | INDEC, en profundidad | Más de 33.000 datasets de 38 portales públicos |

Si querés datos de muchos organismos además del INDEC, OpenArg cubre más fuentes. Si preferís consultar la API del INDEC en vivo con tu propio token, el proyecto de Santino es muy completo. Este servidor apunta a que cualquiera pueda preguntar sobre el INDEC sin ningún paso previo.

---

## Arquitectura y decisiones de diseño

![Demo de arquitectura de indec-mcp: consulta en vivo, espejo diario en DuckDB, swap atómico y secreto estadístico](https://raw.githubusercontent.com/MagcDEV/indec-mcp/main/docs/img/architecture-demo.gif)

▶ [Ver video completo en 1080p con audio (35s)](docs/video/indec-mcp-demo.mp4)

```text
INDEC API (api.indec.gob.ar, PostgREST, JWT)
      │  1 sync diario: ~2.000 requests (~20 min)
      ▼
indec-sync ──► data/indec.duckdb   (24 tablas, ~2M de filas, swap atómico vía .tmp)
                     │  solo lectura + sandbox
                     ▼
              Mirror (mirror.py, topics.py, indices.py, living.py)
                     │
              MCP server (server.py) ──► stdio (uvx indec-mcp)  o  Streamable HTTP (Cloud Run)
```

- **Espejo diario en DuckDB en lugar de proxy en vivo:** la API del INDEC está en beta y exige registro y token por usuario. Con un espejo centralizado que se actualiza una vez al día, los clientes consultan sin token, la latencia es local y el INDEC recibe ~2.000 requests diarios sin importar cuántos usuarios se conecten.
- **Refresh completo con swap atómico:** el INDEC revisa cifras provisorias, así que un append incremental dejaría datos viejos. Cada sync construye `indec.duckdb.tmp`, valida conteos y claves primarias, y reemplaza la base en un solo paso para que ningún cliente lea un archivo a medio escribir. Si un dataset falla, se conserva la tabla anterior marcada como `stale`.
- **SQL libre sandboxeado (`query_sql`):** abre la base como `ATTACH … (READ_ONLY)` en una instancia en memoria con `enable_external_access=false` (configuración bloqueada), acepta solo un `SELECT`, corta a los 5 segundos y devuelve hasta 500 filas (máximo 4 consultas concurrentes).
- **Transparencia en datos faltantes:** en comercio exterior, las filas ocultas por secreto estadístico se reportan explícitamente junto con el resultado para que el asistente nunca muestre una suma parcial como si fuera el total.

---

## Datos incluidos

Los **24 servicios de datos** del [Catálogo API-INDEC](https://api.indec.gob.ar), unos 2 millones de filas, actualizados todos los días a las 19:00 (hora de Argentina). El INDEC publica sus informes a las 16:00.

- **Precios:** IPC por región y categoría (desde dic-2016), canastas básicas CBA y CBT (desde abr-2016), precios mayoristas, costo de la construcción y redeterminación de obras públicas
- **Salarios:** índice de salarios por sector
- **Actividad:** EMAE (general y por sectores) e índice de producción industrial manufacturera y minera
- **Condiciones de vida:** pobreza e indigencia (semestral), mercado de trabajo (trimestral) y canasta de crianza
- **Comercio interior y servicios:** supermercados, autoservicios mayoristas, centros de compras, electrodomésticos y encuesta de tendencia de negocios de comercio
- **Comercio exterior:** exportaciones (desde 1986) e importaciones, por país y categoría
- **Población:** proyecciones 2022–2040 por provincia, sexo y edad, y estimaciones por departamento 2022–2035 (base Censo 2022)

Estado y fecha de la última actualización: <https://indec-mcp-214653042568.us-central1.run.app/health>

## Límites de uso

Para que el servicio siga siendo gratis y estable para todos, hay un límite por conexión:

- hasta **20 consultas seguidas**, después **30 por minuto**;
- hasta **2.000 por día**.

Una pregunta normal usa pocas consultas, entre 2 y 10. Si llegás al límite, el asistente recibe un aviso para esperar unos segundos.

## Preguntas frecuentes

**¿Es oficial?** No. Es un proyecto independiente que usa la API pública del INDEC. Ante cualquier duda, la referencia es [indec.gob.ar](https://www.indec.gob.ar).

**¿Ven mis conversaciones?** No. El servidor solo recibe las consultas de datos que hace el asistente (por ejemplo, "IPC de Alimentos desde 2025"), no tu chat.

**¿Qué guarda el servidor?** La instancia pública en Google Cloud Run **no guarda analíticas de uso persistentes por pedido**. Solo mantiene contadores temporales en memoria para aplicar los límites de uso (que se pierden al reiniciarse la instancia). Google Cloud Run lleva registros técnicos estándar de red y solicitudes según [la política de privacidad de Google Cloud](https://cloud.google.com/terms/cloud-privacy-notice). Tu conversación la procesa tu aplicación de IA (Claude, ChatGPT…) según sus propias políticas. Política completa: [PRIVACY.md](https://github.com/MagcDEV/indec-mcp/blob/main/PRIVACY.md).

**¿Cuesta algo?** El servidor es gratis. Lo que uses de tu asistente de IA depende de tu plan con ese servicio.

**¿Por qué una cifra no coincide exactamente con el informe del INDEC?** Puede pasar por redondeo cuando se calcula una variación, o porque en comercio exterior se excluyen los datos confidenciales. El asistente debería aclararlo en esos casos.

**¿Puedo instalarlo en mi propio servidor?** Sí: [docs/development.md](https://github.com/MagcDEV/indec-mcp/blob/main/docs/development.md) explica cómo correrlo y [docs/deploy.md](https://github.com/MagcDEV/indec-mcp/blob/main/docs/deploy.md) cómo publicarlo.

## Para desarrolladores

- [docs/development.md](https://github.com/MagcDEV/indec-mcp/blob/main/docs/development.md): arquitectura, herramientas MCP, cómo correrlo localmente y tests
- [docs/deploy.md](https://github.com/MagcDEV/indec-mcp/blob/main/docs/deploy.md): despliegue, configuración, protección contra abuso y operación
- [docs/api-research.md](https://github.com/MagcDEV/indec-mcp/blob/main/docs/api-research.md): cómo funciona la API del INDEC, con mediciones reales
- [docs/datasets.md](https://github.com/MagcDEV/indec-mcp/blob/main/docs/datasets.md): los 24 datasets con sus columnas
- [docs/submissions.md](https://github.com/MagcDEV/indec-mcp/blob/main/docs/submissions.md): material para publicar en directorios de MCP
- [PRIVACY.md](https://github.com/MagcDEV/indec-mcp/blob/main/PRIVACY.md): política de privacidad

## Créditos

- **Datos:** [INDEC](https://www.indec.gob.ar), mediante el [Catálogo API-INDEC](https://api.indec.gob.ar).
- **Ideas:** varias funciones (buscar códigos de comercio exterior por nombre, informar los datos confidenciales, herramientas dedicadas por tema (precios mayoristas, construcción, industria, salarios, actividad, canastas, pobreza y empleo), los *prompts* y la guía de signos convencionales) están inspiradas en [SantinoSpingola/indec-mcp](https://github.com/SantinoSpingola/indec-mcp) (MIT). Se reimplementaron en Python, sin copiar su código.
- **Licencia:** [MIT](https://github.com/MagcDEV/indec-mcp/blob/main/LICENSE).

---

## English

**Ask Claude, ChatGPT or Cursor about Argentina's official statistics (INDEC): inflation, wages, poverty, trade and population.** There's no signup, no API token and nothing to install. Add this remote MCP server (Streamable HTTP, no auth):

```
https://indec-mcp-214653042568.us-central1.run.app/mcp
```

To run it on your own machine instead, use `uvx indec-mcp` (stdio). It downloads a ~12 MB copy of the data on first start and keeps it fresh, still with no token.

The server holds a daily copy of all 24 datasets in INDEC's new API. It offers 17 read-only tools: headline indicators; one tool per topic (CPI, wages, basic and child-raising baskets, poverty, labor market, EMAE by sector, wholesale prices, construction costs, industrial production, foreign trade with name lookup, population); series comparison such as real wages; and sandboxed SQL. It also has 5 prompts and resources. Answers cite INDEC with the period of each figure and flag provisional or confidential data. Limits are 20 requests in a burst, 30 per minute and 2,000 per day for each client. The project is unofficial and MIT-licensed. Technical documentation is in [docs/development.md](https://github.com/MagcDEV/indec-mcp/blob/main/docs/development.md).
