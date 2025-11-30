import os
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SECRET_KEY'] = 'phoenix_nation_secret_key_123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///phoenix.db'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024 # Aumentei para 100MB (vídeos curtos/imagens)

# Extensões permitidas
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'gif', 'mp4'}

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- MODELOS ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False) # Nome de Login
    real_name = db.Column(db.String(150)) # Nome Real
    rank = db.Column(db.String(100))      # Cargo (Soldado, General, etc)
    password = db.Column(db.String(150), nullable=False)
    is_admin = db.Column(db.Boolean, default=False) # Poder Supremo

class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    filename = db.Column(db.String(200), nullable=False)
    file_type = db.Column(db.String(50)) # 'pdf', 'image', 'video'
    description = db.Column(db.String(500))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- ROTAS DE ACESSO ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        real_name = request.form.get('real_name')
        username = request.form.get('username')
        rank = request.form.get('rank')
        password = request.form.get('password')
        admin_code = request.form.get('admin_code')

        if User.query.filter_by(username=username).first():
            flash('Este login já está em uso.', 'error')
            return redirect(url_for('register'))

        # Lógica de Admin: Se souber a senha mestra, vira Admin
        is_admin_user = False
        if admin_code == "PHOENIX-COMMANDER": 
            is_admin_user = True
            rank = "Comandante Supremo" # Força o cargo se for admin

        new_user = User(
            username=username, 
            real_name=real_name,
            rank=rank,
            password=generate_password_hash(password, method='pbkdf2:sha256'),
            is_admin=is_admin_user
        )
        db.session.add(new_user)
        db.session.commit()
        flash('Credencial Criada. Apresente-se.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Acesso Negado.', 'error')
    return render_template('login.html')

# --- DASHBOARD & MÍDIA ---
@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)

@app.route('/media')
@login_required
def media():
    # Pega apenas imagens e vídeos
    media_files = Document.query.filter(Document.file_type.in_(['image', 'video'])).all()
    return render_template('media.html', user=current_user, files=media_files)

# --- UPLOAD (SÓ ADMIN) ---
@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_file():
    # Segurança: Chuta quem não é admin
    if not current_user.is_admin:
        flash('Permissão insuficiente.', 'error')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        title = request.form.get('title')
        desc = request.form.get('description')
        file = request.files['file']
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            # Detecta tipo
            ext = filename.rsplit('.', 1)[1].lower()
            ftype = 'pdf' if ext == 'pdf' else ('video' if ext == 'mp4' else 'image')

            new_doc = Document(title=title, filename=filename, description=desc, file_type=ftype)
            db.session.add(new_doc)
            db.session.commit()
            
            flash('Arquivo salvo no banco de dados.', 'success')
            return redirect(url_for('dashboard' if ftype == 'pdf' else 'media'))
            
    return render_template('upload.html')

# --- APIS E VISUALIZADORES ---
@app.route('/api/books')
@login_required
def get_books():
    # Retorna só PDFs para a estante
    docs = Document.query.filter_by(file_type='pdf').all()
    return jsonify([{'id': d.id, 'title': d.title} for d in docs])

@app.route('/view_document/<int:doc_id>')
@login_required
def view_document(doc_id):
    doc = Document.query.get_or_404(doc_id)
    return render_template('viewer.html', book=doc)

@app.route('/files/<filename>')
@login_required
def serve_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)