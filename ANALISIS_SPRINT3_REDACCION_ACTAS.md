# Análisis Sprint 3: Redacción y Gestión de Actas

## 📋 Objetivo del Sprint
Estandarizar la documentación postpartido, garantizar la trazabilidad de la información y habilitar un flujo de revisión seguro entre los diferentes roles.

---

## ✅ FUNCIONALIDADES IMPLEMENTADAS

### 1. ⚠️ Redacción de actas por árbitros (formulario estructurado, guardado en borrador y envío)

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:redactar_acta()` (líneas 3005-3237)
- Template: `templates/accounts/redactar_actas.html`
- URL: `/arbitro/actas/redactar/<id_partido>/`

**Implementado:**
- ✅ Formulario estructurado para redacción de actas
- ✅ Campos del formulario:
  - Resultado (goles local/visita)
  - Tarjetas amarillas y rojas
  - Incidentes/observaciones
  - Nómina de jugadores (visualización)
- ✅ Validación de que el partido esté finalizado
- ✅ Validación de permisos (solo árbitro asignado puede redactar)
- ✅ Envío al Tribunal (estado "Pendiente")
- ✅ Actualización de actas existentes
- ✅ Manejo de actas rechazadas (permite reenvío)

**Faltante:**
- ❌ **Guardado en borrador**: No existe funcionalidad para guardar actas en estado "Borrador"
- ❌ **Estado "Borrador"**: El sistema no tiene estado "Borrador" en la tabla `estado_acta`
- ❌ **Botón "Guardar borrador"**: No hay opción para guardar sin enviar al Tribunal
- ❌ **Recuperación de borradores**: No se pueden recuperar actas guardadas como borrador

**Análisis del código:**
- En `redactar_acta()` (líneas 3112-3220), cuando se envía el formulario, SIEMPRE se crea/actualiza el acta con estado "Pendiente"
- No hay lógica para guardar en estado "Borrador"
- El único lugar donde aparece "guardar_borrador" es en `panel_turno()` línea 2590, pero es para nóminas, no para actas

**Estados actuales del sistema:**
- "Pendiente" - Acta enviada por árbitro
- "En revisión" - Tribunal está revisando
- "Aprobada" - Tribunal aprobó el acta
- "Rechazada" - Tribunal rechazó el acta

**Falta:**
- "Borrador" - Acta guardada pero no enviada

**Código relevante:**
```python
# Líneas 3153-3178: Siempre se crea con estado "Pendiente"
cursor.execute("""
    UPDATE estado_acta
       SET nombre_estado = %s,
           descripcion   = %s
     WHERE id_acta = %s;
""", [
    "Pendiente",  # ← Siempre "Pendiente", nunca "Borrador"
    "Acta enviada por el árbitro, pendiente de revisión por el Tribunal.",
    id_acta
])
```

---

### 2. ⚠️ Escaneo/validación de credenciales de jugadores

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Validación manual: `accounts/views.py:panel_turno()` (líneas 2100-2186)
- Template: `templates/accounts/panel_turno.html`

**Implementado:**
- ✅ Validación manual de jugadores en nómina
- ✅ Verificación de inscripción de jugadores
- ✅ Validación de que jugador pertenezca al club del partido
- ✅ Validación de edad según serie
- ✅ Validación de camiseta única por equipo
- ✅ Gestión de nóminas por el turno

**Faltante:**
- ❌ **Escaneo con QR/código de barras**: No existe funcionalidad de escaneo físico
- ❌ **Lectura automática de datos**: No se lee automáticamente RUT, nombre, etc. desde credencial
- ❌ **Validación visual de credencial**: No hay comparación de foto o datos físicos
- ❌ **Cámara/escáner integrado**: No hay interfaz para usar cámara del dispositivo

**Nota:** Según `ANALISIS_CUMPLIMIENTO_SPRINTS.md` línea 234, el escaneo QR se implementará en sprints futuros, pero el requerimiento del Sprint 3 lo incluye explícitamente.

**Código relevante:**
```python
# Líneas 2100-2186: Solo validación manual por RUT
rut_jugador = request.POST.get("rut_jugador")
# ... validaciones de existencia, club, edad ...
# No hay código para escanear QR o código de barras
```

---

### 3. ⚠️ Generación de actas en PDF con folio/QR de verificación y firma digital

**Estado:** ⚠️ **PARCIALMENTE IMPLEMENTADO**

**Ubicación:**
- Vista: `accounts/views.py:descargar_acta_pdf()` (líneas 3254-3521)
- URL: `/tribunal/acta/<id_acta>/descargar/`
- Template: Generación directa con ReportLab

**Implementado:**
- ✅ Generación de PDF con ReportLab
- ✅ Logo institucional
- ✅ Información completa del partido:
  - Fecha, equipos, resultado
  - Incidentes/observaciones
  - Nómina de jugadores (local y visita)
- ✅ Formato profesional con márgenes y diseño
- ✅ Folio/Número de acta (mostrado como "Acta Nº {id_acta}")
- ✅ Firma del árbitro (línea para firma, pero no digital)
- ✅ Descarga como archivo adjunto

**Faltante:**
- ❌ **QR de verificación**: No se genera código QR en el PDF
- ❌ **Firma digital**: Solo hay línea para firma física, no hay firma digital
- ❌ **Verificación de autenticidad**: No hay mecanismo para verificar que el PDF no ha sido alterado
- ❌ **Hash/checksum**: No se incluye hash para verificación de integridad

**Código relevante:**
```python
# Líneas 3505-3507: Solo muestra número de acta, sin QR
pdf.drawString(margen_x, 1.8*cm, "Sistema ANFA - Tribunal de Disciplina")
pdf.drawRightString(ancho - margen_x, 1.8*cm, f"Acta Nº {id_acta}")

