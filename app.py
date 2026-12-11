"""Bedienoberfläche für den KI-Profilegenerator.  Start: streamlit run app.py"""
import io
import os
import joblib
import pandas as pd
import streamlit as st

from train import build_mlp, load, loo_mae, build_linear

MODEL = "model.joblib"
DATA = "data/KI_Tabelle.xlsx"

st.set_page_config(page_title="KI-Profilegenerator", layout="wide")
st.title("KI-Profilegenerator")


@st.cache_resource
def get_model(mtime):
    return joblib.load(MODEL)


def train(path_or_file):
    X, Y = load(path_or_file)
    model = build_mlp().fit(X, Y)
    bundle = {"model": model, "inputs": list(X.columns), "outputs": list(Y.columns)}
    joblib.dump(bundle, MODEL)
    get_model.clear()
    return X, Y


if not os.path.exists(MODEL):
    with st.spinner("Kein Modell gefunden – trainiere mit der Beispieltabelle ..."):
        train(DATA)

bundle = get_model(os.path.getmtime(MODEL))
model, inputs, outputs = bundle["model"], bundle["inputs"], bundle["outputs"]

tab_one, tab_many, tab_train = st.tabs(["Einzelberechnung", "Mehrere aus Excel", "Training"])

# ---------- Einzelberechnung ----------
with tab_one:
    try:
        defaults = load(DATA)[0].iloc[0].to_dict()
    except Exception:
        defaults = {}
    st.subheader("Eingaben")
    cols = st.columns(5)
    values = {}
    for i, name in enumerate(inputs):
        values[name] = cols[i % 5].number_input(name, value=float(defaults.get(name, 0.0)), step=1.0, format="%g")

    pred = pd.Series(model.predict(pd.DataFrame([values]))[0], index=outputs).round(0)
    st.subheader("Ausgaben")
    groups = {
        "Y-Positionen (YP)": [o for o in outputs if o.startswith("YP")],
        "Y-Geschwindigkeiten (YV)": [o for o in outputs if o.startswith("YV")],
        "X-Positionen (XP)": [o for o in outputs if o.startswith("XP")],
        "X-Geschwindigkeiten (XV)": [o for o in outputs if o.startswith("XV")],
    }
    rest = [o for o in outputs if not any(o in g for g in groups.values())]
    groups["Z und Geschwindigkeiten"] = rest
    gcols = st.columns(len(groups))
    for c, (title, names) in zip(gcols, groups.items()):
        c.markdown(f"**{title}**")
        c.dataframe(pred[names].astype(int).rename("Wert").to_frame(), use_container_width=True,
                    height=38 + 35 * len(names))

    buf = io.BytesIO()
    pd.concat([pd.DataFrame([values]), pred.to_frame().T.reset_index(drop=True)], axis=1).to_excel(buf, index=False)
    st.download_button("Ergebnis als Excel herunterladen", buf.getvalue(), "ergebnis.xlsx")

# ---------- Mehrere aus Excel ----------
with tab_many:
    st.write("Excel-Datei mit den Eingabespalten hochladen "
             "(Zeile 1 = Namen; Zeile 2 = input1… darf vorhanden sein).")
    up = st.file_uploader("Excel-Datei", type=["xlsx"], key="many")
    if up:
        raw = pd.read_excel(up, header=None)
        header = list(raw.iloc[0].astype(str))
        start = 2 if str(raw.iloc[1, 0]).lower().startswith("input") else 1
        X = raw.iloc[start:].dropna(how="all")
        X.columns = header
        missing = [n for n in inputs if n not in X.columns]
        if missing:
            st.error(f"Fehlende Spalten: {', '.join(missing)}")
        else:
            X = X[inputs].astype(float).reset_index(drop=True)
            res = pd.concat([X, pd.DataFrame(model.predict(X), columns=outputs).round(0)], axis=1)
            st.dataframe(res, use_container_width=True)
            buf = io.BytesIO()
            res.to_excel(buf, index=False)
            st.download_button("Ergebnisse als Excel herunterladen", buf.getvalue(), "ergebnisse.xlsx")

# ---------- Training ----------
with tab_train:
    st.write("Neue Trainingstabelle hochladen (gleicher Aufbau wie die Original-Tabelle: "
             "Zeile 1 Namen, Zeile 2 input1…/output1…, ab Zeile 3 Daten). "
             "Ohne Upload wird die mitgelieferte Tabelle verwendet.")
    tfile = st.file_uploader("Trainingstabelle", type=["xlsx"], key="train")
    check = st.checkbox("Genauigkeit prüfen (Leave-One-Out, dauert etwas länger)", value=True)
    if st.button("Netz trainieren", type="primary"):
        if tfile:
            with open(DATA, "wb") as f:
                f.write(tfile.getvalue())
        with st.spinner("Training läuft ..."):
            X, Y = train(DATA)
            st.success(f"Fertig: {len(X)} Datensätze, {X.shape[1]} Eingaben, {Y.shape[1]} Ausgaben.")
            if check:
                rep = pd.DataFrame({"Fehler Netz (MAE)": loo_mae(build_mlp(), X, Y),
                                    "Fehler Linear (MAE)": loo_mae(build_linear(), X, Y),
                                    "Spannweite": Y.max() - Y.min()}, index=Y.columns).round(1)
                st.dataframe(rep, use_container_width=True)
        st.button("Ansicht aktualisieren")
