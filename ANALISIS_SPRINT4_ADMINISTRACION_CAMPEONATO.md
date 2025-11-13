# Análisis Sprint 4: Administración del Campeonato

## 📋 Objetivo del Sprint
Mantener el sistema deportivo actualizado, proporcionando información confiable y automatizada sobre los resultados, sanciones y posiciones del campeonato.

---

## ✅ FUNCIONALIDADES IMPLEMENTADAS

### 1. ⚠️ Actualización semanal de sanciones

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Registro al aprobar actas: `accounts/views.py:panel_tribunal()` (líneas 2727-2743)
- Modelo: `accounts/models.py:Sanciones` (líneas 282-292)
- Template: `templates/accounts/tribunal.html` (líneas 260-277)

**Implementado:**
- ✅ Registro de sanciones al aprobar actas
- ✅ Campos de sanción:
  - ID jugador (opcional)
  - ID club (opcional)
  - Tipo de sanción
  - Motivo
  - Fecha de incidencia (automática: CURRENT_DATE)
- ✅ Formulario en panel del Tribunal para registrar sanciones
- ✅ Visualización de sanciones en portal público (`portal_home()` líneas 3650-3679)
- ✅ Filtrado de sanciones por serie

**Faltante:**
- ❌ **Panel independiente de sanciones**: No existe formulario dedicado para registrar sanciones semanales sin estar aprobando un acta
- ❌ **Registro de cumplimiento**: No se registra si la sanción fue cumplida o no
- ❌ **Campo de cumplimiento**: La tabla `sanciones` no tiene campo para estado de cumplimiento
- ❌ **Fechas de cumplimiento**: No se registra fecha de inicio ni fecha de término de la sanción
- ❌ **Sanciones a cuerpos técnicos**: Solo se pueden sancionar jugadores y clubes, no cuerpos técnicos
- ❌ **Sanciones a árbitros**: No se pueden registrar sanciones a árbitros
- ❌ **Historial de cumplimiento**: No hay seguimiento del estado de cumplimiento de sanciones

**Análisis del código:**
```python
# Líneas 2727-2743: Solo se registra al aprobar acta
cursor.execute("""
    INSERT INTO sanciones (
        id_jugador,
        id_serie,
        id_club,
        tipo,
        motivo,
        fecha_inc
    )
    VALUES (%s, %s, %s, %s, %s, CURRENT_DATE);
""", [id_jugador, id_serie, id_club, tipo_final, motivo_final])
```

**Estructura actual de tabla `sanciones`:**
- `id_sancion` (PK)
- `tipo` (tipo de sanción)
- `fecha_inc` (fecha de incidencia)
- `motivo` (descripción)
- `id_jugador` (FK, opcional)
- `id_club` (FK, opcional)

**Falta:**
- Campo `cumplida` (boolean)
- Campo `fecha_cumplimiento` (date)
- Campo `fecha_inicio` (date)
- Campo `fecha_termino` (date)
- Campo `id_arbitro` (FK, para sancionar árbitros)
- Campo `id_cuerpo_tecnico` (FK, para sancionar cuerpos técnicos)

**Observaciones:**
- El template `tribunal.html` tiene un formulario para sanciones (líneas 260-277), pero solo funciona al aprobar actas
- No hay vista independiente para gestionar sanciones semanales
- No hay seguimiento de cumplimiento de sanciones

---

### 2. ⚠️ Actualización semanal de resultados de partidos

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Actualización automática: `accounts/views.py:redactar_acta()` (líneas 3138-3151)
- Visualización: `accounts/views.py:portal_home()` (líneas 3559-3780)

**Implementado:**
- ✅ Actualización automática de resultados mediante actas
- ✅ Registro de marcadores (goles local/visita)
- ✅ Actualización de estado del partido
- ✅ Visualización de resultados en portal público
- ✅ Datos oficiales registrados:
  - Fecha y hora del partido
  - Equipos (local vs visitante)
  - Resultado (goles)
  - Incidentes

