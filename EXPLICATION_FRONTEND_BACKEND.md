# 🌤️ EXPLICATION COMPLÈTE: FRONTEND + BACKEND

## 📖 COMMENT ÇA FONCTIONNE?

### 🎯 ARCHITECTURE DU SYSTÈME

```
┌─────────────────────────────────────────────────────────────┐
│                    UTILISATEUR                               │
│            (Ouvre le navigateur web)                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│                 FRONTEND (Interface Web)                     │
│  • HTML + CSS + JavaScript                                   │
│  • Formulaire de sélection (ville, nombre de jours)         │
│  • Graphiques interactifs (Chart.js)                         │
│  • Affichage des événements extrêmes                         │
│  Fichier: demo_interface.html                                │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ HTTP Requests
                     │ (fetch API)
                     ↓
┌─────────────────────────────────────────────────────────────┐
│              BACKEND API (FastAPI)                           │
│  Port: 8000                                                  │
│  • Reçoit les requêtes HTTP                                  │
│  • Traite les données                                        │
│  • Retourne JSON                                             │
│  Fichier: model/api.py                                       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ↓
         ┌───────────┴───────────┐
         │                       │
         ↓                       ↓
┌─────────────────┐    ┌─────────────────────────┐
│  LSTM MODEL     │    │  EXTREME EVENT          │
│  • Prédictions  │    │  DETECTION              │
│  • 7 jours      │    │  • 6 types d'événements │
│  • 58K params   │    │  • 4 niveaux sévérité   │
└─────────────────┘    └─────────────────────────┘
         │                       │
         └───────────┬───────────┘
                     ↓
         ┌───────────────────────┐
         │  INGÉNIERIE DES       │
         │  CONNAISSANCES        │
         │  • Fuzzy Logic        │
         │  • Ontologie OWL      │
         │  • Graph Neo4j        │
         └───────────┬───────────┘
                     ↓
         ┌───────────────────────┐
         │  BASE DE DONNÉES      │
         │  PostgreSQL           │
         │  • Stockage forecasts │
         │  • Historique         │
         └───────────────────────┘
```

---

## 🔄 FLUX D'EXÉCUTION DÉTAILLÉ

### **ÉTAPE 1: L'utilisateur ouvre l'interface**

📂 **Fichier:** `demo_interface.html`

**Ce qui se passe:**
1. Le navigateur charge la page HTML
2. CSS stylise l'interface (couleurs, layout, animations)
3. JavaScript s'initialise et teste la connexion API

```javascript
// Au chargement de la page
window.addEventListener('load', async () => {
    // Test de connexion au backend
    const response = await fetch('http://localhost:8000/ping');
    if (response.ok) {
        showStatus('success', '✅ Backend API connecté et prêt!');
    }
});
```

**Résultat visuel:**
- Interface violette/bleue avec dégradé
- Formulaire avec dropdown (Casablanca, Beni Mellal, Salé)
- Input pour nombre de jours (défaut: 7)
- Bouton "Générer la Prévision"

---

### **ÉTAPE 2: L'utilisateur clique sur "Générer la Prévision"**

**Action JavaScript:**
```javascript
async function generateForecast() {
    const city = document.getElementById('city').value;  // Ex: "casablanca"
    const days = document.getElementById('days').value;  // Ex: 7
    
    // Affiche le spinner de chargement
    document.getElementById('loadingIndicator').style.display = 'block';
    
    // Appel API
    const response = await fetch(
        `http://localhost:8000/forecast?city=${city}&days=${days}`,
        { method: 'POST' }
    );
    
    const data = await response.json();
    displayForecast(data);  // Affiche les résultats
}
```

**Ce qui est envoyé au backend:**
```
POST http://localhost:8000/forecast?city=casablanca&days=7
```

---

### **ÉTAPE 3: Le Backend reçoit la requête**

📂 **Fichier:** `model/api.py`

```python
@app.post("/forecast", response_model=ForecastResponse)
async def generate_forecast(
    city: str,
    days: int = 7,
    db: Session = Depends(get_db)
):
    """
    Génère une prévision météo à N jours
    
    Paramètres:
        - city: casablanca | beni_mellal | sale
        - days: 1-14 jours (défaut: 7)
    
    Retour: JSON avec forecast + extreme_events
    """
    
    # 1. Valide la ville
    if city not in ["casablanca", "beni_mellal", "sale"]:
        raise HTTPException(404, "Ville non supportée")
    
    # 2. Appelle le modèle LSTM
    forecast_data = run_forecast(city, days)
    # → Charge le modèle LSTM pré-entraîné
    # → Génère les prédictions pour 7 jours
    # → Retourne: température, précipitation, vent, humidité, etc.
    
    # 3. Détecte les événements extrêmes
    extreme_events = detect_extreme_events(forecast_data, city)
    # → Analyse les prédictions
    # → Détecte: canicules, pluies intenses, vents forts, etc.
    # → Calcule la sévérité (LOW, MODERATE, HIGH, EXTREME)
    
    # 4. Sauvegarde dans PostgreSQL
    for day in forecast_data:
        crud.create_forecast(db, city, day)
    
    # 5. Retourne le JSON
    return {
        "city": city,
        "forecast": forecast_data,  # Liste de 7 jours
        "extreme_events": extreme_events,  # Liste d'événements
        "generated_at": datetime.utcnow()
    }
