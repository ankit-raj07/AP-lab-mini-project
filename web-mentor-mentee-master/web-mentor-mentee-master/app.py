from flask import Flask, render_template, request, redirect, url_for
from models import db, User, Message
from flask_login import LoginManager, login_user, login_required, logout_user, current_user

app = Flask(__name__)
app.config['SECRET_KEY'] = "secret123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route('/')
def home():
    return render_template("login.html")


@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']
        role = request.form['role']

        user = User(username=username,password=password,role=role)

        db.session.add(user)
        db.session.commit()

        return redirect('/')

    return render_template("register.html")


@app.route('/login', methods=['POST'])
def login():

    username = request.form['username']
    password = request.form['password']

    user = User.query.filter_by(username=username,password=password).first()

    if user:
        login_user(user)
        return redirect('/dashboard')

    return "Invalid Login"


@app.route('/dashboard')
@login_required
def dashboard():

    users = User.query.filter(User.id != current_user.id).all()

    return render_template("dashboard.html", users=users)


@app.route('/chat/<int:user_id>', methods=['GET','POST'])
@login_required
def chat(user_id):

    other_user = User.query.get(user_id)

    if request.method == "POST":
        msg = request.form.get("message")

        if msg:
            new_message = Message(
                sender_id=current_user.id,
                receiver_id=user_id,
                message=msg
            )

            db.session.add(new_message)
            db.session.commit()

        return redirect(url_for('chat', user_id=user_id))

    messages = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
    ).all()

    return render_template(
        "chat.html",
        messages=messages,
        other_user=other_user,
        current_user=current_user
    )


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/')


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5001)