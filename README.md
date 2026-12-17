# LeafCure AI

LeafCure AI is a Flask web application for identifying common plant leaf diseases from an uploaded image and displaying the likely cause and suggested care.

## Important: the trained model is a separate download

The uploaded source ZIP does **not** include the trained neural-network weights. The app therefore starts and displays its homepage, but real disease predictions stay disabled until the model is added.

Expected model path and exact filename:

`models/plant_disease_recog_model_pwp.keras`

Original model download supplied by the source project:
https://drive.google.com/file/d/1Ond7UzrNOfdAXWedjlZr2sDXYU6MRBuj/view?usp=sharing

Download the model from that source, then place the file in the `models` folder. Do not rename it. Restart the app after adding it. The source code and class-description JSON cannot recreate trained weights; do not use a random model or placeholder file.

## Windows setup (recommended: Python 3.11, 64-bit)

### Option A — easiest

Double-click `run_leafcure.bat`. It creates `.venv` if needed, installs the pinned dependencies, and starts the app.

### Option B — VS Code terminal (PowerShell)

Open the folder containing `app.py`, then run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser. Keep the terminal open while using the site. Press `Ctrl+C` in the terminal to stop the server.

If PowerShell blocks environment activation, run this once in that terminal and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Dependencies

- Python 3.11
- Flask
- TensorFlow 2.18.x (Keras 3)
- NumPy 1.26+ or 2.0.x
- Pillow

## Project features

- LeafCure AI branding across the application.
- Project-relative model and data paths.
- Graceful startup when the optional model file is absent.
- JPG, JPEG and PNG uploads with an 8 MB limit.
- Safe generated upload filenames.
- User-friendly error handling for failed predictions.
- Disease names, causes and care suggestions loaded from `plant_disease.json`.

## Important note

Predictions are an initial indication, not a laboratory diagnosis. Confirm serious or spreading infections with an agriculture professional.
