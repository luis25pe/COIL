import flet as ft
import os

from sklearn.tree import DecisionTreeClassifier
import numpy as np

# Definiciones de colores y símbolos, usando constantes de Flet para consistencia
COLOR_BLANCO = ft.Colors.WHITE 
COLOR_AZUL_BOTON = ft.Colors.BLUE_600 
COLOR_ROJO_ERROR = ft.Colors.RED_600 
ICONO_CARGA = "📂" 
ICONO_ANALISIS = "🔬" 


# ============================================================
#               MODELO ID3 (ÁRBOL DE DECISIÓN)
# ============================================================

# Mapas simples para convertir "Sí"/"No" a 1/0
MAP_SI_NO = {"Sí": 1, "No": 0}

# Etiquetas de salida
CLASE_SIN_FISURA = "sin_fisura"
CLASE_PLASTICA_HELADA = "plastica_helada"
CLASE_ESTRUCTURAL_COMPRESION = "estructural_compresion"

# Creamos un dataset sencillo coherente con las reglas de ingeniería:
# Feature vector = [prof_banda, humedad, ensanchamiento]
# prof_banda: 0 = micro (<0.3mm), 1 = fisura (0.3-3mm), 2 = grieta (>3mm)
X_train = []
y_train = []

# 1) Casos sin fisura significativa (microfisura sin humedad ni ensanchamiento)
for prof_band in [0]:  # microfisura
    for humedad in [0]:
        for ens in [0]:
            X_train.append([prof_band, humedad, ens])
            y_train.append(CLASE_SIN_FISURA)

# 2) Fisura plástica por heladas tempranas (humedad/manchas blancas, sin ensanchamiento)
#    tanto para fisuras como grietas
for prof_band in [1, 2]:  # fisura o grieta
    humedad = 1           # Sí
    ens = 0               # No
    X_train.append([prof_band, humedad, ens])
    y_train.append(CLASE_PLASTICA_HELADA)

# 3) Fisura estructural por compresión simple (ensanchamiento presente)
#    puede haber o no humedad, pero el ensanchamiento domina.
for prof_band in [1, 2]:  # fisura o grieta
    for humedad in [0, 1]:
        ens = 1           # Sí
        X_train.append([prof_band, humedad, ens])
        y_train.append(CLASE_ESTRUCTURAL_COMPRESION)

# Convertir a arrays de numpy
X_train = np.array(X_train)
y_train = np.array(y_train)

# Crear y entrenar el árbol (ID3 usando entropy)
arbol_id3 = DecisionTreeClassifier(criterion="entropy", random_state=42)
arbol_id3.fit(X_train, y_train)


def _banda_profundidad(profundidad_mm: float) -> int:
    """Convierte profundidad continua a banda discreta."""
    if profundidad_mm < 0.30:
        return 0  # microfisura
    elif profundidad_mm <= 3.0:
        return 1  # fisura
    else:
        return 2  # grieta


def predecir_clase_id3(profundidad_mm: float, tiene_humedad: str, columna_ensanchada: str) -> str:
    """
    Usa el árbol de decisión ID3 para predecir la clase de la fisura.
    Entrada textual (Sí/No) -> se codifica y se pasa al modelo.
    """
    prof_band = _banda_profundidad(profundidad_mm)
    h = MAP_SI_NO.get(tiene_humedad, 0)
    ens = MAP_SI_NO.get(columna_ensanchada, 0)

    X = np.array([[prof_band, h, ens]])
    clase_pred = arbol_id3.predict(X)[0]
    return clase_pred