```

**Traitement LSTM:**
```python
# Dans model/knoweldge_system/run_forecast.py
def run_forecast(city: str, days: int):
    # 1. Charge le modèle LSTM pré-entraîné
    model_path = f"data/{city}/best_lstm_model.pt"
    model = WeatherLSTM(input_size=7, hidden_size=64, num_layers=2)
    model.load_state_dict(torch.load(model_path))
    
    # 2. Charge les données historiques (14 derniers jours)
    historical_data = load_recent_data(city, lookback=14)
    
    # 3. Normalise les données
    scaled_data = feature_scaler.transform(historical_data)
    
    # 4. Prédiction avec le réseau de neurones
    with torch.no_grad():
        predictions = model(scaled_data)
    
    # 5. Dénormalise les résultats
    forecast = target_scaler.inverse_transform(predictions)
    
    return forecast  # 7 jours de prévisions
```

**Détection d'événements extrêmes:**
```python
# Dans model/extreme_events.py
def detect_extreme_events(forecast_df, city):
    events = []
    
    # Canicule: Température > 35°C pendant 3+ jours
    heatwave = detect_heatwave(forecast_df)
    if heatwave:
        events.append({
            "event_type": "HEATWAVE",
            "severity": calculate_severity(heatwave),
            "timeline": {
                "start_day": heatwave['start'],
                "end_day": heatwave['end'],
                "duration_days": heatwave['duration'],
                "peak_day": heatwave['peak_day'],
                "peak_value": heatwave['peak_temp']
            },
            "recommendations": [
                "Restez hydraté",
                "Évitez l'exposition prolongée au soleil",
                "Portez des vêtements légers"
            ]
        })
    
    # Même logique pour:
    # - COLD_SPELL (froid < 5°C)
    # - HEAVY_RAIN (pluie > 50mm)
    # - DROUGHT (pas de pluie 14+ jours)
    # - HIGH_WIND (vent > 60 km/h)
    # - LOW_VISIBILITY (visibilité < 1000m)
    
    return events
