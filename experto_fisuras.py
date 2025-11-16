# experto_fisuras.py
from modelo_id3 import (
    predecir_clase_id3,
)


def _tipo_defecto_por_profundidad(profundidad_mm: float) -> str:
    if profundidad_mm > 3.0:
        return f"⚠️ GRIETA ({profundidad_mm:.2f} mm > 3.0 mm)"
    elif profundidad_mm >= 0.30:
        return f"🔍 FISURA ({profundidad_mm:.2f} mm entre 0.30 y 3.0 mm)"
    else:
        return f"⚪ MICROFISURA ({profundidad_mm:.2f} mm < 0.30 mm)"


def _interpretar_clase(clase: str, profundidad_mm: float) -> tuple[str, str, str, str]:
    """
    A partir de la etiqueta de Clase (B1, B2, B3, B4, C1)
    devuelve (clasificacion_final, severidad, causa, recomendacion)
    """

    # Por simplicidad, usamos el prefijo (B1, B2, B3, B4, C1)
    prefijo = clase.split()[0]

    if prefijo == "B1":
        clasificacion_final = "🟢 RIESGO BAJO (fisura plástica micro-superficial)"
        severidad = "Baja"
        causa = "Fisura plástica micro-superficial, asociada a heladas tempranas leves o retracción superficial."
        recomendacion = (
            "Defecto leve. Monitorear periódicamente, sellar fisuras finas si se incrementan "
            "y revisar condiciones de exposición (humedad, cambios de temperatura)."
        )

    elif prefijo == "B2":
        clasificacion_final = "🟡 RIESGO BAJO–MEDIO (helada temprana leve)"
        severidad = "Baja-Media"
        causa = "Fisura plástica por heladas tempranas de intensidad leve."
        recomendacion = (
            "Revisar drenaje y condiciones de curado. Aplicar sellado superficial si las fisuras "
            "se vuelven más pronunciadas y mantener vigilancia en cambios de estación."
        )

    elif prefijo == "B3":
        clasificacion_final = "🟠 RIESGO MODERADO (helada temprana moderada)"
        severidad = "Media"
        causa = "Fisura plástica por heladas tempranas moderadas."
        recomendacion = (
            "Se recomienda inspección detallada de la zona afectada, corregir problemas de drenaje "
            "y considerar reparación localizada si las fisuras evolucionan o se combinan con desprendimientos."
        )

    elif prefijo == "B4":
        clasificacion_final = "🔴 RIESGO ALTO (helada temprana severa)"
        severidad = "Alta"
        causa = "Fisura plástica por heladas tempranas severas, con daño significativo al material."
        recomendacion = (
            "Se recomienda intervención inmediata: evaluación por especialista, reparación profunda "
            "y revisión integral del sistema de protección ante bajas temperaturas."
        )

    elif prefijo == "C1":
        # Podemos ajustar según profundidad: si es muy profunda => rojo
        if profundidad_mm > 3.0:
            clasificacion_final = "🔴 RIESGO ALTO estructural (C1 compresión incipiente)"
            severidad = "Alta"
        else:
            clasificacion_final = "🟠 RIESGO MODERADO–ALTO estructural (C1 compresión incipiente)"
            severidad = "Media-Alta"

        causa = (
            "Fisura estructural incipiente por compresión simple (aplastamiento/ensanchamiento) en el elemento."
        )
        recomendacion = (
            "Es necesario realizar una evaluación estructural detallada. Se recomienda restringir cargas "
            "adicionales, documentar el progreso de la fisura y considerar refuerzo o reparación estructural."
        )

    else:
        clasificacion_final = "⚪ Caso no reconocido"
        severidad = "N/A"
        causa = "Clasificación desconocida por el sistema experto."
        recomendacion = "Verificar datos de entrada y el modelo entrenado."

    return clasificacion_final, severidad, causa, recomendacion


def analizar_defecto(
    image_path: str,
    dias_ultima_inspeccion: int,
    temp_ambiente_C: float,
    aspecto: str,
    profundidad_mm: float,
    tiene_humedad: str,
    columna_ensanchada: str,
) -> dict:
    """
    Sistema experto:
    1) Valida datos
    2) Determina tipo geométrico (microfisura, fisura, grieta)
    3) Llama al modelo ID3 (fine-tuneado) entrenado con tu BD
    4) Traduce la clase a causa/severidad/recomendación
    """

    clasificacion_final = ""
    severidad = ""
    causa = "N/A"
    recomendacion = ""
    confianza = 0.0

    # 1. Validación de la profundidad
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
            "TipoDefecto": tipo_defecto,
            "Confianza": confianza,
            "ClaseModelo": "N/A",
        }

    tipo_defecto = _tipo_defecto_por_profundidad(profundidad_mm)

    # 2. Llamar al modelo ID3 sobre tu BD real
    clase_pred, confianza = predecir_clase_id3(
        dias_ultima_inspeccion,
        temp_ambiente_C,
        profundidad_mm,
        aspecto,
        tiene_humedad,
        columna_ensanchada,
    )

    # 3. Interpretar la clase
    clasificacion_final, severidad, causa, recomendacion = _interpretar_clase(
        clase_pred,
        profundidad_mm,
    )

    return {
        "Clasificacion": clasificacion_final,
        "Severidad": severidad,
        "Causa": causa,
        "Recomendacion": recomendacion,
        "TipoDefecto": tipo_defecto,
        "Confianza": confianza,
        "ClaseModelo": clase_pred,
    }
