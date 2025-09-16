from flask import Flask, render_template, redirect, url_for, flash, request
from config import Config
from models import db, User, PortfolioItem, Brand, Proposal
from forms import RegistrationForm, LoginForm, PortfolioForm, ProposalForm
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from email_utils import send_proposal_email
from flask_mail import Mail
import os

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
mail = Mail(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.before_first_request
def create_tables():
    db.create_all()
    if Brand.query.count() == 0:
        sample_brands = [
            Brand(name='TravelCo', category='viajes', email='contact@travelco.com'),
            Brand(name='HotelLux', category='hoteles', email='booking@hotellux.com'),
            Brand(name='LifeStylePro', category='lifestyle', email='hello@lifestylepro.com'),
            Brand(name='AppBoost', category='apps', email='support@appboost.com')
        ]
        db.session.bulk_save_objects(sample_brands)
        db.session.commit()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Registro exitoso. Ahora puedes iniciar sesión.')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Has iniciado sesión correctamente.')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Email o contraseña incorrectos.')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión.')
    return redirect(url_for('index'))

@app.route('/portfolio')
@login_required
def portfolio():
    items = PortfolioItem.query.filter_by(user_id=current_user.id).all()
    return render_template('portfolio.html', items=items)

@app.route('/portfolio/add', methods=['GET', 'POST'])
@login_required
def add_portfolio():
    form = PortfolioForm()
    if form.validate_on_submit():
        item = PortfolioItem(
            title=form.title.data,
            description=form.description.data,
            link=form.link.data,
            user_id=current_user.id
        )
        db.session.add(item)
        db.session.commit()
        flash('Item agregado a tu portafolio.')
        return redirect(url_for('portfolio'))
    return render_template('add_portfolio.html', form=form)

@app.route('/brands')
@login_required
def brands():
    category = request.args.get('category')
    query = Brand.query
    if category:
        query = query.filter_by(category=category)
    brands = query.all()
    categories = db.session.query(Brand.category).distinct()
    return render_template('brands.html', brands=brands, categories=categories)

@app.route('/proposal/send/<int:brand_id>', methods=['GET', 'POST'])
@login_required
def send_proposal(brand_id):
    brand = Brand.query.get_or_404(brand_id)
    form = ProposalForm()
    form.portfolio_item.choices = [(item.id, item.title) for item in PortfolioItem.query.filter_by(user_id=current_user.id).all()]
    if form.validate_on_submit():
        proposal = Proposal(
            brand_id=brand.id,
            portfolio_item_id=form.portfolio_item.data,
            user_id=current_user.id,
            message=form.message.data,
            status='Enviado'
        )
        db.session.add(proposal)
        db.session.commit()

        portfolio_link = PortfolioItem.query.get(form.portfolio_item.data).link or "No disponible"
        try:
            send_proposal_email(
                to_email=brand.email,
                brand_name=brand.name,
                user_name=current_user.username,
                message=form.message.data,
                portfolio_link=portfolio_link
            )
            flash('Propuesta enviada y email enviado a la marca.')
        except Exception as e:
            flash(f'Propuesta guardada pero fallo el envío de email: {e}')

        return redirect(url_for('brands'))
    return render_template('send_proposal.html', brand=brand, form=form)

@app.route('/proposals')
@login_required
def proposals():
    proposals = Proposal.query.filter_by(user_id=current_user.id).order_by(Proposal.timestamp.desc()).all()
    return render_template('proposals.html', proposals=proposals)

if __name__ == '__main__':
    app.run(debug=True)