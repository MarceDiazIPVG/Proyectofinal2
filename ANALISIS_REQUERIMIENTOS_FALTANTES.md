# Análisis de Requerimientos Funcionales Faltantes

## 📋 Resumen Ejecutivo

Este documento identifica las funcionalidades y validaciones que faltan implementar en el software según los requerimientos funcionales del sistema.

---

## 🔴 REQUERIMIENTOS FUNCIONALES DEL SISTEMA - FALTANTES

### ✅ RF 1: Validación de usuario en base de datos
**Estado:** ✅ **IMPLEMENTADO**
- Validación implementada en `accounts/views.py:login_view()` (líneas 98-200)
- Verifica existencia del usuario en tabla `login` y `usuarios`
- Valida contraseña y estado activo

---

### ⚠️ RF 2: Sistema de pago en línea para árbitros
**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Implementado:**
- ✅ Integración con Webpay Plus (`accounts/payments/webpay_plus.py`)
- ✅ Creación de transacciones de pago (`accounts/views.py:panel_turno()` líneas 2024-2060)
- ✅ Confirmación de pagos (`accounts/views.py:webpay_confirm()` líneas 4124-4232)
- ✅ Historial de pagos (`accounts/views.py:historial_pagos()` líneas 4240-4283)

**Faltante:**
- ❌ **Pago automático al finalizar el encuentro**: Actualmente el pago se inicia manualmente desde el panel de turno. Falta automatizar el proceso cuando el árbitro finaliza el acta.
- ❌ **Transferencia bancaria automática**: El sistema solo procesa pagos con Webpay (tarjeta), falta implementar transferencia bancaria directa.
- ❌ **Registro de método de pago preferido del árbitro**: No existe campo en la base de datos para almacenar la cuenta bancaria o método de pago preferido del árbitro.
- ❌ **Registro de pagos en efectivo**: No hay funcionalidad para registrar pagos en efectivo (solo mencionado en requerimiento).

**Validaciones faltantes:**
- ❌ Validar que el árbitro tenga cuenta bancaria registrada antes de procesar pago automático
- ❌ Validar que el partido esté finalizado antes de generar pago
- ❌ Validar que no exista un pago previo para el mismo partido

---

### ❌ RF 3: Historial de árbitros con resultados, tarjetas y llave
**Estado:** ❌ **NO IMPLEMENTADO**

**Faltante:**
- ❌ **Vista de historial completo del árbitro**: No existe una vista que muestre todos los partidos dirigidos con:
  - Resultados de partidos
  - Tarjetas amarillas y rojas otorgadas
  - Llave/fase del torneo (octavos, cuartos, semis, final)
- ❌ **Agregación de estadísticas**: No se calculan totales de partidos dirigidos, tarjetas otorgadas, etc.
- ❌ **Filtros por torneo o fecha**: No hay filtros para ver historial por período o campeonato específico

**Nota:** Existe `partidos_asignados()` que muestra partidos asignados, pero no incluye:
- Tarjetas otorgadas por partido
- Fase/llave del torneo
- Estadísticas agregadas

---

### ✅ RF 4: Descarga de actas en PDF
**Estado:** ✅ **IMPLEMENTADO**
- Implementado en `accounts/views.py:descargar_acta_pdf()` (líneas 3254-3521)
- Genera PDF con logo institucional y formato profesional
- URL: `/tribunal/acta/<id_acta>/descargar/`

---

### ⚠️ RF 5: Historial de actas con filtros (admin)
**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Implementado:**
- ✅ Vista de actas en panel tribunal (`accounts/views.py:panel_tribunal()` líneas 2628-2817)
- ✅ Vista de actas del árbitro (`accounts/views.py:actas_arbitro()` líneas 2931-2997)

