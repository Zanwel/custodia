# Análisis · SPEC-017

Siete requisitos funcionales y uno no funcional cubiertos por cinco criterios. T001 cubre AC-001, AC-002, AC-003 y AC-005. T002 cubre AC-004 y depende solo de T001. Sin dependencias circulares ni requisitos huérfanos.

La política nueva difiere deliberadamente de SPEC-001 y no reabre la propuesta cancelada de SPEC-004. La rama incluye el trabajo técnico de SPEC-016. Su piloto real sigue pendiente y no constituye una dependencia de esta funcionalidad. La referencia histórica queda aislada en el banco.

La guía y las pruebas deben distinguir coste observado y calidad. El cambio no mide calidad real ni cambia la configuración guardada. Sin hallazgos críticos o altos abiertos en el análisis previo.

Ronda 1. El [contrato de lectura](contracts/lectura.md) enumera motivos y ubicaciones en estado, sesión y telemetría y referencia los agregados. T001 documenta las decisiones y T002 los agregados. Se conservan los cinco criterios y las dependencias.