# ============================================================
# --- Lógica de Backend (Identificación de Fisura/Grieta y Causa) ---
# ============================================================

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
        return {
            "Clasificacion": clasificacion_final,
            "Severidad": severidad,
            "Causa": causa,
            "Recomendacion": recomendacion,
            "TipoDefecto": tipo_defecto
        }
        
    # 2. Determinar tipo geométrico base
    if profundidad_mm > 3.0:
        tipo_defecto = f"⚠️ GRIETA ({profundidad_mm:.2f} mm > 3.0 mm)"
    elif profundidad_mm >= 0.30:
        tipo_defecto = f"🔍 FISURA ({profundidad_mm:.2f} mm entre 0.30 y 3.0 mm)"
    else:
        tipo_defecto = f"⚪ MICROFISURA ({profundidad_mm:.2f} mm < 0.30 mm)"

    # 3. Usar el modelo ID3 para predecir la CLASE
    clase_pred = predecir_clase_id3(profundidad_mm, tiene_humedad, columna_ensanchada)

    # 4. Traducir la clase a causa + severidad + recomendación
    if clase_pred == CLASE_SIN_FISURA:
        causa = "Sin fisura significativa / retracción superficial"
        clasificacion_final = "🟢 Sin Fisuras Significativas"
        severidad = "Baja"
        recomendacion = (
            "El patrón de entrada indica una microfisura muy superficial sin humedad ni ensanchamiento. "
            "Probable retracción o desgaste superficial. Mantener monitoreo rutinario."
        )

    elif clase_pred == CLASE_PLASTICA_HELADA:
        causa = "Fisura plástica: heladas tempranas"

        if profundidad_mm > 3.0:
            clasificacion_final = "🔴 RIESGO ALTO"
            severidad = "Alta"
            recomendacion = (
                "Se detecta una grieta profunda con presencia de humedad/manchas blancas, "
                "compatibles con daño por heladas tempranas. Se recomienda intervención inmediata "
                "y revisión del sistema de drenaje/protección ante bajas temperaturas."
            )
        elif profundidad_mm >= 0.30:
            clasificacion_final = "🟠 RIESGO MODERADO"
            severidad = "Media"
            recomendacion = (
                "Fisura con indicios de humedad/manchas blancas, "
                "compatible con fisura plástica por heladas tempranas. "
                "Mejorar condiciones de drenaje y monitorear la evolución del defecto."
            )
        else:
            clasificacion_final = "🟡 Riesgo Bajo–Medio"
            severidad = "Baja-Media"
            recomendacion = (
                "Microfisura con presencia de humedad/manchas blancas. "
                "Podría ser un inicio de fisura plástica por heladas tempranas. "
                "Se recomienda vigilancia periódica."
            )

    elif clase_pred == CLASE_ESTRUCTURAL_COMPRESION:
        causa = "Fisura estructural: compresión simple"

        if profundidad_mm > 3.0:
            clasificacion_final = "🔴 RIESGO ALTO"
            severidad = "Alta"
            recomendacion = (
                "Grieta profunda en elemento con ensanchamiento compatible con compresión simple. "
                "Esto sugiere una fisura estructural severa. Se requiere evaluación profesional "
                "y posible refuerzo estructural inmediato."
            )
        else:
            clasificacion_final = "🟠 RIESGO MODERADO - ALTO"
            severidad = "Media-Alta"
            recomendacion = (
                "Fisura en elemento con ensanchamiento compatible con compresión simple. "
                "Puede tratarse de una fisura estructural en desarrollo. "
                "Se recomienda inspección detallada y seguimiento cercano."
            )

    else:
        # Caso de seguridad por si llegara otra etiqueta (no debería)
        causa = "Clasificación desconocida"
        clasificacion_final = "⚪ Caso no reconocido"
        severidad = "N/A"
        recomendacion = "Revise los parámetros de entrada o el modelo de decisión."

    return {
        "Clasificacion": clasificacion_final,
        "Severidad": severidad,
        "Causa": causa,
        "Recomendacion": recomendacion,
        "TipoDefecto": tipo_defecto
    }


# ============================================================
# --- Aplicación de Frontend con Flet ---
# ============================================================

def main(page: ft.Page):
    page.title = "Identificación de Fisuras y Grietas con Flet (ID3)"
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
            resultado_text.content = ft.Text(
                "Error: Por favor, ingrese un valor numérico válido y positivo para Profundidad.",
                color=COLOR_ROJO_ERROR,
                size=16
            ) 
            page.update()
            return

        aspecto = aspecto_input.value
        tiene_humedad = humedad_input.value
        columna_ensanchada = ensanchamiento_input.value
        
        # Ejecutar la lógica de análisis (usando ID3)
        resultado = analizar_imagen_y_datos(
            current_file_path.value,
            aspecto,
            profundidad_mm,
            tiene_humedad,
            columna_ensanchada
        )
        
        # Mostrar resultados
        resultado_content = ft.Column([
            ft.Text("✅ Análisis Completado (ID3)", weight=ft.FontWeight.BOLD, size=18),
            ft.Divider(),
            ft.Text(f"Tipo de Defecto: {resultado['TipoDefecto']}", size=16, selectable=True), 
            ft.Text(
                f"Clasificación de Riesgo: {resultado['Clasificacion']}", 
                size=16, 
                weight=ft.FontWeight.BOLD,
                color=(
                    ft.Colors.RED_700 if '🔴' in resultado['Clasificacion'] else 
                    ft.Colors.ORANGE_500 if '🟠' in resultado['Clasificacion'] else 
                    ft.Colors.YELLOW_600 if '🟡' in resultado['Clasificacion'] else 
                    ft.Colors.GREEN_600
                )
            ),
            ft.Text(f"Severidad Estimada: {resultado['Severidad']}", size=16, selectable=True),
            ft.Text(f"Causa Probable: {resultado['Causa']}", size=16, selectable=True),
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
    columna_parametros = ft.Column(
        [
            ft.Text("Parámetros de Análisis", size=20, weight=ft.FontWeight.BOLD),
            aspecto_input,
            profundidad_mm_input, 
            humedad_input,
            ensanchamiento_input,
            ft.Container(height=20),
            ft.ElevatedButton(
                content=ft.Row([ft.Text(ICONO_ANALISIS), ft.Text("Analizar Defecto")]),
                on_click=ejecutar_analisis, 
                bgcolor=COLOR_AZUL_BOTON,
                color=COLOR_BLANCO
            ),
            ft.Divider(),
            ft.Text("Resultado del Análisis:", size=20, weight=ft.FontWeight.BOLD),
            resultado_text,
            leyenda_integrantes
        ],
        horizontal_alignment=ft.CrossAxisAlignment.START,
        spacing=15
    )
    
    columna_imagen = ft.Column(
        [
            ft.Text("Carga de Imagen", size=24, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.ElevatedButton(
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
