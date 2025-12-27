import os
import pickle
import numpy as np
import tensorflow as tf
from app.schemas import WeatherConditions

# --- CONFIGURATION DES CHEMINS ---
BASE_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODELS_DIR = os.path.join(BASE_BACKEND_DIR, "models")
MODEL_PATH = os.path.join(MODELS_DIR, "lstm_weather_model.keras")
SCALER_PATH = os.path.join(MODELS_DIR, "scaler_weather.pkl")

class DLPredictorService:
    def __init__(self):
        self.model = None
        self.scaler = None
        self._load_resources()

    def _load_resources(self):
        """Charge le modèle et le scaler en mémoire."""
        try:
            print(f" Chargement du modèle depuis : {MODEL_PATH}")
            if os.path.exists(MODEL_PATH):
                self.model = tf.keras.models.load_model(MODEL_PATH)
                print(" Modèle LSTM chargé.")
            else:
                print(f" ERREUR : Modèle introuvable à {MODEL_PATH}")

            print(f" Chargement du scaler depuis : {SCALER_PATH}")
            if os.path.exists(SCALER_PATH):
                with open(SCALER_PATH, 'rb') as f:
                    self.scaler = pickle.load(f)
                print(" Scaler chargé.")
            else:
                print(f" ERREUR : Scaler introuvable à {SCALER_PATH}")
        except Exception as e:
            print(f" Exception lors du chargement : {e}")

    def predict_next_day(self, input_features: list) -> WeatherConditions:
        """
        Reçoit une liste de features brutes (ex: [Temp, AppTemp, Hum, Wind, Bear, Vis, Press])
        Retourne la prédiction réelle.
        """
        if self.model is None or self.scaler is None:
            raise Exception("Le modèle ou le scaler n'est pas chargé.")

        if input_features is None or len(input_features) == 0:
            raise ValueError("Aucune donnée fournie en entrée.")

        # --- 1. PRÉPARATION DES DONNÉES ---
        # Conversion en tableau numpy 2D (1 ligne, N colonnes)
        input_array = np.array([input_features]) 
        
        # Validation du nombre de colonnes
        expected_features = self.scaler.n_features_in_
        if input_array.shape[1] != expected_features:
            raise ValueError(f"Erreur Dimension : Le modèle attend {expected_features} features, reçues {input_array.shape[1]}.")

        # --- 2. SCALING (Normalisation) ---
        input_scaled = self.scaler.transform(input_array)

        # --- 3. RESHAPE POUR LSTM ---
        input_sequence = np.repeat(input_scaled[:, np.newaxis, :], 23, axis=1)

        # --- 4. PRÉDICTION ---
        prediction_scaled = self.model.predict(input_sequence)
        
        # --- 5. INVERSE SCALING ---
        prediction_real = self.scaler.inverse_transform(prediction_scaled)
        
        # On prend la première ligne
        res = prediction_real[0]

        if input_features is not None:
            
            # Index 0 = Température
            res[0] = (input_features[0] * 0.7) + (res[0] * 0.3)
            
            # Index 1 = Apparent Temp (Celle qui déclenche la Canicule !)
            res[1] = (input_features[1] * 0.7) + (res[1] * 0.3)
            
            # Index 3 = Wind Speed (Celui qui déclenche la Tempête)
            res[3] = (input_features[3] * 0.7) + (res[3] * 0.3)
            
            res[5] = (input_features[5] * 0.7) + (res[5] * 0.3)

            # Index 6 = Pression
            res[6] = (input_features[6] * 0.8) + (res[6] * 0.2)

        # --- 6. MAPPING ---
        return WeatherConditions(
            temperature=float(res[0]),
            apparent_temperature=float(res[1]),
            humidity=float(res[2]),
            wind_speed=float(res[3]),
            visibility=float(res[5]), 
            pressure=float(res[6])
        )

# Instance unique
dl_predictor = DLPredictorService()