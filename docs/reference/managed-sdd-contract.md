# Contrato de documentación `custodia-sdd/1`

Al empezar un proyecto nuevo o ampliar uno, Claude Code, Codex u OpenCode escribe una especificación antes de la implementación. Custodia valida los documentos y construye el plan a partir de `spec/custodia.json`. También puedes [importar una especificación existente](../guides/spec-driven-development.md#importar-una-especificación-existente).

## Estructura

Los archivos se guardan en la raíz del proyecto gestionado. El Markdown explica el diseño y los criterios. El manifiesto JSON fija las tareas, dependencias, pesos y comandos que interpreta Custodia.

| Archivo | Contenido |
| --- | --- |
| `AGENTS.md` | Instrucciones, convenciones y comandos para el implementador |
| `spec/custodia.json` | Manifiesto del contrato |
| `spec/overview.md` | Objetivo, alcance, glosario y definición de terminado. En la documentación generada, también `## Supuestos` |
| `spec/requirements.md` | Requisitos y criterios de aceptación, con secciones como `### RF-001 · Formatear segundos enteros` y `### RNF-001 · Usar solo la biblioteca estándar` |
| `spec/architecture.md` | Módulos, interfaces y decisiones como `### DEC-001 · Separar minutos y segundos con divmod` |
| `spec/testing.md` | Estrategia de pruebas y comandos de verificación |
| `spec/tasks.md` | Hitos y tareas como `### T001 · Implementar duracion.formatear y probar los límites` |
| `spec/design.md` | Opcional para el validador. Describe la interfaz y los recursos visuales cuando corresponda |
| `assets/` | Recursos del proyecto, si los hay |

Usa un encabezado por identificador. Al abrir una sesión de implementación, Custodia incluye en el encargo la sección de la tarea y las secciones que esta cita, hasta un límite total que depende de la ventana del modelo: dos quintas partes de sus tokens, entre 9.000 y 32.000 caracteres. El agente puede abrir los documentos completos en el proyecto.

El desarrollo del propio Custodia no usa este contrato. Sus especificaciones siguen el [flujo de trabajo](../../specs/workflow.md). Las carpetas 001 a 004 de [specs/](../../specs/) conservan el formato de este contrato porque son anteriores a esa adopción.

La [especificación del razonamiento adaptativo](../../specs/001-razonamiento-adaptativo/spec/overview.md) es un ejemplo completo del contrato. Sus rutas de código y pruebas se resuelven desde la raíz de Custodia. El archivo [specs/constitution.md](../../specs/constitution.md) recoge las reglas de desarrollo del supervisor y queda fuera de los archivos exigidos a los proyectos gestionados.

## Manifiesto

Este ejemplo describe una función en Python. Para importarlo hay que acompañarlo de los seis archivos Markdown obligatorios de la tabla. El plan pide al implementador que cree `duracion.py` y las pruebas de la clase `Formato`. La validación inicial comprueba la estructura y las referencias. Los comandos se ejecutan más adelante, durante la implementación y la revisión.

```json
{
  "contract": "custodia-sdd/1",
  "project": {
    "name": "Duración",
    "goal": "Mostrar tiempos en minutos y segundos en una aplicación de cronometraje.",
    "stack": ["Python 3.11", "unittest"],
    "check": "python3 -m unittest -v test_duracion",
    "display": false
  },
  "requirements": [
    {"id": "RF-001", "kind": "functional", "title": "Formatear segundos enteros", "priority": "must"},
    {"id": "RNF-001", "kind": "non-functional", "title": "Usar solo la biblioteca estándar", "priority": "should"}
  ],
  "decisions": [{"id": "DEC-001", "title": "Separar minutos y segundos con divmod"}],
  "milestones": [{"id": "M1", "title": "Conversión de tiempos"}],
  "assets": [],
  "tasks": [
    {
      "id": "T001",
      "title": "Implementar duracion.formatear y probar los límites",
      "milestone": "M1",
      "requirements": ["RF-001", "RNF-001"],
      "decisions": ["DEC-001"],
      "depends": [],
      "weight": 2,
      "files": ["duracion.py", "test_duracion.py"],
      "accept": [
        "Para 0, 65 y 3601 segundos devuelve 00:00, 01:05 y 60:01 respectivamente.",
        "Un entero negativo produce ValueError. Las pruebas funcionan sin instalar paquetes."
      ],
      "check": "python3 -m unittest -v test_duracion.Formato.test_limites test_duracion.Formato.test_negativos",
      "visual": false
    }
  ],
  "done": {
    "definition": "La función devuelve mm:ss con minutos sin límite y al menos dos dígitos por campo. Rechaza los negativos.",
    "check": "python3 -m unittest -v test_duracion && python3 -c \"from duracion import formatear as f; assert f(6000) == '100:00'\""
  }
}
```

| Campo | Significado |
| --- | --- |
| `project.check` | Comando obligatorio de verificación sin Internet. Se usa si una tarea o la auditoría omiten su propio comando |
| `project.display` | Activa la pantalla virtual del proyecto para navegador o WebGL |
| `requirements[].priority` | `must` por defecto. También admite `should` y `could` |
| `assets[]` | Indica `path`, `purpose` y `source`. Para `generated`, `svg` o `file` el archivo ya debe existir. Usa `pending` para un recurso que creará el implementador |
| `tasks[].weight` | Esfuerzo estimado de 1 a 8. El valor predeterminado es 1 |
| `tasks[].depends` | Identificadores de las tareas que deben estar verificadas antes de empezar |
| `tasks[].requirements` | Lista obligatoria de requisitos cubiertos por la tarea |
| `tasks[].accept` | Lista no vacía de criterios observables para QA |
| `tasks[].check` | Comando opcional de la tarea. Si se omite o está vacío, se usa `project.check`. Debe funcionar en una copia sin red ni `.custodia` |
| `tasks[].visual` | Pide a QA una revisión visual. Si hace falta pantalla, establece también `project.display` en `true` y prepara Xvfb con `./custodia display` |
| `done.definition` y `done.check` | La definición de terminado es obligatoria. Si se omite el comando de auditoría o está vacío, se usa `project.check` |

Custodia añade **AUDIT** en fase de revisión. Depende de todas las tareas y comprueba el producto completo en una sesión independiente. Su peso es el 5 % del peso del plan, redondeado al entero más cercano con un mínimo de 1. En el ejemplo, la tarea pesa 2 y la auditoría pesa 1. Tras aprobar la tarea, el avance es del 66,67 % hasta que se apruebe la auditoría.

## Validación

| Ámbito | Qué comprueba Custodia |
| --- | --- |
| Integridad | Versión del contrato, nombre, objetivo y comando del proyecto. Cada Markdown obligatorio debe tener al menos 80 caracteres tras recortar los espacios de los extremos |
| Requisitos | Lista no vacía con identificadores únicos `RF-###` o `RNF-###`, título, prioridad válida y sección propia en `requirements.md` |
| Decisiones e hitos | Identificadores como `DEC-001` y `M1` o `M12`. El título de cada hito es un texto. Cada decisión necesita su sección en `architecture.md` |
| Recursos y archivos | Rutas relativas dentro del proyecto, sin `..` ni enlaces simbólicos en los campos `assets[].path` y `tasks[].files` |
| Tareas | De 1 a 400, con identificadores `T###` únicos, título de hasta 200 caracteres, criterios de hasta 700 caracteres cada uno, lista de requisitos, comando efectivo y peso entero de 1 a 8 |
| Referencias | Cada requisito, decisión, hito y dependencia citada existe. Las dependencias no pueden incluir ciclos ni la propia tarea |
| Cobertura | Cada requisito `must` aparece en la lista `requirements` de al menos una tarea |
| Terminado | `done.definition` es obligatoria |

La ausencia de decisiones, una tarea sin sección en `tasks.md` o un requisito `should` o `could` sin cubrir producen avisos que permiten importar el plan. La documentación que genera un agente cumple además las [reglas de detalle](../guides/spec-driven-development.md#documentación-con-agentes), que no se aplican a una especificación importada. Si hay errores durante la generación, Custodia devuelve hasta 60 al agente e intenta continuar la misma sesión cuando dispone de su identificador. Tras ocho intentos fallidos se detiene. Los límites de cuota y las interrupciones se tratan aparte.

Mantén el conjunto de criterios de cada tarea dentro de 2.800 caracteres, incluidas las viñetas y los saltos de línea. Custodia recorta a ese tamaño el texto que pasa a la tarea. Cada comando admite hasta 1.000 caracteres. Si necesitas más espacio, incluye un script de verificación en el proyecto y usa su invocación como comando.
