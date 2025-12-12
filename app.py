from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from passlib.hash import pbkdf2_sha256
import os, uuid, datetime

app = Flask(__name__)
CORS(app, origins=['*'])
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'data.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120))
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(300))
    token = db.Column(db.String(300), nullable=True)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    email = db.Column(db.String(200))

@app.before_first_request
def create_tables():
    db.create_all()
    # create admin user if not exists
    if not User.query.filter_by(email='admin@jaycrest.local').first():
        u = User(name='Admin', email='admin@jaycrest.local', password=pbkdf2_sha256.hash('admin123'))
        db.session.add(u); db.session.commit()

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    if not data.get('email') or not data.get('password') or not data.get('name'):
        return jsonify({'message':'name,email,password required'}),400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message':'Email exists'}),400
    u = User(name=data['name'], email=data['email'], password=pbkdf2_sha256.hash(data['password']))
    db.session.add(u); db.session.commit()
    return jsonify({'message':'Registered'})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    user = User.query.filter_by(email=data.get('email')).first()
    if not user or not pbkdf2_sha256.verify(data.get('password',''), user.password):
        return jsonify({'message':'Invalid credentials'}),401
    token = str(uuid.uuid4())
    user.token = token
    db.session.commit()
    return jsonify({'token': token})

def auth_required(f):
    from functools import wraps
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = request.headers.get('Authorization') or ''
        if not token:
            return jsonify({'message':'Missing token'}),401
        user = User.query.filter_by(token=token).first()
        if not user:
            return jsonify({'message':'Invalid token'}),401
        return f(user, *args, **kwargs)
    return wrapper

@app.route('/api/students', methods=['GET','POST'])
@auth_required
def students(current_user):
    if request.method == 'POST':
        data = request.get_json() or {}
        if not data.get('name') or not data.get('email'):
            return jsonify({'message':'name and email required'}),400
        s = Student(name=data['name'], email=data['email'])
        db.session.add(s); db.session.commit()
        return jsonify({'message':'Student added'})
    else:
        students = Student.query.all()
        return jsonify({'students':[{'id':s.id,'name':s.name,'email':s.email} for s in students]})

@app.route('/api/results', methods=['GET'])
@auth_required
def results(current_user):
    # sample static results; extend as needed
    sample = [
        {'student_id':1, 'name':'John Doe', 'subject':'Mathematics', 'score':78},
        {'student_id':1, 'name':'John Doe', 'subject':'English', 'score':85},
    ]
    return jsonify({'results': sample})

@app.route('/api/payments', methods=['POST'])
@auth_required
def payments(current_user):
    data = request.get_json() or {}
    # This is a demo placeholder. Integrate real payment gateway later.
    return jsonify({'message':'Payment recorded','data':data})

@app.route('/')
def home():
    return "Jaycrest Backend Running"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5000)))
