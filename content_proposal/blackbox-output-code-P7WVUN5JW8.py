from flask_mail import Message
from flask import current_app
from app import mail

def send_proposal_email(to_email, brand_name, user_name, message, portfolio_link):
    subject = f"Propuesta de colaboración de {user_name}"
    body = f"""
Hola {brand_name},

{user_name} te ha enviado una propuesta de colaboración:

{message}

Puedes ver su portafolio aquí: {portfolio_link}

Saludos,
Plataforma de Propuestas de Contenido
"""
    msg = Message(subject, recipients=[to_email], body=body)
    mail.send(msg)