```

---

### **ÉTAPE 4: Le Backend retourne la réponse JSON**

**Exemple de réponse:**
```json
{
  "city": "casablanca",
  "forecast": [
    {
      "date": "2026-01-05",
      "temperature": 18.5,
      "precipitation": 2.3,
      "wind_speed": 15.2,
      "humidity": 65.8,
      "dew_point": 12.1,
      "visibility": 10.0,
      "pressure": 1013.2
    },
    {
      "date": "2026-01-06",
      "temperature": 22.1,
      "precipitation": 0.0,
      "wind_speed": 12.5,
      "humidity": 58.3,
      "dew_point": 13.8,
      "visibility": 10.0,
      "pressure": 1015.1
    },
    // ... 5 autres jours
  ],
  "extreme_events": [
    {
      "event_type": "HEATWAVE",
      "severity": "HIGH",
      "confidence": "HIGH",
      "timeline": {
        "start_day": "2026-01-08",
        "end_day": "2026-01-11",
        "duration_days": 4,
        "peak_day": "2026-01-10",
        "peak_value": 38.5
      },
      "recommendations": [
        "Restez hydraté en buvant beaucoup d'eau",
        "Évitez l'exposition prolongée au soleil",
        "Portez des vêtements légers et clairs",
        "Restez dans des endroits frais ou climatisés",
        "Surveillez les personnes vulnérables"
      ]
    }
  ],
  "generated_at": "2026-01-04T21:30:00Z"
}
```

---

### **ÉTAPE 5: Le Frontend affiche les résultats**

**JavaScript traite la réponse:**
```javascript
function displayForecast(data) {
    // 1. Affiche la section des résultats
    document.getElementById('forecastResults').style.display = 'block';
    
    // 2. Extrait les données
    const dates = data.forecast.map(f => new Date(f.date).toLocaleDateString());
    const temps = data.forecast.map(f => f.temperature);
    const precips = data.forecast.map(f => f.precipitation);
    const winds = data.forecast.map(f => f.wind_speed);
    
    // 3. Crée les graphiques avec Chart.js
    createTemperatureChart(dates, temps);
    createPrecipitationChart(dates, precips);
    createWindChart(dates, winds);
    
    // 4. Affiche les événements extrêmes
    displayEvents(data.extreme_events);
}
```

**Graphiques Chart.js:**
```javascript
// Graphique de température
new Chart(document.getElementById('tempChart'), {
    type: 'line',
    data: {
        labels: ['Lun 5', 'Mar 6', 'Mer 7', ...],
        datasets: [{
            label: 'Température',
            data: [18.5, 22.1, 25.3, 28.7, 32.1, 35.4, 38.5],
            borderColor: 'rgb(255, 99, 132)',  // Rouge
            backgroundColor: 'rgba(255, 99, 132, 0.1)',
            tension: 0.4  // Courbe lisse
        }]
    }
});
```

**Affichage des événements:**
```javascript
function displayEvents(events) {
    const html = events.map(event => `
        <div class="event-card ${event.severity}">
            <div class="event-header">
                <h3>🔥 ${event.event_type}</h3>
                <span class="badge">${event.severity}</span>
            </div>
            <p>Durée: ${event.timeline.duration_days} jours</p>
            <p>Pic: ${event.timeline.peak_day} (${event.timeline.peak_value}°C)</p>
            <ul>
                ${event.recommendations.map(r => `<li>${r}</li>`).join('')}
            </ul>
        </div>
    `).join('');
    
    document.getElementById('eventsContainer').innerHTML = html;
}
```

**Résultat visuel:**
- ✅ 4 graphiques interactifs (température, pluie, vent, humidité)
- ✅ Cartes colorées pour chaque événement extrême
  - Rouge: EXTREME
  - Orange: HIGH
  - Jaune: MODERATE
  - Vert: LOW
- ✅ Liste de recommandations de sécurité

---

## 🧠 MODULES D'INTELLIGENCE

### **1. LSTM (Deep Learning)**
```
Entrée: 14 jours d'historique × 7 variables
        ↓
[ Couche LSTM 1: 64 neurones ]
        ↓
[ Couche LSTM 2: 64 neurones ]
        ↓
[ Couche Dense: 3 sorties ]
        ↓
Sortie: Température, Précipitation, Vent (7 jours)
```

**Paramètres:**
- 58,993 paramètres entraînables
- MAE: 1.48°C (très précis!)
- Entraîné sur 6 ans de données (2192 jours)

### **2. Détection d'Événements Extrêmes**
```python
# Seuils pour Casablanca
HEATWAVE: temp > 35°C pendant 3+ jours
COLD_SPELL: temp < 5°C pendant 3+ jours  
HEAVY_RAIN: pluie > 50mm en 24h
DROUGHT: 0mm de pluie pendant 14+ jours
HIGH_WIND: vent > 60 km/h
LOW_VISIBILITY: visibilité < 1000m
```

### **3. Logique Floue (Fuzzy Logic)**
```
Température: {froid, confortable, chaud}
Vent: {calme, modéré, fort}
Pluie: {sec, léger, intense}
        ↓
27 règles expertes
        ↓
