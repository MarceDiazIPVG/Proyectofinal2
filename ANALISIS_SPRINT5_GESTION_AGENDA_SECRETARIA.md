# Análisis Sprint 5: Gestión de Agenda Oficial y Funciones de Secretaría

## 📋 Objetivo del Sprint
Optimizar la coordinación administrativa del campeonato, centralizando la gestión documental y mejorando la comunicación interna entre los distintos roles.

---

## ✅ FUNCIONALIDADES IMPLEMENTADAS

### 1. ⚠️ Módulo de agenda oficial

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:panel_secretaria()` (líneas 3929-3956)
- Template: `templates/accounts/secretaria.html` (líneas 287-360)
- URL: `/secretaria/`
- Función auxiliar: `accounts/views.py:_parse_reunion_desc()` (líneas 3880-3902)

**Implementado:**
- ✅ **Programar reuniones**: Formulario completo con:
  - Título
  - Fecha
  - Hora
  - Lugar
  - Detalle/acuerdos
- ✅ **Eliminar reuniones**: Botón para eliminar reuniones existentes
- ✅ **Listado de reuniones**: Visualización de todas las reuniones programadas
- ✅ **Almacenamiento**: Se guardan en tabla `anuncio` con prefijo `[REUNION]`
- ✅ **Formato estructurado**: Los datos se guardan como `FECHA=...;HORA=...;LUGAR=...;DETALLE=...`

**Faltante:**
- ❌ **Modificar reuniones**: No existe funcionalidad para editar reuniones existentes
- ❌ **Solo se puede eliminar y crear nueva**: No hay botón "Editar" ni formulario de edición
- ❌ **Validación de fechas**: No valida que la fecha sea futura
- ❌ **Validación de conflictos**: No valida si hay reuniones superpuestas en fecha/hora

**Análisis del código:**
```python
# Líneas 3929-3947: Solo crear y eliminar
if accion == "crear_reunion":
    # ... crear nueva reunión
    
if accion == "eliminar_reunion":
    # ... eliminar reunión
    
# NO HAY: if accion == "modificar_reunion"
```

**Estructura de datos:**
- Las reuniones se almacenan en `anuncio` con formato:
  - `titulo`: `[REUNION] {título}`
  - `descripcion`: `FECHA={fecha};HORA={hora};LUGAR={lugar};DETALLE={detalle}`
  - `fecha_publicacion`: Fecha de creación del registro

**Solución necesaria:**
1. Agregar acción `modificar_reunion` en `panel_secretaria()`
2. Agregar botón "Editar" en el template
3. Agregar formulario de edición prellenado con datos existentes

---

### 2. ⚠️ Gestión de reuniones de dirigentes

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Misma vista: `accounts/views.py:panel_secretaria()` (líneas 3929-3947)
- Template: `templates/accounts/secretaria.html` (líneas 317-320)

**Implementado:**
- ✅ **Registro de reuniones**: Se pueden crear reuniones con título, fecha, hora, lugar
- ✅ **Campo de detalle**: Permite registrar acuerdos en el campo "Detalle / acuerdos"
- ✅ **Almacenamiento de información**: Los acuerdos se guardan en el campo `DETALLE` del formato estructurado

**Faltante:**
- ❌ **Registro de asistentes**: No existe funcionalidad para registrar quién asistió a la reunión
- ❌ **Lista de asistentes**: No hay campo o tabla para gestionar asistentes
- ❌ **Generación de actas internas**: No se generan actas formales de las reuniones
- ❌ **Formato de acta**: No hay plantilla o formato estructurado para actas
- ❌ **Asociación de asistentes**: No se puede vincular usuarios/roles a una reunión específica
- ❌ **Registro de acuerdos estructurado**: Los acuerdos se guardan como texto libre, no estructurado

**Análisis del código:**
- El campo "Detalle / acuerdos" (línea 319 del template) es un textarea libre
- No hay tabla intermedia para asistentes (ej: `reunion_asistente`)
- No hay generación de documentos PDF o formato estructurado para actas

**Estructura actual:**
```python
# Solo se guarda texto libre en DETALLE
desc = f"FECHA={fecha};HORA={hora};LUGAR={lugar};DETALLE={detalle}"
```

**Solución necesaria:**
1. Crear tabla `reunion_asistente` con campos:
   - `id_reunion` (FK a `anuncio.id_anuncio`)
   - `rut` (FK a `usuarios.rut`)
   - `digitov`
   - `rol` (opcional)
   - `asistio` (boolean)
2. Agregar formulario para seleccionar asistentes
3. Implementar generación de acta en PDF con formato estructurado
4. Agregar campos estructurados para acuerdos (lista numerada)

---

### 3. ⚠️ Gestión documental

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:panel_secretaria()` (líneas 3995-4020, 4082-4099)
- Template: `templates/accounts/secretaria.html` (líneas 441-515)
- Modelo: `accounts/models.py:Documento` (líneas 123-133)

