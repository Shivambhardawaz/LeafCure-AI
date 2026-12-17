from pathlib import Path
import tensorflow as tf

print("TF", tf.__version__)
model_path = Path(__file__).resolve().parent / "models" / "plant_disease_recog_model_pwp.keras"
m = tf.keras.models.load_model(str(model_path))
print("OK", m.input_shape)
