
from flask import Flask, render_template, request, redirect, url_for, abort
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.config['SECRET_KEY'] = 'book_secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///booknest.db'

db = SQLAlchemy(app)
migrate = Migrate(app, db)

login_manager = LoginManager(app)
login_manager.login_view = 'login'


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(100))

    books = db.relationship('Book', backref='owner', lazy=True)


class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    author = db.Column(db.String(100))
    year = db.Column(db.Integer)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    isbn = db.Column(db.String(20))

    # Add this column before the SECOND migration
    # isbn = db.Column(db.String(20))


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route('/')
def home():
    return redirect(url_for('dashboard')) if current_user.is_authenticated else redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        full_name = request.form['full_name']
        password = request.form['password']

        if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
            return "Username or email already exists"

        user = User(
            username=username,
            email=email,
            full_name=full_name,
            password_hash=generate_password_hash(password)
        )

        db.session.add(user)
        db.session.commit()

        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            username=request.form['username']
        ).first()

        if user and check_password_hash(
            user.password_hash, request.form['password']
        ):
            login_user(user)
            return redirect(url_for('dashboard'))

        return "Invalid username or password"

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    books = Book.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', books=books)


@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_book():
    if request.method == 'POST':
        book = Book(
            title=request.form['title'],
            author=request.form['author'],
            year=request.form['year'],
            user_id=current_user.id
        )

        db.session.add(book)
        db.session.commit()

        return redirect(url_for('dashboard'))

    return render_template('add_book.html')


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_book(id):
    book = db.get_or_404(Book, id)

    if book.user_id != current_user.id:
        abort(403)

    if request.method == 'POST':
        book.title = request.form['title']
        book.author = request.form['author']
        book.year = request.form['year']

        db.session.commit()
        return redirect(url_for('dashboard'))

    return render_template('add_book.html', book=book)


@app.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_book(id):
    book = db.get_or_404(Book, id)

    if book.user_id != current_user.id:
        abort(403)

    db.session.delete(book)
    db.session.commit()

    return redirect(url_for('dashboard'))


@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        email = request.form['email']

        existing = User.query.filter(
            User.email == email,
            User.id != current_user.id
        ).first()

        if existing:
            return "Email already in use"

        current_user.full_name = request.form['full_name']
        current_user.email = email

        db.session.commit()
        return redirect(url_for('dashboard'))

    return render_template('profile.html')


if __name__ == '__main__':
    app.run(debug=True)