**Faltante:**
- ❌ **Panel de administrador para ver historial de actas**: No existe vista específica para admin
- ❌ **Filtros por fecha**: No hay filtros de fecha (desde/hasta) en las vistas existentes
- ❌ **Filtros por árbitro**: No se puede filtrar actas por árbitro específico
- ❌ **Filtros por campeonato/torneo**: No existe filtro por torneo

**Validaciones faltantes:**
- ❌ Validar que las fechas del filtro sean válidas (desde < hasta)
- ❌ Validar que el árbitro seleccionado exista y tenga rol de árbitro

---

### ❌ RF 6: Validación de árbitros del mismo club
**Estado:** ❌ **NO IMPLEMENTADO**

**Faltante:**
- ❌ **Validación al asignar árbitro**: En `asignar_partidos()` (líneas 740-840) NO se valida que el árbitro asignado no pertenezca al mismo club que los equipos del partido
- ❌ **Verificación de club del árbitro**: No se consulta la tabla `usuarios.id_club` o `jugadores.id_club` para verificar si el árbitro pertenece a alguno de los clubes del partido

**Validaciones faltantes:**
- ❌ Antes de asignar árbitro, validar que `usuarios.id_club` del árbitro NO sea igual a `partidos.id_club` (club local) ni al club visitante
- ❌ Si el árbitro es también jugador, validar que `jugadores.id_club` no coincida con los clubes del partido
- ❌ Mostrar mensaje de error claro cuando se intenta asignar árbitro del mismo club

---

## 🔴 REQUERIMIENTOS FUNCIONALES DE USUARIO - FALTANTES

### ✅ RF 1: Registro de usuarios
**Estado:** ✅ **IMPLEMENTADO**
- Implementado en `accounts/views.py:registrar_usuario()` (líneas 201-400)
- Formulario en `accounts/forms.py:RegistroUsuarioForm` (líneas 33-76)
- URL: `/usuarios/registrar/`

---

### ✅ RF 2: Ingreso de datos para login
**Estado:** ✅ **IMPLEMENTADO**
- Implementado en `accounts/views.py:login_view()` (líneas 98-200)
- Valida RUT y contraseña

---

### ✅ RF 3: Asignación de roles por administrador
**Estado:** ✅ **IMPLEMENTADO**
- Implementado en `accounts/views.py:asignar_rol()` (líneas 402-730)
- URL: `/roles/asignar/`

---

### ⚠️ RF 4: Actualización semanal de información del campeonato
**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Implementado:**
- ✅ Tabla de posiciones se actualiza automáticamente (`accounts/views.py:_recalcular_tabla_torneo()` líneas 3600-3850)
- ✅ Sanciones se muestran en portal público (`accounts/views.py:portal_home()`)

**Faltante:**
- ❌ **Panel de actualización de sanciones**: No existe formulario en panel tribunal para registrar sanciones semanales (solo se registran al aprobar actas)
- ❌ **Panel de actualización de resultados**: No hay vista para que admin actualice resultados manualmente (solo se actualizan mediante actas)
- ❌ **Panel de noticias del campeonato**: Existe template `noticias_admin.html` pero no hay vista implementada

**Validaciones faltantes:**
- ❌ Validar que las sanciones tengan jugador o club asociado
- ❌ Validar que las fechas de sanciones sean válidas

---

### ✅ RF 5: Actualización de tabla de goleo
**Estado:** ✅ **IMPLEMENTADO**
- Se actualiza automáticamente al aprobar actas
- Implementado en `accounts/views.py:_recalcular_tabla_torneo()` (líneas 3600-3850)

---

### ❌ RF 6: Modificación de reglas del campeonato
**Estado:** ❌ **NO IMPLEMENTADO**

**Faltante:**
- ❌ **Vista de administración de reglamento**: Existe template `reglamento_admin.html` pero no hay vista en `accounts/views.py`
- ❌ **URL para reglamento**: No existe ruta en `core/urls.py` para gestionar reglamento
- ❌ **Formulario de edición**: No existe formulario para crear/editar reglamento
- ❌ **Gestión de versiones**: No se gestionan versiones históricas del reglamento

