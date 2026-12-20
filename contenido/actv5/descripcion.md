# Descripción del proyecto

## Qué es Goose

**Goose** es un agente de inteligencia artificial de código abierto que se ejecuta en el propio ordenador del usuario. A diferencia de un asistente que solo sugiere código, Goose puede **actuar**: leer y editar archivos, ejecutar comandos, instalar dependencias, lanzar pruebas y usar otras herramientas, siguiendo las instrucciones que le da el usuario en lenguaje natural.

Aunque nació para tareas de ingeniería de software, también se usa para investigación, redacción, automatización y análisis de datos.

## Ficha del proyecto

| Campo | Valor |
|---|---|
| Nombre | goose (inicialmente *codename goose*) |
| Tipo | Agente de IA / framework para agentes |
| Creador original | Block (empresa de Square, Cash App, Afterpay y TIDAL) |
| Publicación | 28 de enero de 2025 |
| Gobernanza actual | Agentic AI Foundation (AAIF), dentro de la Linux Foundation, desde diciembre de 2025 |
| Licencia | Apache License 2.0 |
| Lenguaje principal | Rust |
| Plataformas | Aplicación de escritorio (macOS, Linux, Windows) y línea de comandos (CLI) |
| Repositorio | https://github.com/aaif-goose/goose |
| Documentación | https://goose-docs.ai/ |

## Historia

1. **Origen interno en Block.** Goose empezó como una herramienta interna para que los ingenieros de Block automatizaran tareas repetitivas: navegar por bases de código grandes, escribir código repetitivo, depurar errores.
2. **Liberación (enero de 2025).** La Open Source Program Office de Block lo publicó como software libre con licencia Apache 2.0.
3. **Donación a la Linux Foundation (diciembre de 2025).** Block lo aportó como uno de los tres proyectos fundacionales de la nueva **Agentic AI Foundation**, junto al Model Context Protocol (MCP) de Anthropic y AGENTS.md de OpenAI. El objetivo es que el proyecto tenga una gobernanza neutral y no dependa de una sola empresa.
4. **Cambio de repositorio (2026).** Con el traspaso a la fundación, el repositorio pasó de `block/goose` a la organización `aaif-goose`.

## Cómo funciona

- **Cualquier modelo de lenguaje (LLM).** Goose no está atado a un proveedor: puede usar modelos de Anthropic, OpenAI, Google, OpenRouter, Amazon Bedrock o modelos locales.
- **Extensiones mediante MCP.** Se conecta a herramientas y fuentes de datos (GitHub, bases de datos, navegador, etc.) a través del estándar abierto *Model Context Protocol*.
- **Recetas.** Flujos de trabajo guardados en YAML que se pueden repetir y compartir.
- **Subagentes.** Puede repartir una tarea en varios agentes que trabajan en paralelo.
- **Integración con editores.** Soporta el *Agent Client Protocol* (ACP), por lo que funciona desde Zed, JetBrains o VS Code.
- **Seguridad.** Permisos por herramienta, modo *sandbox* y detección de inyección de instrucciones (*prompt injection*).

## Por qué lo hemos elegido como caso de estudio

- Es un proyecto **libre y muy activo**, con una comunidad grande (más de 600 contribuidores).
- Muestra un caso interesante de **ciclo de vida de un proyecto libre**: nace dentro de una empresa, se libera y finalmente se cede a una fundación neutral.
- Pertenece a un ámbito **actual y en plena evolución**, el de los agentes de IA.

## Fuentes

- Documentación oficial de Goose: https://goose-docs.ai/
- Anuncio de Block (enero de 2025): https://block.xyz/inside/block-open-source-introduces-codename-goose
- Linux Foundation, formación de la AAIF (diciembre de 2025): https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation

[Volver a Actv-5](/actv5)
