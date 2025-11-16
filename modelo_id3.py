# modelo_id3.py
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import GridSearchCV, StratifiedKFold

# Ruta de tu base de datos real
RUTA_DATASET = "C:\\Users\\luisp\\Desktop\\Semestre 5\\IA\\Unidad3\\COIL\\dataset_fisura_plastica_clasificada.csv"

# Mapas de codificación
MAP_SI_NO = {"Sí": 1, "Si": 1, "No": 0}
MAP_ASPECTO = {"Concreto": 0, "Asfalto": 1, "Metal": 2}

# El modelo se guarda en esta variable global
arbol_id3: DecisionTreeClassifier | None = None

# Las columnas de features que usaremos
FEATURES = [
    "dias_ultima_inspeccion",
    "temp_ambiente_C",
    "profundidad_mm",
    "aspecto_enc",
    "hum_enc",
    "ens_enc",
]


def _banda_profundidad(profundidad_mm: float) -> int:
    """
    (Opcional) Si quieres seguir usando bandas,
    puedes usar esta función en el sistema experto.
    """
    if profundidad_mm < 0.30:
        return 0  # microfisura
    elif profundidad_mm <= 3.0:
        return 1  # fisura
    else:
        return 2  # grieta


def cargar_dataset_desde_csv(ruta: str = RUTA_DATASET):
    """
    Carga el dataset de fisuras desde el CSV proporcionado.
    Espera columnas:
    id, dias_ultima_inspeccion, temp_ambiente_C, profundidad_mm,
    aspecto, humedad, columna_ensanchada, Clase
    """
    df = pd.read_csv(ruta)

    # Codificar variables categóricas
    df["aspecto_enc"] = df["aspecto"].map(MAP_ASPECTO)
    df["hum_enc"] = df["humedad"].map(MAP_SI_NO)
    df["ens_enc"] = df["columna_ensanchada"].map(MAP_SI_NO)

    X = df[FEATURES].values
    y = df["Clase"].values

    return X, y


def entrenar_modelo_con_fine_tuning():
    """
    Entrena el árbol de decisión ID3 (DecisionTreeClassifier con entropy)
    usando tu dataset y aplica un fine-tuning de hiperparámetros
    con GridSearchCV.
    """
    global arbol_id3
    X, y = cargar_dataset_desde_csv()

    # Definimos el espacio de búsqueda (fine-tuning)
    param_grid = {
        "max_depth": [3, 4, 5, None],
        "min_samples_split": [2, 5, 10],
        "min_samples_leaf": [1, 2, 5],
    }

    base_tree = DecisionTreeClassifier(
        criterion="entropy",
        random_state=42
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    grid = GridSearchCV(
        estimator=base_tree,
        param_grid=param_grid,
        cv=cv,
        n_jobs=None
    )

    grid.fit(X, y)

    # Mejor modelo encontrado (fine-tuned)
    arbol_id3 = grid.best_estimator_

    # (Opcional) puedes imprimir esto en consola para depurar
    print("Mejores hiperparámetros encontrados:", grid.best_params_)
    print(f"Accuracy CV (promedio): {grid.best_score_:.3f}")


def _asegurar_modelo_entrenado():
    global arbol_id3
    if arbol_id3 is None:
        entrenar_modelo_con_fine_tuning()


def predecir_clase_id3(
    dias_ultima_inspeccion: int,
    temp_ambiente_C: float,
    profundidad_mm: float,
    aspecto: str,
    tiene_humedad: str,
    columna_ensanchada: str
):
    """
    Usa el árbol de decisión (entrenado y fine-tuneado) para predecir la Clase.
    Devuelve (clase_predicha, confianza)
    """

    _asegurar_modelo_entrenado()

    aspecto_enc = MAP_ASPECTO.get(aspecto, 0)
    hum_enc = MAP_SI_NO.get(tiene_humedad, 0)
    ens_enc = MAP_SI_NO.get(columna_ensanchada, 0)

    X = np.array([[
        dias_ultima_inspeccion,
        temp_ambiente_C,
        profundidad_mm,
        aspecto_enc,
        hum_enc,
        ens_enc
    ]])

    clase_pred = arbol_id3.predict(X)[0]
    proba = float(arbol_id3.predict_proba(X)[0].max())

    return clase_pred, proba