**Validaciones faltantes:**
- ❌ Validar que el reglamento tenga fecha de vigencia
- ❌ Validar que no haya reglamentos con fechas superpuestas

---

### ✅ RF 7: Designación de árbitros por administrador
**Estado:** ✅ **IMPLEMENTADO**
- Implementado en `accounts/views.py:asignar_partidos()` (líneas 740-1044)
- URL: `/partidos/asignar/`

**Faltante:**
- ❌ **Validación RF 6**: Falta validar que árbitro no sea del mismo club (ver RF 6 del sistema)

---

### ✅ RF 8: Registro de nuevos usuarios por administrador
**Estado:** ✅ **IMPLEMENTADO**
- Mismo que RF 1 de usuario
- URL: `/usuarios/registrar/`

---

### ✅ RF 9: Calendario de partidos asignados para árbitros
**Estado:** ✅ **IMPLEMENTADO**
- Implementado en `accounts/views.py:calendario_arbitro()` (líneas 1423-1574)
- URL: `/arbitros/calendario/`
- Muestra partidos asignados y disponibilidad

---

### ⚠️ RF 10: Redacción de actas con resultado, sanciones y goleadores
**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Implementado:**
- ✅ Redacción de actas (`accounts/views.py:redactar_acta()` líneas 3005-3237)
- ✅ Registro de resultado (goles local/visita)
- ✅ Registro de tarjetas amarillas y rojas
- ✅ Registro de incidentes

**Faltante:**
- ❌ **Registro de goleadores**: No existe funcionalidad para indicar qué jugadores anotaron goles
- ❌ **Asociación de goles a jugadores**: No se registra qué jugador anotó cada gol
- ❌ **Tabla de goleadores**: No se genera tabla de goleadores del campeonato

**Validaciones faltantes:**
- ❌ Validar que los goleadores pertenezcan a la nómina del partido
- ❌ Validar que la suma de goles de goleadores no exceda los goles del equipo

---

### ✅ RF 11: Edición de disponibilidad en calendario
**Estado:** ✅ **IMPLEMENTADO**
- Implementado en `accounts/views.py:calendario_arbitro()` (líneas 1423-1574)
- Formularios en `accounts/forms.py:DisponibilidadAgregarForm` y `DisponibilidadEliminarForm` (líneas 157-239)
- Permite agregar y eliminar franjas de disponibilidad

---

### ✅ RF 12: Edición de cargo arbitral (central/lineman)
**Estado:** ✅ **IMPLEMENTADO**
- Implementado en `accounts/views.py:editar_cargo_arbitral()` (líneas 600-730)
- URL: `/arbitros/editar-cargo/`
- Formulario en `accounts/forms.py:EditarCargoArbitralForm` (líneas 112-141)

---

### ⚠️ RF 13: Escaneo de credenciales de jugadores
**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Implementado:**
- ✅ Validación de jugadores en nómina (`accounts/views.py:panel_turno()` líneas 2100-2186)
- ✅ Verificación de inscripción de jugadores

**Faltante:**
- ❌ **Escaneo con QR/código de barras**: No existe funcionalidad de escaneo físico de credenciales
- ❌ **Lectura automática de datos**: No se lee automáticamente RUT, nombre, etc. desde credencial
- ❌ **Validación visual de credencial**: No hay comparación de foto o datos físicos

**Nota:** Según `ANALISIS_CUMPLIMIENTO_SPRINTS.md`, el escaneo QR se implementará en sprints futuros.

---

### ⚠️ RF 14: Acta complementaria del turno
**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Implementado:**
- ✅ Panel de turno permite ver partidos asignados (`accounts/views.py:panel_turno()` líneas 1584-2617)
- ✅ Gestión de nóminas de jugadores