**Implementado:**
- ✅ **Registro de documentos**: Formulario para registrar documentos con:
  - Nombre del documento
  - Tipo de documento (texto libre: "Acta", "Oficio", "Recibo", "Boleta", "Citación", etc.)
  - Referencia/ruta/glosa (campo `archivo`)
  - Club asociado (opcional)
  - Fecha de subida (automática)
- ✅ **Eliminación de documentos**: Botón para eliminar documentos
- ✅ **Listado de documentos**: Visualización de todos los documentos registrados
- ✅ **Asociación con clubes**: Permite vincular documentos a clubes específicos
- ✅ **Tipos de documentos soportados**: Mediante campo texto libre se pueden registrar:
  - Recibos
  - Boletas
  - Citaciones
  - Oficios
  - Actas
  - Cualquier otro tipo

**Faltante:**
- ❌ **Subida de archivos reales**: Solo se registra referencia/ruta, no se suben archivos físicos
- ❌ **Almacenamiento de archivos**: No hay sistema de almacenamiento de archivos (S3, local, etc.)
- ❌ **Edición de documentos**: No se pueden modificar documentos existentes
- ❌ **Validación de tipos**: No hay validación de tipos de documento permitidos
- ❌ **Metadatos adicionales**: No hay campos para número de documento, fecha de emisión, etc.

**Análisis del código:**
```python
# Líneas 3995-4011: Solo registro de referencia
cursor.execute("""
    INSERT INTO documento (nombre, tipo_documento, archivo, fecha_subida, id_club)
    VALUES (%s, %s, %s, NOW(), %s)
""", [nombre, tipo_documento or None, referencia or None, id_club])
```

**Estructura del modelo:**
```python
class Documento(models.Model):
    id_documento = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    tipo_documento = models.CharField(max_length=50, blank=True, null=True)
    archivo = models.TextField(blank=True, null=True)  # Solo referencia/ruta
    fecha_subida = models.DateField(blank=True, null=True)
    id_club = models.ForeignKey(Club, models.DO_NOTHING, db_column='id_club')
```

**Observaciones:**
- El campo `archivo` es `TextField`, lo que sugiere que se espera una ruta o URL, no un archivo binario
- No hay integración con Django `FileField` o sistema de archivos
- El comentario en el código dice "solo registro, sin archivo real" (línea 3995)

---

