# Política de privacidad · Privacy policy

*Vigente desde el 29 de diciembre de 2026 · Effective December 29, 2026*

Esta política cubre el servidor MCP público `https://indec-mcp-214653042568.us-central1.run.app/mcp` («el servicio»). El servicio es un proyecto independiente y **no oficial**: no está afiliado al INDEC.

## Español

**Qué datos recibe el servicio.** El servicio solo recibe las consultas de datos que tu asistente de IA le envía, por ejemplo: «inflación de Alimentos desde 2025» o «exportaciones a China en 2025». No recibe tu conversación, tu nombre ni tu cuenta. No requiere registro ni inicio de sesión.

**Qué guardamos y para qué.** En la instancia pública alojada en Google Cloud Run, **las analíticas de uso persistentes por pedido están desactivadas** (`USAGE_ENABLED=0`). No guardamos una base de datos de consultas, usuarios ni temas.

Para aplicar los límites de uso y cuidar la estabilidad del servicio, mantenemos únicamente contadores temporales en memoria por conexión (y para los rangos de IP publicados de proveedores de IA como Anthropic u OpenAI), que se pierden cuando la instancia se reinicia o escala a cero. Cuando se registra un límite alcanzado (`429`), el log solo incluye un hash corto de la IP, nunca la dirección IP en sí. No usamos cookies ni rastreadores, y no creamos perfiles.

**Dónde se aloja.** En Google Cloud (Google LLC): Cloud Run y Cloud Storage en la región `us-central1` (Estados Unidos). Google Cloud puede llevar sus propios registros técnicos estándar de red y solicitudes según [su aviso de privacidad](https://cloud.google.com/terms/cloud-privacy-notice).

**Con quién compartimos.** Con nadie. No vendemos, cedemos ni compartimos datos con terceros, salvo que la ley lo exija.

**Tu asistente de IA.** Tu conversación la procesa la aplicación que uses (Claude, ChatGPT, Cursor…), según sus propias políticas. Este servicio no tiene acceso a ella.

**Autoalojamiento.** Si alguien aloja su propia copia y activa `USAGE_ENABLED=1`, el servidor guarda estadísticas anónimas en SQLite local durante 90 días (hash HMAC de la IP, nombre de cliente, herramienta y tema general, nunca texto SQL).

**Contacto.** Para consultas sobre privacidad, abrí un issue en <https://github.com/MagcDEV/indec-mcp/issues>.

**Cambios.** Si esta política cambia, se actualizará este archivo, y su historial queda visible en GitHub.

## English

**What the service receives.** The service only receives the data queries your AI assistant sends it, for example "Food inflation since 2025" or "exports to China in 2025". It never receives your conversation, name or account, and it needs no signup or login.

**What we store and why.** On the public instance hosted on Google Cloud Run, **persistent per-request usage analytics are disabled** (`USAGE_ENABLED=0`). We do not store a database of queries, users, or topics.

To enforce usage limits and keep the service stable, we keep only ephemeral in-memory counters per connection (and for the published IP ranges of AI providers such as Anthropic or OpenAI), which are lost when the instance restarts or scales to zero. When a rate limit (`429`) is logged, only a short hash of the IP is written — never the IP address itself. There are no cookies or trackers, and no profiling.

**Where it's hosted.** On Google Cloud (Google LLC): Cloud Run and Cloud Storage in `us-central1` (United States). Google Cloud may keep standard technical network and request logs under [its privacy notice](https://cloud.google.com/terms/cloud-privacy-notice).

**Sharing.** None. We don't sell, transfer or share data with third parties, unless the law requires it.

**Your AI assistant.** Your conversation is processed by the app you use (Claude, ChatGPT, Cursor…) under its own policies. This service has no access to it.

**Self-hosting.** If someone self-hosts their own copy and enables `USAGE_ENABLED=1`, the server records anonymous statistics in local SQLite for 90 days (HMAC hash of the IP, client name, tool, and coarse topic — never SQL text).

**Contact.** For privacy questions, open an issue at <https://github.com/MagcDEV/indec-mcp/issues>.

**Changes.** If this policy changes, this file is updated, and its history is visible on GitHub.
