from flask import Flask, request, render_template_string
import mysql.connector

# Configuration de la base de données
try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="Thermo-db"
    )
    cursor = db.cursor()
    print("Connexion à la base de données réussie")
except Exception as e:
    print(f"Erreur de connexion à la base de données: {e}")
    db = None
    cursor = None

app = Flask(__name__)

html = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Calculateur de Pression de Bulle</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        html, body {
            width: 100%;
            height: 100%;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Poppins', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            color: #0f1419;
            min-height: 100vh;
            width: 100vw;
            overflow-x: hidden;
            overflow-y: auto;
            position: relative;
            background: linear-gradient(45deg, #0a1428 0%, #00d4ff 25%, #ff006e 50%, #00d4ff 75%, #0a1428 100%);
            background-size: 400% 400%;
            animation: gradient-shift 25s ease infinite;
        }

        @keyframes gradient-shift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        body::before {
            content: '';
            position: fixed;
            inset: 0;
            pointer-events: none;
            background:
                radial-gradient(circle at 15% 18%, rgba(0, 212, 255, 0.35) 0%, transparent 35%),
                radial-gradient(circle at 85% 15%, rgba(255, 0, 110, 0.25) 0%, transparent 30%);
            opacity: 1;
            z-index: -2;
        }

        .main-layout {
            display: grid;
            grid-template-columns: minmax(0, 1.8fr) minmax(320px, 1fr);
            gap: 28px;
            width: min(100%, 1540px);
            max-width: 1540px;
            min-height: calc(100vh - 50px);
            padding: 24px;
            margin: 20px auto;
            align-items: stretch;
            position: relative;
            z-index: 1;
        }

        .form-panel,
        .results-panel {
            background: rgba(255, 255, 255, 0.99);
            backdrop-filter: blur(80px);
            border: 2px solid rgba(0, 212, 255, 0.5);
            border-radius: 50px;
            box-shadow: 0 60px 200px rgba(0, 212, 255, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.9), 0 0 100px rgba(0, 212, 255, 0.2), 0 0 50px rgba(255, 0, 110, 0.15);
            overflow: hidden;
            position: relative;
        }

        .form-panel {
            padding: 0;
            display: flex;
            flex-direction: column;
            gap: 0;
        }

        .form-panel::before,
        .results-panel::before {
            content: '';
            position: absolute;
            inset: 0;
            background: radial-gradient(circle at top right, rgba(102, 126, 234, 0.08), transparent 30%),
                        radial-gradient(circle at bottom left, rgba(240, 147, 251, 0.08), transparent 25%);
            pointer-events: none;
            opacity: 1;
        }

        h1 {
            font-size: 4.2rem;
            font-weight: 950;
            text-align: center;
            margin-bottom: 12px;
            background: linear-gradient(135deg, #00d4ff 0%, #ff006e 50%, #00f2fe 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            padding-top: 40px;
            letter-spacing: -2px;
            text-shadow: 0 4px 30px rgba(0, 212, 255, 0.3);
        }

        .subtitle {
            text-align: center;
            background: linear-gradient(135deg, #00d4ff 0%, #ff006e 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-size: 1.6rem;
            font-weight: 800;
            margin-bottom: 20px;
            letter-spacing: 0.5px;
        }

        .badge {
            text-align: center;
            display: inline-block;
            margin: 0 auto 40px;
            padding: 16px 32px;
            color: #fff;
            background: linear-gradient(135deg, #00d4ff 0%, #ff006e 100%);
            border-radius: 999px;
            border: 2px solid rgba(0, 212, 255, 0.6);
            font-weight: 900;
            font-size: 1.15em;
            letter-spacing: 2px;
            box-shadow: 0 20px 50px rgba(0, 212, 255, 0.4), inset 0 1px 20px rgba(255, 255, 255, 0.3);
            text-transform: uppercase;
        }

        form {
            padding: 32px;
        }

        .form-section {
            margin-bottom: 36px;
            padding: 36px;
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.1), rgba(255, 0, 110, 0.08));
            border-radius: 32px;
            border: 2px solid rgba(0, 212, 255, 0.3);
            border-left: 6px solid #00d4ff;
            box-shadow: inset 0 0 0 1px rgba(0, 212, 255, 0.15), 0 0 30px rgba(0, 212, 255, 0.08);
        }

        .form-section h3 {
            color: #00d4ff;
            margin-bottom: 24px;
            font-size: 1.65em;
            font-weight: 800;
            letter-spacing: 0.5px;
        }

        .form-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
        }

        .form-group {
            margin-bottom: 15px;
        }

        label {
            display: block;
            margin-bottom: 10px;
            font-weight: 700;
            color: #00d4ff;
            font-size: 1.1em;
            letter-spacing: 0.5px;
        }

        input[type="text"], input[type="password"] {
            width: 100%;
            padding: 18px 24px;
            border: 2px solid rgba(0, 212, 255, 0.4);
            border-radius: 18px;
            font-size: 1.05em;
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.05), rgba(255, 0, 110, 0.03));
            color: #0f1419;
            transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
            font-weight: 600;
        }

        input[type="text"]:focus, input[type="password"]:focus {
            outline: none;
            border-color: #00d4ff;
            box-shadow: 0 0 40px rgba(0, 212, 255, 0.6), inset 0 0 20px rgba(0, 212, 255, 0.12);
            background: #ffffff;
            transform: translateY(-2px);
        }

        .submit-btn {
            background: linear-gradient(135deg, #00d4ff 0%, #ff006e 50%, #00d4ff 100%);
            color: #ffffff;
            padding: 22px 48px;
            border: 2px solid rgba(0, 212, 255, 0.6);
            border-radius: 20px;
            font-size: 1.2em;
            font-weight: 950;
            cursor: pointer;
            width: 100%;
            margin-top: 16px;
            transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 30px 70px rgba(0, 212, 255, 0.5), inset 0 1px 20px rgba(255, 255, 255, 0.3);
            letter-spacing: 2px;
            text-transform: uppercase;
        }

        .submit-btn:hover {
            transform: translateY(-5px) scale(1.02);
            box-shadow: 0 40px 90px rgba(0, 212, 255, 0.7), 0 0 40px rgba(255, 0, 110, 0.4), inset 0 1px 25px rgba(255, 255, 255, 0.4);
        }

        .submit-btn:active {
            transform: translateY(-2px);
        }

        .results {
            padding: 32px;
        }

        .results h2 {
            color: #00d4ff;
            text-align: center;
            margin-bottom: 32px;
            font-size: 2.5em;
            font-weight: 950;
            letter-spacing: -1px;
        }

        .user-info {
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.15), rgba(255, 0, 110, 0.12));
            padding: 28px;
            border-radius: 26px;
            margin-bottom: 36px;
            border: 2px solid rgba(0, 212, 255, 0.3);
            font-weight: 800;
            color: #00d4ff;
            font-size: 1.3em;
            letter-spacing: 0.5px;
        }

        .user-info .separator {
            margin: 0 16px;
            opacity: 0.8;
            color: #ff006e;
        }

        .results-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 24px;
            margin-bottom: 32px;
            align-items: stretch;
        }

        .result-card {
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.18), rgba(255, 0, 110, 0.15));
            padding: 36px 28px;
            border-radius: 32px;
            box-shadow: 0 28px 100px rgba(0, 212, 255, 0.25), inset 0 1px 10px rgba(255,255,255,0.5), 0 0 50px rgba(255, 0, 110, 0.15);
            border: 2.5px solid rgba(0, 212, 255, 0.35);
            text-align: center;
            transition: all 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
            backdrop-filter: blur(20px);
        }

        .result-card:hover {
            transform: translateY(-16px) scale(1.05);
            box-shadow: 0 40px 140px rgba(0, 212, 255, 0.45), inset 0 1px 15px rgba(255,255,255,0.6), 0 0 80px rgba(255, 0, 110, 0.3);
            border-color: rgba(0, 212, 255, 0.65);
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.25), rgba(255, 0, 110, 0.22));
        }

        .result-label {
            font-size: 0.95em;
            font-weight: 700;
            color: #00d4ff;
            margin-top: 20px;
            letter-spacing: 0.8px;
            text-transform: uppercase;
            opacity: 0.95;
        }

        .result-value {
            font-size: 3.1em;
            font-weight: 950;
            background: linear-gradient(135deg, #00d4ff 0%, #ff006e 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin: 12px 0 0 0;
            letter-spacing: -1.5px;
            display: block;
        }

        .bubble-pressure {
            grid-column: span 2;
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.3), rgba(255, 0, 110, 0.25));
            border: 3px solid rgba(0, 212, 255, 0.5);
            box-shadow: 0 40px 150px rgba(0, 212, 255, 0.4), inset 0 1px 15px rgba(255,255,255,0.6), 0 0 100px rgba(255, 0, 110, 0.25);
            position: relative;
        }

        .bubble-pressure::before {
            content: '';
            position: absolute;
            inset: 0;
            background: linear-gradient(135deg, transparent, rgba(255, 0, 110, 0.15), transparent);
            border-radius: 32px;
        }

        .bubble-pressure .result-value {
            font-size: 3.6em;
            background: linear-gradient(135deg, #00d4ff 0%, #ff006e 50%, #00f2fe 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            position: relative;
            z-index: 2;
        }

        .bubble-pressure .result-label {
            position: relative;
            z-index: 2;
            font-size: 1.05em;
        }

        .verification {
            text-align: center;
            padding: 28px;
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.12), rgba(255, 0, 110, 0.1));
            border-radius: 24px;
            border: 2px solid rgba(0, 212, 255, 0.25);
        }

        .success {
            color: #1a7f4d;
            font-weight: 900;
            font-size: 1.2em;
            letter-spacing: 0.5px;
        }

        .error {
            color: #c41e3a;
            font-weight: 900;
            font-size: 1.2em;
            letter-spacing: 0.5px;
        }

        @media (max-width: 900px) {
            .main-layout {
                grid-template-columns: 1fr;
                width: calc(100% - 28px);
                min-height: auto;
                margin: 16px auto;
            }

            .form-panel,
            .results-panel {
                min-height: auto;
            }
            
            .form-grid,
            .results-grid {
                grid-template-columns: 1fr;
                gap: 18px;
            }
            
            .bubble-pressure {
                grid-column: span 1;
            }

            .result-card {
                padding: 32px 24px;
            }
        }
    </style>
