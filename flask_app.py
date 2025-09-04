from flask import Flask, request, render_template
from flask_bootstrap import Bootstrap
from flask_moment import Moment
from datetime import datetime

app = Flask(__name__)
bootstrap = Bootstrap(app)
moment = Moment(app)

@app.route("/")
def main():
    return render_template('index.html', current_time=datetime.utcnow())


@app.route("/user/<name>/<prontuario>/<instituicao>")
def user_page(name, prontuario, instituicao):
    return render_template(
        "user_page.html",
        name=name,
        prontuario=prontuario,
        instituicao=instituicao,
    )


@app.route("/contextorequisicao/<name>")
def contexto(name):
    user_agent = request.headers.get("User-Agent", "desconhecido")
    remote_ip = request.remote_addr or "desconhecido"
    host = request.host or "desconhecido"
    return render_template(
        "contexto_req.html",
        name=name,
        user_agent=user_agent,
        remote_ip=remote_ip,
        host=host,
    )

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == "__main__":
    app.run(debug=True)