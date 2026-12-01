# Importando o Flask-SQLAlchemy
from flask_sqlalchemy import SQLAlchemy
# Importando o datetime para a data da postagem
from datetime import datetime
# Carregando o SQLAlchemy em uma variável
db = SQLAlchemy()


# Tabela de usuários
class Usuario(db.Model):
    # Atributos (colunas)
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False)

    # Relacionamento 1 para N com Post
    posts = db.relationship('Post', backref='autor', lazy=True)

    # Função construtora
    def __init__(self, nome, email, senha):
        self.nome = nome
        self.email = email
        self.senha = senha


# Tabela de postagens (fotos)
class Post(db.Model):
    # Atributos (colunas)
    id = db.Column(db.Integer, primary_key=True)
    imagem = db.Column(db.String(255), nullable=False)
    legenda = db.Column(db.String(255), nullable=True)
    data_post = db.Column(db.DateTime, default=datetime.now)
    # Chave estrangeira (autor da postagem)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'),
                           nullable=False)

    # Relacionamento 1 para N com Curtida (apaga as curtidas junto com o post)
    curtidas = db.relationship('Curtida', backref='post', lazy=True,
                               cascade='all, delete-orphan')

    # Função construtora
    def __init__(self, imagem, legenda, usuario_id):
        self.imagem = imagem
        self.legenda = legenda
        self.usuario_id = usuario_id


# Tabela de curtidas (quem curtiu qual post)
class Curtida(db.Model):
    # Atributos (colunas)
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'),
                           nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'),
                        nullable=False)

    # Função construtora
    def __init__(self, usuario_id, post_id):
        self.usuario_id = usuario_id
        self.post_id = post_id
