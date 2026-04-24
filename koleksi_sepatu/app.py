import os
from flask import Flask, render_template, url_for, request, redirect
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__)

# --- KONFIGURASI ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///koleksi_sepatu.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads/'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

db = SQLAlchemy(app)

# --- MODEL (Hanya Sepatu, User dihapus) ---
class Sepatu(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    merk = db.Column(db.String(50), nullable=False)
    ukuran = db.Column(db.Integer, nullable=False)
    gambar = db.Column(db.String(200), nullable=True)

# Inisialisasi Database
with app.app_context():
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    db.create_all()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- ROUTES ---

@app.route('/')
def index():
    q = request.args.get('search')
    if q:
        koleksi = Sepatu.query.filter((Sepatu.nama.contains(q)) | (Sepatu.merk.contains(q))).all()
    else:
        koleksi = Sepatu.query.order_by(Sepatu.id.desc()).all()
    return render_template('index.html', koleksi=koleksi)

@app.route('/tambah', methods=['GET', 'POST'])
def tambah():
    if request.method == 'POST':
        nama = request.form['nama']
        merk = request.form['merk']
        ukuran = request.form['ukuran']
        file = request.files['gambar']
        
        filename = "default.jpg"
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        baru = Sepatu(nama=nama, merk=merk, ukuran=ukuran, gambar=filename)
        db.session.add(baru)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('tambah.html')

@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    sepatu = Sepatu.query.get_or_404(id)
    if request.method == 'POST':
        sepatu.nama = request.form['nama']
        sepatu.merk = request.form['merk']
        sepatu.ukuran = request.form['ukuran']
        file = request.files['gambar']
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            sepatu.gambar = filename
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('update.html', sepatu=sepatu)

@app.route('/delete/<int:id>')
def delete(id):
    item = Sepatu.query.get_or_404(id)
    if item.gambar and item.gambar != 'default.jpg':
        path = os.path.join(app.config['UPLOAD_FOLDER'], item.gambar)
        if os.path.exists(path):
            os.remove(path)
    db.session.delete(item)
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run(debug=True)