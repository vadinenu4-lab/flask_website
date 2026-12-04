from flask import Flask, render_template, request, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from passlib.hash import sha256_crypt
from werkzeug.utils import redirect

app = Flask(__name__)
app.secret_key = "loginform"

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:@localhost/collage'
app.config['SQLALCHEMY_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class blog(db.Model):
    index = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(80), nullable=False)
    blogcontent = db.Column(db.String(120), nullable=False)
    title = db.Column(db.String(256), nullable=False)

class mydb(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(256))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/demo")
def demo():
    return render_template("demo.html")

@app.route("/service")
def service():
    return render_template("service.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        try:
            user = mydb.query.filter_by(email=email).first()

            if user is None:
                flash("Email not found")
                return redirect(url_for('login'))

            
            if sha256_crypt.verify(password, user.password):
                session['email'] = email
                session['name'] = user.name
                return redirect(url_for('profile'))

            else:
                flash("Invalid password")
                return redirect(url_for('login'))

        except Exception as e:
             print("LOGIN ERROR:", e)
             flash(str(e))
             return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/register', methods=['POST', 'GET'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        name = request.form['name']
        password = request.form['password']

        encpassword = sha256_crypt.encrypt(password)

        try:
            entry = mydb(
                name=name,
                email=email,
                password=encpassword
            )

            db.session.add(entry)
            db.session.commit()

            flash("registration done")
            return redirect(url_for('login'))

        except Exception as e:
            db.session.rollback()
            print(e)
            flash("try again")
            return redirect(url_for('register'))

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('email', None)
    session.pop('name', None)
    return redirect(url_for('login'))

@app.route("/profile")
def profile():
    if 'email' in session:
        blogs = blog.query.filter_by(email=session['email']).all()

        return render_template('Profile.html',blogs=blogs,name=session.get('name',''))
    else:
        return redirect(url_for('login'))

@app.route('/editpost/<int:id>')
def editpost(id):
    if 'email' in session:
        user = blog.query.filter_by(index=id).first()
        return render_template(
            'editpost.html',
            username=session['email'],
            account=user
        )
    else:
        return render_template('login.html')

@app.route('/updatepost/<int:id>', methods=['GET', 'POST'])
def updatepost(id):
    if 'email' in session:
        if request.method == 'POST':
            user = blog.query.filter_by(index=id).first()
            user.title = request.form['title']
            user.blogcontent = request.form['blogcontent']
            db.session.commit()
            flash("updated successfully")
            return redirect('/profile')
        else:
            flash("try again")
            return redirect(url_for('/profile'))
    else:
        return render_template('login.html')

@app.route('/deletepost/<int:id>')
def deletepost(id):
    if 'email' in session:
        user = blog.query.filter_by(index=id).first()
        db.session.delete(user)
        db.session.commit()
        flash("delete successfully")
        return redirect('/profile')
    else:
        return render_template('login.html')
app.run(debug=True)