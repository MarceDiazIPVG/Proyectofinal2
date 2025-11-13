# Análisis Sprint 6: Historial, Pagos y Consultas

## 📋 Objetivo del Sprint
Consolidar los módulos del sistema, garantizando la trazabilidad completa de la información y facilitando la gestión económica y administrativa del campeonato.

---

## ✅ FUNCIONALIDADES IMPLEMENTADAS

### 1. ❌ Consulta histórica de árbitros

**Estado:** ❌ **NO IMPLEMENTADO**

**Ubicación:**
- Vista parcial: `accounts/views.py:partidos_asignados()` (líneas 1368-1414)
- Vista parcial: `accounts/views.py:actas_arbitro()` (líneas 2931-2997)
- Template: `templates/accounts/partidos_asignados.html`

**Faltante:**
- ❌ **Vista de historial completo**: No existe una vista dedicada que muestre el historial completo del árbitro
- ❌ **Participación acumulada**: No se muestran estadísticas agregadas de partidos dirigidos
- ❌ **Evaluaciones**: No existe sistema de evaluaciones de árbitros
- ❌ **Designaciones acumuladas**: No se muestra total de designaciones por período
- ❌ **Tarjetas otorgadas**: No se muestran tarjetas amarillas y rojas otorgadas por partido
- ❌ **Fase del torneo**: No se muestra la llave/fase del torneo (octavos, cuartos, semis, final)
- ❌ **Estadísticas agregadas**: No se calculan totales de:
  - Partidos dirigidos
  - Tarjetas amarillas otorgadas
  - Tarjetas rojas otorgadas
  - Partidos por fase del torneo
- ❌ **Filtros por torneo o fecha**: No hay filtros para ver historial por período o campeonato específico

**Análisis del código:**
- `partidos_asignados()` solo muestra partidos asignados al árbitro actual
- `actas_arbitro()` muestra actas redactadas, pero no incluye tarjetas ni fase del torneo
- No hay tabla o modelo para evaluaciones de árbitros
- No hay campo en `partidos` o `acta_partido` para fase del torneo

**Código relevante:**
```python
# Líneas 1378-1410: Solo muestra partidos asignados, sin estadísticas
cursor.execute("""
    SELECT DISTINCT ON (p.id_partido)
        p.id_partido, p.fecha, p.hora,
        COALESCE(p.club_local, '') AS local,
        COALESCE(p.club_visitante, '') AS visita,
        COALESCE(ca.nombre, '') AS cancha,
        COALESCE(ea.nombre_estado, p.estado) AS estado_final,
        (a.id_acta IS NOT NULL) AS tiene_acta
    FROM partidos p
    LEFT JOIN cancha ca ON ca.id_cancha = p.id_cancha
    LEFT JOIN acta_partido a ON a.id_partido = p.id_partido
    LEFT JOIN estado_acta ea ON ea.id_acta = a.id_acta
    WHERE p.rut = %s AND UPPER(p.digitov) = UPPER(%s)
    ORDER BY p.id_partido, a.id_acta DESC;
""", [rut, dv])
```

**Solución necesaria:**
1. Crear vista `historial_arbitro()` que muestre:
   - Lista de partidos dirigidos con resultados
   - Tarjetas otorgadas por partido
   - Fase del torneo (si existe campo)
   - Estadísticas agregadas
2. Agregar campo `fase_torneo` a tabla `partidos` o `acta_partido`
3. Crear tabla `evaluacion_arbitro` si se requiere sistema de evaluaciones
4. Agregar filtros por fecha y torneo

---

### 2. ⚠️ Sistema de pagos en línea

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Creación de pagos: `accounts/views.py:panel_turno()` (líneas 2024-2085)
- Confirmación: `accounts/views.py:webpay_confirm()` (líneas 4124-4232)
- Integración Webpay: `accounts/payments/webpay_plus.py`
- Modelo: `accounts/models.py:Pagos` (líneas 207-230)
- Template: `templates/payments/webpay_result.html`

