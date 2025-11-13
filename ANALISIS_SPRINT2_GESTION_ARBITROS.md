# Análisis Sprint 2: Gestión y Asignación de Árbitros

## 📋 Objetivo del Sprint
Optimizar la interacción entre administradores y árbitros mediante una asignación eficiente y sin conflictos, fortaleciendo la gestión operativa del sistema.

---

## ✅ FUNCIONALIDADES IMPLEMENTADAS

### 1. ⚠️ Asignación de árbitros a partidos (con consideración de tipo)

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:asignar_partidos()` (líneas 740-1043)
- Template: `templates/accounts/asignar_partidos.html`
- URL: `/partidos/asignar/`

**Implementado:**
- ✅ Asignación de árbitro principal a partidos
- ✅ Validación de existencia de usuario
- ✅ Validación de rol de árbitro activo
- ✅ Desasignación de árbitros
- ✅ Interfaz para asignar árbitro por RUT y DV
- ✅ Visualización de árbitros asignados en listado de partidos

**Faltante:**
- ❌ **Consideración del tipo de árbitro**: El sistema NO considera el tipo de cargo arbitral (Árbitro Central, Asistente 1, Asistente 2, Cuarto Árbitro) al asignar
- ❌ **Asignación de múltiples árbitros**: Solo se asigna un árbitro principal por partido, no se pueden asignar asistentes o cuarto árbitro
- ❌ **Validación de tipo requerido**: No se valida si el árbitro tiene el cargo adecuado para el tipo de asignación

**Observaciones:**
- Existe la funcionalidad de editar cargo arbitral (`editar_cargo_arbitral()`), pero esta información NO se utiliza al asignar árbitros a partidos
- La tabla `partidos` solo tiene campos `rut` y `digitov` para un árbitro, no hay campos para asistentes o cuarto árbitro
- El requerimiento menciona "considerando su tipo (central, asistente o cuarto árbitro)", pero esto no está implementado

**Código relevante:**
```python
# Líneas 790-840: Solo valida existencia y rol, no tipo de cargo
if assign_arbitro:
    # ... validaciones de usuario y rol ...
    cursor.execute("""
        UPDATE partidos
           SET rut = %s, digitov = UPPER(%s)
         WHERE id_partido = %s;
    """, [rut, dv, partido_id])
```

---

### 2. ❌ Validación de conflictos de designación (horarios)

**Estado:** ❌ **NO IMPLEMENTADO**

**Faltante:**
- ❌ **Validación de conflictos de horario**: No se valida si un árbitro ya tiene otro partido asignado en el mismo horario/fecha
- ❌ **Verificación de solapamiento**: No se verifica si el nuevo partido se solapa con partidos ya asignados al árbitro
- ❌ **Mensajes de error**: No hay mensajes que adviertan sobre conflictos de horario

**Análisis del código:**
En `asignar_partidos()` (líneas 790-840), solo se validan:
1. Formato de RUT y DV
2. Existencia del usuario
3. Rol de árbitro activo

**NO se valida:**
- Si el árbitro ya tiene un partido en la misma fecha y hora
- Si el árbitro tiene disponibilidad registrada para ese día/horario
- Si hay solapamiento con otros partidos asignados

**Validación necesaria (no implementada):**
```python
# Ejemplo de validación que debería existir:
cursor.execute("""
    SELECT id_partido, fecha, hora, club_local, club_visitante
      FROM partidos
     WHERE rut = %s AND UPPER(digitov) = UPPER(%s)
       AND fecha = %s
       AND hora = %s
       AND id_partido != %s;
""", [rut, dv, fecha_partido, hora_partido, partido_id])
if cursor.fetchone():
    messages.error(request, "El árbitro ya tiene un partido asignado en ese horario.")
    return redirect("asignar_partidos")
```

**Impacto:**
- ⚠️ **CRÍTICO**: Un árbitro puede ser asignado a múltiples partidos en el mismo horario
- ⚠️ Esto puede causar problemas operativos graves

---

### 3. ✅ Disponibilidad semanal de árbitros

**Estado:** ✅ **COMPLETAMENTE IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:calendario_arbitro()` (líneas 1423-1575)
- Formularios: `accounts/forms.py:DisponibilidadAgregarForm` y `DisponibilidadEliminarForm` (líneas 157-239)
- Template: `templates/accounts/calendario_arbitro.html`
- URL: `/arbitros/calendario/`

