# KI-Profilegenerator

Neuronales Netz (Multi-Layer-Perceptron, 2×32 Neuronen, tanh), das aus 10 Eingaben
(Diameter, Height, PSpeed, AbstandTaschen, AnzahlTaschen, AbstandReihen,
KuehlofenPosition, Platte, QuerachseEndPos, Querband) 35 Ausgaben (YP0 … SpeedUpP7) vorhersagt.

## Tabellenformat
- Zeile 1: Spaltennamen
- Zeile 2: Rolle (`input1`…`input10`, `output1`…`output35`)
- ab Zeile 3: Daten

## Bedienoberfläche (empfohlen)
Windows: Doppelklick auf **`start.bat`** – installiert beim ersten Mal die Pakete und öffnet die Oberfläche im Browser.
Alternativ: `pip install -r requirements.txt` und dann `streamlit run app.py`.

Reiter:
- **Einzelberechnung** – 10 Eingaben eintippen, die 35 Ausgaben erscheinen sofort; Export als Excel.
- **Mehrere aus Excel** – Datei mit Eingabespalten hochladen, Ergebnisse ansehen und herunterladen.
- **Training** – (neue) Trainingstabelle hochladen und das Netz neu trainieren, inkl. Genauigkeitsprüfung.

## Benutzung über die Kommandozeile
```bash
pip install -r requirements.txt
python train.py data/KI_Tabelle.xlsx      # trainiert, zeigt Leave-One-Out-Fehler, speichert model.joblib
python predict.py 60 240 200 80 36 15 430 180 730 100
python predict.py --xlsx neue_eingaben.xlsx
```

## Hinweis
Mit nur 16 Trainingsdatensätzen ist die Genauigkeit begrenzt. `train.py` gibt pro Ausgabe den
mittleren absoluten Fehler (Leave-One-Out) aus, verglichen mit einem linearen Modell.
Mehr Datensätze verbessern das Netz am stärksten – einfach Zeilen in der Tabelle ergänzen und neu trainieren.
