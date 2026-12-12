# Grabadora — Contexto del proyecto

## Qué es

App para grabar y transcribir clases universitarias. Flujo MVP: grabar → transcripción automática → chat con IA sobre el contenido → guardar o descartar.

Prototipo de referencia: `prototipo_grabadora.html`

## Stack técnico

- Backend: Python 3.10 + Flask.
- Base de datos: SQLite con WAL mode.
- Frontend: Tailwind CDN (sin framework JS).
- Transcripción: Web Speech API (browser-side).
- IA: Claude API (Haiku).
- Deploy: Render.
- Tests: pytest — **requerido**, no declarar tarea lista sin correr tests.
- **NO** usar Node.js, React ni frameworks pesados.
- Cambios estructurales: pedir confirmación primero.

## Skills relevantes

- `/agent-browser` — testing del flujo grabación → transcripción → chat en Render
- `/frontend-design` — mejoras de UI en el reproductor y vista de transcripción
- `/setup-audit` — audita el entorno completo de Claude Code (skills, hooks, MCPs, memoria)
- `/find-skills` — busca e instala skills del ecosistema para este proyecto
- `/proactive-agent` — arquitectura proactiva; ayuda a mantener contexto entre sesiones
