# Importando o Flask para a aplicação
from flask import render_template, request, redirect, url_for, flash, session
# Importando os Models
from models.database import db, Usuario, Post, Curtida
# Importando a biblioteca Werkzeug
from werkzeug.security import generate_password_hash, check_password_hash
# Importando a biblioteca OS (Manipula o sistema operacional)
import os
# Importando a biblioteca UUID (Gera um nome aleatório para o arquivo)
import uuid
# Importando o datetime para calcular o tempo da postagem
from datetime import datetime


# Criando a função principal para inicializar as rotas
def init_app(app):
    # FUNÇÃO DE MIDDLEWARE
    @app.before_request
    def check_auth():
        # Rotas que PRECISAM de autenticação
        rotasProtegidas = ['feed', 'upload', 'chat', 'deletar', 'curtir']
        # Se o usuário tentar acessar uma rota protegida sem estar autenticado
        if request.endpoint in rotasProtegidas and 'user_id' not in session:
            flash('Faça login para acessar essa página!', 'warning')
            return redirect(url_for('login'))

    # FILTRO DO JINJA PARA MOSTRAR O TEMPO (ex: "há 5 min")
    @app.template_filter('tempo')
    def tempo(data):
        segundos = int((datetime.now() - data).total_seconds())
        if segundos < 60:
            return 'agora mesmo'
        if segundos < 3600:
            return f'há {segundos // 60} min'
        if segundos < 86400:
            return f'há {segundos // 3600} h'
        if segundos < 7 * 86400:
            return f'há {segundos // 86400} d'
        return data.strftime('%d/%m/%Y')

    # LISTA DE EXTENSÕES PERMITIDAS
    FILE_TYPES = set(['png', 'jpg', 'jpeg', 'gif'])

    # FUNÇÃO PARA VALIDAR O TIPO DE ARQUIVO ENVIADO
    def arquivos_permitidos(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in FILE_TYPES

    # ROTA PRINCIPAL
    @app.route('/')
    def home():
        # Se estiver logado vai para o feed, senão vai para o login
        if 'user_id' in session:
            return redirect(url_for('feed'))
        return redirect(url_for('login'))

    # ROTA DE CADASTRO
    @app.route('/cadastro', methods=['GET', 'POST'])
    def cadastro():
        if request.method == 'POST':
            # COLETA OS DADOS DO FORMULÁRIO
            nome = request.form['nome']
            email = request.form['email']
            senha = request.form['senha']
            # VERIFICANDO SE O E-MAIL JÁ ESTÁ CADASTRADO
            if Usuario.query.filter_by(email=email).first():
                flash('Este e-mail já está cadastrado!', 'danger')
                return redirect(url_for('cadastro'))
            # GERANDO O HASH DE SENHA (CRIPTOGRAFIA)
            senha_com_hash = generate_password_hash(senha, method='scrypt')
            # ENVIANDO OS DADOS PARA O MODEL
            novo_usuario = Usuario(nome=nome, email=email, senha=senha_com_hash)
            # GRAVANDO NO BANCO
            db.session.add(novo_usuario)
            db.session.commit()
            flash('Cadastro realizado com sucesso! Faça seu login.', 'success')
            return redirect(url_for('login'))
        return render_template('cadastro.html')

    # ROTA DE LOGIN
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        # VERIFICANDO SE O MÉTODO É POST
        if request.method == 'POST':
            # COLETANDO OS DADOS DO USUÁRIO
            email = request.form['email']
            senha = request.form['senha']
            # BUSCANDO O USUÁRIO NO BANCO
            usuario = Usuario.query.filter_by(email=email).first()
            # SE O USUARIO EXISTIR E A SENHA (hash) ESTIVER CORRETA
            if usuario and check_password_hash(usuario.senha, senha):
                # AQUI SERÁ CRIADA A SESSÃO
                session['user_id'] = usuario.id
                session['usuario_nome'] = usuario.nome
                session['usuario_email'] = usuario.email
                # Mensagem de Feedback
                flash('Você foi autenticado com sucesso! Bem-vindo!', 'success')
                return redirect(url_for('feed'))
            # CASO E-MAIL OU SENHA INCORRETOS
            flash('Falha no login. Verifique os dados e tente novamente!', 'danger')
            return redirect(url_for('login'))
        return render_template('login.html')

    # ROTA DE LOGOUT
    @app.route('/logout')
    def logout():
        # Destruindo a sessão do usuário
        session.clear()
        return redirect(url_for('login'))

    # ROTA DO FEED (LINHA DO TEMPO)
    @app.route('/feed')
    def feed():
        # Selecionando todos os posts do mais recente para o mais antigo
        posts = Post.query.order_by(Post.data_post.desc()).all()
        # IDs dos posts que o usuário logado já curtiu
        curtidos = [c.post_id for c in
                    Curtida.query.filter_by(usuario_id=session['user_id'])]
        return render_template('feed.html', posts=posts, curtidos=curtidos)

    # ROTA DE UPLOAD (NOVA POSTAGEM)
    @app.route('/upload', methods=['POST'])
    def upload():
        # GUARDO O ARQUIVO EM UMA VARIÁVEL
        file = request.files['file']
        # Verificar se a extensão é válida
        if not arquivos_permitidos(file.filename):
            flash('Arquivo não permitido! Envie somente png, jpg, jpeg ou gif.', 'danger')
            return redirect(url_for('feed'))
        # SE A EXTENSÃO FOR VÁLIDA
        # Pegando a extensão do arquivo
        extensao = file.filename.rsplit('.', 1)[1].lower()
        # Gere um nome aleatório para o arquivo (mantendo a extensão)
        filename = f'{uuid.uuid4()}.{extensao}'
        # Salva o arquivo no servidor (na pasta uploads)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        # Grava o post na tabela (ligado ao usuário logado)
        post = Post(filename, request.form.get('legenda'), session['user_id'])
        db.session.add(post)
        db.session.commit()
        flash('Foto publicada com sucesso!', 'success')
        return redirect(url_for('feed'))

    # ROTA PARA EXCLUIR UM POST (DESAFIO EXTRA)
    @app.route('/deletar/<int:id>', methods=['POST'])
    def deletar(id):
        post = Post.query.get(id)
        # Só o autor pode apagar a própria foto
        if post and post.usuario_id == session['user_id']:
            # Apagando o arquivo do disco
            caminho = os.path.join(app.config['UPLOAD_FOLDER'], post.imagem)
            if os.path.exists(caminho):
                os.remove(caminho)
            # Apagando do banco
            db.session.delete(post)
            db.session.commit()
            flash('Post excluído com sucesso!', 'success')
        return redirect(url_for('feed'))

    # ROTA PARA CURTIR / DESCURTIR UM POST
    @app.route('/curtir/<int:id>', methods=['POST'])
    def curtir(id):
        # Se o post não existir, volta para o feed
        if not Post.query.get(id):
            return redirect(url_for('feed'))
        # Verificando se o usuário já curtiu esse post
        curtida = Curtida.query.filter_by(
            usuario_id=session['user_id'], post_id=id).first()
        if curtida:
            # Já curtiu: remove a curtida
            db.session.delete(curtida)
        else:
            # Ainda não curtiu: grava a curtida
            db.session.add(Curtida(session['user_id'], id))
        db.session.commit()
        # Volta para o feed na altura do post
        return redirect(url_for('feed') + f'#post-{id}')

    # ROTA DO CHAT
    @app.route('/chat')
    def chat():
        return render_template('chat.html',
                               nickname=session.get('usuario_nome'))
