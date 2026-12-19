import os, uuid
from pathlib import Path
from functools import wraps
import click
from flask import Flask, render_template, redirect, url_for, flash, request, abort, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm, CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from wtforms import StringField, PasswordField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from config import Config
from models import db, User, Video, Rating, Comment

app = Flask(__name__)
app.config.from_object(Config)
Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
Path(app.instance_path).mkdir(parents=True, exist_ok=True)
db.init_app(app)
CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Войдите, чтобы продолжить."

@login_manager.user_loader
def load_user(uid):
    return db.session.get(User, int(uid))

def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapped(*a, **kw):
        if not current_user.is_admin:
            abort(403)
        return fn(*a, **kw)
    return wrapped

def allowed_file(name):
    return "." in name and name.rsplit(".", 1)[1].lower() in app.config["ALLOWED_VIDEO_EXTENSIONS"]

class RegisterForm(FlaskForm):
    username = StringField("Логин", validators=[DataRequired(), Length(min=3, max=40)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Пароль", validators=[DataRequired(), Length(min=8)])
    confirm = PasswordField("Повтор пароля", validators=[DataRequired(), EqualTo("password")])
    submit = SubmitField("Зарегистрироваться")
    def validate_username(self, field):
        if User.query.filter_by(username=field.data.strip()).first():
            raise ValidationError("Логин уже занят.")
    def validate_email(self, field):
        if User.query.filter_by(email=field.data.strip().lower()).first():
            raise ValidationError("Email уже зарегистрирован.")

class LoginForm(FlaskForm):
    username = StringField("Логин", validators=[DataRequired()])
    password = PasswordField("Пароль", validators=[DataRequired()])
    submit = SubmitField("Войти")

class UploadForm(FlaskForm):
    title = StringField("Название", validators=[DataRequired(), Length(max=120)])
    description = TextAreaField("Описание", validators=[Length(max=5000)])
    submit = SubmitField("Загрузить")

class CommentForm(FlaskForm):
    text = TextAreaField("Комментарий", validators=[DataRequired(), Length(max=2000)])
    submit = SubmitField("Отправить")

@app.context_processor
def common():
    return {"site_name": "VideoHost"}

@app.get("/")
def index():
    q = request.args.get("q", "").strip()
    query = Video.query.filter_by(status="active")
    if q:
        query = query.filter(Video.title.ilike(f"%{q}%"))
    return render_template("index.html", videos=query.order_by(Video.created_at.desc()).all(), query=q)

@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(username=form.username.data.strip(), email=form.email.data.strip().lower(),
                    password_hash=generate_password_hash(form.password.data), role="user")
        db.session.add(user); db.session.commit(); login_user(user)
        flash("Аккаунт создан.", "success")
        return redirect(url_for("index"))
    return render_template("register.html", form=form)

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data.strip()).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            nxt = request.args.get("next", "")
            if nxt.startswith("/") and not nxt.startswith("//"):
                return redirect(nxt)
            return redirect(url_for("index"))
        flash("Неверный логин или пароль.", "danger")
    return render_template("login.html", form=form)

@app.post("/logout")
@login_required
def logout():
    logout_user(); flash("Вы вышли из аккаунта.", "info")
    return redirect(url_for("index"))

@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    form = UploadForm()
    if form.validate_on_submit():
        f = request.files.get("video")
        if not f or not f.filename:
            flash("Выберите видеофайл.", "danger")
        elif not allowed_file(f.filename):
            flash("Разрешены MP4, WebM и MOV.", "danger")
        else:
            original = secure_filename(f.filename) or "video"
            ext = original.rsplit(".", 1)[1].lower()
            stored = uuid.uuid4().hex + "." + ext
            f.save(os.path.join(app.config["UPLOAD_FOLDER"], stored))
            video = Video(user_id=current_user.id, title=form.title.data.strip(),
                          description=(form.description.data or "").strip(),
                          filename=stored, original_filename=original)
            db.session.add(video); db.session.commit()
            flash("Видео опубликовано.", "success")
            return redirect(url_for("video_detail", video_id=video.id))
    return render_template("upload.html", form=form)

@app.route("/video/<int:video_id>", methods=["GET", "POST"])
def video_detail(video_id):
    video = db.get_or_404(Video, video_id)
    if video.status == "blocked" and not (current_user.is_authenticated and current_user.is_admin):
        abort(404)
    form = CommentForm()
    if request.method == "POST":
        if not current_user.is_authenticated:
            return redirect(url_for("login", next=request.path))
        if form.validate_on_submit():
            db.session.add(Comment(user_id=current_user.id, video_id=video.id, text=form.text.data.strip()))
            db.session.commit(); flash("Комментарий добавлен.", "success")
            return redirect(url_for("video_detail", video_id=video.id) + "#comments")
    rating = Rating.query.filter_by(user_id=current_user.id, video_id=video.id).first() if current_user.is_authenticated else None
    comments = Comment.query.filter_by(video_id=video.id).order_by(Comment.created_at.desc()).all()
    return render_template("video.html", video=video, form=form, comments=comments, my_rating=rating.value if rating else None)

@app.get("/media/<int:video_id>")
def media(video_id):
    video = db.get_or_404(Video, video_id)
    if video.status == "blocked" and not (current_user.is_authenticated and current_user.is_admin):
        abort(404)
    return send_from_directory(app.config["UPLOAD_FOLDER"], video.filename, conditional=True)

@app.post("/video/<int:video_id>/rate/<int:value>")
@login_required
def rate(video_id, value):
    if value not in (-1, 1): abort(400)
    video = db.get_or_404(Video, video_id)
    if video.status != "active" and not current_user.is_admin: abort(404)
    item = Rating.query.filter_by(user_id=current_user.id, video_id=video.id).first()
    if item and item.value == value: db.session.delete(item)
    elif item: item.value = value
    else: db.session.add(Rating(user_id=current_user.id, video_id=video.id, value=value))
    db.session.commit()
    return redirect(url_for("video_detail", video_id=video.id))

@app.post("/comment/<int:comment_id>/delete")
@login_required
def delete_comment(comment_id):
    c = db.get_or_404(Comment, comment_id)
    if c.user_id != current_user.id and not current_user.is_admin: abort(403)
    vid = c.video_id; db.session.delete(c); db.session.commit()
    flash("Комментарий удалён.", "success")
    return redirect(url_for("video_detail", video_id=vid) + "#comments")

@app.post("/video/<int:video_id>/delete")
@login_required
def delete_video(video_id):
    v = db.get_or_404(Video, video_id)
    if v.user_id != current_user.id and not current_user.is_admin: abort(403)
    path = os.path.join(app.config["UPLOAD_FOLDER"], v.filename)
    db.session.delete(v); db.session.commit()
    if os.path.isfile(path): os.remove(path)
    flash("Видео удалено.", "success")
    return redirect(url_for("admin_dashboard" if current_user.is_admin else "profile"))

@app.get("/profile")
@login_required
def profile():
    videos = Video.query.filter_by(user_id=current_user.id).order_by(Video.created_at.desc()).all()
    return render_template("profile.html", videos=videos)

@app.get("/admin")
@admin_required
def admin_dashboard():
    q = request.args.get("q", "").strip()
    query = Video.query.join(User).order_by(Video.created_at.desc())
    if q: query = query.filter(db.or_(Video.title.ilike(f"%{q}%"), User.username.ilike(f"%{q}%")))
    return render_template("admin/dashboard.html", videos=query.all(), query=q, users_count=User.query.count())

@app.post("/admin/video/<int:video_id>/toggle")
@admin_required
def toggle_video(video_id):
    v = db.get_or_404(Video, video_id)
    if v.status == "active":
        v.status = "blocked"
        v.restriction_reason = (request.form.get("reason", "").strip()[:300] or "Ограничено администратором")
        flash("Видео заблокировано.", "warning")
    else:
        v.status = "active"; v.restriction_reason = ""
        flash("Видео разблокировано.", "success")
    db.session.commit()
    return redirect(url_for("admin_dashboard"))

@app.errorhandler(403)
def e403(_): return render_template("error.html", code=403, message="Недостаточно прав."), 403
@app.errorhandler(404)
def e404(_): return render_template("error.html", code=404, message="Страница не найдена."), 404
@app.errorhandler(413)
def e413(_): return render_template("error.html", code=413, message="Файл больше 500 МБ."), 413

@app.cli.command("init-db")
def init_db():
    db.create_all()
    click.echo("Таблицы базы данных созданы.")

@app.cli.command("create-admin")
@click.option("--username", prompt=True)
@click.option("--email", prompt=True)
@click.password_option()
def create_admin(username, email, password):
    db.create_all()
    if User.query.filter(db.or_(User.username == username, User.email == email.lower())).first():
        raise click.ClickException("Пользователь с таким логином или email уже существует.")
    db.session.add(User(username=username, email=email.lower(),
                        password_hash=generate_password_hash(password), role="admin"))
    db.session.commit()
    click.echo("Администратор создан.")

if __name__ == "__main__":
    with app.app_context(): db.create_all()
    app.run(debug=True)
