import os

from flask_wtf.csrf import CSRFProtect

from flask import Flask, flash, redirect, render_template, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user

from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length

from models import Usuario, db


app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "estoEsDePrueba",
)

csrf = CSRFProtect(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///usuarios.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = "iniciar_sesion"
login_manager.login_message = "Inicia sesión para acceder a esa página."
login_manager.init_app(app)


@login_manager.user_loader
def cargar_usuario(user_id):
    try:
        return db.session.get(Usuario, int(user_id))
    except (TypeError, ValueError):
        return None


class RegistroForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=80)])
    email = EmailField(
        "Correo electrónico",
        validators=[DataRequired(), Email(), Length(max=120)],
    )
    password = PasswordField(
        "Contraseña",
        validators=[DataRequired(), Length(min=12, max=128)],
    )
    confirmar_password = PasswordField(
        "Confirmar contraseña",
        validators=[
            DataRequired(),
            EqualTo("password", message="Las contraseñas no coinciden."),
        ],
    )
    submit = SubmitField("Crear cuenta")


class LoginForm(FlaskForm):
    email = EmailField(
        "Correo electrónico",
        validators=[DataRequired(), Email(), Length(max=120)],
    )
    password = PasswordField(
        "Contraseña",
        validators=[DataRequired(), Length(max=128)],
    )
    submit = SubmitField("Iniciar sesión")


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if current_user.is_authenticated:
        return redirect(url_for("privado"))

    form = RegistroForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()

        usuario_existente = db.session.scalar(
            db.select(Usuario).where(Usuario.email == email)
        )
        if usuario_existente:
            flash("No se pudo crear la cuenta con esos datos.", "error")
            return render_template("registro.html", form=form)

        usuario = Usuario(
            nombre=form.nombre.data.strip(),
            email=email,
        )
        usuario.set_password(form.password.data)

        try:
            db.session.add(usuario)
            db.session.commit()
        except Exception:
            db.session.rollback()
            app.logger.exception("No se pudo guardar el usuario")
            flash("No se pudo completar el registro. Inténtalo de nuevo.", "error")
            return render_template("registro.html", form=form)

        login_user(usuario)
        return redirect(url_for("privado"))

    return render_template("registro.html", form=form)


@app.route("/iniciar-sesion", methods=["GET", "POST"])
def iniciar_sesion():
    if current_user.is_authenticated:
        return redirect(url_for("privado"))

    form = LoginForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        usuario = db.session.scalar(
            db.select(Usuario).where(Usuario.email == email)
        )

        # Mensaje genérico para no revelar qué correos están registrados.
        if usuario is None or not usuario.check_password(form.password.data):
            flash("Correo o contraseña incorrectos.", "error")
            return render_template("iniciar_sesion.html", form=form)

        login_user(usuario)
        return redirect(url_for("privado"))

    return render_template("iniciar_sesion.html", form=form)


@app.route("/privado")
@login_required
def privado():
    return render_template("privado.html", usuario=current_user)


@app.route("/cerrar-sesion", methods=["POST"])
@login_required
def cerrar_sesion():
    logout_user()
    flash("Has cerrado sesión.", "success")
    return redirect(url_for("inicio"))


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)