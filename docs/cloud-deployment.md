# Despliegue del agente IE COL en la nube

## Estado actual

La primera fase valida que GitHub Actions puede iniciar un agente administrado por OpenAI y cargar las reglas editoriales de este repositorio. La prueba es manual, de solo lectura y no se conecta a WordPress.

## Ejecutar la prueba inicial

1. Abra el repositorio en GitHub.
2. Entre en **Actions**.
3. Seleccione **Prueba manual del agente en la nube**.
4. Pulse **Run workflow** y confirme con el botón verde.
5. Abra la ejecución y revise el paso **Ejecutar la prueba en modo lectura**.
6. Al final, descargue el artefacto `resultado-prueba-ie-col` si desea conservar el diagnóstico.

El resultado correcto debe incluir `ESTADO: LISTO`, `SKILL_CARGADA: SI`, `NAMESPACE_UX: ie-num` y `PUBLICACION_PERMITIDA_EN_ESTA_PRUEBA: NO`.

## Gates antes de automatizar contenido

No se activará el horario hasta completar, en este orden:

1. Validar la ejecución manual con OpenAI.
2. Autorizar el MCP remoto de WordPress IE COL mediante OAuth, sin copiar tokens al repositorio.
3. Hacer una lectura real de inventario y confirmar que el agente puede detectar duplicados.
4. Probar la creación de un único borrador controlado y leerlo nuevamente desde WordPress.
5. Configurar el aviso de cierre sin exponer el webhook.
6. Solo entonces activar el horario automático.

## Horario previsto

Cuando todos los gates estén aprobados, los horarios de lunes a viernes en Bogotá se traducen así en GitHub Actions:

- 8:30 a. m. Bogotá: `30 13 * * 1-5` en UTC.
- 2:00 p. m. Bogotá: `0 19 * * 1-5` en UTC.

Estos horarios todavía no están activos.

