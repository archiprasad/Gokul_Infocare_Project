from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
import re
import os

app = Flask(__name__)

# Database Configuration - Automatically creates the file path
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'contacts.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Model
class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    address = db.Column(db.String(200))
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(10), nullable=False)

# Initialize Database: This recreates the DB if it was deleted
with app.app_context():
    db.create_all()

def validate_contact(data, contact_id=None):
    email = data.get('email', '')
    phone = data.get('phone', '')

    # Strict Email: Lowercase, no spaces
    if not re.match(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$", email):
        return "Email must be lowercase, no spaces, and valid format."

    # Strict Phone: 10 digits only
    if not (phone.isdigit() and len(phone) == 10):
        return "Phone number must be exactly 10 digits."

    # Duplicate check (ignores current record if editing)
    existing = Contact.query.filter_by(email=email).first()
    if existing and (contact_id is None or existing.id != contact_id):
        return "This email is already registered to another contact."

    return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/contacts', methods=['GET'])
def get_contacts():
    contacts = Contact.query.all()
    return jsonify([{
        "id": c.id, "first_name": c.first_name, "last_name": c.last_name,
        "address": c.address, "email": c.email, "phone": c.phone
    } for c in contacts])

@app.route('/contacts', methods=['POST'])
def add_contact():
    data = request.json
    error = validate_contact(data)
    if error: return jsonify({"error": error}), 400

    new_contact = Contact(
        first_name=data['first_name'], last_name=data['last_name'],
        address=data.get('address', ''), email=data['email'], phone=data['phone']
    )
    db.session.add(new_contact)
    db.session.commit()
    return jsonify({"message": "Added"}), 201

@app.route('/contacts/<int:id>', methods=['PUT'])
def update_contact(id):
    contact = Contact.query.get_or_404(id)
    data = request.json
    error = validate_contact(data, contact_id=id)
    if error: return jsonify({"error": error}), 400

    contact.first_name = data.get('first_name', contact.first_name)
    contact.last_name = data.get('last_name', contact.last_name)
    contact.address = data.get('address', contact.address)
    contact.email = data.get('email', contact.email)
    contact.phone = data.get('phone', contact.phone)
    db.session.commit()
    return jsonify({"message": "Updated"})

@app.route('/contacts/<int:id>', methods=['DELETE'])
def delete_contact(id):
    contact = Contact.query.get_or_404(id)
    db.session.delete(contact)
    db.session.commit()
    return jsonify({"message": "Deleted"})

if __name__ == '__main__':
    app.run(debug=True)