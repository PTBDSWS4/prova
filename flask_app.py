import os
from flask import Flask, render_template, redirect, url_for
from flask_bootstrap import Bootstrap
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, RadioField
from wtforms.validators import DataRequired
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime
from flask_moment import Moment


basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hard to guess string'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'data.sqlite')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

bootstrap = Bootstrap(app)
db = SQLAlchemy(app)
migrate = Migrate(app, db)
moment = Moment(app)


class Disciplina(db.Model):
    __tablename__ = 'disciplinas'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True)
    semestre = db.Column(db.Integer)

    def __repr__(self):
        return f"<Disciplina {self.nome} - {self.semestre}º>"


class DisciplinaForm(FlaskForm):
    disciplina = StringField("Nome da disciplina", validators=[DataRequired()])
    semestre = RadioField(
        "Semestre",
        choices=[
            ('1', '1º semestre'),
            ('2', '2º semestre'),
            ('3', '3º semestre'),
            ('4', '4º semestre'),
            ('5', '5º semestre'),
            ('6', '6º semestre'),
        ],
        validators=[DataRequired()]
    )
    submit = SubmitField("Cadastrar")


@app.route('/')
def main():
    return render_template(
        'index.html',
        current_time=datetime.utcnow()
    )



@app.route('/disciplinas', methods=['GET', 'POST'])
def disciplinas():
    form = DisciplinaForm()

    if form.validate_on_submit():
        nome = form.disciplina.data.strip().upper()
        semestre = int(form.semestre.data)

        # Verifica duplicidade
        existente = Disciplina.query.filter_by(nome=nome).first()
        if not existente:
            nova = Disciplina(nome=nome, semestre=semestre)
            db.session.add(nova)
            db.session.commit()

        return redirect(url_for('main'))

    lista = Disciplina.query.order_by(Disciplina.semestre).all()

    return render_template('disciplinas.html', form=form, disciplinas=lista)

@app.route('/ocorrencias')
def ocorrencias():
    return render_template(
        'ocorrencias.html',
        current_time=datetime.utcnow()
    )


@app.errorhandler(500)
def internal_error(e):
    return render_template('500.html'), 500

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.shell_context_processor
def make_shell_context():
    return dict(db=db, Disciplina=Disciplina)