**Funcionalidades implementadas:**
- ✅ Registro de disponibilidad por día de la semana (0=Domingo, 6=Sábado)
- ✅ Registro de franjas horarias (inicio y fin)
- ✅ Modificación de disponibilidad (agregar/eliminar)
- ✅ Validación de traslapes en disponibilidad:
  - No permite registrar dos franjas que se solapen en el mismo día
  - Validación implementada en `overlap_exists()` (líneas 1439-1455)
  - Validación también en formulario `DisponibilidadAgregarForm.clean()` (líneas 207-228)
- ✅ Visualización de disponibilidad semanal
- ✅ Estado activo/inactivo de disponibilidad

**Validaciones implementadas:**
- ✅ Validación de formato de hora (HH:MM)
- ✅ Validación de que hora inicio < hora fin
- ✅ Validación de que no haya solapamiento con disponibilidad existente
- ✅ Validación de día válido (0-6)

**Código relevante:**
```python
# Líneas 1439-1455: Validación de traslapes
def overlap_exists(cur, dia, ini, fin):
    cur.execute("""
        SELECT 1
          FROM disponibilidad_arbitro
         WHERE rut = %s
           AND UPPER(digitov) = UPPER(%s)
           AND dia_semana = %s
           AND activo = TRUE
           AND CAST(%s AS TIME) < franja_fin
           AND CAST(%s AS TIME) > franja_inicio
         LIMIT 1;
    """, [rut, dv, dia, ini, fin])
    return cur.fetchone() is not None
```

**Características adicionales:**
- ✅ Interfaz intuitiva con formulario y tabla
- ✅ Mensajes de éxito/error claros
- ✅ Formato de horas consistente (HH:MM)

---

### 4. ✅ Calendario individual para cada árbitro

**Estado:** ✅ **COMPLETAMENTE IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:calendario_arbitro()` (líneas 1527-1575)
- Template: `templates/accounts/calendario_arbitro.html`
- URL: `/arbitros/calendario/`

**Funcionalidades implementadas:**
- ✅ Visualización de partidos asignados al árbitro autenticado
- ✅ Ordenamiento por fecha y hora
- ✅ Información mostrada:
  - ID del partido
  - Fecha y hora
  - Club local vs Club visitante
  - Cancha asignada
- ✅ Integración con disponibilidad semanal en la misma vista
- ✅ Vista personalizada según el árbitro logueado

**Consulta implementada:**
```python
# Líneas 1531-1539: Consulta de partidos asignados
cursor.execute("""
    SELECT p.id_partido, p.fecha, p.hora, p.club_local, p.club_visitante,
           COALESCE(can.nombre, 'No definida') AS cancha
      FROM partidos p
 LEFT JOIN cancha can ON can.id_cancha = p.id_cancha
     WHERE p.rut = %s
       AND UPPER(p.digitov) = UPPER(%s)
  ORDER BY p.fecha ASC, (p.hora IS NULL) ASC, p.hora ASC, p.id_partido ASC;
""", [rut, dv])
```

**Características:**
- ✅ Solo muestra partidos del árbitro autenticado
- ✅ Ordenamiento lógico (fecha, hora)
- ✅ Manejo de valores NULL en hora
- ✅ Información completa y clara

---

### 5. ✅ Edición de perfil de árbitros

**Estado:** ✅ **COMPLETAMENTE IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:editar_perfil()` (líneas 1204-1359)
- Template: `templates/accounts/editar_perfil.html`
- URL: `/arbitros/perfil/editar/`

**Funcionalidades implementadas:**
- ✅ Actualización de información personal:
  - Correo electrónico
  - Teléfono
  - Dirección
  - Comuna
- ✅ Cambio de contraseña (opcional):
  - Validación de contraseña actual
  - Validación de coincidencia de nuevas contraseñas
  - Validación de longitud mínima (4 caracteres)
  - Prevención de usar la misma contraseña actual
- ✅ Visualización de datos actuales (solo lectura):
  - RUT (no editable)
  - Nombre completo (no editable)
  - Cargo arbitral (no editable)

**Nota:** Esta funcionalidad fue analizada en detalle en el Sprint 1, ya que forma parte de la base del sistema de usuarios.

---

### 6. ✅ Validaciones en edición de perfil

**Estado:** ✅ **COMPLETAMENTE IMPLEMENTADO**

