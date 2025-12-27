import os
from typing import List
from owlready2 import *
from app.schemas import WeatherConditions, Alert, RiskAnalysis

# 1. Configuration du chemin vers le fichier .owl généré
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ONTO_PATH = os.path.join(BASE_DIR, "ontology", "climat.owl")

class ClimateExpertSystem:
    def __init__(self):
        print(f"Chargement de l'Ontologie depuis : {ONTO_PATH}")
        try:
            # On charge l'ontologie une seule fois au démarrage
            self.onto = get_ontology(f"file://{ONTO_PATH}").load()
            print("Ontologie chargée et prête à raisonner.")
        except Exception as e:
            print(f"Erreur critique : Impossible de charger l'ontologie. {e}")
            self.onto = None

    def evaluate(self, data: WeatherConditions) -> RiskAnalysis:
        """
        Utilise le RAISONNEUR SÉMANTIQUE (Pellet via SWRL) pour détecter les alertes.
        """
        detected_alerts = []
        
        # Si l'ontologie n'est pas chargée, on retourne une erreur
        if not self.onto:
            return RiskAnalysis(status="ERREUR", alerts=[], summary="Ontologie non chargée.")

        # --- ÉTAPE 1 : CRÉATION DE L'INDIVIDU (INSTANCIATION) ---
        with self.onto:
            # On crée un individu temporaire
            pred = self.onto.PredictionMeteo("current_prediction")
            
            # --- ÉTAPE 2 : INJECTION DES DONNÉES (DATA PROPERTIES) ---
            
            pred.a_temperature = float(data.temperature)
            pred.a_vitesse_vent = float(data.wind_speed)
            pred.a_visibilite = float(data.visibility)
            
            # Conversion Humidité (si < 1.0 on met en %, sinon on laisse)
            humidity_val = data.humidity * 100 if data.humidity < 1.0 else data.humidity
            pred.a_humidite = float(humidity_val)

            # --- ÉTAPE 3 : LANCEMENT DU RAISONNEUR (INFERENCE) ---
            try:
                # On lance le raisonneur pour qu'il applique les règles SWRL
                sync_reasoner_pellet(infer_property_values=True, infer_data_property_values=True)
            except Exception as e:
                print(f"Erreur Reasoner (Java manquant ?) : {e}")
        
        # --- ÉTAPE 4 : ANALYSE DES RÉSULTATS (CLASSIFICATION) ---
        
        # A. DÉTECTION CANICULE
        if self.onto.Canicule in pred.is_a:
            detected_alerts.append(Alert(
                type="CANICULE",
                niveau="ROUGE",
                description=f"Inférence SWRL : Température critique détectée ({data.temperature:.1f}°C).",
                regle_id="SWRL_RULE_CANICULE"
            ))

        # B. DÉTECTION TEMPÊTE
        if self.onto.Tempete in pred.is_a:
            detected_alerts.append(Alert(
                type="TEMPÊTE",
                niveau="ROUGE",
                description=f"Inférence SWRL : Vent violent détecté ({data.wind_speed:.1f} km/h).",
                regle_id="SWRL_RULE_TEMPETE"
            ))

        # C. DÉTECTION SIROCCO
        if self.onto.Sirocco in pred.is_a:
            detected_alerts.append(Alert(
                type="SIROCCO",
                niveau="ORANGE",
                description="Inférence SWRL : Conditions de Sirocco identifiées.",
                regle_id="SWRL_RULE_SIROCCO"
            ))

        # --- ÉTAPE 5 : NETTOYAGE ---
        destroy_entity(pred)

        # --- CONSTRUCTION RÉPONSE ---
        status = "ALERTE" if detected_alerts else "NORMAL"
        summary = f"Ontologie : {len(detected_alerts)} alerte(s) inférée(s)." if detected_alerts else "Ontologie : RAS."

        return RiskAnalysis(status=status, alerts=detected_alerts, summary=summary)

# Instance unique
reasoner = ClimateExpertSystem()