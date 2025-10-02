from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, SelectField
from wtforms.validators import DataRequired
from flask import Flask, render_template, session, redirect, url_for
from flask_moment import Moment
from flask_bootstrap import Bootstrap
from flask_migrate import Migrate

import os
from flask_sqlalchemy import SQLAlchemy
basedir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__)
app.config['SECRET_KEY'] = 'chave secreta'
app.config['SQLALCHEMY_DATABASE_URI'] =\
    'sqlite:///' + os.path.join(basedir, 'data.sqlite')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


bootstrap = Bootstrap(app)
moment = Moment(app)
migrate = Migrate(app, db)


class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    users = db.relationship('User', backref='role', lazy='dynamic')

    def __repr__(self):
        return '<Role %r>' % self.name

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))

    def __repr__(self):
        return '<User> %r' % self.username

class NameForm(FlaskForm):
    name = StringField('Qual o seu nome?', validators=[DataRequired()])
    role = SelectField('Função?', coerce=int, validators=[DataRequired()])

    submit = SubmitField('Submit')

@app.shell_context_processor
def make_shell_context():
    return dict(
        db=db,
        User=User,
        Role=Role)

@app.route('/', methods=['GET', 'POST'])
def main():
    form = NameForm()
    form.role.choices = [(r.id, r.name) for r in Role.query.order_by(Role.name).all()]

    if form.validate_on_submit():
        user = User.query.filter_by(username=form.name.data, role_id = form.role.data).first()
        user_role = Role.query.get(form.role.data)

        if user is None:
            if user_role is None:
                user_role = Role(name='User')
                db.session.add(user_role)
                db.session.commit()

            user = User(username=form.name.data, role=user_role)
            db.session.add(user)
            db.session.commit()

            session['known'] = False
        else:
            session['known'] = True

        session['name'] = form.name.data
        return redirect(url_for('main'))

    users_list = User.query.join(Role).order_by(Role.name).all()
    roles_list = Role.query.order_by(Role.name).all()

    return render_template(
        'index.html',
        form=form,
        name=session.get('name'),
        known=session.get('known', False),
        users=users_list,
        roles = roles_list)

if __name__ == "__main__":
    app.run(debug=True)