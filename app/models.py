from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Materia(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    categoria = db.Column(db.String(100))
    imagem = db.Column(db.String(300))
    video = db.Column(db.String(300))
    audio = db.Column(db.String(300))
    texto = db.Column(db.Text)
    legenda_video = db.Column(db.String(300), nullable=True)
    legenda_audio = db.Column(db.String(300), nullable=True)
    autor_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    autor = db.relationship('Usuario', backref='materias')

    perguntas = db.relationship(
        "Pergunta",
        backref="materia",
        cascade="all, delete-orphan",
        lazy=True
    )


class Pergunta(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    materia_id = db.Column(
        db.Integer,
        db.ForeignKey("materia.id"),
        nullable=False
    )

    enunciado = db.Column(db.Text, nullable=False)

    alternativa_a = db.Column(db.String(300), nullable=False)
    alternativa_b = db.Column(db.String(300), nullable=False)
    alternativa_c = db.Column(db.String(300), nullable=False)

    correta = db.Column(db.String(1), nullable=False)


class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha = db.Column(db.String(200), nullable=False)
    tipo = db.Column(db.String(20), nullable=False, default="usuario")