**Faltante:**
- ❌ **Actualización manual por administrador**: No existe vista para que el administrador actualice resultados manualmente
- ❌ **Panel de actualización semanal**: No hay interfaz dedicada para actualizar resultados de la semana
- ❌ **Edición de resultados existentes**: No se pueden modificar resultados ya registrados (solo mediante actas)
- ❌ **Validación de resultados**: No hay validación de que los resultados sean coherentes (ej: no puede haber más goles que minutos de juego)

**Análisis del código:**
- Los resultados se actualizan SOLO cuando el árbitro redacta el acta
- No hay vista para que el administrador edite resultados directamente
- No hay funcionalidad de "actualización semanal" como proceso separado

**Código relevante:**
```python
# Líneas 3138-3151: Actualización solo mediante actas
cursor.execute("""
    UPDATE acta_partido
    SET goles_local = %s,
        goles_visita = %s,
        incidentes = %s,
        tarjetas_amarillas = %s,
        tarjetas_rojas = %s,
        fecha_encuentro = %s
    WHERE id_acta = %s;
""", [goles_local, goles_visita, incidentes, ...])
```

---

### 3. ✅ Automatización de tabla de posiciones

**Estado:** ✅ **COMPLETAMENTE IMPLEMENTADO**

**Ubicación:**
- Función de recálculo: `accounts/views.py:_recalcular_tabla_torneo()` (líneas 3784-3874)
- Llamada automática: `accounts/views.py:panel_tribunal()` (línea 2699)
- Visualización: `accounts/views.py:portal_home()` (líneas 3682-3771)
- Template: `templates/accounts/posiciones.html`
- Modelo: `accounts/models.py:Tablaposiciones` (líneas 306-320)

**Funcionalidades implementadas:**
- ✅ Recalculación automática al aprobar actas
- ✅ Cálculo de estadísticas:
  - Partidos jugados (PJ)
  - Partidos ganados (PG)
  - Partidos empatados (PE)
  - Partidos perdidos (PP)
  - Goles a favor (GF)
  - Goles en contra (GC)
  - Puntos (según reglamento: 3 por ganar, 1 por empatar)
- ✅ Ordenamiento según reglamento:
  - Primero por puntos
  - Luego por diferencia de goles
  - Luego por goles a favor
- ✅ Actualización en tabla `tablaposiciones`
- ✅ Visualización en portal público con filtro por serie

**Código relevante:**
```python
# Líneas 3832-3844: Cálculo de puntos según reglamento
if gl > gv:
    stats[club_local]["pg"]  += 1
    stats[club_visita]["pp"] += 1
    stats[club_local]["pts"] += 3
elif gl < gv:
    stats[club_visita]["pg"]  += 1
    stats[club_local]["pp"]   += 1
    stats[club_visita]["pts"] += 3
else:
    stats[club_local]["pe"]  += 1
    stats[club_visita]["pe"] += 1
    stats[club_local]["pts"] += 1
    stats[club_visita]["pts"] += 1
```

**Características:**
- ✅ Solo usa actas con estado "Aprobada"
- ✅ Reemplaza completamente la tabla (DELETE + INSERT)
- ✅ Transacciones atómicas para consistencia
- ✅ Manejo de valores NULL en goles

**Nota:** El requerimiento menciona "aplicando los criterios del reglamento", pero actualmente usa criterios estándar (3 puntos por ganar, 1 por empatar). Si el reglamento tiene criterios diferentes, deberían leerse desde la tabla `reglamento`.

---

### 4. ❌ Modificación de reglas del campeonato

**Estado:** ❌ **NO IMPLEMENTADO**

**Ubicación:**
- Template: `templates/accounts/reglamento_admin.html` (existe)
- Modelo: `accounts/models.py:Reglamento` (líneas 258-270)