### 4. ⚠️ Sistema de notificaciones internas

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:panel_secretaria()` (líneas 3958-3993)
- Template: `templates/accounts/secretaria.html` (líneas 362-439)

**Implementado:**
- ✅ **Creación de notificaciones**: Formulario para crear notificaciones con:
  - Título
  - Mensaje/descripción
- ✅ **Estados de notificación**: 
  - Pendiente (`[NOTIF][PENDIENTE]`)
  - Enviada (`[NOTIF][ENVIADA]`)
- ✅ **Marcar como enviada**: Botón para cambiar estado de pendiente a enviada
- ✅ **Eliminación**: Botón para eliminar notificaciones
- ✅ **Listado**: Visualización de todas las notificaciones

**Faltante:**
- ❌ **Envío real a roles**: No hay sistema de envío real de notificaciones a usuarios específicos
- ❌ **Selección de destinatarios**: No se puede seleccionar a quién enviar la notificación
- ❌ **Notificaciones por rol**: No se pueden enviar notificaciones a roles específicos (Administrador, Árbitro, Tribunal, etc.)
- ❌ **Sistema de notificaciones en panel**: Los usuarios no ven notificaciones en sus paneles
- ❌ **Notificaciones por email**: No hay integración con sistema de emails
- ❌ **Notificaciones push**: No hay sistema de notificaciones push o en tiempo real
- ❌ **Historial de lectura**: No se registra quién leyó la notificación

**Análisis del código:**
```python
# Líneas 3973-3983: Solo cambia el prefijo del título
if accion == "enviar_notificacion":
    cursor.execute("""
        UPDATE anuncio
           SET titulo = REPLACE(titulo, '[PENDIENTE]', '[ENVIADA]')
         WHERE id_anuncio = %s
    """, [id_anuncio])
```

**Estructura actual:**
- Las notificaciones se almacenan en `anuncio` con prefijos:
  - `[NOTIF][PENDIENTE] {título}` - Pendiente de envío
  - `[NOTIF][ENVIADA] {título}` - Marcada como enviada
- No hay tabla intermedia para destinatarios
- No hay sistema de entrega real

**Solución necesaria:**
1. Crear tabla `notificacion_destinatario` con campos:
   - `id_notificacion` (FK a `anuncio.id_anuncio`)
   - `rut` (FK a `usuarios.rut`)
   - `digitov`
   - `rol` (opcional, para notificaciones por rol)
   - `leida` (boolean)
   - `fecha_lectura` (timestamp)
2. Agregar formulario para seleccionar destinatarios (usuarios o roles)
3. Implementar vista de notificaciones en paneles de usuarios
4. Agregar contador de notificaciones no leídas
5. (Opcional) Integrar con sistema de emails

---

### 5. ❌ Búsqueda y consulta de documentos

**Estado:** ❌ **NO IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:panel_secretaria()` (líneas 4082-4099)
- Template: `templates/accounts/secretaria.html` (líneas 481-514)

**Faltante:**
- ❌ **Filtros por fecha**: No hay filtros para buscar documentos por rango de fechas
- ❌ **Filtros por tipo**: No hay filtros para buscar por tipo de documento
- ❌ **Filtros por participantes**: No hay filtros para buscar por club asociado
- ❌ **Búsqueda por texto**: No hay búsqueda por nombre o contenido
- ❌ **Formulario de búsqueda**: No existe interfaz para realizar búsquedas
- ❌ **Ordenamiento avanzado**: Solo se ordena por fecha de subida descendente

**Análisis del código:**
```python
# Líneas 4082-4099: Solo listado sin filtros
cursor.execute("""
    SELECT d.id_documento, d.nombre, d.tipo_documento, d.archivo, d.fecha_subida,
           c.nombre AS club_nombre
      FROM documento d
 LEFT JOIN club c ON c.id_club = d.id_club
  ORDER BY d.fecha_subida DESC NULLS LAST, d.id_documento DESC;
""")
```

**Solución necesaria:**
1. Agregar formulario de búsqueda en el template con campos:
   - Fecha desde / hasta
   - Tipo de documento (select)
   - Club (select)
   - Nombre (texto)
2. Modificar la consulta SQL para incluir filtros WHERE según parámetros GET
3. Agregar paginación si hay muchos resultados
4. Agregar ordenamiento por columnas (fecha, tipo, nombre, club)

