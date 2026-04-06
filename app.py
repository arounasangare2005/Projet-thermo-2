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
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            color: #243749;
            min-height: 100vh;
            width: 100vw;
            overflow-x: hidden;
            overflow-y: auto;
            position: relative;
            background: radial-gradient(circle at top left, rgba(225, 238, 255, 0.9), transparent 20%),
                        radial-gradient(circle at bottom right, rgba(214, 234, 255, 0.92), transparent 22%),
                        linear-gradient(180deg, #f7fbff 0%, #e6eff9 45%, #dbe7f5 100%);
        }

        body::before {
            content: '';
            position: fixed;
            inset: 0;
            pointer-events: none;
            background:
                radial-gradient(circle at 20% 20%, rgba(255, 255, 255, 0.48) 0%, transparent 24%),
                radial-gradient(circle at 82% 18%, rgba(173, 217, 255, 0.32) 0%, transparent 24%),
                linear-gradient(90deg, rgba(255,255,255,0.04) 0 1px, transparent 1px 30px),
                linear-gradient(0deg, rgba(255,255,255,0.04) 0 1px, transparent 1px 30px);
            opacity: 0.95;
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
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(18px);
            border: 1px solid rgba(110, 141, 182, 0.22);
            border-radius: 28px;
            box-shadow: 0 28px 80px rgba(76, 102, 141, 0.12);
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
            background: radial-gradient(circle at top right, rgba(148, 183, 231, 0.15), transparent 30%),
                        radial-gradient(circle at bottom left, rgba(226, 241, 255, 0.24), transparent 18%);
            pointer-events: none;
            opacity: 0.9;
        }

        h1 {
            font-size: 3rem;
            font-weight: 900;
            text-align: center;
            margin-bottom: 10px;
            color: #1f3652;
            padding-top: 24px;
        }

        .subtitle {
            text-align: center;
            color: #4f6b8a;
            font-size: 1.25rem;
            font-weight: 700;
            margin-bottom: 16px;
        }

        .badge {
            text-align: center;
            display: inline-block;
            margin: 0 auto 24px;
            padding: 10px 18px;
            color: #1d3b5f;
            background: rgba(83, 138, 215, 0.14);
            border-radius: 999px;
            border: 1px solid rgba(83, 138, 215, 0.22);
            font-weight: 700;
        }

        form {
            padding: 32px;
        }

        .form-section {
            margin-bottom: 30px;
            padding: 26px;
            background: rgba(231, 241, 252, 0.9);
            border-radius: 22px;
            border-left: 4px solid rgba(83, 138, 215, 0.82);
        }

        .form-section h3 {
            color: #1e3a5a;
            margin-bottom: 20px;
            font-size: 1.45em;
            font-weight: 700;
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
            margin-bottom: 8px;
            font-weight: 600;
            color: #3d506a;
            font-size: 1.05em;
        }

        input[type="text"], input[type="password"] {
            width: 100%;
            padding: 14px 16px;
            border: 1px solid rgba(115, 141, 171, 0.32);
            border-radius: 14px;
            font-size: 1em;
            background: #f5f9ff;
            color: #233a55;
            transition: all 0.25s ease;
        }

        input[type="text"]:focus, input[type="password"]:focus {
            outline: none;
            border-color: rgba(72, 113, 195, 0.9);
            box-shadow: 0 0 18px rgba(72, 113, 195, 0.12);
            background: #ffffff;
        }

        .submit-btn {
            background: linear-gradient(135deg, #4b81e2, #68b8ff);
            color: #ffffff;
            padding: 18px 34px;
            border: none;
            border-radius: 16px;
            font-size: 1.05em;
            font-weight: 800;
            cursor: pointer;
            width: 100%;
            margin-top: 10px;
            transition: transform 0.25s ease, box-shadow 0.25s ease;
            box-shadow: 0 14px 30px rgba(74, 126, 213, 0.2);
        }

        .submit-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 18px 34px rgba(74, 126, 213, 0.28);
        }

        .results {
            padding: 32px;
        }

        .results h2 {
            color: #1f3956;
            text-align: center;
            margin-bottom: 24px;
            font-size: 2.05em;
        }

        .user-info {
            background: rgba(226, 238, 252, 0.95);
            padding: 20px;
            border-radius: 18px;
            margin-bottom: 28px;
            border-left: 4px solid rgba(74, 115, 197, 0.9);
        }

        .results-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin-bottom: 28px;
        }

        .result-card {
            background: #f9fbff;
            padding: 24px;
            border-radius: 20px;
            box-shadow: 0 18px 40px rgba(72, 103, 150, 0.08);
            border: 1px solid rgba(148, 167, 194, 0.2);
            text-align: center;
        }

        .result-value {
            font-size: 2.4em;
            font-weight: 900;
            color: #1f3651;
            margin: 18px 0;
        }

        .bubble-pressure {
            grid-column: span 2;
            background: linear-gradient(135deg, rgba(96, 135, 218, 0.92), rgba(125, 186, 255, 0.22));
            color: #08356f;
            border-top-color: rgba(48, 108, 196, 0.9);
        }

        .bubble-pressure .result-value {
            font-size: 2.7em;
            color: #0f2a55;
        }

        .verification {
            text-align: center;
            padding: 22px;
            background: rgba(255, 255, 255, 0.94);
            border-radius: 18px;
            border: 1px solid rgba(136, 156, 183, 0.2);
        }

        .success {
            color: #1a745a;
            font-weight: bold;
        }

        .error {
            color: #b24444;
            font-weight: bold;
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
            }
            
            .bubble-pressure {
                grid-column: span 1;
            }
        }
    </style>
</head>
<body>
    <div class="main-layout">
        <div class="form-panel">
            <h1>🧪 Calculateur de Pression de Bulle</h1>
            <div class="subtitle">Procédés et Ingénierie Chimique</div>
            <div class="badge">1ère Année - Excellence Académique</div>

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
                    <strong>Projet:</strong> {{ result.nom_projet }} | 
                    <strong>Chercheur:</strong> {{ result.nom }}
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
