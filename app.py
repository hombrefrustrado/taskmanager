from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import os
from models import db, Note, User


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///notes.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-change-me")


db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

@app.before_request
def ensure_db():
    # Create tables if they don't exist
    db.create_all()

@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    if current_user.is_authenticated:
        # Filtrar solo las notas del usuario actual
        query = Note.query.filter_by(user_id=current_user.id)
        if q:
            query = query.filter((Note.title.contains(q)) | (Note.content.contains(q)))
        notes = query.order_by(Note.id.desc()).all()
    else:
        # Usuario no logueado, no mostrar notas
        notes = []
    return render_template("index.html",user=current_user, notes=notes, q=q)

@app.route("/create", methods=["GET", "POST"])
@login_required
def create():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        if not title or not content:
            flash("Título y contenido son obligatorios.", "error")
            return redirect(url_for("create"))
        note = Note(
            title=title, 
            content=content,
            user_id=current_user.id
            )
        db.session.add(note)
        db.session.commit()
        flash("Nota creada correctamente.", "success")
        return redirect(url_for("index"))
    return render_template("create.html")

@app.route("/<int:note_id>/edit", methods=["GET", "POST"])
@login_required
def edit(note_id):
    note = Note.query.get_or_404(note_id)

    if note.user_id != current_user.id:
        flash("No tienes permiso para editar esta nota.", "error")
        return redirect(url_for("index"))
    
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        if not title or not content:
            flash("Título y contenido son obligatorios.", "error")
            return redirect(url_for("edit", note_id=note.id))
        note.title = title
        note.content = content
        db.session.commit()
        flash("Nota actualizada.", "success")
        return redirect(url_for("index"))
    return render_template("edit.html", note=note)

@app.route("/<int:note_id>/delete", methods=["POST"])
@login_required
def delete(note_id):
    note = Note.query.get_or_404(note_id)
    
    if note.user_id != current_user.id:
        flash("No tienes permiso para eliminar esta nota.", "error")
        return redirect(url_for("index"))
    
    db.session.delete(note)
    db.session.commit()
    flash("Nota eliminada.", "success")
    return redirect(url_for("index"))

@app.route("/login",methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.verify_password(password):
            login_user(user)
            flash('Has iniciado sesión correctamente.', 'success')
            return redirect(url_for('index'))
        else:
            flash('Email o contraseña incorrectos.', 'danger')
    
    return render_template('login.html')


@app.route("/register",methods=['GET','POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'GET':
        return render_template('register.html')
    elif request.method == 'POST':
        name = request.form.get('username')
        password = request.form.get('password')
        

        if User.query.filter_by(username=name).first():
            flash('Nombre de usuario en uso actualmente, usa otro')
            return redirect(url_for('register'))
        
        def generate_random_id(length=8):
            import string
            import secrets
            """Genera un ID alfanumérico único de 8 caracteres"""
            alphabet = string.ascii_letters + string.digits  # A-Z, a-z, 0-9
            while True:
                user_id = ''.join(secrets.choice(alphabet) for _ in range(8))
                if not User.query.get(user_id):  # Verifica que no exista
                    return user_id
        random_id = generate_random_id()
        while User.query.get(random_id):
            random_id = generate_random_id()
        
        new_user = User(
            id=random_id,
            username=name,
            
        )
        new_user.password = password
        db.session.add(new_user)
        db.session.commit()
        flash("Inicio de sesion exitoso")
        return redirect(url_for('login'))
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesion de manera exitosa')
    return redirect(url_for('index'))
if __name__ == "__main__":
    app.run(debug=True)