**Implementado:**
- ✅ **Integración con Webpay Plus**: Sistema completo de pagos en línea
- ✅ **Creación de transacciones**: Se crean pagos asociados a partidos
- ✅ **Confirmación de pagos**: Se confirma y actualiza estado de pagos
- ✅ **Registro de pagos**: Se guardan en tabla `pagos` con:
  - Monto
  - Estado (PENDIENTE, PAGADO, ERROR)
  - Fecha de pago
  - Datos de Transbank (token, buy_order, auth_code, etc.)
- ✅ **Asociación con partidos**: Los pagos están vinculados a partidos específicos

**Faltante:**
- ❌ **Pagos por designaciones**: No se pueden crear pagos por designaciones (solo por partidos)
- ❌ **Pagos por sanciones**: No se pueden crear pagos asociados a sanciones
- ❌ **Tipos de pago diferenciados**: Aunque existe `id_tipo` en el modelo, solo se usa para Webpay
- ❌ **Pago automático al finalizar encuentro**: El pago se inicia manualmente desde panel de turno
- ❌ **Transferencia bancaria**: Solo funciona con Webpay (tarjeta), no hay transferencia directa
- ❌ **Registro de pagos en efectivo**: No hay funcionalidad para registrar pagos en efectivo

**Análisis del código:**
```python
# Líneas 2024-2055: Solo pagos por partidos
cursor.execute("""
    INSERT INTO pagos (
        monto, estado, fecha_pago, id_tipo,
        rut, digitov, id_partido
    )
    VALUES (%s, %s, NULL, %s, %s, %s, %s)
    RETURNING id_pago;
""", [monto, 'PENDIENTE', 1, rut_arbitro, dv_arbitro, partido_id])
```

**Estructura del modelo:**
```python
class Pagos(models.Model):
    id_pago = models.AutoField(primary_key=True)
    monto = models.IntegerField()
    estado = models.CharField(max_length=20, blank=True, null=True)
    fecha_pago = models.DateField(blank=True, null=True)
    id_tipo = models.ForeignKey('TipoPago', models.DO_NOTHING, db_column='id_tipo', blank=True, null=True)
    rut = models.ForeignKey('Usuario', models.DO_NOTHING, db_column='rut')
    digitov = models.CharField(max_length=1)
    id_partido = models.ForeignKey('Partidos', models.DO_NOTHING, db_column='id_partido')
    # Campos Transbank...
```

**Observaciones:**
- El modelo tiene `id_tipo` pero solo se usa para Webpay (valor 1)
- No hay campo para asociar pagos a sanciones o designaciones
- El pago se crea manualmente desde el panel de turno, no automáticamente

**Solución necesaria:**
1. Agregar campos opcionales a tabla `pagos`:
   - `id_sancion` (FK, opcional)
   - `id_designacion` (FK, opcional, si existe tabla de designaciones)
   - `metodo_pago` (texto: "webpay", "transferencia", "efectivo")
2. Crear vista para pagos por sanciones
3. Implementar registro de pagos en efectivo
4. (Opcional) Automatizar pago al finalizar encuentro

---

### 3. ⚠️ Consulta de historial de actas con filtros

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Vista árbitro: `accounts/views.py:actas_arbitro()` (líneas 2931-2997)
- Vista tribunal: `accounts/views.py:panel_tribunal()` (líneas 2628-2817)
- Templates: `templates/accounts/actas_arbitro.html`, `templates/accounts/tribunal.html`
- URLs: `/arbitros/actas/`, `/tribunal/`

**Implementado:**
- ✅ **Historial de actas del árbitro**: Vista con paginación (9 actas por página)
- ✅ **Historial de actas del tribunal**: Vista con actas pendientes y revisadas
- ✅ **Filtrado implícito por árbitro**: En vista del árbitro, solo muestra sus actas
- ✅ **Visualización de estados**: Muestra estado de cada acta
- ✅ **Información básica**: Muestra fecha, equipos, resultado, incidentes

