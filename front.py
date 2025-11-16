import flet as ft
import os
import random

# --- Lógica de Backend (Simulación de Identificación de Fisuras) ---
def analizar_imagen_y_datos(image_path, dias, temp, aspecto):
    probabilidad_fisura = random.uniform(0.1, 0.95)

    if probabilidad_fisura > 0.7:
        if dias > 90 or temp < 5:
            clasificacion = "🔴 RIESGO ALTO: Fatiga o estrés térmico grave."
            severidad = "Crítica"
        else:
            clasificacion = "🟠 Fisura Moderada Detectada"
            severidad = "Media"
    else:
        clasificacion = "🟢 Sin Fisuras Significativas"
        severidad = "Baja"

    return {
        "Clasificacion": clasificacion,
        "Severidad": severidad,
        "Recomendacion": f"Revisar la estructura de {aspecto}. Se analizaron {dias} días de contexto con una temperatura de {temp}°C."
    }

# --- Aplicación de Frontend con Flet ---
def main(page: ft.Page):
    page.title = "Identificación de Fisuras con Flet"
    page.vertical_alignment = ft.CrossAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    # si tu versión no soporta el enum, puedes usar: page.scroll = "auto"
    page.scroll = ft.ScrollMode.ADAPTIVE

    # Componentes de Entrada
    dias_input = ft.TextField(
        label="Días desde la última inspección",
        value="30",
        width=300,
        keyboard_type=ft.KeyboardType.NUMBER
    )

    temp_input = ft.Slider(
        min=-10, max=40, divisions=50, label="{value}°C", value=20, width=300
    )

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

    # Componentes de Salida
    image_display = ft.Image(src="", width=400, height=300, fit=ft.ImageFit.CONTAIN, visible=False)
    resultado_text = ft.Container(content=ft.Text("Esperando análisis...", size=16), padding=10)
    current_file_path = ft.Text("", visible=False)

    # Función para manejar la selección del archivo
    def file_picker_result(e: ft.FilePickerResultEvent):
        if e.files:
            file_path = getattr(e.files[0], "path", None)
            if not file_path:
                resultado_text.content = ft.Text(
                    "Esta vista no soporta lectura directa de archivos (sin 'path'). Ejecuta en modo escritorio.",
                    color=ft.colors.RED, size=14
                )
                image_display.visible = False
                page.update()
                return

            current_file_path.value = file_path
            image_display.src = file_path
            image_display.visible = True
            resultado_text.content = ft.Text(f"Imagen cargada: {os.path.basename(file_path)}", size=16)
            page.update()
        else:
            resultado_text.content = ft.Text("No se seleccionó ninguna imagen.", color=ft.colors.RED, size=16)
            image_display.visible = False
            page.update()

    # Inicializar el selector de archivos
    file_picker = ft.FilePicker(on_result=file_picker_result)
    page.overlay.append(file_picker)

    # Función para ejecutar el análisis
    def ejecutar_analisis(e):
        if not current_file_path.value:
            resultado_text.content = ft.Text("Por favor, cargue una imagen primero.", color=ft.colors.RED, size=16)
            page.update()
            return

        try:
            dias = int(dias_input.value)
        except ValueError:
            dias = 0

        temp = int(temp_input.value)
        aspecto = aspecto_input.value

        # Ejecutar la lógica de análisis
        resultado = analizar_imagen_y_datos(current_file_path.value, dias, temp, aspecto)

        # Mostrar resultados
        resultado_content = ft.Column([
            ft.Text("✅ Análisis Completado", weight=ft.FontWeight.BOLD, size=18),
            ft.Divider(),
            ft.Text(f"Clasificación: {resultado['Clasificacion']}", size=16),
            ft.Text(f"Severidad Estimada: {resultado['Severidad']}", size=16),
            ft.Text(f"Recomendación: {resultado['Recomendacion']}", size=16),
        ], spacing=10)

        resultado_text.content = resultado_content
        page.update()

    # --- Layout de la Aplicación ---
    page.add(
        ft.Row(
            [
                # Columna Izquierda: Carga de Imagen
                ft.Column(
                    [
                        ft.Text("Carga de Imagen", size=24, weight=ft.FontWeight.BOLD),
                        ft.Divider(),
                        ft.ElevatedButton(
                            "📂 Cargar Imagen",
                            icon="upload_file",  # reemplazo de ft.icons.UPLOAD_FILE
                            on_click=lambda _: file_picker.pick_files(
                                dialog_title="Seleccionar imagen de fisura",
                                allow_multiple=False,
                                allowed_extensions=['jpg', 'jpeg', 'png']
                            ),
                        ),
                        ft.Container(height=10),
                        image_display,
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.START,
                    spacing=20
                ),
                ft.VerticalDivider(width=1),
                # Columna Derecha: Parámetros y Resultado
                ft.Column(
                    [
                        ft.Text("Parámetros de Análisis", size=20, weight=ft.FontWeight.BOLD),
                        dias_input,
                        ft.Column([
                            ft.Text("Temperatura Ambiente:", size=14),
                            temp_input
                        ], spacing=0),
                        aspecto_input,
                        ft.Container(height=20),
                        # Botón sin MaterialState; estilo simple (si tu versión lo soporta) o por defecto
                        ft.ElevatedButton(
                            "🔬 Analizar Fisuras",
                            on_click=ejecutar_analisis,
                            icon="science",  # reemplazo de ft.icons.SCIENCE
                            # Si tu build soporta ButtonStyle simple, descomenta:
                            # style=ft.ButtonStyle(color=ft.colors.WHITE, bgcolor=ft.colors.BLUE_700)
                        ),
                        ft.Divider(),
                        ft.Text("Resultado del Análisis:", size=20, weight=ft.FontWeight.BOLD),
                        resultado_text
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.START,
                    spacing=15
                )
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=50
        )
    )

# --- Ejecución Principal ---
if __name__ == "__main__":
    # Si en tu versión no existe WEB_BROWSER, prueba ft.AppView.FLET_APP
    ft.app(target=main, view=ft.AppView.WEB_BROWSER)