**Ejemplo de implementación:**
```python
# En panel_secretaria(), agregar filtros:
fecha_desde = request.GET.get("fecha_desde")
fecha_hasta = request.GET.get("fecha_hasta")
tipo_doc = request.GET.get("tipo_documento")
id_club_filtro = request.GET.get("id_club")
nombre_buscar = request.GET.get("nombre")

query = """
    SELECT d.id_documento, d.nombre, d.tipo_documento, d.archivo, d.fecha_subida,
           c.nombre AS club_nombre
      FROM documento d
 LEFT JOIN club c ON c.id_club = d.id_club
     WHERE 1=1
"""
params = []

if fecha_desde:
    query += " AND d.fecha_subida >= %s"
    params.append(fecha_desde)

if fecha_hasta:
    query += " AND d.fecha_subida <= %s"
    params.append(fecha_hasta)

if tipo_doc:
    query += " AND d.tipo_documento = %s"
    params.append(tipo_doc)

if id_club_filtro:
    query += " AND d.id_club = %s"
    params.append(id_club_filtro)

if nombre_buscar:
    query += " AND d.nombre ILIKE %s"
    params.append(f"%{nombre_buscar}%")

query += " ORDER BY d.fecha_subida DESC NULLS LAST, d.id_documento DESC;"

cursor.execute(query, params)
```

---

## 📊 RESUMEN DE CUMPLIMIENTO

| Funcionalidad | Estado | Completitud | Observaciones |
|--------------|--------|-------------|---------------|
| Módulo de agenda oficial | ⚠️ | 67% | Crear y eliminar OK, falta modificar |
| Gestión de reuniones de dirigentes | ⚠️ | 40% | Falta registro de asistentes y actas internas |
| Gestión documental | ⚠️ | 60% | Registro OK, falta subida de archivos y edición |
| Sistema de notificaciones internas | ⚠️ | 50% | Creación OK, falta envío real y destinatarios |
| Búsqueda y consulta de documentos | ❌ | 0% | No implementado |

**Cumplimiento total del Sprint 5: ⚠️ 43%**

---

## 🔴 FUNCIONALIDADES CRÍTICAS FALTANTES

### 1. ❌ Modificación de reuniones

**Impacto:** 🟡 **MEDIO** - Mejora la usabilidad

**Descripción:**
Actualmente solo se pueden crear y eliminar reuniones. No hay funcionalidad para modificar una reunión existente.

**Solución propuesta:**
```python
# Agregar en panel_secretaria(), después de "eliminar_reunion":

# 🔹 Modificar reunión
if accion == "modificar_reunion":
    id_anuncio = request.POST.get("id_anuncio")
    titulo = (request.POST.get("titulo") or "").strip()
    fecha = request.POST.get("fecha") or ""
    hora = request.POST.get("hora") or ""
    lugar = (request.POST.get("lugar") or "").strip()
    detalle = (request.POST.get("detalle") or "").strip()
    
    if not titulo or not fecha or not hora or not lugar:
        messages.error(request, "Completa título, fecha, hora y lugar.")
    else:
        desc = f"FECHA={fecha};HORA={hora};LUGAR={lugar};DETALLE={detalle}"
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE anuncio
                   SET titulo = %s,
                       descripcion = %s
                 WHERE id_anuncio = %s
            """, [f"[REUNION] {titulo}", desc, id_anuncio])
        messages.success(request, "Reunión modificada correctamente.")
    return redirect(f"{request.path}?tab=reuniones")
```

**En el template, agregar botón "Editar":**
```html
<div class="sec-item-actions">
    <button type="button" onclick="editarReunion({{ r.id }})" class="sec-btn-sm primary">Editar</button>
    <form method="post" style="margin:0;">
        {% csrf_token %}
        <input type="hidden" name="accion" value="eliminar_reunion">
        <input type="hidden" name="tab" value="reuniones">
        <input type="hidden" name="id_anuncio" value="{{ r.id }}">
        <button type="submit" class="sec-btn-sm danger">Eliminar</button>
    </form>
</div>
```

---

### 2. ❌ Registro de asistentes a reuniones

**Impacto:** 🔴 **ALTO** - Requerimiento explícito del sprint

**Descripción:**
No existe funcionalidad para registrar quién asistió a una reunión de dirigentes.

**Solución propuesta:**
1. **Crear tabla en BD:**
```sql
CREATE TABLE reunion_asistente (
    id_asistencia SERIAL PRIMARY KEY,
    id_anuncio INTEGER REFERENCES anuncio(id_anuncio),
    rut INTEGER,
    digitov VARCHAR(1),
    asistio BOOLEAN DEFAULT FALSE,
    rol VARCHAR(50),
    FOREIGN KEY (rut, digitov) REFERENCES usuarios(rut, digitov)
);
```