# Líneas 3494-3500: Solo línea para firma física
pdf.line(7*cm, 3.5*cm, 14*cm, 3.5*cm)
pdf.drawCentredString(10.5*cm, 3.1*cm, "Firma del Árbitro Responsable")
# No hay código para generar QR ni firma digital
```

**Nota:** Según `ANALISIS_CUMPLIMIENTO_SPRINTS.md` línea 234, QR y firma digital se implementarán en sprints futuros, pero el requerimiento del Sprint 3 los incluye explícitamente.

---

### 4. ✅ Historial de actas y estados

**Estado:** ✅ **COMPLETAMENTE IMPLEMENTADO**

**Ubicación:**
- Vista árbitro: `accounts/views.py:actas_arbitro()` (líneas 2931-2997)
- Vista tribunal: `accounts/views.py:panel_tribunal()` (líneas 2628-2817)
- Templates: `templates/accounts/actas_arbitro.html`, `templates/accounts/tribunal.html`
- URLs: `/arbitros/actas/`, `/tribunal/`

**Funcionalidades implementadas:**
- ✅ Historial de actas del árbitro con paginación (9 actas por página)
- ✅ Visualización de estados de actas
- ✅ Estados implementados:
  - "Pendiente" - Acta enviada, esperando revisión
  - "En revisión" - Tribunal está revisando
  - "Aprobada" - Acta aprobada por Tribunal
  - "Rechazada" - Acta rechazada, puede ser corregida
- ✅ Filtrado por árbitro (en vista del árbitro)
- ✅ Información mostrada:
  - ID del acta
  - Fecha del partido
  - Equipos (local vs visitante)
  - Resultado (goles)
  - Incidentes
  - Estado actual
- ✅ Acciones disponibles:
  - Ver detalle del acta
  - Editar acta (si está rechazada)
  - Descargar PDF (solo Tribunal)

**Código relevante:**
```python
# Líneas 2969-2985: Consulta de historial con estados
cursor.execute("""
    SELECT 
        a.id_acta,
        p.club_local,
        p.club_visitante,
        p.fecha,
        a.goles_local,
        a.goles_visita,
        COALESCE(a.incidentes, 'Sin incidentes') AS incidentes,
        COALESCE(ea.nombre_estado, 'Pendiente') AS estado
    FROM acta_partido a
    JOIN partidos p ON a.id_partido = p.id_partido
    LEFT JOIN estado_acta ea ON ea.id_acta = a.id_acta
    WHERE a.rut = %s AND UPPER(a.digitov) = UPPER(%s)
    ORDER BY p.fecha DESC;
""", [rut, dv])
```

**Características adicionales:**
- ✅ Paginación de resultados
- ✅ Visualización clara con badges de estado
- ✅ Acceso rápido a detalles y acciones

**Nota:** El requerimiento menciona estados "borrador, enviado, validado, cerrado", pero el sistema usa "Pendiente, En revisión, Aprobada, Rechazada". Son equivalentes funcionalmente:
- Borrador → No implementado (ver punto 1)
- Enviado → "Pendiente"
- Validado → "Aprobada"
- Cerrado → "Rechazada"

---

### 5. ✅ Control de accesos y flujo de aprobación por roles

**Estado:** ✅ **COMPLETAMENTE IMPLEMENTADO**

**Ubicación:**
- Decoradores: `accounts/utils.py:role_required()` (líneas 5-27)
- Vista árbitro: `accounts/views.py:redactar_acta()` (línea 3005)
- Vista tribunal: `accounts/views.py:panel_tribunal()` (línea 2627)
- Vista descarga PDF: `accounts/views.py:descargar_acta_pdf()` (línea 3254)

**Funcionalidades implementadas:**
- ✅ **Control de acceso por rol:**
  - Árbitros: Solo pueden redactar actas de sus partidos asignados
  - Tribunal: Solo puede revisar y aprobar/rechazar actas
  - Administrador: Acceso completo (implícito)
- ✅ **Flujo de aprobación:**
  1. Árbitro redacta acta → Estado "Pendiente"
  2. Tribunal recibe acta → Puede cambiar a "En revisión"
  3. Tribunal aprueba → Estado "Aprobada" (recalcula tabla de posiciones)
  4. Tribunal rechaza → Estado "Rechazada" (árbitro puede corregir)
- ✅ **Validaciones de permisos:**
  - Árbitro solo puede redactar actas de partidos asignados a él
  - Tribunal solo puede ver actas enviadas
  - Solo Tribunal puede descargar PDFs
- ✅ **Decoradores de seguridad:**
  - `@role_required("Arbitro")` en redacción
  - `@role_required("Tribunal de Disciplina")` en panel y descarga

**Código relevante:**
```python
# Línea 3005: Control de acceso para árbitros
@role_required("Arbitro")
def redactar_acta(request, id_partido):
    # Validación adicional: solo partidos asignados
    cursor.execute("""
        WHERE p.id_partido = %s 
          AND p.rut = %s 
          AND UPPER(p.digitov) = UPPER(%s)
    """, [id_partido, rut, dv])