Score de risque: 0-100
```

---

## 📊 EXEMPLE COMPLET DE SESSION

### **1. Utilisateur arrive sur la page**
```
[Browser] GET demo_interface.html
[Browser] Load CSS, JavaScript, Chart.js
[Browser] Test API connection
[API] GET /ping → {"status": "ok"}
[Browser] ✅ Affiche "Backend API connecté"
```

### **2. Utilisateur sélectionne "Casablanca" et clique**
```
[Browser] Affiche spinner de chargement
[Browser] POST /forecast?city=casablanca&days=7
[API] Reçoit la requête
[API] Charge model LSTM (data/casablanca/best_lstm_model.pt)
[API] Génère 7 jours de prévisions
[API] Détecte événements extrêmes
[API] Sauvegarde dans PostgreSQL
[API] Retourne JSON (2KB de données)
[Browser] Reçoit la réponse
[Browser] Crée 4 graphiques Chart.js
[Browser] Affiche événements avec couleurs
[Browser] Cache le spinner
[Browser] ✅ Affiche les résultats
```

### **3. Temps d'exécution typique**
```
- Chargement page: 0.5s
- Appel API: 0.2s
- Prédiction LSTM: 0.8s
- Détection événements: 0.3s
- Sauvegarde DB: 0.1s
- Rendu graphiques: 0.5s
━━━━━━━━━━━━━━━━━━━━━━
TOTAL: ~2.4 secondes
```

---

## 🔧 TECHNOLOGIES UTILISÉES

### **Frontend:**
- **HTML5**: Structure de la page
- **CSS3**: Design moderne avec gradients, animations
- **JavaScript ES6+**: Logique interactive
- **Chart.js 4.4**: Bibliothèque de graphiques
- **Fetch API**: Appels HTTP asynchrones

### **Backend:**
- **FastAPI 2.0**: Framework web Python moderne
- **Uvicorn**: Serveur ASGI haute performance
- **PyTorch**: Deep learning (LSTM)
- **Pandas**: Manipulation de données
- **NumPy**: Calculs numériques
- **SQLAlchemy**: ORM pour PostgreSQL

### **Base de Données:**
- **PostgreSQL 16**: Stockage des prévisions
- **JSONB**: Format flexible pour événements

### **Infrastructure:**
- **Docker**: Containerisation
- **Docker Compose**: Orchestration multi-services

---

## 🎨 PERSONNALISATION VISUELLE

### **Palette de couleurs:**
```css
/* Violet/Bleu principal */
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

/* Événements extrêmes */
.EXTREME  → Rouge (#dc3545)
.HIGH     → Orange (#fd7e14)
.MODERATE → Jaune (#ffc107)
.LOW      → Vert (#28a745)
```

### **Animations:**
- Transition des boutons au survol (0.3s)
- Spinner de chargement (rotation infinie)
- Apparition en fondu des graphiques
- Effets d'ombre (box-shadow)

---

## 📱 RESPONSIVE DESIGN

L'interface s'adapte automatiquement:
- **Desktop (>1200px)**: 4 graphiques en grille 2×2
- **Tablet (768-1200px)**: 2 graphiques par ligne
- **Mobile (<768px)**: 1 graphique en pleine largeur

```css
.charts-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
    gap: 30px;
}
```

---

## 🚀 COMMENT DÉMARRER?

### **1. Démarrer le Backend:**
```powershell
cd C:\Users\Khadi\projet_kulxi
.\.venv\Scripts\uvicorn model.api:app --host 0.0.0.0 --port 8000
```

### **2. Ouvrir l'Interface:**
```powershell
start demo_interface.html
```

### **3. Utiliser l'API directement:**
```powershell
# Test de connexion
Invoke-RestMethod http://localhost:8000/ping

# Générer une prévision
Invoke-RestMethod -Method POST "http://localhost:8000/forecast?city=casablanca&days=7"

# Voir la documentation interactive
start http://localhost:8000/docs
```

---

## 🎯 POINTS CLÉS À RETENIR

1. **Architecture Décuplée**: Frontend et Backend sont indépendants
2. **API REST**: Communication via JSON (format standard)
3. **Temps Réel**: Graphiques générés dynamiquement
4. **Intelligence**: LSTM + Détection d'événements + Fuzzy Logic
5. **Scalabilité**: Peut gérer plusieurs villes et horizons de prévision
6. **Documentation**: Swagger UI auto-générée (/docs)
7. **Production-Ready**: Docker, PostgreSQL, CI/CD

---

## 📚 RESSOURCES SUPPLÉMENTAIRES

- **Documentation API**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Code Source Backend**: model/api.py
- **Code Source LSTM**: model/knoweldge_system/helpers.py
- **Interface React (avancée)**: frontend/src/App.js

---

**🎓 PROJET RÉALISÉ DANS LE CADRE DU COURS:**
Projet Multidisciplinaire IID - Système de Prévision Météo avec Intelligence Artificielle

**📅 Date:** Janvier 2026
**✅ Status:** Opérationnel et déployable