**Ubicación:** `accounts/views.py:editar_perfil()` (líneas 1258-1359)

**Validaciones implementadas:**
- ✅ **Correo obligatorio**: Verifica que el correo no esté vacío
- ✅ **Formato de correo**: Valida que sea Gmail (línea 1269)
- ✅ **Contraseña actual**: Verifica que la contraseña actual sea correcta
- ✅ **Coincidencia de contraseñas**: Valida que nueva y confirmación coincidan
- ✅ **Longitud mínima**: Contraseña debe tener al menos 4 caracteres
- ✅ **Contraseña diferente**: No permite usar la misma contraseña actual
- ✅ **Existencia de registro**: Verifica que el usuario exista en BD

**Código relevante:**
```python
# Líneas 1264-1271: Validación de correo
if not correo:
    messages.error(request, "El correo es obligatorio.")
    return redirect("editar_perfil")

correo_lower = correo.lower()
if not correo_lower.endswith("@gmail.com"):
    messages.error(request, "El correo debe ser una cuenta de Gmail (termina en @gmail.com).")
    return redirect("editar_perfil")

# Líneas 1304-1317: Validaciones de contraseña
if nueva_pass1 != nueva_pass2:
    messages.error(request, "La nueva contraseña y su confirmación no coinciden.")
    return redirect("editar_perfil")

if len(nueva_pass1) < 4:
    messages.error(request, "La nueva contraseña debe tener al menos 4 caracteres.")
    return redirect("editar_perfil")

if nueva_pass1 == actual_pass:
    messages.error(request, "La nueva contraseña no puede ser igual a la actual.")
    return redirect("editar_perfil")
```

**Características de seguridad:**
- ✅ Validación de contraseña actual antes de cambiar
- ✅ Prevención de contraseñas débiles
- ✅ Mensajes de error claros y específicos

---

## 📊 RESUMEN DE CUMPLIMIENTO

| Funcionalidad | Estado | Completitud | Observaciones |
|--------------|--------|-------------|---------------|
| Asignación de árbitros a partidos | ⚠️ | 60% | Falta considerar tipo de árbitro (central/asistente/cuarto) |
| Validación de conflictos de horario | ❌ | 0% | **CRÍTICO**: No implementado |
| Disponibilidad semanal | ✅ | 100% | Completamente implementado |
| Calendario individual | ✅ | 100% | Completamente implementado |
| Edición de perfil | ✅ | 100% | Completamente implementado |
| Validaciones en edición | ✅ | 100% | Completamente implementado |

**Cumplimiento total del Sprint 2: ⚠️ 77%**

---

## 🔴 FUNCIONALIDADES CRÍTICAS FALTANTES

### 1. ❌ Validación de conflictos de horario (CRÍTICO)

**Impacto:** 🔴 **ALTO** - Puede causar problemas operativos graves

**Descripción:**
El sistema permite asignar un árbitro a múltiples partidos en el mismo horario, lo cual es físicamente imposible.

**Solución propuesta:**
```python
# Agregar en asignar_partidos() después de validar rol de árbitro (línea 826):

# Validar conflictos de horario
with connection.cursor() as cursor:
    # Obtener fecha y hora del partido
    cursor.execute("""
        SELECT fecha, hora
          FROM partidos
         WHERE id_partido = %s
         LIMIT 1;
    """, [partido_id])
    partido_info = cursor.fetchone()
    
    if partido_info:
        fecha_partido, hora_partido = partido_info
        
        # Verificar si el árbitro ya tiene un partido en ese horario
        cursor.execute("""
            SELECT id_partido, club_local, club_visitante
              FROM partidos
             WHERE rut = %s
               AND UPPER(digitov) = UPPER(%s)
               AND fecha = %s
               AND hora = %s
               AND id_partido != %s;
        """, [rut, dv, fecha_partido, hora_partido, partido_id])
        
        conflicto = cursor.fetchone()
        if conflicto:
            id_conflicto, local_conf, visita_conf = conflicto
            messages.error(
                request,
                f"⚠️ El árbitro ya tiene un partido asignado en ese horario: "
                f"Partido #{id_conflicto} ({local_conf} vs {visita_conf}). "
                f"Fecha: {fecha_partido}, Hora: {hora_partido}"
            )
            return redirect("asignar_partidos")
```

