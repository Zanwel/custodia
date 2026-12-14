# Decisiones de arquitectura

Un ADR (registro de decisión de arquitectura) documenta una decisión transversal y significativa de Custodia: la que afecta a varios módulos, a un contrato o a una garantía de la [constitución](../../specs/constitution.md), y que sería costoso revertir. Las decisiones propias de una sola especificación se quedan en su `plan.md`.

## Cuándo se escribe

- Durante el plan de una especificación, cuando su diseño toma una decisión transversal. El `plan.md` enlaza el ADR.
- Cuando se sustituye o se retira una decisión transversal anterior.

No se escriben ADR para decisiones históricas sin una fuente que las documente.

## Procedimiento

1. Copia la [plantilla](0000-template.md) en `docs/adr/NNNN-nombre.md`. `NNNN` es el siguiente número libre con cuatro cifras, y `nombre` va en minúsculas y con guiones.
2. Rellena todos los campos y apartados. El identificador es `ADR-NNNN` y coincide con el número del archivo.
3. Empieza en `PROPOSED` y añade el ADR a la lista de este documento.
4. El ADR pasa a `ACCEPTED` cuando la revisión de la especificación que lo propone obtiene `APPROVED`.
5. Los números no se reutilizan, ni siquiera los de ADR retirados.

## Estados

| Estado | Significado |
| --- | --- |
| `PROPOSED` | Propuesto en una especificación todavía sin aprobar |
| `ACCEPTED` | Vigente |
| `SUPERSEDED` | Sustituido por otro ADR. Indica el sucesor |
| `DEPRECATED` | Retirado sin sucesor. Indica el motivo |

Un ADR sustituido o retirado se conserva. Solo cambian su estado y una línea que enlaza el sucesor o explica la retirada. El sucesor enlaza el ADR que sustituye en su apartado Contexto.

## Registro

| ADR | Título | Estado |
| --- | --- | --- |
| [0000](0000-template.md) | Plantilla | — |

Aún no hay ADR. La plantilla no es una decisión.