**Faltante:**
- ❌ **Vista de administración**: No existe vista en `accounts/views.py` para gestionar reglamento
- ❌ **URL para reglamento**: No existe ruta en `core/urls.py` para acceder al reglamento
- ❌ **Formulario funcional**: El template existe pero no hay backend que lo procese
- ❌ **Creación de reglamento**: No se puede crear nuevo reglamento
- ❌ **Edición de reglamento**: No se puede editar reglamento existente
- ❌ **Gestión de versiones**: No se gestionan versiones históricas del reglamento
- ❌ **Fechas de vigencia**: Aunque el modelo tiene `fecha_vigencia` y `fecha_termino`, no se utilizan

**Estructura del modelo:**
```python
class Reglamento(models.Model):
    id_reglamento = models.AutoField(primary_key=True)
    reglas = models.TextField(blank=True, null=True)
    activo = models.BooleanField(blank=True, null=True)
    fecha_vigencia = models.DateField(blank=True, null=True)
    fecha_termino = models.DateField(blank=True, null=True)
    fecha_creacion = models.DateField(blank=True, null=True)
    rut = models.ForeignKey('Usuario', models.DO_NOTHING, db_column='rut')
    digitov = models.CharField(max_length=1)
```

**Template existente:**
- `templates/accounts/reglamento_admin.html` tiene formulario completo
- Formulario espera URL `reglamento_admin` que no existe
- Formulario permite editar reglas y marcar como activo

**Validaciones faltantes:**
- ❌ Validar que el reglamento tenga fecha de vigencia
- ❌ Validar que no haya reglamentos con fechas superpuestas
- ❌ Validar que solo un reglamento esté activo a la vez

**Solución necesaria:**
1. Crear vista `reglamento_admin()` en `accounts/views.py`
2. Agregar URL en `core/urls.py`
3. Implementar lógica de creación/edición
4. Implementar gestión de versiones
5. Validar fechas de vigencia

---

### 5. ❌ Módulo de actualización de noticias del torneo

**Estado:** ❌ **NO IMPLEMENTADO**

**Ubicación:**
- Template: `templates/accounts/noticias_admin.html` (existe)
- Modelo: `accounts/models.py:Anuncio` (líneas 34-45)
- Visualización: `accounts/views.py:portal_home()` (líneas 3610-3645)

**Faltante:**
- ❌ **Vista de administración**: No existe vista en `accounts/views.py` para gestionar noticias
- ❌ **URL para noticias**: No existe ruta en `core/urls.py` para acceder a noticias
- ❌ **Formulario funcional**: El template existe pero no hay backend que lo procese
- ❌ **Creación de noticias**: No se puede crear nueva noticia del torneo
- ❌ **Edición de noticias**: No se puede editar noticia existente
- ❌ **Eliminación de noticias**: No se puede eliminar noticia
- ❌ **Panel de administración**: No hay listado de noticias para administrar

**Estructura del modelo:**
```python
class Anuncio(models.Model):
    id_anuncio = models.AutoField(primary_key=True)
    titulo = models.CharField(max_length=100, blank=True, null=True)
    fecha_publicacion = models.DateTimeField(blank=True, null=True)
    descripcion = models.TextField(blank=True, null=True)
    id_partido = models.ForeignKey('Partidos', models.DO_NOTHING, db_column='id_partido', blank=True, null=True)
    rut = models.ForeignKey('Usuario', models.DO_NOTHING, db_column='rut')
    digitov = models.CharField(max_length=1)
```

**Template existente:**
- `templates/accounts/noticias_admin.html` tiene formulario completo
- Formulario espera URL `noticias_admin` que no existe
- Formulario permite crear noticias con título, descripción e ID de partido

**Nota:** Existe funcionalidad de notificaciones en `panel_secretaria()` (líneas 3958-3993), pero usa la tabla `anuncio` con prefijos `[NOTIF]`. El requerimiento del Sprint 4 es específico para noticias del torneo, que debería ser diferente.

