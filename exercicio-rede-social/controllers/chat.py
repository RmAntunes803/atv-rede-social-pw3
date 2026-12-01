# Importando o request para pegar o ID da conexão
from flask import request
# Importando o emit para enviar eventos aos clientes
from flask_socketio import emit


def init_app(socketio):
    # Usuário conectou
    @socketio.on("connect")
    def handle_connect():
        print(f"O usuário com a ID: {request.sid} se conectou.")

    # Usuário desconectou
    @socketio.on("disconnect")
    def handle_disconnect():
        print(f"O usuário com a ID: {request.sid} desconectou.")

    # Usuário entrou no chat (avisa todos os presentes)
    @socketio.on("join")
    def handle_join(data):
        print(f"O usuário {data['nickname']} entrou no chat!")
        emit("join", data, broadcast=True)

    # Usuário enviou mensagem (retransmite para todos)
    @socketio.on("msg")
    def handle_msg(data):
        print(data)
        emit("showmsg", data, broadcast=True)
