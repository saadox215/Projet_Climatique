from pydantic import BaseModel
from typing import List, Optional

# --- INPUT : Ce que l'utilisateur ou le système envoie pour demander une prédiction ---
class PredictionRequest(BaseModel):
    date_cible: Optional[str] = None
    features_input: Optional[List[float]] = None 

# --- INTERMÉDIAIRE : Données Météo Physiques (Sortie du DL) ---
class WeatherConditions(BaseModel):
    temperature: float
    apparent_temperature: float
    humidity: float
    wind_speed: float
    visibility: float
    pressure: float

# --- OUTPUT IC : Alerte individuelle ---
class Alert(BaseModel):
    type: str           # ex: CANICULE
    niveau: str         # ROUGE, ORANGE, JAUNE
    description: str
    regle_id: str

# --- OUTPUT IC : Analyse globale ---
class RiskAnalysis(BaseModel):
    status: str         # NORMAL ou ALERTE
    alerts: List[Alert] = []
    summary: str

# --- RÉPONSE FINALE API ---
class PredictionResponse(BaseModel):
    status: str = "success"
    meteo_physique: WeatherConditions
    analyse_semantique: RiskAnalysis