**Solución necesaria:**
1. Crear vista `noticias_admin()` en `accounts/views.py`
2. Agregar URL en `core/urls.py`
3. Implementar CRUD completo (crear, leer, actualizar, eliminar)
4. Diferenciar entre noticias del torneo y notificaciones internas
5. Permitir acceso a Secretaría y Administrador

---

## 📊 RESUMEN DE CUMPLIMIENTO

| Funcionalidad | Estado | Completitud | Observaciones |
|--------------|--------|-------------|---------------|
| Actualización semanal de sanciones | ⚠️ | 40% | Solo al aprobar actas, falta panel independiente y cumplimiento |
| Actualización semanal de resultados | ⚠️ | 60% | Automática mediante actas, falta actualización manual |
| Automatización tabla de posiciones | ✅ | 100% | Completamente implementado |
| Modificación de reglas | ❌ | 0% | Template existe pero no hay vista ni URL |
| Módulo de noticias del torneo | ❌ | 0% | Template existe pero no hay vista ni URL |

**Cumplimiento total del Sprint 4: ❌ 40%**

---

## 🔴 FUNCIONALIDADES CRÍTICAS FALTANTES

### 1. ❌ Panel independiente de sanciones semanales

**Impacto:** 🔴 **ALTO** - Requerimiento explícito del sprint

**Descripción:**
El sistema solo permite registrar sanciones al aprobar actas. No hay panel dedicado para que el Tribunal registre sanciones semanales con detalle de causas, fechas, jugadores y cumplimiento.

**Solución propuesta:**
```python
# Crear nueva vista en accounts/views.py:

@role_required("Tribunal de Disciplina")
def gestionar_sanciones(request):
    """Panel para gestionar sanciones semanales del Tribunal."""
    
    if request.method == "POST":
        accion = request.POST.get("accion")
        
        if accion == "crear_sancion":
            # Crear nueva sanción
            id_jugador = request.POST.get("id_jugador")
            id_club = request.POST.get("id_club")
            id_serie = request.POST.get("id_serie")
            tipo = request.POST.get("tipo")
            motivo = request.POST.get("motivo")
            fecha_inc = request.POST.get("fecha_inc")
            fecha_inicio = request.POST.get("fecha_inicio")
            fecha_termino = request.POST.get("fecha_termino")
            
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO sanciones (
                        id_jugador, id_club, id_serie,
                        tipo, motivo, fecha_inc,
                        fecha_inicio, fecha_termino, cumplida
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, FALSE);
                """, [id_jugador, id_club, id_serie, tipo, motivo, 
                      fecha_inc, fecha_inicio, fecha_termino])
        
        elif accion == "marcar_cumplida":
            # Marcar sanción como cumplida
            id_sancion = request.POST.get("id_sancion")
            with connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE sanciones
                       SET cumplida = TRUE,
                           fecha_cumplimiento = CURRENT_DATE
                     WHERE id_sancion = %s;
                """, [id_sancion])
    
    # Listar sanciones
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT s.id_sancion, s.tipo, s.motivo, s.fecha_inc,
                   s.fecha_inicio, s.fecha_termino, s.cumplida,
                   j.nombre || ' ' || j.apellido AS jugador,
                   c.nombre AS club
              FROM sanciones s
         LEFT JOIN jugadores j ON j.rut_jugador = s.id_jugador
         LEFT JOIN club c ON c.id_club = s.id_club
          ORDER BY s.fecha_inc DESC;
        """)
        sanciones = cursor.fetchall()
    
    return render(request, "accounts/gestionar_sanciones.html", {
        "sanciones": sanciones
    })
```

**Cambios necesarios en BD:**
1. Agregar campo `cumplida` (boolean) a tabla `sanciones`
2. Agregar campo `fecha_cumplimiento` (date) a tabla `sanciones`
3. Agregar campo `fecha_inicio` (date) a tabla `sanciones`
4. Agregar campo `fecha_termino` (date) a tabla `sanciones`
5. Agregar campo `id_serie` (FK) si no existe

