const express = require('express');
const axios = require('axios');
const cors = require('cors');
const http = require('http');
const { Server } = require("socket.io");

const app = express();
const server = http.createServer(app);
const io = new Server(server, {
    cors: { origin: "*" } // Autorise Angular
});

app.use(cors());
app.use(express.json());

// --- CONFIGURATION ---
const FASTAPI_URL = 'http://127.0.0.1:8000/predict';

// --- ENDPOINT REST (Pour test manuel depuis Angular) ---
app.post('/api/analyze', async (req, res) => {
    try {
        console.log("Reçu d'Angular:", req.body);
        
        // 1. Appel au Cerveau Python
        const pythonResponse = await axios.post(FASTAPI_URL, req.body);
        
        console.log("Réponse Python:", pythonResponse.data);
        res.json(pythonResponse.data);
    } catch (error) {
        console.error("Erreur communication Python:", error.message);
        res.status(500).json({ error: "Python API Offline" });
    }
});

// --- SIMULATION BIG DATA (Mock Kafka/Flink) ---
// Toutes les 3 secondes, on génère une donnée et on la pousse au front
setInterval(() => {
    // Génération aléatoire "intelligente" (pour éviter des valeurs absurdes)
    const mockData = {
        date_cible: "2026-07-20",
        features_input: [
            30 + Math.random() * 15, // Temp (25-40)
            28 + Math.random() * 15, // Ressenti
            0.1 + Math.random() * 0.5, // Humidité
            10 + Math.random() * 80,  // Vent (parfois tempête !)
            180,                      // Direction
            10,                       // Visibilité
            1010                      // Pression
        ]
    };

    // On prévient Angular qu'une nouvelle donnée "Big Data" est arrivée
    io.emit('big-data-event', mockData);
    console.log("📡 Simulation Big Data envoyée");

}, 5000); // Toutes les 5 secondes

// --- DÉMARRAGE ---
server.listen(3000, () => {
    console.log('Gateway Node.js démarrée sur le port 3000');
});