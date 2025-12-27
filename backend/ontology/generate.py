from owlready2 import *
import os

# --- 1. CONFIGURATION ---
backend_path = "backend/ontology"
if not os.path.exists(backend_path):
    os.makedirs(backend_path)

save_path = os.path.join(backend_path, "climat.owl")
print(f"Création de l'ontologie à : {save_path}")

# --- 2. CRÉATION DU GRAPHE ---
# On crée une ontologie vierge
onto = get_ontology("http://ensa.khouribga.ma/climat.owl")

with onto:
    # --- A. DÉFINITION DES CLASSES (Concepts) ---
    class DonneeMeteo(Thing):
        pass

    class PredictionMeteo(DonneeMeteo):
        """Un individu de cette classe représente 'Demain'"""
        pass

    class SituationDangereuse(Thing):
        """Classe mère des alertes"""
        pass

    class Canicule(SituationDangereuse):
        pass
    
    class Tempete(SituationDangereuse):
        pass

    class Sirocco(SituationDangereuse):
        pass
    
    class Brouillard(SituationDangereuse):
        pass

    # --- B. DÉFINITION DES PROPRIÉTÉS (Variables) ---
    class a_temperature(DataProperty, FunctionalProperty):
        domain = [PredictionMeteo]
        range = [float]

    class a_vitesse_vent(DataProperty, FunctionalProperty):
        domain = [PredictionMeteo]
        range = [float]
        
    class a_humidite(DataProperty, FunctionalProperty):
        domain = [PredictionMeteo]
        range = [float] # En pourcentage (ex: 15.0 pour 15%)
    
    class a_visibilite(DataProperty, FunctionalProperty):
        domain = [PredictionMeteo]
        range = [float]

    # --- C. RÈGLES SWRL (L'Intelligence du Graphe) ---
    # C'est ici qu'on définit la logique.
    # Syntaxe : Condition(?x) ^ Val(?x, ?v) ^ Test(?v) -> Conclusion(?x)

    # RÈGLE 1 : CANICULE
    # Si une prédiction ?p a une température ?t > 40.0 => Alors ?p est une Canicule
    rule_canicule = Imp()
    rule_canicule.set_as_rule(
        """PredictionMeteo(?p), a_temperature(?p, ?t), greaterThan(?t, 40.0) -> Canicule(?p)"""
    )

    # RÈGLE 2 : TEMPÊTE
    # Si vent > 80.0 => Tempête
    rule_tempete = Imp()
    rule_tempete.set_as_rule(
        """PredictionMeteo(?p), a_vitesse_vent(?p, ?v), greaterThan(?v, 80.0) -> Tempete(?p)"""
    )

    # RÈGLE 3 : SIROCCO (CHERGUI)
    # Si Temp > 30 ET Humidité < 20 (0.20 * 100 = 20) ET Vent > 25 => Sirocco
    # Note: SWRL gère mal les "ET" complexes parfois, mais essayons la conjonction
    rule_sirocco = Imp()
    rule_sirocco.set_as_rule(
        """PredictionMeteo(?p), 
           a_temperature(?p, ?t), greaterThan(?t, 30.0),
           a_humidite(?p, ?h), lessThan(?h, 20.0),
           a_vitesse_vent(?p, ?v), greaterThan(?v, 25.0) 
           -> Sirocco(?p)"""
    )

# --- 3. SAUVEGARDE ---
onto.save(file=save_path)
print(f"Ontologie avec règles SWRL générée !")
print(" Note : Pour que ces règles s'exécutent, le Backend aura besoin de Java installé (pour Pellet).")