**Faltante:**
- ❌ **Panel de administrador**: No existe vista específica para admin ver historial de actas
- ❌ **Filtros por fecha**: No hay filtros de fecha (desde/hasta) en las vistas existentes
- ❌ **Filtros por equipo**: No se puede filtrar actas por club local o visitante
- ❌ **Filtros por árbitro (admin)**: No se puede filtrar actas por árbitro específico desde admin
- ❌ **Filtros por torneo**: No existe filtro por torneo/campeonato
- ❌ **Búsqueda por texto**: No hay búsqueda por texto (equipos, incidentes, etc.)

**Análisis del código:**
```python
# Líneas 2969-2985: Solo consulta sin filtros
cursor.execute("""
    SELECT 
        a.id_acta, p.club_local, p.club_visitante, p.fecha,
        a.goles_local, a.goles_visita,
        COALESCE(a.incidentes, 'Sin incidentes') AS incidentes,
        COALESCE(ea.nombre_estado, 'Pendiente') AS estado
    FROM acta_partido a
    JOIN partidos p ON a.id_partido = p.id_partido
    LEFT JOIN estado_acta ea ON ea.id_acta = a.id_acta
    WHERE a.rut = %s AND UPPER(a.digitov) = UPPER(%s)
    ORDER BY p.fecha DESC;
""", [rut, dv])
```

**Nota:** El template `partidos_asignados.html` tiene filtros JavaScript (líneas 228-256), pero son solo del lado del cliente y no se aplican en la consulta SQL.

**Solución necesaria:**
1. Crear vista `historial_actas_admin()` para administradores
2. Agregar formulario de filtros con campos:
   - Fecha desde / hasta
   - Árbitro (select)
   - Equipo (select o texto)
   - Torneo (select)
   - Estado (select)
3. Modificar consulta SQL para incluir filtros WHERE según parámetros GET
4. Agregar paginación para resultados grandes

---

### 4. ✅ Historial de pagos

**Estado:** ✅ **COMPLETAMENTE IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:historial_pagos()` (líneas 4240-4283)
- Template: `templates/payments/historial_pagos.html`
- URL: `/pagos/historial/`
- Modelo: `accounts/models.py:Pagos` (líneas 207-230)

**Funcionalidades implementadas:**
- ✅ **Listado de pagos**: Muestra todos los pagos del usuario autenticado
- ✅ **Montos**: Muestra el monto de cada pago
- ✅ **Fechas**: Muestra fecha de pago y fecha del partido
- ✅ **Estado de transacción**: Muestra estado (PENDIENTE, PAGADO, ERROR)
- ✅ **Información del partido**: Muestra equipos y fecha del partido asociado
- ✅ **Ordenamiento**: Ordenado por fecha de pago descendente
- ✅ **Filtrado por usuario**: Solo muestra pagos del usuario autenticado

**Código relevante:**
```python
# Líneas 4250-4281: Consulta completa de historial
cursor.execute("""
    SELECT 
        pg.id_pago, pg.monto, pg.estado, pg.fecha_pago,
        pa.id_partido, pa.fecha, pa.hora,
        COALESCE(pa.club_local, '') AS local,
        COALESCE(pa.club_visitante, '') AS visita
    FROM pagos pg
    JOIN partidos pa ON pa.id_partido = pg.id_partido
    WHERE pg.rut = %s AND UPPER(pg.digitov) = UPPER(%s)
    ORDER BY pg.fecha_pago DESC, pg.id_pago DESC;
""", [rut, dv])
```

**Características:**
- ✅ Muestra información completa de cada pago
- ✅ Asociación con partidos
- ✅ Estados claros
- ✅ Formato de fecha legible

**Mejoras opcionales (no críticas):**
- Agregar filtros por fecha o estado
- Agregar exportación a Excel/CSV
- Agregar resumen de totales (monto total pagado, pendiente, etc.)

---

## 📊 RESUMEN DE CUMPLIMIENTO

| Funcionalidad | Estado | Completitud | Observaciones |
|--------------|--------|-------------|---------------|
| Consulta histórica de árbitros | ❌ | 0% | No implementado |
| Sistema de pagos en línea | ⚠️ | 60% | Solo pagos por partidos, falta designaciones y sanciones |
| Consulta de historial de actas | ⚠️ | 50% | Vistas básicas OK, falta filtros y panel admin |
| Historial de pagos | ✅ | 100% | Completamente implementado |

**Cumplimiento total del Sprint 6: ⚠️ 52%**

---

## 🔴 FUNCIONALIDADES CRÍTICAS FALTANTES

### 1. ❌ Vista de historial completo de árbitros

**Impacto:** 🔴 **ALTO** - Requerimiento explícito del sprint

**Descripción:**
No existe una vista que muestre el historial completo del árbitro con participación, evaluaciones y designaciones acumuladas.

**Solución propuesta:**
```python
# Crear nueva vista en accounts/views.py:

@role_required("Arbitro", "Administrador")
def historial_arbitro(request, rut=None, dv=None):
    """Historial completo del árbitro con estadísticas."""
    
    # Si es admin, puede ver historial de cualquier árbitro
    if request.user.has_role("Administrador") and rut and dv:
        rut_arbitro, dv_arbitro = rut, dv
    else:
        rut_arbitro, dv_arbitro = _parse_rut_from_session(request)
    
    # Filtros opcionales
    fecha_desde = request.GET.get("fecha_desde")
    fecha_hasta = request.GET.get("fecha_hasta")
    id_torneo = request.GET.get("id_torneo")
    
    with connection.cursor() as cursor:
        # 1) Partidos dirigidos con resultados y tarjetas
        query = """
            SELECT 
                p.id_partido,
                p.fecha,
                p.club_local,
                p.club_visitante,
                a.goles_local,
                a.goles_visita,
                COALESCE(a.tarjetas_amarillas, 0) AS amarillas,
                COALESCE(a.tarjetas_rojas, 0) AS rojas,
                COALESCE(t.nombre, 'N/A') AS torneo,
                COALESCE(p.fase_torneo, 'Fase regular') AS fase
            FROM partidos p
            LEFT JOIN acta_partido a ON a.id_partido = p.id_partido
            LEFT JOIN torneo t ON t.id_torneo = a.id_torneo
            WHERE p.rut = %s AND UPPER(p.digitov) = UPPER(%s)
        """
        params = [rut_arbitro, dv_arbitro]
        
        if fecha_desde:
            query += " AND p.fecha >= %s"
            params.append(fecha_desde)
        
        if fecha_hasta:
            query += " AND p.fecha <= %s"
            params.append(fecha_hasta)
        
        if id_torneo:
            query += " AND a.id_torneo = %s"
            params.append(id_torneo)
        
        query += " ORDER BY p.fecha DESC;"
        cursor.execute(query, params)
        partidos = cursor.fetchall()
        
        # 2) Estadísticas agregadas
        cursor.execute("""
            SELECT 
                COUNT(*) AS total_partidos,
                SUM(CASE WHEN a.id_acta IS NOT NULL THEN 1 ELSE 0 END) AS partidos_con_acta,
                SUM(COALESCE(a.tarjetas_amarillas, 0)) AS total_amarillas,
                SUM(COALESCE(a.tarjetas_rojas, 0)) AS total_rojas
            FROM partidos p
            LEFT JOIN acta_partido a ON a.id_partido = p.id_partido
            WHERE p.rut = %s AND UPPER(p.digitov) = UPPER(%s)
        """, [rut_arbitro, dv_arbitro])
        stats = cursor.fetchone()
        
        # 3) Evaluaciones (si existe tabla)
        evaluaciones = []
        try:
            cursor.execute("""
                SELECT fecha_evaluacion, calificacion, comentario
                FROM evaluacion_arbitro
                WHERE rut = %s AND UPPER(digitov) = UPPER(%s)
                ORDER BY fecha_evaluacion DESC
            """, [rut_arbitro, dv_arbitro])
            evaluaciones = cursor.fetchall()
        except:
            pass  # Tabla no existe aún
    
    return render(request, "accounts/historial_arbitro.html", {
        "partidos": partidos,
        "stats": stats,
        "evaluaciones": evaluaciones,
        "rut_arbitro": rut_arbitro,
        "dv_arbitro": dv_arbitro,
    })