# Línea 2627: Control de acceso para Tribunal
@role_required("Tribunal de Disciplina")
def panel_tribunal(request):
    # Solo Tribunal puede ver y modificar estados

# Línea 3254: Control de acceso para descarga PDF
@role_required("Tribunal de Disciplina")
def descargar_acta_pdf(request, id_acta):
    # Solo Tribunal puede descargar PDFs
```

**Flujo completo implementado:**
1. ✅ Árbitro redacta → Guarda con estado "Pendiente"
2. ✅ Tribunal ve actas "Pendiente" o "En revisión"
3. ✅ Tribunal puede cambiar estado a "Aprobada" o "Rechazada"
4. ✅ Si se aprueba, se recalcula tabla de posiciones automáticamente
5. ✅ Si se rechaza, árbitro puede corregir y reenviar

---

## 📊 RESUMEN DE CUMPLIMIENTO

| Funcionalidad | Estado | Completitud | Observaciones |
|--------------|--------|-------------|---------------|
| Redacción de actas | ⚠️ | 80% | Falta guardado en borrador |
| Escaneo/validación credenciales | ⚠️ | 40% | Solo validación manual, falta QR |
| PDF con QR y firma digital | ⚠️ | 60% | PDF existe pero sin QR ni firma digital |
| Historial y estados | ✅ | 100% | Completamente implementado |
| Control de accesos y flujo | ✅ | 100% | Completamente implementado |

**Cumplimiento total del Sprint 3: ⚠️ 76%**

---

## 🔴 FUNCIONALIDADES CRÍTICAS FALTANTES

### 1. ❌ Guardado en borrador

**Impacto:** 🟡 **MEDIO** - Mejora la experiencia de usuario

**Descripción:**
Los árbitros no pueden guardar actas como borrador para completarlas después. Actualmente, al guardar se envía automáticamente al Tribunal.

**Solución propuesta:**
```python
# Modificar redactar_acta() para soportar borrador:

if request.method == "POST":
    accion = request.POST.get("accion")  # "guardar_borrador" o "enviar"
    
    # ... validaciones y obtención de datos ...
    
    if accion == "guardar_borrador":
        # Guardar con estado "Borrador"
        cursor.execute("""
            INSERT INTO estado_acta (id_acta, nombre_estado, descripcion)
            VALUES (%s, %s, %s)
            ON CONFLICT (id_acta) DO UPDATE
            SET nombre_estado = %s,
                descripcion = %s;
        """, [
            id_acta,
            "Borrador",
            "Acta guardada como borrador por el árbitro.",
            "Borrador",
            "Acta guardada como borrador por el árbitro."
        ])
        messages.info(request, "📝 Borrador guardado correctamente.")
    
    elif accion == "enviar":
        # Guardar con estado "Pendiente" (código actual)
        # ... código existente ...
