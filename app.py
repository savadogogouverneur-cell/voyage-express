from flask import Flask, render_template, request, redirect, url_for, flash
from flask_socketio import SocketIO, emit
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///voyages.db"
app.config["SECRET_KEY"] = "voyageexpress2026"
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "connexion"
socketio = SocketIO(app)

# MODELES
class Utilisateur(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    mot_de_passe = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.now)

class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("utilisateur.id"))
    ville = db.Column(db.String(100))
    date = db.Column(db.String(50))
    jours = db.Column(db.Integer)
    voyageurs = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now)

class BilletAvion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("utilisateur.id"))
    ville = db.Column(db.String(100))
    classe = db.Column(db.String(50))
    prix = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now)

class DemandeVisa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("utilisateur.id"))
    nom = db.Column(db.String(100))
    nationalite = db.Column(db.String(100))
    passeport = db.Column(db.String(50))
    arrivee = db.Column(db.String(50))
    type_visa = db.Column(db.String(50))
    ville = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.now)

@login_manager.user_loader
def load_user(user_id):
    return Utilisateur.query.get(int(user_id))

destinations = [
    {"id": 1, "pays": "France", "ville": "Paris", "description": "La ville de l'amour", "emoji": "🗼", "image": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=400"},
    {"id": 2, "pays": "Japon", "ville": "Tokyo", "description": "Mélange de modernité et tradition", "emoji": "🗾", "image": "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=400"},
    {"id": 3, "pays": "Maroc", "ville": "Marrakech", "description": "La ville rouge", "emoji": "🕌", "image": "https://images.unsplash.com/photo-1597212618440-806262de4f2b?w=400"},
    {"id": 4, "pays": "USA", "ville": "New York", "description": "La ville qui ne dort jamais", "emoji": "🗽", "image": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=400"},
    {"id": 5, "pays": "Italie", "ville": "Rome", "description": "La ville éternelle", "emoji": "🏛️", "image": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=400"},
    {"id": 6, "pays": "Thaïlande", "ville": "Bangkok", "description": "Temples et street food", "emoji": "🛕", "image": "https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=400"},
    {"id": 7, "pays": "Burkina Faso", "ville": "Ouagadougou", "description": "La ville des hommes intègres", "emoji": "🌍", "image": "https://images.unsplash.com/photo-1547471080-7cc2caa01a7e?w=400"},
    {"id": 8, "pays": "Sénégal", "ville": "Dakar", "description": "La porte de l'Afrique de l'Ouest", "emoji": "🌊", "image": "https://images.unsplash.com/photo-1580746738099-b2d3e5d2e8e4?w=400"},
    {"id": 9, "pays": "Côte d'Ivoire", "ville": "Abidjan", "description": "La perle des lagunes", "emoji": "🏙️", "image": "https://images.unsplash.com/photo-1612697517391-d5b5a9064f59?w=400"},
    {"id": 10, "pays": "Egypte", "ville": "Le Caire", "description": "La ville des pharaons", "emoji": "🏺", "image": "https://images.unsplash.com/photo-1539650116574-75c0c6d73f6e?w=400"},
    {"id": 11, "pays": "Espagne", "ville": "Barcelone", "description": "Art, plage et architecture", "emoji": "🏖️", "image": "https://images.unsplash.com/photo-1583422409516-2895a77efded?w=400"},
    {"id": 12, "pays": "Emirats Arabes", "ville": "Dubaï", "description": "La ville du futur", "emoji": "🏗️", "image": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=400"},
]

hotels = {
    "Paris": [
        {"nom": "Hôtel Eiffel", "etoiles": 5, "prix": 250, "emoji": "🏰"},
        {"nom": "Paris Centre", "etoiles": 3, "prix": 120, "emoji": "🏨"},
        {"nom": "Budget Paris", "etoiles": 2, "prix": 60, "emoji": "🛏️"},
    ],
    "Tokyo": [
        {"nom": "Tokyo Palace", "etoiles": 5, "prix": 300, "emoji": "🏯"},
        {"nom": "Shibuya Inn", "etoiles": 3, "prix": 100, "emoji": "🏨"},
        {"nom": "Tokyo Budget", "etoiles": 2, "prix": 50, "emoji": "🛏️"},
    ],
    "Marrakech": [
        {"nom": "Riad Royal", "etoiles": 5, "prix": 200, "emoji": "🕌"},
        {"nom": "Medina Hotel", "etoiles": 3, "prix": 80, "emoji": "🏨"},
        {"nom": "Atlas Budget", "etoiles": 2, "prix": 40, "emoji": "🛏️"},
    ],
    "New York": [
        {"nom": "Manhattan Tower", "etoiles": 5, "prix": 400, "emoji": "🗽"},
        {"nom": "Brooklyn Inn", "etoiles": 3, "prix": 150, "emoji": "🏨"},
        {"nom": "NYC Budget", "etoiles": 2, "prix": 80, "emoji": "🛏️"},
    ],
    "Rome": [
        {"nom": "Hotel Colosseo", "etoiles": 5, "prix": 280, "emoji": "🏛️"},
        {"nom": "Roma Centro", "etoiles": 3, "prix": 110, "emoji": "🏨"},
        {"nom": "Roma Budget", "etoiles": 2, "prix": 55, "emoji": "🛏️"},
    ],
    "Bangkok": [
        {"nom": "Bangkok Palace", "etoiles": 5, "prix": 180, "emoji": "🛕"},
        {"nom": "Sukhumvit Inn", "etoiles": 3, "prix": 70, "emoji": "🏨"},
        {"nom": "Thai Budget", "etoiles": 2, "prix": 30, "emoji": "🛏️"},
    ],
    "Ouagadougou": [
        {"nom": "Hôtel Indépendance", "etoiles": 5, "prix": 120, "emoji": "🌍"},
        {"nom": "Hôtel Ricardo", "etoiles": 3, "prix": 60, "emoji": "🏨"},
        {"nom": "Pension Watinoma", "etoiles": 2, "prix": 25, "emoji": "🛏️"},
    ],
    "Dakar": [
        {"nom": "Terrou-Bi", "etoiles": 5, "prix": 150, "emoji": "🌊"},
        {"nom": "Hôtel Lagon", "etoiles": 3, "prix": 70, "emoji": "🏨"},
        {"nom": "Dakar Budget", "etoiles": 2, "prix": 30, "emoji": "🛏️"},
    ],
    "Abidjan": [
        {"nom": "Sofitel Abidjan", "etoiles": 5, "prix": 160, "emoji": "🏙️"},
        {"nom": "Hôtel Plateau", "etoiles": 3, "prix": 75, "emoji": "🏨"},
        {"nom": "Abidjan Budget", "etoiles": 2, "prix": 35, "emoji": "🛏️"},
    ],
    "Le Caire": [
        {"nom": "Marriott Cairo", "etoiles": 5, "prix": 200, "emoji": "🏺"},
        {"nom": "Hôtel Pyramides", "etoiles": 3, "prix": 90, "emoji": "🏨"},
        {"nom": "Cairo Budget", "etoiles": 2, "prix": 40, "emoji": "🛏️"},
    ],
    "Barcelone": [
        {"nom": "Hotel Arts", "etoiles": 5, "prix": 320, "emoji": "🏖️"},
        {"nom": "Barcelona Centre", "etoiles": 3, "prix": 130, "emoji": "🏨"},
        {"nom": "Barcelona Budget", "etoiles": 2, "prix": 65, "emoji": "🛏️"},
    ],
    "Dubaï": [
        {"nom": "Burj Al Arab", "etoiles": 5, "prix": 1500, "emoji": "🏗️"},
        {"nom": "Dubai Marina", "etoiles": 3, "prix": 200, "emoji": "🏨"},
        {"nom": "Dubai Budget", "etoiles": 2, "prix": 80, "emoji": "🛏️"},
    ],
}

@app.route("/")
def accueil():
    return render_template("destinations.html", destinations=destinations)

@app.route("/inscription", methods=["GET", "POST"])
def inscription():
    if request.method == "POST":
        nom = request.form["nom"]
        email = request.form["email"]
        mot_de_passe = request.form["mot_de_passe"]
        existant = Utilisateur.query.filter_by(email=email).first()
        if existant:
            flash("Cet email est déjà utilisé !", "danger")
            return redirect(url_for("inscription"))
        hashed = generate_password_hash(mot_de_passe)
        user = Utilisateur(nom=nom, email=email, mot_de_passe=hashed)
        db.session.add(user)
        db.session.commit()
        flash("Compte créé avec succès ! Connectez-vous.", "success")
        return redirect(url_for("connexion"))
    return render_template("inscription.html")

@app.route("/connexion", methods=["GET", "POST"])
def connexion():
    if request.method == "POST":
        email = request.form["email"]
        mot_de_passe = request.form["mot_de_passe"]
        user = Utilisateur.query.filter_by(email=email).first()
        if user and check_password_hash(user.mot_de_passe, mot_de_passe):
            login_user(user)
            return redirect(url_for("accueil"))
        flash("Email ou mot de passe incorrect !", "danger")
    return render_template("connexion.html")

@app.route("/deconnexion")
@login_required
def deconnexion():
    logout_user()
    return redirect(url_for("accueil"))

@app.route("/profil")
@login_required
def profil():
    reservations = Reservation.query.filter_by(user_id=current_user.id).all()
    billets = BilletAvion.query.filter_by(user_id=current_user.id).all()
    visas = DemandeVisa.query.filter_by(user_id=current_user.id).all()
    return render_template("profil.html", reservations=reservations, billets=billets, visas=visas)

@app.route("/reserver/<int:id>")
def reserver(id):
    destination = destinations[id - 1]
    return render_template("reservation.html", destination=destination)

@app.route("/hotels/<ville>")
def voir_hotels(ville):
    liste_hotels = hotels.get(ville, [])
    return render_template("hotels.html", ville=ville, hotels=liste_hotels)

@app.route("/confirmation", methods=["POST"])
def confirmation():
    ville = request.form["ville"]
    jours = request.form["jours"]
    date = request.form["date"]
    voyageurs = request.form["voyageurs"]
    hotel = request.form.get("hotel", "Non choisi")
    user_id = current_user.id if current_user.is_authenticated else None
    reservation = Reservation(user_id=user_id, ville=ville, date=date, jours=int(jours), voyageurs=int(voyageurs))
    db.session.add(reservation)
    db.session.commit()
    return render_template("confirmation.html", ville=ville, jours=jours, date=date, voyageurs=voyageurs, hotel=hotel)

@app.route("/avion/<ville>")
def avion(ville):
    return render_template("avion.html", ville=ville)

@app.route("/confirmation_avion/<ville>/<classe>/<prix>")
def confirmation_avion(ville, classe, prix):
    from datetime import date
    today = date.today().strftime("%d/%m/%Y")
    user_id = current_user.id if current_user.is_authenticated else None
    billet = BilletAvion(user_id=user_id, ville=ville, classe=classe, prix=int(prix))
    db.session.add(billet)
    db.session.commit()
    return render_template("confirmation_avion.html", ville=ville, classe=classe, prix=prix, date=today)

@app.route("/visa/<ville>")
def visa(ville):
    return render_template("visa.html", ville=ville)

@app.route("/confirmation_visa", methods=["POST"])
def confirmation_visa():
    nom = request.form["nom"]
    nationalite = request.form["nationalite"]
    passeport = request.form["passeport"]
    arrivee = request.form["arrivee"]
    type_visa = request.form["type_visa"]
    ville = request.form["ville"]
    user_id = current_user.id if current_user.is_authenticated else None
    demande = DemandeVisa(user_id=user_id, nom=nom, nationalite=nationalite, passeport=passeport, arrivee=arrivee, type_visa=type_visa, ville=ville)
    db.session.add(demande)
    db.session.commit()
    return render_template("confirmation_visa.html", nom=nom, nationalite=nationalite, passeport=passeport, arrivee=arrivee, type_visa=type_visa, ville=ville)

@app.route("/admin")
def admin():
    reservations = Reservation.query.order_by(Reservation.created_at.desc()).all()
    billets = BilletAvion.query.order_by(BilletAvion.created_at.desc()).all()
    visas = DemandeVisa.query.order_by(DemandeVisa.created_at.desc()).all()
    utilisateurs = Utilisateur.query.all()
    return render_template("admin.html", reservations=reservations, billets=billets, visas=visas, utilisateurs=utilisateurs)

class Paiement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("utilisateur.id"))
    ville = db.Column(db.String(100))
    service = db.Column(db.String(100))
    montant = db.Column(db.Integer)
    nom_carte = db.Column(db.String(100))
    email = db.Column(db.String(100))
    reference = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.now)

@app.route("/paiement/<ville>/<service>/<montant>")
def paiement(ville, service, montant):
    return render_template("paiement.html", ville=ville, service=service, montant=montant)
@app.route("/confirmation_paiement", methods=["POST"])
def confirmation_paiement():
    ville = request.form["ville"]
    service = request.form["service"]
    montant = request.form["montant"]
    nom_carte = request.form["nom_carte"]
    email = request.form["email"]
    from datetime import date
    import random
    today = date.today().strftime("%d/%m/%Y")
    reference = str(random.randint(100000, 999999))
    user_id = current_user.id if current_user.is_authenticated else None
    paiement = Paiement(user_id=user_id, ville=ville, service=service, montant=int(montant), nom_carte=nom_carte, email=email, reference=reference)
    db.session.add(paiement)
    db.session.commit()
    return render_template("confirmation_paiement.html", ville=ville, service=service, montant=montant, nom_carte=nom_carte, email=email, date=today, reference=reference)
with app.app_context():
    db.create_all()

@app.route("/chat")
def chat():
    return render_template("chat.html")

@socketio.on("message")
def handle_message(data):
    emit("message", data, broadcast=True)

if __name__ == "__main__":
    socketio.run(app, debug=True)