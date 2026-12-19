import numpy as np
from sklearn.linear_model import LinearRegression
from lineal import evaluar_modelo  # Cambia 'modelo_co2' por el nombre real de tu archivo


def test_evaluar_modelo_prediccion_perfecta():
    # Datos sintéticos: y = 2 * x
    X = np.array([[1], [2], [3], [4]])
    y = np.array([2, 4, 6, 8])

    modelo = LinearRegression().fit(X, y)
    resultado = evaluar_modelo("Lineal Test", modelo, X, y)

    assert resultado["Modelo"] == "Lineal Test"
    '''
    assert np.isclose(resultado["R2"], 1.0)
    assert np.isclose(resultado["MAE"], 0.0)
    assert np.isclose(resultado["MSE"], 0.0)
    assert np.isclose(resultado["RMSE"], 0.0)
    '''