</head>
<body>
    <div class="main-layout">
        <div class="form-panel">
            <h1>🧪 Calculateur de Pression de Bulle</h1>
            <div class="subtitle">Procédés et Ingénierie Chimique</div>

            <form method="POST">
                <div class="form-section">
                    <h3>👤 Informations du Projet</h3>
                    <div class="form-group">
                        <label>Nom du Projet:</label>
                        <input type="text" name="nom_projet" placeholder="Entrez le nom du projet" required>
                    </div>
                    <div class="form-group">
                        <label>Nom et Prénom:</label>
                        <input type="text" name="nom" placeholder="Entrez votre nom complet" required>
                    </div>
                    <div class="form-group">
                        <label>Mot de passe:</label>
                        <input type="password" name="mot_de_passe" placeholder="Entrez votre mot de passe" required>
                    </div>
                </div>
                
                <div class="form-section">
                    <h3>⚗️ Paramètres de Calcul</h3>
                    <div class="form-grid">
                        <div class="form-group">
                            <label>Fraction molaire x₁ (0-1):</label>
                            <input type="text" name="x1" placeholder="Ex: 0.6" required>
                        </div>
                        <div class="form-group">
                            <label>Fraction molaire x₂ (0-1):</label>
                            <input type="text" name="x2" placeholder="Ex: 0.4" required>
                        </div>
                        <div class="form-group">
                            <label>Pression de saturation P₁sat (bar):</label>
                            <input type="text" name="P1_sat" placeholder="Ex: 2.5" required>
                        </div>
                        <div class="form-group">
                            <label>Pression de saturation P₂sat (bar):</label>
                            <input type="text" name="P2_sat" placeholder="Ex: 1.8" required>
                        </div>
                    </div>
                </div>
                
                <button type="submit" class="submit-btn">🚀 Calculer la Pression de Bulle</button>
            </form>

            {% if error_message %}
            <div class="status-box status-error">
                ⚠️ {{ error_message }}
            </div>
            {% endif %}
        </div>

        <div class="results-panel">
            {% if result %}
            <div class="results">
                <h2>📊 Résultats du Calcul</h2>
                
                <div class="user-info">
                    <strong>Projet:</strong> {{ result.nom_projet }} <span class="separator">•</span> {{ result.nom }}
                </div>
                
                <div class="results-grid">
                    <div class="result-card">
                        <div class="result-value">{{ result.x1 }}</div>
                        <div class="result-label">Fraction molaire x₁</div>
                    </div>
                    <div class="result-card">
                        <div class="result-value">{{ result.x2 }}</div>
                        <div class="result-label">Fraction molaire x₂</div>
                    </div>
                    <div class="result-card">
                        <div class="result-value">{{ result.P1_sat }}</div>
                        <div class="result-label">P₁sat (bar)</div>
                    </div>
                    <div class="result-card">
                        <div class="result-value">{{ result.P2_sat }}</div>
                        <div class="result-label">P₂sat (bar)</div>
                    </div>
                    <div class="result-card bubble-pressure">
                        <div class="result-value">{{ result.P_bulle }}</div>
                        <div class="result-label">PRESSION DE BULLE (bar)</div>
                    </div>
                    <div class="result-card">
                        <div class="result-value">{{ result.y1 }}</div>
                        <div class="result-label">Fraction vapeur y₁</div>
                    </div>
                    <div class="result-card">
                        <div class="result-value">{{ result.y2 }}</div>
                        <div class="result-label">Fraction vapeur y₂</div>
                    </div>
                </div>
                
                <div class="verification">
                    <h4>Vérification: y₁ + y₂ = {{ result.sum_y }}</h4>
                    {% if result.sum_y == 1.0 %}
                        <div class="success">✓ Calcul correct - Excellent travail !</div>
                    {% else %}
                        <div class="error">✗ Erreur de calcul - Vérifiez vos données</div>
                    {% endif %}
                </div>
            </div>
            {% endif %}
        </div>
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error_message = None
    
    if request.method == "POST":
        try:
            nom_projet = request.form.get("nom_projet", "Sans titre")
            nom = request.form.get("nom", "Utilisateur")
            mot_de_passe = request.form.get("mot_de_passe", "")
            
            x1 = float(request.form["x1"])
            x2 = float(request.form["x2"])
            P1_sat = float(request.form["P1_sat"])
            P2_sat = float(request.form["P2_sat"])

            # Validation des données
            if abs((x1 + x2) - 1.0) > 1e-6:
                error_message = "Erreur: x₁ + x₂ doit être égal à 1.0"
            elif x1 < 0 or x1 > 1 or x2 < 0 or x2 > 1:
                error_message = "Erreur: Les fractions molaires doivent être entre 0 et 1"
            elif P1_sat <= 0 or P2_sat <= 0:
                error_message = "Erreur: Les pressions de saturation doivent être positives"
            else:
                P_bulle = x1 * P1_sat + x2 * P2_sat
                y1 = (x1 * P1_sat) / P_bulle
                y2 = (x2 * P2_sat) / P_bulle
                
                result = {
                    "nom_projet": nom_projet,
                    "nom": nom,
                    "x1": round(x1, 6),
                    "x2": round(x2, 6),
                    "P1_sat": round(P1_sat, 6),
                    "P2_sat": round(P2_sat, 6),
                    "P_bulle": round(P_bulle, 6),
                    "y1": round(y1, 6),
                    "y2": round(y2, 6),
                    "sum_y": round(y1 + y2, 6)
                }
                
                # Sauvegarde en base de données (si disponible)
                if db and cursor:
                    try:
                        cursor.execute(
                            "INSERT INTO calculs (x1, x2, P1_sat, P2_sat, P_bulle, y1, y2) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                            (x1, x2, P1_sat, P2_sat, P_bulle, y1, y2)
                        )
                        db.commit()
                        print("Données sauvegardées en base")
                    except Exception as db_error:
                        print(f"Erreur base de données: {db_error}")
                        # Ne pas afficher l'erreur à l'utilisateur, continuer sans sauvegarde
                
        except ValueError as e:
            error_message = "Erreur: Veuillez entrer des valeurs numériques valides"
        except Exception as e:
            error_message = f"Erreur inattendue: {str(e)}"
            print(f"Erreur: {e}")

    return render_template_string(html, result=result, error_message=error_message)

if __name__ == "__main__":
    app.run(debug=True)
