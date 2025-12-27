from fastapi import FastAPI, HTTPException
from app.schemas import PredictionRequest, PredictionResponse, RiskAnalysis
from app.services.dl_predictor import dl_predictor
from app.services.ic_reasoner import reasoner, WeatherConditions

app = FastAPI(
    title="Weather Shield AI",
    description="API de prédiction climatique hybride (Deep Learning + Ingénierie des Connaissances)",
    version="1.0"
)

@app.get("/")
def read_root():
    return {"message": "API Climat Opérationnelle. Utilisez /predict pour tester."}

@app.post("/predict", response_model=PredictionResponse)
def predict_weather(request: PredictionRequest):
    """
    Endpoint principal :
    1. Récupère/Génère les données physiques (Deep Learning)
    2. Analyse les risques (Moteur de Règles IC)
    3. Retourne le résultat complet
    """
    try:
        # Étape 1 : Prédiction Physique (DL)
        meteo_data: WeatherConditions = dl_predictor.predict_next_day(request.features_input)
        
        # Étape 2 : Inférence Sémantique (IC)
        analyse_risque: RiskAnalysis = reasoner.evaluate(meteo_data)
        
        # Étape 3 : Réponse
        return PredictionResponse(
            status="success",
            meteo_physique=meteo_data,
            analyse_semantique=analyse_risque
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur interne : {str(e)}")

# Permet de lancer avec : python main.py
if __name__ == "__main__":
    import uvicorn
    # Lance le serveur sur le port 8000
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)