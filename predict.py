"""Vorhersage mit dem trainierten Netz.

Beispiele:
  python predict.py 60 240 200 80 36 15 430 180 730 100
  python predict.py --xlsx neue_eingaben.xlsx   (gleicher Tabellenaufbau, nur Input-Spalten nötig)
"""
import sys
import joblib
import pandas as pd

bundle = joblib.load("model.joblib")
model, inputs, outputs = bundle["model"], bundle["inputs"], bundle["outputs"]

if len(sys.argv) > 2 and sys.argv[1] == "--xlsx":
    raw = pd.read_excel(sys.argv[2], header=None)
    X = raw.iloc[2:].dropna(how="all").astype(float)
    X.columns = list(raw.iloc[0].astype(str))
    X = X[inputs]
else:
    vals = [float(v) for v in sys.argv[1:]]
    if len(vals) != len(inputs):
        sys.exit(f"Bitte {len(inputs)} Werte angeben: {' '.join(inputs)}")
    X = pd.DataFrame([vals], columns=inputs)

pred = pd.DataFrame(model.predict(X), columns=outputs).round(0)
print(pred.T.to_string(header=[f"Satz {i+1}" for i in range(len(pred))]))
