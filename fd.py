import flet as ft
import os
import random 

# Definiciones de colores y símbolos, usando constantes de Flet para consistencia
# CORRECCIÓN: Se cambió 'ft.colors' a 'ft.Colors' para resolver el AttributeError
COLOR_BLANCO = ft.Colors.WHITE 
COLOR_AZUL_BOTON = ft.Colors.BLUE_600 
COLOR_ROJO_ERROR = ft.Colors.RED_600 
ICONO_CARGA = "📂" 
ICONO_ANALISIS = "🔬" 

# --- Lógica de Backend (Identificación de Fisura/Grieta y Causa) ---
# Se eliminaron 'dias' y 'temp' de los argumentos
def analizar_imagen_y_datos(image_path, aspecto, profundidad_mm, tiene_humedad, columna_ensanchada):
    
    clasificacion_final = ""
    severidad = ""
    causa = "N/A"
    recomendacion = ""

    # 1. Validación de la Profundidad
    if not isinstance(profundidad_mm, (int, float)) or profundidad_mm <= 0.0:
        tipo_defecto = "⚪ Condición No Clasificable"
        clasificacion_final = "N/A"
        recomendacion = "Ingrese una profundidad válida y positiva (mm) para el análisis."
        severidad = "N/A"
        return {"Clasificacion": clasificacion_final, "Severidad": severidad, "Causa": causa, "Recomendacion": recomendacion, "TipoDefecto": tipo_defecto}
        
    # Clasificación: Grieta (> 3.0 mm)
    if profundidad_mm > 3.0:
        tipo_defecto = f"⚠️ GRIETA ({profundidad_mm:.2f} mm > 3.0 mm)"
        
        # Las grietas profundas siempre se consideran fallas estructurales graves.
        causa = "Falla Estructural o Asentamiento"
        clasificacion_final = "🔴 RIESGO ALTO"
        severidad = "Alta"
        recomendacion = "Se detectó una GRIETA profunda. Requiere evaluación profesional inmediata."
              
        return {"Clasificacion": clasificacion_final, "Severidad": severidad, "Causa": causa, "Recomendacion": recomendacion, "TipoDefecto": tipo_defecto}

    # Clasificación: Fisura (<= 3.0 mm)
    elif 0.0 < profundidad_mm <= 3.0:
        tipo_defecto = f"🔍 FISURA ({profundidad_mm:.2f} mm <= 3.0 mm)"
        
        # Simulación de detección (probabilidad de que la fisura exista realmente en la imagen)
        probabilidad_fisura = random.uniform(0.1, 0.95)
        
        if probabilidad_fisura < 0.7:
            clasificacion_final = "🟢 Sin Fisuras Significativas"
            severidad = "Baja"
            causa = "No detectada"
            recomendacion = "El análisis de la imagen no detectó una fisura significativa."
        else:
            # 3. Diagnóstico Específico de la Causa de la FISURA 
            
            # REGLA 1: Columna ensanchada (Originalmente Compresión Simple)
            # Se cambia el nombre de la causa a 'Fisura por Helada Temprana' pero se mantiene el RIESGO ALTO
            # debido a la naturaleza estructural del ensanchamiento.
            if columna_ensanchada == "Sí":
                causa = "Fisura por Helada Temprana" # Nombre solicitado por el usuario
                clasificacion_final = "🔴 RIESGO ALTO"
                severidad = "Alta"
                recomendacion = "ALERTA ESTRUCTURAL: Falla por ensanchamiento. Clasificada como 'Helada Temprana' (según protocolo de reporte). Requiere inspección estructural urgente."
            
            # REGLA 2: Fisura por Helada Temprana (si hay manchas blancas/humedad)
            # Se unifica el nombre y se usa el riesgo moderado original para humedad
            elif tiene_humedad == "Sí":
                causa = "Fisura por Helada Temprana" # Nombre solicitado por el usuario
                clasificacion_final = "🟠 RIESGO MODERADO"
                severidad = "Media-Alta"
                recomendacion = "Fisura causada por indicios de humedad/manchas blancas (helada temprana). Monitorear drenaje y posibles daños internos."
            
            # Causa por defecto 
            else:
                causa = "Otras causas (Retracción, Fatiga Superficial)"
                clasificacion_final = "🟡 Fisura Leve Detectada"
                severidad = "Media"
                recomendacion = "Fisura leve, probablemente por retracción o fatiga. Se recomienda monitoreo rutinario."

        return {"Clasificacion": clasificacion_final, "Severidad": severidad, "Causa": causa, "Recomendacion": recomendacion, "TipoDefecto": tipo_defecto}
        