---

### 2. ❌ Vista de modificación de reglamento

**Impacto:** 🟡 **MEDIO** - Requerimiento explícito del sprint

**Descripción:**
Existe template pero no hay vista ni URL implementada.

**Solución propuesta:**
```python
# Crear nueva vista en accounts/views.py:

@role_required("Administrador")
def reglamento_admin(request):
    """Administración de reglamento del campeonato."""
    
    if request.method == "POST":
        reglas = request.POST.get("reglas", "").strip()
        activo = request.POST.get("activo") == "on"
        fecha_vigencia = request.POST.get("fecha_vigencia")
        
        rut, dv = _parse_rut_from_session(request)
        
        # Si hay uno activo, desactivarlo
        if activo:
            with connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE reglamento SET activo = FALSE WHERE activo = TRUE;
                """)
        
        # Crear nuevo reglamento
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO reglamento (
                    reglas, activo, fecha_vigencia,
                    fecha_creacion, rut, digitov
                )
                VALUES (%s, %s, %s, CURRENT_DATE, %s, %s);
            """, [reglas, activo, fecha_vigencia, rut, dv])
        
        messages.success(request, "Reglamento guardado correctamente.")
        return redirect("reglamento_admin")
    
    # GET: Mostrar reglamento actual
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT id_reglamento, reglas, activo, fecha_vigencia,
                   fecha_termino, fecha_creacion
              FROM reglamento
             WHERE activo = TRUE
          ORDER BY fecha_creacion DESC
             LIMIT 1;
        """)
        reglamento = cursor.fetchone()
    
    return render(request, "accounts/reglamento_admin.html", {
        "reglamento": reglamento
    })
```

**Agregar URL:**
```python
# En core/urls.py:
path("admin/reglamento/", role_required("Administrador")(v.reglamento_admin), name="reglamento_admin"),
```

---

### 3. ❌ Vista de noticias del torneo

**Impacto:** 🟡 **MEDIO** - Requerimiento explícito del sprint

**Descripción:**
Existe template pero no hay vista ni URL implementada.

**Solución propuesta:**
```python
# Crear nueva vista en accounts/views.py:

@role_required("Administrador", "Secretaria")
def noticias_admin(request):
    """Administración de noticias del torneo."""
    
    rut, dv = _parse_rut_from_session(request)
    
    if request.method == "POST":
        titulo = request.POST.get("titulo", "").strip()
        descripcion = request.POST.get("descripcion", "").strip()
        id_partido = request.POST.get("id_partido")
        
        if not titulo:
            messages.error(request, "El título es obligatorio.")
        else:
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO anuncio (
                        titulo, fecha_publicacion, descripcion,
                        id_partido, rut, digitov
                    )
                    VALUES (%s, NOW(), %s, %s, %s, %s);
                """, [titulo, descripcion, id_partido, rut, dv])
            
            messages.success(request, "Noticia publicada correctamente.")
            return redirect("noticias_admin")
    
    # GET: Listar noticias
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT id_anuncio, titulo, fecha_publicacion, descripcion, id_partido
              FROM anuncio
             WHERE titulo NOT LIKE '[REUNION]%%'
               AND titulo NOT LIKE '[NOTIF]%%'
          ORDER BY fecha_publicacion DESC;
        """)
        noticias = cursor.fetchall()
    
    return render(request, "accounts/noticias_admin.html", {
        "noticias": noticias
    })
```

**Agregar URL:**
```python
# En core/urls.py:
path("admin/noticias/", role_required("Administrador", "Secretaria")(v.noticias_admin), name="noticias_admin"),
```

**Nota:** El decorador `@role_required` necesita soportar múltiples roles. Actualmente solo acepta un rol. Se debe modificar `accounts/utils.py:role_required()` para aceptar múltiples roles.

---