2. **Agregar formulario en template:**
```html
<!-- En la sección de reuniones, agregar formulario de asistentes -->
<form method="post" class="sec-form">
    {% csrf_token %}
    <input type="hidden" name="accion" value="agregar_asistente">
    <input type="hidden" name="id_anuncio" value="{{ r.id }}">
    <div class="sec-form-group">
        <label>Seleccionar asistente</label>
        <select name="rut" required>
            <option value="">-- Seleccionar --</option>
            {% for usuario in usuarios %}
                <option value="{{ usuario.rut }}">{{ usuario.nombre }} {{ usuario.apellido }}</option>
            {% endfor %}
        </select>
    </div>
    <div class="sec-form-group">
        <label>Rol en la reunión</label>
        <input type="text" name="rol" placeholder="Ej: Presidente, Secretario, etc.">
    </div>
    <button type="submit" class="sec-btn-primary">Agregar asistente</button>
</form>
```

3. **Agregar lógica en vista:**
```python
if accion == "agregar_asistente":
    id_anuncio = request.POST.get("id_anuncio")
    rut_asistente = request.POST.get("rut")
    dv_asistente = request.POST.get("digitov")
    rol = request.POST.get("rol", "").strip()
    
    with connection.cursor() as cursor:
        cursor.execute("""
            INSERT INTO reunion_asistente (id_anuncio, rut, digitov, asistio, rol)
            VALUES (%s, %s, %s, TRUE, %s)
        """, [id_anuncio, rut_asistente, dv_asistente, rol])
    
    messages.success(request, "Asistente registrado.")
    return redirect(f"{request.path}?tab=reuniones")
```

---

### 3. ❌ Generación de actas internas

**Impacto:** 🔴 **ALTO** - Requerimiento explícito del sprint

**Descripción:**
No se generan actas formales de las reuniones de dirigentes.

**Solución propuesta:**
1. **Agregar botón "Generar acta" en template**
2. **Crear vista para generar PDF:**
```python
@role_required("Secretaria")
def generar_acta_reunion(request, id_anuncio):
    """Genera un PDF con el acta de la reunión."""
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from io import BytesIO
    
    # Obtener datos de la reunión
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT titulo, descripcion, fecha_publicacion
              FROM anuncio
             WHERE id_anuncio = %s
        """, [id_anuncio])
        reunion = cursor.fetchone()
        
        cursor.execute("""
            SELECT u.nombre, u.apellidop, u.apellidom, ra.rol
              FROM reunion_asistente ra
              JOIN usuarios u ON u.rut = ra.rut AND u.digitov = ra.digitov
             WHERE ra.id_anuncio = %s AND ra.asistio = TRUE
        """, [id_anuncio])
        asistentes = cursor.fetchall()
    
    # Generar PDF
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    
    # Encabezado
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, 750, "ACTA DE REUNIÓN")
    
    # Datos de la reunión
    p.setFont("Helvetica", 12)
    info = _parse_reunion_desc(reunion[1])
    p.drawString(100, 720, f"Título: {reunion[0].replace('[REUNION]', '').strip()}")
    p.drawString(100, 700, f"Fecha: {info['fecha']}")
    p.drawString(100, 680, f"Hora: {info['hora']}")
    p.drawString(100, 660, f"Lugar: {info['lugar']}")
    
    # Asistentes
    p.setFont("Helvetica-Bold", 12)
    p.drawString(100, 630, "Asistentes:")
    y = 610
    for nombre, apellidop, apellidom, rol in asistentes:
        p.setFont("Helvetica", 10)
        texto = f"- {nombre} {apellidop} {apellidom}"
        if rol:
            texto += f" ({rol})"
        p.drawString(120, y, texto)
        y -= 20
    
    # Acuerdos
    p.setFont("Helvetica-Bold", 12)
    p.drawString(100, y - 20, "Acuerdos:")
    p.setFont("Helvetica", 10)
    acuerdos = info.get('detalle', '').split('\n')
    y -= 40
    for acuerdo in acuerdos:
        if acuerdo.strip():
            p.drawString(120, y, f"- {acuerdo.strip()}")
            y -= 20
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="acta_reunion_{id_anuncio}.pdf"'
    return response
```

