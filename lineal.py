import json
import warnings
from pathlib import Path
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LinearRegression, Ridge, RidgeCV, Lasso, LassoCV
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

warnings.filterwarnings("ignore")


# La función queda a nivel raíz para poder importarla fácilmente
def evaluar_modelo(nombre, modelo, X_te, y_te):
    y_pred = modelo.predict(X_te)
    return {
        "Modelo": nombre,
        "R2": r2_score(y_te, y_pred),
        "MAE": mean_absolute_error(y_te, y_pred),
        "MSE": mean_squared_error(y_te, y_pred),
        "RMSE": np.sqrt(mean_squared_error(y_te, y_pred)),
    }


def main():
    ruta = Path(__file__).resolve().parent / "data" / "FuelConsumptionCo2.csv"

    # 1. Carga y limpieza de datos
    df = pd.read_csv(ruta)

    columnas_categoricas = ["MAKE", "MODEL", "VEHICLECLASS", "TRANSMISSION", "FUELTYPE"]
    df = df.drop(columns=columnas_categoricas, errors="ignore")

    df.dropna(inplace=True)
    df.drop_duplicates(inplace=True)

    columnas_constantes = [col for col in df.columns if df[col].nunique() <= 1]
    if columnas_constantes:
        print(f"Columnas constantes eliminadas: {columnas_constantes}")
        df.drop(columns=columnas_constantes, inplace=True)

    print(f"Dimensiones finales del dataset: {df.shape}")
    print(f"Total de valores nulos restantes: {df.isnull().sum().sum()}")

    # 2. Separación de variables y división train / test
    X = df.drop(columns=["CO2EMISSIONS"])
    y = df["CO2EMISSIONS"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.30, random_state=1
    )

    # 3. Definición y entrenamiento de modelos
    alpha_range_ridge = np.logspace(-4, 2, 100)

    modelos = {
        "Regresión Lineal Múltiple": LinearRegression(),
        "Ridge (alpha=0.1)": make_pipeline(StandardScaler(), Ridge(alpha=0.1)),
        "RidgeCV (óptimo)": make_pipeline(
            StandardScaler(),
            RidgeCV(alphas=alpha_range_ridge, scoring="neg_mean_squared_error"),
        ),
        "Lasso (alpha=0.001)": make_pipeline(
            StandardScaler(), Lasso(alpha=0.001, max_iter=10000)
        ),
        "LassoCV (óptimo)": make_pipeline(
            StandardScaler(), LassoCV(n_alphas=100, random_state=1, max_iter=10000)
        ),
    }

    resultados = []
    for nombre, modelo in modelos.items():
        modelo.fit(X_train, y_train)
        resultados.append(evaluar_modelo(nombre, modelo, X_test, y_test))

    # 4. Tabla comparativa de métricas
    df_resultados = pd.DataFrame(resultados).sort_values(by="R2", ascending=False)
    print("\nComparación de modelos:")
    print(df_resultados.to_string(index=False))

    # 5. Inspección de alphas óptimos y coeficientes
    ridge_cv_step = modelos["RidgeCV (óptimo)"].named_steps["ridgecv"]
    lasso_cv_step = modelos["LassoCV (óptimo)"].named_steps["lassocv"]

    print(f"\nAlpha óptimo RidgeCV: {ridge_cv_step.alpha_:.6f}")
    print(f"Alpha óptimo LassoCV: {lasso_cv_step.alpha_:.6f}")

    df_coefs = pd.DataFrame({
        "Variable": X.columns,
        "Linear (sin escalar)": modelos["Regresión Lineal Múltiple"].coef_,
        "RidgeCV (escalado)": ridge_cv_step.coef_,
        "LassoCV (escalado)": lasso_cv_step.coef_,
    })
    print("\nCoeficientes por modelo:")
    print(df_coefs.to_string(index=False))

    # 6. Pronóstico para el perfil de un vehículo nuevo
    nuevo_vehiculo = pd.DataFrame([{
        "ENGINESIZE": 2.4,
        "CYLINDERS": 4,
        "FUELCONSUMPTION_CITY": 9.9,
        "FUELCONSUMPTION_HWY": 7.0,
        "FUELCONSUMPTION_COMB": 8.6,
        "FUELCONSUMPTION_COMB_MPG": 33,
    }])

    # Asegurar el mismo orden y columnas que usó el modelo al entrenar
    nuevo_vehiculo = nuevo_vehiculo.reindex(columns=X.columns, fill_value=0)

    # Usar el pipeline completo para que aplique el StandardScaler automáticamente
    modelo_final = modelos["RidgeCV (óptimo)"]
    prediccion = float(modelo_final.predict(nuevo_vehiculo)[0])

    # 7. Guardar resultado del perfil y métricas en reports/ para Build Artifacts
    directorio_artifacts = Path(__file__).resolve().parent / "reports"
    directorio_artifacts.mkdir(parents=True, exist_ok=True)

    resumen = {
        "perfil_evaluado": nuevo_vehiculo.to_dict(orient="records")[0],
        "modelo_utilizado": "RidgeCV (óptimo)",
        "prediccion_co2": round(prediccion, 2),
        "interpretacion": f"Emisiones estimadas de CO2: {prediccion:.2f} g/km",
        "metricas_modelos": df_resultados.to_dict(orient="records"),
    }

    with open(directorio_artifacts / "coef_optimos.json", "w", encoding="utf-8") as f:
        json.dump(df_coefs.to_dict(orient="records"), f, indent=4, ensure_ascii=False)
    
    print(f"\nPredicción guardada en: {directorio_artifacts / 'coef_optimos.json'}")
    

    with open(directorio_artifacts / "resultado_prediccion.json", "w", encoding="utf-8") as f:
        json.dump(resumen, f, indent=4, ensure_ascii=False)

    print(f"\nPredicción guardada en: {directorio_artifacts / 'resultado_prediccion.json'}")
    return prediccion, df_coefs


if __name__ == "__main__":
    main()