**Faltante:**
- ❌ **Redacción de acta complementaria**: No existe formulario para que el turno redacte un acta adicional/complementaria
- ❌ **Vista de acta del árbitro + acta del turno**: No se muestran ambas actas juntas
- ❌ **Comentarios del turno**: No hay campo para que el turno agregue observaciones complementarias

---

### ⚠️ RF 15: Registro de sanciones disciplinarias
**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Implementado:**
- ✅ Registro de sanciones al aprobar actas (`accounts/views.py:panel_tribunal()` líneas 2713-2743)
- ✅ Modelo `Sanciones` existe (`accounts/models.py` líneas 282-292)

**Faltante:**
- ❌ **Panel independiente de sanciones**: No existe formulario dedicado para registrar sanciones sin estar aprobando un acta
- ❌ **Sanciones a cuerpos técnicos**: Solo se pueden sancionar jugadores y clubes, no cuerpos técnicos
- ❌ **Sanciones a árbitros**: No se pueden registrar sanciones a árbitros
- ❌ **Gestión de cumplimiento**: No se registra si la sanción fue cumplida o no

**Validaciones faltantes:**
- ❌ Validar que la sanción tenga tipo, motivo y fecha
- ❌ Validar que el jugador/club/árbitro exista antes de registrar sanción

---

### ✅ RF 16: Administración de agenda oficial
**Estado:** ✅ **IMPLEMENTADO**
- Implementado en `accounts/views.py:panel_secretaria()` (líneas 3907-4114)
- URL: `/secretaria/`
- Permite gestionar reuniones, notificaciones y documentos

---

## 📊 RESUMEN DE FALTANTES

### Funcionalidades Críticas Faltantes:
1. ❌ **RF 3**: Historial completo de árbitros (resultados, tarjetas, llave)
2. ❌ **RF 6**: Validación de árbitros del mismo club
3. ❌ **RF 6 (Usuario)**: Modificación de reglas del campeonato
4. ❌ **RF 10 (Usuario)**: Registro de goleadores en actas
5. ❌ **RF 5 (Sistema)**: Filtros de actas por fecha, árbitro y campeonato (admin)

### Funcionalidades Parcialmente Implementadas:
1. ⚠️ **RF 2**: Pago automático al finalizar encuentro
2. ⚠️ **RF 4 (Usuario)**: Panel de actualización de sanciones y noticias
3. ⚠️ **RF 13**: Escaneo físico de credenciales (solo validación manual)
4. ⚠️ **RF 14**: Acta complementaria del turno
5. ⚠️ **RF 15**: Panel independiente de sanciones

### Validaciones Faltantes:
1. ❌ Validar que árbitro no pertenezca al mismo club que los equipos
2. ❌ Validar cuenta bancaria antes de pago automático
3. ❌ Validar goleadores pertenezcan a nómina
4. ❌ Validar fechas de filtros (desde < hasta)
5. ❌ Validar reglamentos sin fechas superpuestas
6. ❌ Validar sanciones tengan datos completos

---

## 🎯 PRIORIDADES DE IMPLEMENTACIÓN

### Alta Prioridad:
1. **RF 6 (Sistema)**: Validación de árbitros del mismo club (crítico para integridad)
2. **RF 3 (Sistema)**: Historial completo de árbitros (requerimiento explícito)
3. **RF 5 (Sistema)**: Filtros de actas para administrador

### Media Prioridad:
4. **RF 2 (Sistema)**: Pago automático al finalizar encuentro
5. **RF 10 (Usuario)**: Registro de goleadores
6. **RF 6 (Usuario)**: Modificación de reglamento

### Baja Prioridad:
7. **RF 13**: Escaneo QR de credenciales (futuro)
8. **RF 14**: Acta complementaria del turno
9. **RF 15**: Panel independiente de sanciones

---

*Documento generado el: {{ fecha_actual }}*
*Última revisión del código: accounts/views.py (4283 líneas)*