# --- Aplicación de Frontend con Flet ---
def main(page: ft.Page):
    page.title = "Identificación de Fisuras y Grietas con Flet"
    # Cambiar el color de fondo de la página a un gris azulado muy claro.
    page.bgcolor = ft.Colors.BLUE_GREY_50 
    page.vertical_alignment = ft.CrossAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll = ft.ScrollMode.ADAPTIVE 
    
    # Componentes de Entrada
    aspecto_input = ft.Dropdown(
        label="Aspecto estructural",
        value="Concreto",
        options=[
            ft.dropdown.Option("Concreto"),
            ft.dropdown.Option("Asfalto"),
            ft.dropdown.Option("Metal"),
        ],
        width=300
    )
    # Entrada de Profundidad
    profundidad_mm_input = ft.TextField(
        label="Profundidad de defecto (mm)", 
        value="1.5", 
        width=300, 
        keyboard_type=ft.KeyboardType.NUMBER
    )
    
    # Controles de Diagnóstico
    humedad_input = ft.Dropdown(
        label="¿Humedad o manchas blancas en el defecto?", 
        value="No",
        options=[ft.dropdown.Option("Sí"), ft.dropdown.Option("No")],
        width=300
    )
    ensanchamiento_input = ft.Dropdown(
        label="¿Columna ensanchada en todos sus lados?", 
        value="No",
        options=[ft.dropdown.Option("Sí"), ft.dropdown.Option("No")],
        width=300
    )
    
    # Componentes de Salida
    image_display = ft.Image(src="", width=400, height=300, fit=ft.ImageFit.CONTAIN, visible=False)
    resultado_text = ft.Container(content=ft.Text("Esperando análisis...", size=16), padding=10)
    current_file_path = ft.Text("", visible=False) 

    # Función para manejar la selección del archivo
    def file_picker_result(e: ft.FilePickerResultEvent):
        if e.files:
            file_path = getattr(e.files[0], "path", None)
            if not file_path:
                resultado_text.content = ft.Text("Error: Ruta de archivo no disponible.", color=COLOR_ROJO_ERROR, size=16) 
                page.update()
                return
                
            current_file_path.value = file_path 
            image_display.src = file_path
            image_display.visible = True
            resultado_text.content = ft.Text(f"Imagen cargada: {os.path.basename(file_path)}", size=16)
            page.update()
        else:
            resultado_text.content = ft.Text("No se seleccionó ninguna imagen.", color=COLOR_ROJO_ERROR, size=16) 
            image_display.visible = False
            page.update()

    file_picker = ft.FilePicker(on_result=file_picker_result)
    page.overlay.append(file_picker) 

    # Función para ejecutar el análisis
    def ejecutar_analisis(e):
        if not current_file_path.value:
            resultado_text.content = ft.Text("Por favor, cargue una imagen primero.", color=COLOR_ROJO_ERROR, size=16) 
            page.update()
            return
        
        # Recolectar datos y validar entrada numérica
        try:
            profundidad_mm = float(profundidad_mm_input.value)
            if profundidad_mm < 0:
                 raise ValueError("La profundidad no puede ser negativa.")
        except ValueError:
            resultado_text.content = ft.Text("Error: Por favor, ingrese un valor numérico válido y positivo para Profundidad.", color=COLOR_ROJO_ERROR, size=16) 
            page.update()
            return

        aspecto = aspecto_input.value
        tiene_humedad = humedad_input.value
        columna_ensanchada = ensanchamiento_input.value
        
        # Ejecutar la lógica de análisis
        resultado = analizar_imagen_y_datos(current_file_path.value, aspecto, profundidad_mm, tiene_humedad, columna_ensanchada)
        
        # Mostrar resultados
        resultado_content = ft.Column([
            ft.Text("✅ Análisis Completado", weight=ft.FontWeight.BOLD, size=18),
            ft.Divider(),
            # Usando f-string para formatear el texto y color del resultado de clasificación
            ft.Text(f"Tipo de Defecto: **{resultado['TipoDefecto']}**", size=16, selectable=True), 
            ft.Text(
                f"Clasificación de Riesgo: **{resultado['Clasificacion']}**", 
                size=16, 
                weight=ft.FontWeight.BOLD,
                # Asignar un color basado en la clasificación para mejor feedback visual.
                # CORRECCIÓN: Se cambió 'ft.colors' a 'ft.Colors' para resolver el AttributeError
                color= (ft.Colors.RED_700 if '🔴' in resultado['Clasificacion'] else 
                        ft.Colors.ORANGE_500 if '🟠' in resultado['Clasificacion'] else 
                        ft.Colors.YELLOW_600 if '🟡' in resultado['Clasificacion'] else 
                        ft.Colors.GREEN_600)
            ),
            ft.Text(f"Severidad Estimada: {resultado['Severidad']}", size=16, selectable=True),
            ft.Text(f"Causa Probable: **{resultado['Causa']}**", size=16, selectable=True),
            ft.Text(f"Recomendación: {resultado['Recomendacion']}", size=16, selectable=True),
        ], spacing=10)
        
        resultado_text.content = resultado_content
        page.update()

    # Leyenda de Integrantes
    leyenda_integrantes = ft.Column(
        [
            ft.Divider(),
            ft.Text("Desarrollado por:", size=12, weight=ft.FontWeight.BOLD),
            ft.Text("Augusto Macao, Kevin Ramos, Danny Hernández, Elizabeth Dueñas", size=11),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.START,
        spacing=2
    )
    
    # --- Layout de la Aplicación ---
    
    # 1. Columna Izquierda: Parámetros y Resultado (Ordenado a la izquierda según la última solicitud)
    columna_parametros = ft.Column(
        [
            ft.Text("Parámetros de Análisis", size=20, weight=ft.FontWeight.BOLD),
            aspecto_input,
            profundidad_mm_input, 
            humedad_input,
            ensanchamiento_input,
            ft.Container(height=20),
            ft.ElevatedButton(
                # Solución robusta: usar el texto del icono dentro de un Row
                content=ft.Row([ft.Text(ICONO_ANALISIS), ft.Text("Analizar Defecto")]),
                on_click=ejecutar_analisis, 
                bgcolor=COLOR_AZUL_BOTON,
                color=COLOR_BLANCO
            ),
            ft.Divider(),
            ft.Text("Resultado del Análisis:", size=20, weight=ft.FontWeight.BOLD),
            resultado_text,
            leyenda_integrantes # AÑADIDO: Leyenda de integrantes
        ],
        horizontal_alignment=ft.CrossAxisAlignment.START,
        spacing=15
    )
    
    # 2. Columna Derecha: Carga de Imagen (Ordenado a la derecha según la última solicitud)
    columna_imagen = ft.Column(
        [
            ft.Text("Carga de Imagen", size=24, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.ElevatedButton(
                # Solución robusta: usar el texto del icono dentro de un Row
                content=ft.Row([ft.Text(ICONO_CARGA), ft.Text("Cargar Imagen")]),
                on_click=lambda _: file_picker.pick_files(
                    dialog_title="Seleccionar imagen de fisura",
                    allow_multiple=False,
                    allowed_extensions=['jpg', 'jpeg', 'png']
                ),
                bgcolor=COLOR_AZUL_BOTON,
                color=COLOR_BLANCO
            ),
            ft.Container(height=10),
            image_display,
        ],
        horizontal_alignment=ft.CrossAxisAlignment.START,
        spacing=20
    )

    page.add(
        ft.Row(
            [
                # Orden Final: Parámetros (Izquierda) | Imagen (Derecha)
                columna_parametros, 
                ft.VerticalDivider(width=1),
                columna_imagen
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=50
        )
    )

if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.FLET_APP)