from datetime import datetime, timezone
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
def now():
    return datetime.now(timezone.utc)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")
    created_at = db.Column(db.DateTime(timezone=True), default=now, nullable=False)
    videos = db.relationship("Video", backref="author", cascade="all, delete-orphan")
    comments = db.relationship("Comment", backref="author", cascade="all, delete-orphan")
    ratings = db.relationship("Rating", backref="user", cascade="all, delete-orphan")
    @property
    def is_admin(self):
        return self.role == "admin"

class Video(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, default="")
    filename = db.Column(db.String(255), unique=True, nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default="active", nullable=False)
    restriction_reason = db.Column(db.String(300), default="")
    created_at = db.Column(db.DateTime(timezone=True), default=now, nullable=False)
    comments = db.relationship("Comment", backref="video", cascade="all, delete-orphan")
    ratings = db.relationship("Rating", backref="video", cascade="all, delete-orphan")
    @property
    def likes_count(self):
        return Rating.query.filter_by(video_id=self.id, value=1).count()
    @property
    def dislikes_count(self):
        return Rating.query.filter_by(video_id=self.id, value=-1).count()

class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    video_id = db.Column(db.Integer, db.ForeignKey("video.id"), nullable=False)
    value = db.Column(db.SmallInteger, nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "video_id"), db.CheckConstraint("value IN (-1, 1)"))

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    video_id = db.Column(db.Integer, db.ForeignKey("video.id"), nullable=False)
    text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=now, nullable=False)
