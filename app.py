"""LeafCure AI - plant leaf disease recognition web application."""
from __future__ import annotations
import json, os, tempfile, uuid
from pathlib import Path
from flask import Flask, flash, redirect, render_template, request, send_from_directory, url_for

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "plant_disease_recog_model_pwp.keras"
DATA_PATH = BASE_DIR / "plant_disease.json"
UPLOAD_DIR = BASE_DIR / "uploadimages"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
MAX_UPLOAD_BYTES = 8 * 1024 * 1024

app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY", "leafcure-ai-local-dev-key"),
                  MAX_CONTENT_LENGTH=MAX_UPLOAD_BYTES, UPLOAD_FOLDER=str(UPLOAD_DIR))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
with DATA_PATH.open(encoding="utf-8") as f:
    plant_disease = json.load(f)

if "KERAS_HOME" not in os.environ:
    try:
        with (Path.home() / ".keras" / "keras.json").open("rb"):
            pass
    except FileNotFoundError:
        pass
    except OSError:
        os.environ["KERAS_HOME"] = str(Path(tempfile.gettempdir()) / "leafcure_keras")

# Keep the website usable even when the optional model dependency/file is absent.
try:
    import tensorflow as tf
except ImportError:
    tf = None
model, model_error = None, None
if tf is None:
    model_error = "TensorFlow is not installed."
elif not MODEL_PATH.is_file():
    model_error = f"Model file not found: {MODEL_PATH.relative_to(BASE_DIR)}"
else:
    try:
        model = tf.keras.models.load_model(str(MODEL_PATH))
    except Exception as exc:
        model_error = f"The model could not be loaded: {exc}"


def allowed_file(filename: str) -> bool:
    return Path(filename).suffix.lower().lstrip(".") in ALLOWED_EXTENSIONS


def predict_disease(image_path: Path) -> dict:
    if model is None or tf is None:
        raise RuntimeError(model_error or "The trained model is unavailable.")
    image = tf.keras.utils.load_img(str(image_path), target_size=(160, 160), color_mode="rgb")
    array = tf.keras.utils.img_to_array(image).astype("float32")
    predictions = model.predict(array[None, ...], verbose=0)
    index = int(predictions[0].argmax())
    if index >= len(plant_disease):
        raise RuntimeError("Model output does not match plant_disease.json.")
    result = dict(plant_disease[index])
    result["confidence"] = float(predictions[0][index]) * 100
    return result


@app.route("/", methods=["GET"])
def home():
    return render_template("home.html", model_ready=model is not None)


@app.route("/upload/", methods=["POST"])
def uploadimage():
    uploaded = request.files.get("img")
    if uploaded is None or not uploaded.filename:
        flash("Please choose a leaf image before submitting.", "error")
        return redirect(url_for("home"))
    if not allowed_file(uploaded.filename):
        flash("Unsupported file type. Please upload a JPG or PNG image.", "error")
        return redirect(url_for("home"))
    if model is None:
        flash(f"LeafCure AI is running, but predictions are disabled. {model_error} "
              "Follow the model setup instructions in README.md, then restart the app.", "error")
        return redirect(url_for("home"))

    extension = Path(uploaded.filename).suffix.lower()
    saved_name = f"leaf_{uuid.uuid4().hex}{extension}"
    image_path = UPLOAD_DIR / saved_name
    uploaded.save(image_path)
    try:
        result = predict_disease(image_path)
    except Exception as exc:
        image_path.unlink(missing_ok=True)
        app.logger.exception("Image prediction failed")
        flash(f"Could not analyse this image: {exc}", "error")
        return redirect(url_for("home"))
    return render_template("home.html", model_ready=True, result=result,
                           image_url=url_for("uploaded_images", filename=saved_name))


@app.route("/uploadimages/<path:filename>")
def uploaded_images(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.errorhandler(413)
def file_too_large(_error):
    flash("Image is too large. Please upload an image smaller than 8 MB.", "error")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
