# ui_app.py
import flet as ft
import os

from experto_fisuras import analizar_defecto

COLOR_BLANCO = ft.Colors.WHITE
COLOR_AZUL_BOTON = ft.Colors.BLUE_600
COLOR_ROJO_ERROR = ft.Colors.RED_600
ICONO_CARGA = "📂"
ICONO_ANALISIS = "🔬"


def main(page: ft.Page):
    page.title = "Sistema Experto de Fisuras (ID3 + Fine-Tuning)"
    page.bgcolor = ft.Colors.BLUE_GREY_50
    page.vertical_alignment = ft.CrossAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll = ft.ScrollMode.ADAPTIVE

    # === Entradas ===
    aspecto_input = ft.Dropdown(
        label="Aspecto estructural",
        value="Concreto",
        options=[
            ft.dropdown.Option("Concreto"),
            ft.dropdown.Option("Asfalto"),
            ft.dropdown.Option("Metal"),
        ],
        width=300,
    )

    profundidad_mm_input = ft.TextField(
        label="Profundidad de defecto (mm)",
        value="1.5",
        width=300,
        keyboard_type=ft.KeyboardType.NUMBER,
    )

    dias_input = ft.TextField(
        label="Días desde la última inspección",
        value="30",
        width=300,
        keyboard_type=ft.KeyboardType.NUMBER,
    )

    temp_input = ft.TextField(
        label="Temperatura ambiente (°C)",
        value="10",
        width=300,
        keyboard_type=ft.KeyboardType.NUMBER,
    )

    humedad_input = ft.Dropdown(
        label="¿Humedad o manchas blancas en el defecto?",
        value="No",
        options=[ft.dropdown.Option("Sí"), ft.dropdown.Option("No")],
        width=300,
    )

    ensanchamiento_input = ft.Dropdown(
        label="¿Columna ensanchada en todos sus lados?",
        value="No",
        options=[ft.dropdown.Option("Sí"), ft.dropdown.Option("No")],
        width=300,
    )

    # === Salidas ===
    image_display = ft.Image(
        src="", width=400, height=300, fit=ft.ImageFit.CONTAIN, visible=False
    )
    resultado_text = ft.Container(
        content=ft.Text("Esperando análisis...", size=16),
        padding=10
    )
    current_file_path = ft.Text("", visible=False)

    # === File Picker ===
    def file_picker_result(e: ft.FilePickerResultEvent):
        if e.files:
            file_path = getattr(e.files[0], "path", None)
            if not file_path:
                resultado_text.content = ft.Text(
                    "Error: Ruta de archivo no disponible.",
                    color=COLOR_ROJO_ERROR,
                    size=16,
                )
                page.update()
                return

            current_file_path.value = file_path
            image_display.src = file_path
            image_display.visible = True
            resultado_text.content = ft.Text(
                f"Imagen cargada: {os.path.basename(file_path)}",
                size=16,
            )
            page.update()
        else:
            resultado_text.content = ft.Text(
                "No se seleccionó ninguna imagen.",
                color=COLOR_ROJO_ERROR,
                size=16,
            )
            image_display.visible = False
            page.update()

    file_picker = ft.FilePicker(on_result=file_picker_result)
    page.overlay.append(file_picker)

    # === Botón de análisis ===
    def ejecutar_analisis(e):
        if not current_file_path.value:
            resultado_text.content = ft.Text(
                "Por favor, cargue una imagen primero.",
                color=COLOR_ROJO_ERROR,
                size=16,
            )
            page.update()
            return

        # Validaciones
        try:
            profundidad_mm = float(profundidad_mm_input.value)
            if profundidad_mm < 0:
                raise ValueError()
        except ValueError:
            resultado_text.content = ft.Text(
                "Error: Ingrese una profundidad válida y positiva (mm).",
                color=COLOR_ROJO_ERROR,
                size=16,
            )
            page.update()
            return

        try:
            dias_ultima_inspeccion = int(dias_input.value)
            if dias_ultima_inspeccion < 0:
                raise ValueError()
        except ValueError:
            resultado_text.content = ft.Text(
                "Error: Ingrese un número válido de días desde la última inspección.",
                color=COLOR_ROJO_ERROR,
                size=16,
            )
            page.update()
            return

        try:
            temp_ambiente_C = float(temp_input.value)
        except ValueError:
            resultado_text.content = ft.Text(
                "Error: Ingrese una temperatura ambiente válida (°C).",
                color=COLOR_ROJO_ERROR,
                size=16,
            )
            page.update()
            return

        aspecto = aspecto_input.value
        tiene_humedad = humedad_input.value
        columna_ensanchada = ensanchamiento_input.value

        # Llamamos al sistema experto (que usa el modelo + reglas)
        resultado = analizar_defecto(
            current_file_path.value,
            dias_ultima_inspeccion,
            temp_ambiente_C,
            aspecto,
            profundidad_mm,
            tiene_humedad,
            columna_ensanchada,
        )

        confianza_pct = resultado["Confianza"] * 100.0

        resultado_content = ft.Column(
            [
                ft.Text(
                    "✅ Análisis Completado (Árbol ID3 con fine-tuning + Sistema Experto)",
                    weight=ft.FontWeight.BOLD,
                    size=18,
                ),
                ft.Divider(),
                ft.Text(
                    f"Clase según la BD: {resultado['ClaseModelo']}",
                    size=14,
                    italic=True,
                    selectable=True,
                ),
                ft.Text(
                    f"Tipo de Defecto: {resultado['TipoDefecto']}",
                    size=16,
                    selectable=True,
                ),
                ft.Text(
                    f"Clasificación de Riesgo: {resultado['Clasificacion']}",
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color=(
                        ft.Colors.RED_700
                        if "🔴" in resultado["Clasificacion"]
                        else ft.Colors.ORANGE_500
                        if "🟠" in resultado["Clasificacion"]
                        else ft.Colors.YELLOW_600
                        if "🟡" in resultado["Clasificacion"]
                        else ft.Colors.GREEN_600
                    ),
                ),
                ft.Text(
                    f"Severidad Estimada: {resultado['Severidad']}",
                    size=16,
                    selectable=True,
                ),
                ft.Text(
                    f"Causa Probable: {resultado['Causa']}",
                    size=16,
                    selectable=True,
                ),
                ft.Text(
                    f"Recomendación: {resultado['Recomendacion']}",
                    size=16,
                    selectable=True,
                ),
                ft.Text(
                    f"Confianza del modelo (probabilidad): {confianza_pct:.1f}%",
                    size=14,
                    italic=True,
                ),
            ],
            spacing=10,
        )

        resultado_text.content = resultado_content
        page.update()

    # Leyenda de integrantes
    leyenda_integrantes = ft.Column(
        [
            ft.Divider(),
            ft.Text("Desarrollado por:", size=12, weight=ft.FontWeight.BOLD),
            ft.Text(
                "Augusto Macao, Kevin Ramos, Danny Hernández, Elizabeth Dueñas",
                size=11,
            ),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.START,
        spacing=2,
    )

    # Layout
    columna_parametros = ft.Column(
        [
            ft.Text("Parámetros de Análisis", size=20, weight=ft.FontWeight.BOLD),
            aspecto_input,
            profundidad_mm_input,
            dias_input,
            temp_input,
            humedad_input,
            ensanchamiento_input,
            ft.Container(height=20),
            ft.ElevatedButton(
                content=ft.Row([ft.Text(ICONO_ANALISIS), ft.Text("Analizar Defecto")]),
                on_click=ejecutar_analisis,
                bgcolor=COLOR_AZUL_BOTON,
                color=COLOR_BLANCO,
            ),
            ft.Divider(),
            ft.Text("Resultado del Análisis:", size=20, weight=ft.FontWeight.BOLD),
            resultado_text,
            leyenda_integrantes,
        ],
        horizontal_alignment=ft.CrossAxisAlignment.START,
        spacing=15,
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
                    allowed_extensions=["jpg", "jpeg", "png"],
                ),
                bgcolor=COLOR_AZUL_BOTON,
                color=COLOR_BLANCO,
            ),
            ft.Container(height=10),
            image_display,
        ],
        horizontal_alignment=ft.CrossAxisAlignment.START,
        spacing=20,
    )

    page.add(
        ft.Row(
            [columna_parametros, ft.VerticalDivider(width=1), columna_imagen],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=50,
        )
    )


if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.FLET_APP)
