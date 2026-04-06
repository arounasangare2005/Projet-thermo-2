from flask import Flask, request, render_template_string
import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="Thermo-db"
)

cursor = db.cursor()

app = Flask(__name__)

html = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Calcul Pression de Bulle</title>
</head>
<body>
    <h1>Bonjour ! C'est ton premier site Flask !</h1>
    <form method="POST">
        x1 : <input type="text" name="x1" required><br>
        x2 : <input type="text" name="x2" required><br>
        P1_sat : <input type="text" name="P1_sat" required><br>
        P2_sat : <input type="text" name="P2_sat" required><br>
        <input type="submit" value="Calculer">
    </form>

    {% if result %}
        <h2>Résultats :</h2>
        <p>Pression de bulle : {{ result.P_bulle }}</p>
        <p>y1 : {{ result.y1 }}</p>
        <p>y2 : {{ result.y2 }}</p>
        <p>y1 + y2 = {{ result.y1 + result.y2 }}</p>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        x1 = float(request.form["x1"])
        x2 = float(request.form["x2"])
        P1_sat = float(request.form["P1_sat"])
        P2_sat = float(request.form["P2_sat"])

        P_bulle = x1 * P1_sat + x2 * P2_sat
        y1 = (x1 * P1_sat) / P_bulle
        y2 = (x2 * P2_sat) / P_bulle
        cursor.execute(
            "INSERT INTO calculs (x1, x2, P1_sat, P2_sat, P_bulle, y1, y2) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (x1, x2, P1_sat, P2_sat, P_bulle, y1, y2)
        )
        db.commit()

        result = {"P_bulle": P_bulle, "y1": y1, "y2": y2}

    return render_template_string(html, result=result)

if __name__ == "__main__":
    app.run(debug=True)