```

**Cambios necesarios en BD:**
1. Agregar campo `fase_torneo` a tabla `partidos` (VARCHAR, opcional)
2. (Opcional) Crear tabla `evaluacion_arbitro` con campos:
   - `id_evaluacion` (PK)
   - `rut` (FK)
   - `digitov`
   - `fecha_evaluacion` (DATE)
   - `calificacion` (INTEGER, 1-10)
   - `comentario` (TEXT)

---

### 2. ❌ Panel de administrador para historial de actas con filtros

**Impacto:** 🔴 **ALTO** - Requerimiento explícito del sprint

**Descripción:**
No existe vista para que el administrador consulte historial de actas con filtros por fecha, equipo, árbitro o torneo.

**Solución propuesta:**
```python
# Crear nueva vista en accounts/views.py:

@role_required("Administrador")
def historial_actas_admin(request):
    """Panel de administrador para consultar historial de actas con filtros."""
    
    # Obtener filtros de GET
    fecha_desde = request.GET.get("fecha_desde")
    fecha_hasta = request.GET.get("fecha_hasta")
    rut_arbitro = request.GET.get("rut_arbitro")
    id_equipo = request.GET.get("id_equipo")
    id_torneo = request.GET.get("id_torneo")
    estado = request.GET.get("estado")
    
    # Construir consulta con filtros
    query = """
        SELECT 
            a.id_acta,
            p.fecha,
            p.club_local,
            p.club_visitante,
            u.nombre || ' ' || u.apellidop AS nombre_arbitro,
            a.rut AS rut_arbitro,
            a.digitov AS dv_arbitro,
            a.goles_local,
            a.goles_visita,
            COALESCE(ea.nombre_estado, 'Pendiente') AS estado,
            COALESCE(t.nombre, 'N/A') AS torneo
        FROM acta_partido a
        JOIN partidos p ON p.id_partido = a.id_partido
        LEFT JOIN usuarios u ON u.rut = a.rut AND u.digitov = a.digitov
        LEFT JOIN estado_acta ea ON ea.id_acta = a.id_acta
        LEFT JOIN torneo t ON t.id_torneo = a.id_torneo
        WHERE 1=1
    """
    params = []
    
    if fecha_desde:
        query += " AND p.fecha >= %s"
        params.append(fecha_desde)
    
    if fecha_hasta:
        query += " AND p.fecha <= %s"
        params.append(fecha_hasta)
    
    if rut_arbitro:
        query += " AND a.rut = %s AND UPPER(a.digitov) = UPPER(%s)"
        params.extend([rut_arbitro, request.GET.get("dv_arbitro", "")])
    
    if id_equipo:
        query += " AND (p.id_club_local = %s OR p.id_club_visitante = %s)"
        params.extend([id_equipo, id_equipo])
    
    if id_torneo:
        query += " AND a.id_torneo = %s"
        params.append(id_torneo)
    
    if estado:
        query += " AND ea.nombre_estado = %s"
        params.append(estado)
    
    query += " ORDER BY p.fecha DESC;"
    
    with connection.cursor() as cursor:
        cursor.execute(query, params)
        actas = cursor.fetchall()
        
        # Obtener listas para filtros
        cursor.execute("SELECT rut, digitov, nombre, apellidop FROM usuarios WHERE rut IN (SELECT DISTINCT rut FROM acta_partido);")
        arbitros = cursor.fetchall()
        
        cursor.execute("SELECT id_club, nombre FROM club ORDER BY nombre;")
        equipos = cursor.fetchall()
        
        cursor.execute("SELECT id_torneo, nombre FROM torneo ORDER BY nombre;")
        torneos = cursor.fetchall()
    
    # Paginación
    paginator = Paginator(actas, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    
    return render(request, "accounts/historial_actas_admin.html", {
        "page_obj": page_obj,
        "actas": page_obj.object_list,
        "arbitros": arbitros,
        "equipos": equipos,
        "torneos": torneos,
        "filtros": {
            "fecha_desde": fecha_desde,
            "fecha_hasta": fecha_hasta,
            "rut_arbitro": rut_arbitro,
            "id_equipo": id_equipo,
            "id_torneo": id_torneo,
            "estado": estado,
        }
    })
```

**Agregar URL:**
```python
# En core/urls.py:
path("admin/actas/historial/", role_required("Administrador")(v.historial_actas_admin), name="historial_actas_admin"),
```

---

### 3. ⚠️ Sistema de pagos para designaciones y sanciones

**Impacto:** 🟡 **MEDIO** - Mejora la funcionalidad

**Descripción:**
El sistema solo permite pagos por partidos. No se pueden crear pagos asociados a designaciones o sanciones.

**Solución propuesta:**
1. **Modificar modelo `Pagos`** para agregar campos opcionales:
```python
# Agregar a tabla pagos:
ALTER TABLE pagos ADD COLUMN id_sancion INTEGER REFERENCES sanciones(id_sancion);
ALTER TABLE pagos ADD COLUMN concepto VARCHAR(100);  -- "Partido", "Designación", "Sanción"
```

2. **Modificar vista de creación de pagos** para aceptar diferentes tipos:
```python
# En panel_turno() o nueva vista, agregar:
if accion == "crear_pago_designacion":
    # Crear pago por designación
    ...
elif accion == "crear_pago_sancion":
    # Crear pago por sanción
    ...
```

3. **Agregar formularios** en templates para crear pagos por designaciones o sanciones

---

## 🔍 OBSERVACIONES ADICIONALES

### Mejoras opcionales (no críticas):

1. **Exportación de historiales:**
   - Exportar historial de árbitros a Excel/PDF
   - Exportar historial de actas a Excel/PDF
   - Exportar historial de pagos a Excel/PDF

2. **Gráficos y estadísticas:**
   - Gráfico de partidos dirigidos por mes
   - Gráfico de tarjetas otorgadas
   - Estadísticas comparativas entre árbitros

3. **Notificaciones de pagos:**
   - Notificar al árbitro cuando se crea un pago
   - Notificar cuando el pago es confirmado
   - Recordatorios de pagos pendientes

4. **Sistema de evaluaciones:**
   - Permitir que el Tribunal evalúe árbitros
   - Mostrar promedio de evaluaciones en historial
   - Historial de evaluaciones por árbitro

---

## ✅ CONCLUSIÓN

El **Sprint 6: Historial, Pagos y Consultas** está **INCOMPLETO** al 52%.

### Funcionalidades completadas (1/4):
- ✅ Historial de pagos

### Funcionalidades parciales (2/4):
- ⚠️ Sistema de pagos en línea (solo partidos, falta designaciones y sanciones)
- ⚠️ Consulta de historial de actas (vistas básicas OK, falta filtros y panel admin)

### Funcionalidades faltantes (1/4):
- ❌ Consulta histórica de árbitros

### Prioridad de implementación:
1. 🔴 **ALTA**: Vista de historial completo de árbitros (requerimiento explícito)
2. 🔴 **ALTA**: Panel de administrador para historial de actas con filtros (requerimiento explícito)
3. 🟡 **MEDIA**: Sistema de pagos para designaciones y sanciones (mejora funcionalidad)

### Notas importantes:
- El historial de pagos está completamente implementado y funciona correctamente
- El sistema de pagos funciona bien para partidos, pero falta extenderlo a otros conceptos
- Las vistas de actas existen pero no tienen filtros avanzados
- No existe sistema de evaluaciones de árbitros
- No existe vista de historial completo de árbitros con estadísticas

---

*Análisis realizado el: {{ fecha_actual }}*
*Código revisado: accounts/views.py (4283 líneas), accounts/models.py, templates/payments/*, templates/accounts/**

