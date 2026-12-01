# Importando o Flask para a aplicação
from flask import Flask
# Importando o SocketIO
from flask_socketio import SocketIO
# Importando o SQLAlchemy
from models.database import db
# Importando os Controllers (rotas e chat)
from controllers import routes, chat
# Importando a biblioteca OS (Manipula o sistema operacional)
import os

# Carregando o Flask na variável "app"
app = Flask(__name__, template_folder='views')

# Pasta base do projeto
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Passando o endereço do banco para o Flask-SQLAlchemy (SQLite)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + \
    os.path.join(BASE_DIR, 'models/rede_social.sqlite3')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# DEFININDO UMA CHAVE SECRETA
app.config['SECRET_KEY'] = 'chave_secreta_rede_social'
# DEFININDO O TEMPO DA SESSÃO
app.config['PERMANENT_SESSION_LIFETIME'] = 3600
# DEFININDO A PASTA QUE RECEBERÁ OS UPLOADS
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'static/uploads')
# DEFININDO TAMANHO MÁXIMO DE ARQUIVOS DE UPLOAD (16 MB)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Configuração do SocketIO
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# Enviando a variável app para as rotas
routes.init_app(app)
# Iniciando o controller de chat
chat.init_app(socketio)

# Iniciando o servidor na porta 5000
if __name__ == '__main__':
    # Cria a pasta de uploads caso não exista
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    # Inicializando o FLASK-SQLALCHEMY
    db.init_app(app=app)
    # Enviando a requisição para criar as tabelas
    with app.app_context():
        db.create_all()
    # Inicializando o servidor
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