### 4. ⚠️ Actualización manual de resultados

**Impacto:** 🟡 **MEDIO** - Mejora la funcionalidad

**Descripción:**
No existe vista para que el administrador actualice resultados manualmente.

**Solución propuesta:**
```python
# Crear nueva vista en accounts/views.py:

@role_required("Administrador")
def actualizar_resultados(request):
    """Panel para actualizar resultados de partidos manualmente."""
    
    if request.method == "POST":
        id_partido = request.POST.get("id_partido")
        goles_local = request.POST.get("goles_local")
        goles_visita = request.POST.get("goles_visita")
        
        # Validar y actualizar
        with connection.cursor() as cursor:
            # Actualizar acta si existe
            cursor.execute("""
                UPDATE acta_partido
                   SET goles_local = %s,
                       goles_visita = %s
                 WHERE id_partido = %s;
            """, [goles_local, goles_visita, id_partido])
            
            # Recalcular tabla de posiciones
            cursor.execute("""
                SELECT id_torneo FROM acta_partido WHERE id_partido = %s LIMIT 1;
            """, [id_partido])
            row = cursor.fetchone()
            if row:
                _recalcular_tabla_torneo(row[0])
        
        messages.success(request, "Resultado actualizado correctamente.")
        return redirect("actualizar_resultados")
    
    # GET: Listar partidos
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT p.id_partido, p.fecha, p.club_local, p.club_visitante,
                   a.goles_local, a.goles_visita
              FROM partidos p
         LEFT JOIN acta_partido a ON a.id_partido = p.id_partido
          ORDER BY p.fecha DESC;
        """)
        partidos = cursor.fetchall()
    
    return render(request, "accounts/actualizar_resultados.html", {
        "partidos": partidos
    })
```

---

## 🔍 OBSERVACIONES ADICIONALES

### Mejoras opcionales (no críticas):

1. **Historial de cambios de reglamento:**
   - No se registra quién modificó el reglamento y cuándo
   - **Sugerencia:** Agregar auditoría de cambios

2. **Notificaciones de nuevas noticias:**
   - Los usuarios no reciben notificación de nuevas noticias
   - **Sugerencia:** Implementar sistema de notificaciones

3. **Filtros en sanciones:**
   - No hay filtros para buscar sanciones por jugador, club o fecha
   - **Sugerencia:** Agregar búsqueda y filtros

4. **Exportación de datos:**
   - No se pueden exportar resultados, sanciones o posiciones
   - **Sugerencia:** Agregar exportación a Excel/CSV

---

## ✅ CONCLUSIÓN

El **Sprint 4: Administración del Campeonato** está **INCOMPLETO** al 40%.

### Funcionalidades completadas (1/5):
- ✅ Automatización de tabla de posiciones

### Funcionalidades parciales (2/5):
- ⚠️ Actualización semanal de sanciones (solo al aprobar actas)
- ⚠️ Actualización semanal de resultados (solo automática mediante actas)

### Funcionalidades faltantes (2/5):
- ❌ Modificación de reglas del campeonato
- ❌ Módulo de noticias del torneo

### Prioridad de implementación:
1. 🔴 **ALTA**: Panel independiente de sanciones semanales (requerimiento explícito)
2. 🟡 **MEDIA**: Vista de modificación de reglamento
3. 🟡 **MEDIA**: Vista de noticias del torneo
4. 🟡 **MEDIA**: Actualización manual de resultados

### Notas importantes:
- La tabla de posiciones funciona perfectamente y se actualiza automáticamente
- Las sanciones solo se pueden registrar al aprobar actas, falta panel independiente
- Los templates de reglamento y noticias existen pero no tienen backend
- El sistema necesita modificaciones en la base de datos para soportar cumplimiento de sanciones

---

*Análisis realizado el: {{ fecha_actual }}*
*Código revisado: accounts/views.py (4283 líneas), accounts/models.py, templates/accounts/*