---

### 4. ❌ Búsqueda y filtrado de documentos

**Impacto:** 🔴 **ALTO** - Requerimiento explícito del sprint

**Descripción:**
No existe funcionalidad para buscar o filtrar documentos por fecha, tipo o participantes.

**Solución propuesta:**
Ver sección "5. ❌ Búsqueda y consulta de documentos" más arriba para código completo.

**Resumen:**
1. Agregar formulario de búsqueda en template
2. Modificar consulta SQL para incluir filtros WHERE
3. Agregar paginación
4. Agregar ordenamiento por columnas

---

### 5. ⚠️ Sistema de notificaciones con destinatarios

**Impacto:** 🟡 **MEDIO** - Mejora la funcionalidad

**Descripción:**
Las notificaciones no se envían realmente a usuarios específicos.

**Solución propuesta:**
Ver sección "4. ⚠️ Sistema de notificaciones internas" más arriba.

**Resumen:**
1. Crear tabla `notificacion_destinatario`
2. Agregar formulario para seleccionar destinatarios
3. Implementar vista de notificaciones en paneles de usuarios
4. Agregar contador de no leídas

---

## 🔍 OBSERVACIONES ADICIONALES

### Mejoras opcionales (no críticas):

1. **Subida de archivos reales:**
   - Actualmente solo se registra referencia/ruta
   - **Sugerencia:** Integrar con Django `FileField` o sistema de almacenamiento (S3, local)

2. **Validación de tipos de documento:**
   - Actualmente es texto libre
   - **Sugerencia:** Crear tabla `tipo_documento` con tipos predefinidos

3. **Metadatos adicionales:**
   - Agregar campos para número de documento, fecha de emisión, etc.
   - **Sugerencia:** Extender modelo `Documento` con campos adicionales

4. **Notificaciones por email:**
   - Integrar con sistema de emails para enviar notificaciones
   - **Sugerencia:** Usar Django `send_mail()` o servicio de emails

5. **Calendario visual:**
   - Mostrar reuniones en calendario visual
   - **Sugerencia:** Integrar librería de calendario (FullCalendar, etc.)

---

## ✅ CONCLUSIÓN

El **Sprint 5: Gestión de Agenda Oficial y Funciones de Secretaría** está **INCOMPLETO** al 43%.

### Funcionalidades parciales (4/5):
- ⚠️ Módulo de agenda oficial (67% - falta modificar)
- ⚠️ Gestión de reuniones de dirigentes (40% - falta asistentes y actas)
- ⚠️ Gestión documental (60% - falta subida de archivos)
- ⚠️ Sistema de notificaciones internas (50% - falta envío real)

### Funcionalidades faltantes (1/5):
- ❌ Búsqueda y consulta de documentos (0%)

### Prioridad de implementación:
1. 🔴 **ALTA**: Registro de asistentes a reuniones (requerimiento explícito)
2. 🔴 **ALTA**: Generación de actas internas (requerimiento explícito)
3. 🔴 **ALTA**: Búsqueda y filtrado de documentos (requerimiento explícito)
4. 🟡 **MEDIA**: Modificación de reuniones (mejora usabilidad)
5. 🟡 **MEDIA**: Sistema de notificaciones con destinatarios (mejora funcionalidad)

### Notas importantes:
- La base está implementada pero faltan funcionalidades críticas
- El sistema de notificaciones solo cambia estados, no envía realmente
- Los documentos solo se registran, no se suben archivos reales
- Las reuniones no tienen registro de asistentes ni generación de actas
- No hay búsqueda/filtrado de documentos

---

*Análisis realizado el: {{ fecha_actual }}*
*Código revisado: accounts/views.py (4283 líneas), accounts/models.py, templates/accounts/secretaria.html*