**Validaciones adicionales sugeridas:**
- Validar solapamiento con disponibilidad registrada
- Validar si hay partidos muy cercanos (ej: menos de 2 horas entre partidos)
- Mostrar advertencia si el árbitro tiene muchos partidos en la misma semana

---

### 2. ⚠️ Consideración del tipo de árbitro en asignación

**Impacto:** 🟡 **MEDIO** - Mejora la funcionalidad pero no es crítico

**Descripción:**
El sistema no considera el tipo de cargo arbitral (Árbitro Central, Asistente 1, Asistente 2, Cuarto Árbitro) al asignar árbitros a partidos.

**Solución propuesta:**
1. **Opción A - Validación de tipo:**
   - Al asignar, verificar el cargo del árbitro
   - Mostrar advertencia si el cargo no es adecuado
   - Permitir asignar solo árbitros con cargo "Árbitro Central" como principal

2. **Opción B - Asignación de múltiples árbitros:**
   - Modificar tabla `partidos` para incluir campos de asistentes
   - Permitir asignar Árbitro Central, Asistente 1, Asistente 2, Cuarto Árbitro
   - Validar que cada tipo de cargo sea asignado correctamente

**Código sugerido (Opción A - Validación):**
```python
# Agregar después de validar rol de árbitro (línea 826):

# Verificar cargo arbitral
with connection.cursor() as cursor:
    cursor.execute("""
        SELECT ca.nombre_cargo
          FROM cuerpo_arbitral c
          JOIN cargo_arbitral ca ON ca.id_cargo = c.id_cargo
         WHERE c.rut = %s
           AND UPPER(c.digitov) = UPPER(%s)
         LIMIT 1;
    """, [rut, dv])
    cargo_row = cursor.fetchone()
    
    if cargo_row:
        cargo = cargo_row[0]
        if cargo not in ['Árbitro Central', 'Asistente 1', 'Asistente 2', 'Cuarto Árbitro']:
            messages.warning(
                request,
                f"⚠️ El árbitro tiene cargo '{cargo}'. "
                f"Se recomienda asignar solo árbitros con cargo 'Árbitro Central' como principal."
            )
    else:
        messages.warning(
            request,
            "⚠️ El árbitro no tiene cargo arbitral asignado. "
            "Se recomienda asignar un cargo antes de asignarlo a partidos."
        )
```

---

## 🔍 OBSERVACIONES ADICIONALES

### Mejoras opcionales (no críticas):

1. **Integración disponibilidad con asignación:**
   - Actualmente la disponibilidad se registra pero NO se valida al asignar partidos
   - **Sugerencia:** Validar que el partido esté dentro de la disponibilidad del árbitro

2. **Visualización de disponibilidad en asignación:**
   - Al asignar un árbitro, mostrar su disponibilidad semanal
   - **Sugerencia:** Mostrar calendario de disponibilidad del árbitro antes de asignar

3. **Historial de asignaciones:**
   - No hay registro de quién asignó el árbitro y cuándo
   - **Sugerencia:** Agregar campos de auditoría (usuario que asignó, fecha de asignación)

4. **Notificaciones a árbitros:**
   - Los árbitros no reciben notificación cuando son asignados a un partido
   - **Sugerencia:** Implementar sistema de notificaciones (email o en-app)

---

## ✅ CONCLUSIÓN

El **Sprint 2: Gestión y Asignación de Árbitros** está **PARCIALMENTE COMPLETO** al 77%.

### Funcionalidades completadas (5/6):
- ✅ Disponibilidad semanal de árbitros
- ✅ Calendario individual por árbitro
- ✅ Edición de perfil de árbitros
- ✅ Validaciones en edición de perfil
- ⚠️ Asignación básica de árbitros (sin considerar tipo)

### Funcionalidades faltantes (1/6):
- ❌ **Validación de conflictos de horario** (CRÍTICO)

### Funcionalidades parciales (1/6):
- ⚠️ **Consideración del tipo de árbitro** (no implementado)

### Prioridad de implementación:
1. 🔴 **ALTA**: Validación de conflictos de horario (crítico para operación)
2. 🟡 **MEDIA**: Consideración del tipo de árbitro en asignación
3. 🟢 **BAJA**: Mejoras opcionales (integración disponibilidad, notificaciones, etc.)

---

*Análisis realizado el: {{ fecha_actual }}*
*Código revisado: accounts/views.py (4283 líneas), accounts/forms.py, templates/accounts/*

