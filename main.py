from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Configurar base de datos SQLite
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///peliculas.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ============ MODELO DE PELÍCULA ============
class Pelicula(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    genero = db.Column(db.String(50), nullable=False)
    calificacion = db.Column(db.Float, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "genero": self.genero,
            "calificacion": self.calificacion
        }

# ============ RUTAS DE LA API ============

# Ruta de bienvenida
@app.route("/")
def home():
    return jsonify({"mensaje": "Bienvenido a la API de Películas"})

# GET /peliculas - Obtener todas las películas
@app.route("/peliculas", methods=["GET"])
def get_peliculas():
    peliculas = Pelicula.query.all()
    return jsonify([pelicula.to_dict() for pelicula in peliculas])

# GET /peliculas/<id> - Obtener una película por ID
@app.route("/peliculas/<int:id>", methods=["GET"])
def get_pelicula(id):
    pelicula = Pelicula.query.get(id)
    if pelicula:
        return jsonify(pelicula.to_dict())
    else:
        return jsonify({"error": "No existe la película"}), 404

# POST /peliculas - Crear nueva película
@app.route("/peliculas", methods=["POST"])
def add_pelicula():
    data = request.get_json()
    
    # Validaciones
    if not data.get("titulo"):
        return jsonify({"error": "El título es obligatorio"}), 400
    if not data.get("genero"):
        return jsonify({"error": "El género es obligatorio"}), 400
    
    calificacion = data.get("calificacion")
    if calificacion is None:
        return jsonify({"error": "La calificación es obligatoria"}), 400
    if calificacion < 0 or calificacion > 10:
        return jsonify({"error": "La calificación debe estar entre 0 y 10"}), 400
    
    nueva_pelicula = Pelicula(
        titulo=data["titulo"],
        genero=data["genero"],
        calificacion=calificacion
    )
    db.session.add(nueva_pelicula)
    db.session.commit()
    return jsonify(nueva_pelicula.to_dict()), 201

# PUT /peliculas/<id> - Actualizar película completa
@app.route("/peliculas/<int:id>", methods=["PUT"])
def update_pelicula(id):
    data = request.get_json()
    pelicula = Pelicula.query.get(id)
    
    if not pelicula:
        return jsonify({"error": "No existe la película"}), 404
    
    if data.get("calificacion") is not None:
        if data["calificacion"] < 0 or data["calificacion"] > 10:
            return jsonify({"error": "La calificación debe estar entre 0 y 10"}), 400
    
    pelicula.titulo = data.get("titulo", pelicula.titulo)
    pelicula.genero = data.get("genero", pelicula.genero)
    pelicula.calificacion = data.get("calificacion", pelicula.calificacion)
    
    db.session.commit()
    return jsonify(pelicula.to_dict())

# DELETE /peliculas/<id> - Eliminar película
@app.route("/peliculas/<int:id>", methods=["DELETE"])
def delete_pelicula(id):
    pelicula = Pelicula.query.get(id)
    if pelicula:
        db.session.delete(pelicula)
        db.session.commit()
        return jsonify({"mensaje": "Película eliminada correctamente"})
    else:
        return jsonify({"error": "No existe la película"}), 404

# ============ INICIAR SERVIDOR ============
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    print("\n🎬 API de Películas corriendo en http://localhost:5000")
    print("📋 Endpoints disponibles:")
    print("   GET    /peliculas")
    print("   GET    /peliculas/<id>")
    print("   POST   /peliculas")
    print("   PUT    /peliculas/<id>")
    print("   DELETE /peliculas/<id>\n")
    app.run(debug=True)