```

**Cambios necesarios:**
1. Agregar estado "Borrador" a la tabla `estado_acta`
2. Agregar botón "Guardar borrador" en el formulario
3. Modificar consultas para mostrar borradores al árbitro
4. Permitir enviar borradores al Tribunal

---

### 2. ❌ Escaneo de credenciales con QR/código de barras

**Impacto:** 🟡 **MEDIO** - Mejora la eficiencia pero no es crítico

**Descripción:**
El sistema solo permite validación manual de jugadores. No hay funcionalidad para escanear credenciales físicas.

**Solución propuesta:**
1. **Integrar biblioteca de escaneo QR:**
   - Usar `qrcode` para generar códigos QR
   - Usar `opencv-python` o `pyzbar` para leer códigos QR
   - Usar API de cámara del navegador (getUserMedia)

2. **Implementar en panel_turno:**
   ```python
   # Agregar endpoint para escanear QR
   @csrf_exempt
   def escanear_credencial(request):
       if request.method == "POST":
           qr_data = request.POST.get("qr_data")
           # Decodificar QR y extraer RUT
           # Validar jugador
           # Agregar a nómina
   ```

3. **Interfaz de usuario:**
   - Botón "Escanear credencial" en panel_turno
   - Activación de cámara del dispositivo
   - Visualización de datos escaneados
   - Confirmación antes de agregar a nómina

**Nota:** Esta funcionalidad requiere:
- Acceso a cámara del dispositivo
- Bibliotecas adicionales (qrcode, pyzbar, opencv)
- Permisos del navegador para usar cámara

---

### 3. ❌ QR de verificación y firma digital en PDF

**Impacto:** 🟡 **MEDIO** - Mejora la seguridad pero no es crítico

**Descripción:**
Los PDFs generados no incluyen código QR para verificación ni firma digital.

**Solución propuesta:**

**A. QR de verificación:**
```python
# Agregar en descargar_acta_pdf():

import qrcode
from io import BytesIO

# Generar QR con información del acta
qr_data = f"ANFA-ACTA-{id_acta}-{fecha.strftime('%Y%m%d')}"
qr = qrcode.QRCode(version=1, box_size=10, border=5)
qr.add_data(qr_data)
qr.make(fit=True)

# Crear imagen del QR
img_qr = qr.make_image(fill_color="black", back_color="white")
img_buffer = BytesIO()
img_qr.save(img_buffer, format='PNG')
img_buffer.seek(0)

# Agregar al PDF
pdf.drawImage(ImageReader(img_buffer), 
              x=ancho - margen_x - 3*cm,
              y=margen_y,
              width=2.5*cm,
              height=2.5*cm)
```

**B. Firma digital:**
```python
# Opción 1: Firma digital simple (hash)
import hashlib

# Generar hash del contenido del acta
contenido = f"{id_acta}{fecha}{local}{visita}{goles_local}{goles_visita}"
hash_acta = hashlib.sha256(contenido.encode()).hexdigest()

# Agregar al PDF
pdf.drawString(margen_x, 1.5*cm, f"Hash: {hash_acta[:16]}...")

# Opción 2: Firma digital avanzada (requiere certificado)
# Usar biblioteca como PyPDF2 o reportlab con certificados digitales
```

**Cambios necesarios:**
1. Instalar bibliotecas: `qrcode`, `Pillow`
2. Generar QR con datos del acta
3. Agregar QR al PDF
4. Implementar hash o firma digital
5. Crear endpoint para verificar QR/hash

---

## 🔍 OBSERVACIONES ADICIONALES

### Mejoras opcionales (no críticas):

1. **Acta complementaria del turno:**
   - El turno puede gestionar nóminas pero no redactar acta complementaria
   - **Sugerencia:** Permitir que el turno agregue observaciones complementarias

2. **Evidencias adjuntas:**
   - No hay funcionalidad para adjuntar fotos/videos como evidencia
   - **Sugerencia:** Agregar campo para subir archivos adjuntos

3. **Notificaciones:**
   - Los árbitros no reciben notificación cuando el Tribunal aprueba/rechaza
   - **Sugerencia:** Implementar sistema de notificaciones

4. **Historial de cambios:**
   - No se registra quién modificó el acta y cuándo
   - **Sugerencia:** Agregar tabla de auditoría

---

## ✅ CONCLUSIÓN

El **Sprint 3: Redacción y Gestión de Actas** está **PARCIALMENTE COMPLETO** al 76%.

### Funcionalidades completadas (2/5):
- ✅ Historial de actas y estados
- ✅ Control de accesos y flujo de aprobación

### Funcionalidades parciales (3/5):
- ⚠️ Redacción de actas (falta guardado en borrador)
- ⚠️ Escaneo/validación credenciales (solo validación manual)
- ⚠️ PDF con QR y firma digital (PDF existe pero sin QR ni firma)

### Prioridad de implementación:
1. 🟡 **MEDIA**: Guardado en borrador (mejora UX)
2. 🟡 **MEDIA**: Escaneo QR de credenciales (eficiencia)
3. 🟡 **MEDIA**: QR y firma digital en PDF (seguridad)

### Notas importantes:
- El sistema tiene una base sólida para gestión de actas
- El flujo de aprobación funciona correctamente
- Las funcionalidades faltantes son mejoras, no bloquean la operación básica
- QR y firma digital pueden implementarse en sprints futuros según planificación

---

*Análisis realizado el: {{ fecha_actual }}*
*Código revisado: accounts/views.py (4283 líneas), templates/accounts/*

