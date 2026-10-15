# Agente editorial IE Colombia

Agente reutilizable para investigar, redactar y preparar contenido de **Inteligencia Empresarial Colombia (IE COL)** para empresarios, gerentes y dueños de pymes.

El repositorio conserva el estándar editorial y visual del agente activo: control de duplicados, verificación de fuentes, HTML responsive bajo el namespace `ie-num`, metadatos SEO/AEO, validación de WordPress y notificación de cierre. No contiene credenciales, webhooks ni identificadores privados.

## Qué incluye

- `AGENTS.md`: reglas operativas para agentes que trabajen en este repositorio.
- `skill/ie-col-editorial-agent/SKILL.md`: skill instalable en Codex.
- `skill/ie-col-editorial-agent/references/`: estándares editoriales, UX y publicación.
- `skill/ie-col-editorial-agent/assets/ie-num-template.html`: base visual adaptable para Gutenberg.
- `.github/copilot-instructions.md`: contexto para GitHub Copilot.
- `config/queue.example.yaml`: formato de cola editorial sin datos sensibles.

## Resultado esperado

Cada ejecución trabaja una sola pieza y entrega:

1. Tema e intención validados.
2. Control de duplicados y canibalización.
3. Artículo profundo para empresarios colombianos.
4. HTML UX responsive y funcional.
5. Metadatos SEO, FAQs AEO, fuentes e interlinking real.
6. Borrador verificado en WordPress cuando el conector esté disponible.
7. Aviso de cierre, o un bloque `MENSAJE GOOGLE CHAT PENDIENTE` si no puede enviarse.

## Instalación en Codex

Copie la carpeta `skill/ie-col-editorial-agent` dentro de su directorio de skills de Codex. Después invoque:

```text
Usa $ie-col-editorial-agent para crear o actualizar una pieza de IE Colombia.
```

La conexión a WordPress IE COL, las herramientas de investigación y el canal de notificación se configuran fuera del repositorio. Nunca guarde tokens o webhooks en Git.

## Ejecución en la nube

El repositorio incluye una primera prueba manual en GitHub Actions. Esta valida el secreto `OPENAI_API_KEY`, inicia un agente administrado por OpenAI y carga las reglas editoriales en modo lectura. No crea contenido ni se conecta a WordPress.

Las instrucciones para ejecutarla y los gates de seguridad están en `docs/cloud-deployment.md`. El horario automático permanecerá desactivado hasta validar el OAuth de WordPress, una lectura real del inventario y la creación controlada de un borrador.

## Alcance y seguridad

- Audiencia: empresarios, gerentes y pymes de Colombia; no contadores.
- Tratamiento: tuteo, lenguaje claro, práctico y orientado a decisiones.
- Publicación automática: solo `draft`, salvo autorización explícita.
- Entradas publicadas: no se sobrescriben sin autorización explícita y un mecanismo seguro de revisión.
- No se crean copias de contenidos existentes ni se inventan URLs, cifras, normas o funcionalidades de Alegra.


