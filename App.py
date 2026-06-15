import json
import os
from flask import Flask, request, jsonify, send_from_directory

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_FILE = os.path.join(BASE_DIR, 'contas.json')
app = Flask(__name__, static_folder=BASE_DIR, static_url_path='')


def is_valid_numero(numero):
    return isinstance(numero, str) and numero.strip() != ''


def is_valid_titular(titular):
    return isinstance(titular, str) and titular.strip() != ""


def parse_valor(valor):
    try:
        valor = float(valor)
    except (TypeError, ValueError):
        return None
    return valor if valor > 0 else None


class Conta:
    def __init__(self, numero, titular, saldo=0):
        self.numero = numero
        self.titular = titular
        self.saldo = saldo

    def consultar_saldo(self):
        return self.saldo

    def depositar(self, valor):
        if valor > 0:
            self.saldo += valor
            return True
        return False

    def sacar(self, valor):
        if 0 < valor <= self.saldo:
            self.saldo -= valor
            return True
        return False

    def transferir(self, destino, valor):
        if self.sacar(valor):
            destino.depositar(valor)
            return True
        return False

    def to_dict(self):
        return {
            "numero": self.numero,
            "titular": self.titular,
            "saldo": self.saldo,
        }


class Banco:
    def __init__(self):
        self.contas = {}

    def criar_conta(self, numero, titular):
        if not is_valid_numero(numero) or not is_valid_titular(titular):
            return False
        if numero not in self.contas:
            self.contas[numero] = Conta(numero, titular)
            return True
        return False

    def consultar_saldo(self, numero):
        conta = self.contas.get(numero)
        if conta:
            return conta.consultar_saldo()
        return None

    def realizar_deposito(self, numero, valor):
        conta = self.contas.get(numero)
        if conta and valor is not None:
            return conta.depositar(valor)
        return False

    def realizar_saque(self, numero, valor):
        conta = self.contas.get(numero)
        if conta and valor is not None:
            return conta.sacar(valor)
        return False

    def transferir_dinheiro(self, origem_numero, destino_numero, valor):
        origem = self.contas.get(origem_numero)
        destino = self.contas.get(destino_numero)
        if origem and destino and valor is not None:
            return origem.transferir(destino, valor)
        return False

    def listar_contas(self):
        return [conta.to_dict() for conta in self.contas.values()]

    def salvar_contas(self):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump({num: conta.to_dict() for num, conta in self.contas.items()}, f, indent=2)

    def carregar_contas(self):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                contas_data = json.load(f)
                for num, data in contas_data.items():
                    self.contas[num] = Conta(**data)
        except FileNotFoundError:
            pass


banco = Banco()
banco.carregar_contas()


@app.before_request
def handle_options():
    if request.method == 'OPTIONS':
        response = app.make_default_options_response()
        headers = response.headers
        headers['Access-Control-Allow-Origin'] = '*'
        headers['Access-Control-Allow-Headers'] = 'Content-Type'
        headers['Access-Control-Allow-Methods'] = 'GET,POST,OPTIONS'
        return response


@app.after_request
def apply_cors(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET,POST,OPTIONS'
    return response


@app.route('/', methods=['GET'])
def index():
    return send_from_directory(app.static_folder, 'Index.html')


@app.route('/api', methods=['GET'])
def api_status():
    return jsonify({'mensagem': 'API de banco simples está ativa.'})


@app.route("/contas", methods=["POST"])
def criar_conta():
    data = request.get_json() or {}
    numero = data.get("numero")
    titular = data.get("titular")

    if not is_valid_numero(numero) or not is_valid_titular(titular):
        return jsonify({"erro": "Número e titular devem ser informados."}), 400

    if banco.criar_conta(numero, titular):
        banco.salvar_contas()
        return jsonify({"mensagem": "Conta criada com sucesso.", "conta": banco.contas[numero].to_dict()}), 201

    return jsonify({"erro": "Conta já existe ou dados inválidos."}), 400


@app.route("/contas", methods=["GET"])
def listar_contas():
    return jsonify({"contas": banco.listar_contas()})


@app.route("/contas/<string:numero>/saldo", methods=["GET"])
def consultar_saldo(numero):
    saldo = banco.consultar_saldo(numero)
    if saldo is None:
        return jsonify({"erro": "Conta não encontrada."}), 404
    return jsonify({"numero": numero, "saldo": saldo})


@app.route("/contas/<string:numero>/deposito", methods=["POST"])
def depositar(numero):
    data = request.get_json() or {}
    valor = parse_valor(data.get("valor"))

    if valor is None:
        return jsonify({"erro": "Valor de depósito inválido."}), 400

    if banco.realizar_deposito(numero, valor):
        banco.salvar_contas()
        return jsonify({"mensagem": "Depósito realizado com sucesso.", "saldo": banco.consultar_saldo(numero)})

    return jsonify({"erro": "Conta não encontrada ou valor inválido."}), 404


@app.route("/contas/<string:numero>/saque", methods=["POST"])
def sacar(numero):
    data = request.get_json() or {}
    valor = parse_valor(data.get("valor"))

    if valor is None:
        return jsonify({"erro": "Valor de saque inválido."}), 400

    if banco.realizar_saque(numero, valor):
        banco.salvar_contas()
        return jsonify({"mensagem": "Saque realizado com sucesso.", "saldo": banco.consultar_saldo(numero)})

    return jsonify({"erro": "Conta não encontrada ou saldo insuficiente."}), 400


@app.route("/transferencia", methods=["POST"])
def transferir():
    data = request.get_json() or {}
    origem_numero = data.get("origem")
    destino_numero = data.get("destino")
    valor = parse_valor(data.get("valor"))

    if not is_valid_numero(origem_numero) or not is_valid_numero(destino_numero) or valor is None:
        return jsonify({"erro": "Origem, destino e valor devem ser informados corretamente."}), 400

    if banco.transferir_dinheiro(origem_numero, destino_numero, valor):
        banco.salvar_contas()
        return jsonify({'mensagem': 'Transferência realizada com sucesso.', 'saldo_origem': banco.consultar_saldo(origem_numero), 'saldo_destino': banco.consultar_saldo(destino_numero)})

    return jsonify({"erro": "Transferência não realizada. Verifique contas e saldo."}), 400


if __name__ == "__main__":
    app.run(debug=True)

