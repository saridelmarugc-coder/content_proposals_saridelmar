from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, SelectField, URLField
from wtforms.validators import DataRequired, Email, EqualTo, Length, URL

class RegistrationForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired(), Length(min=3, max=150)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Repetir Contraseña', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Registrarse')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    submit = SubmitField('Iniciar sesión')

class PortfolioForm(FlaskForm):
    title = StringField('Título', validators=[DataRequired()])
    description = TextAreaField('Descripción', validators=[DataRequired()])
    link = URLField('Link (Instagram, YouTube, etc.)', validators=[URL(), Length(max=250)], filters=[lambda x: x or None])
    submit = SubmitField('Guardar')

class ProposalForm(FlaskForm):
    portfolio_item = SelectField('Selecciona item de portafolio', coerce=int, validators=[DataRequired()])
    message = TextAreaField('Mensaje personalizado', validators=[DataRequired(), Length(min=10)])
    submit = SubmitField('Enviar propuesta')