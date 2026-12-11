"""Trainiert ein neuronales Netz (MLP): 10 Eingaben -> 35 Ausgaben.

Tabellenaufbau: Zeile 1 = Spaltennamen (Diameter, Height, ... SpeedUpP7),
Zeile 2 = Rolle der Spalte (input1..input10, output1..output35), danach Daten.

Aufruf:  python train.py [pfad/zur/tabelle.xlsx]
"""
import sys
import warnings
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# lbfgs meldet bei stark regularisierten Mini-Datensätzen oft harmlose Abbruchwarnungen
warnings.filterwarnings("ignore", category=UserWarning)
from sklearn.exceptions import ConvergenceWarning
warnings.filterwarnings("ignore", category=ConvergenceWarning)

XLSX = sys.argv[1] if len(sys.argv) > 1 else "data/KI_Tabelle.xlsx"
MODEL = "model.joblib"


def load(path):
    raw = pd.read_excel(path, header=None)
    names, roles = raw.iloc[0].astype(str), raw.iloc[1].astype(str).str.lower()
    data = raw.iloc[2:].dropna(how="all").astype(float).reset_index(drop=True)
    data.columns = list(names)
    inputs = [n for n, r in zip(names, roles) if r.startswith("input")]
    outputs = [n for n, r in zip(names, roles) if r.startswith("output")]
    return data[inputs], data[outputs]


def build_mlp(seed=0):
    net = MLPRegressor(
        hidden_layer_sizes=(32, 32),
        activation="tanh",
        solver="lbfgs",        # gut geeignet für sehr kleine Datensätze
        alpha=1.0,             # L2-Regularisierung gegen Überanpassung
        max_iter=5000,
        random_state=seed,
    )
    # Ein- und Ausgaben werden standardisiert, Vorhersagen automatisch zurückskaliert
    return TransformedTargetRegressor(
        regressor=make_pipeline(StandardScaler(), net),
        transformer=StandardScaler(),
    )


def build_linear():
    return TransformedTargetRegressor(
        regressor=make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        transformer=StandardScaler(),
    )


def loo_mae(model, X, Y):
    pred = cross_val_predict(model, X, Y, cv=LeaveOneOut())
    return np.abs(pred - Y.values).mean(axis=0)


if __name__ == "__main__":
    X, Y = load(XLSX)
    print(f"{len(X)} Datensätze, {X.shape[1]} Eingaben, {Y.shape[1]} Ausgaben")

    print("Leave-One-Out-Kreuzvalidierung ...")
    mae_nn = loo_mae(build_mlp(), X, Y)
    mae_lin = loo_mae(build_linear(), X, Y)
    report = pd.DataFrame({"MAE_NeuronalesNetz": mae_nn, "MAE_Linear": mae_lin,
                           "Spannweite": Y.max() - Y.min()}, index=Y.columns).round(1)
    print(report.to_string())
    print(f"\nMittlerer MAE  NN: {mae_nn.mean():.1f}   Linear: {mae_lin.mean():.1f}")

    model = build_mlp().fit(X, Y)
    joblib.dump({"model": model, "inputs": list(X.columns), "outputs": list(Y.columns)}, MODEL)
    print(f"\nModell auf allen Daten trainiert und gespeichert: {MODEL}")
