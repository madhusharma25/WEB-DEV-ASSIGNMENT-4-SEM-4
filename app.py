from flask import Flask, render_template, redirect, url_for, request
from config import Config
from models import db, User, Post, Comment, Like
from forms import LoginForm, SignupForm, PostForm
from flask_login import LoginManager, login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route("/")
def index():

    search = request.args.get("search")

    if search:
        posts = Post.query.filter(Post.title.contains(search)).all()
    else:
        posts = Post.query.all()

    return render_template("index.html", posts=posts)

@app.route("/signup", methods=["GET","POST"])
def signup():

    form = SignupForm()

    if form.validate_on_submit():

        hashed = generate_password_hash(form.password.data)

        user = User(username=form.username.data, password=hashed)

        db.session.add(user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("signup.html", form=form)

@app.route("/login", methods=["GET","POST"])
def login():

    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(username=form.username.data).first()

        if user and check_password_hash(user.password, form.password.data):

            login_user(user)

            return redirect(url_for("index"))

    return render_template("login.html", form=form)

@app.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect(url_for("index"))

@app.route("/create", methods=["GET","POST"])
@login_required
def create():

    form = PostForm()

    if form.validate_on_submit():

        image_file = form.image.data
        filename = None

        if image_file:
            filename = image_file.filename
            image_file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        post = Post(
            title=form.title.data,
            content=form.content.data,
            image=filename
        )

        db.session.add(post)
        db.session.commit()

        return redirect(url_for("index"))

    return render_template("create_post.html", form=form)

@app.route("/like/<int:id>")
def like(id):

    like = Like(post_id=id)

    db.session.add(like)
    db.session.commit()

    return redirect(url_for("index"))

@app.route("/comment/<int:id>", methods=["POST"])
def comment(id):

    text = request.form["text"]

    comment = Comment(text=text, post_id=id)

    db.session.add(comment)
    db.session.commit()

    return redirect(url_for("index"))

@app.route("/edit/<int:id>", methods=["GET","POST"])
def edit(id):

    post = Post.query.get_or_404(id)

    if request.method == "POST":
        post.title = request.form["title"]
        post.content = request.form["content"]

        db.session.commit()

        return redirect(url_for("index"))

    return render_template("edit_post.html", post=post)

@app.route("/delete/<int:id>")
def delete(id):

    post = Post.query.get_or_404(id)

    db.session.delete(post)
    db.session.commit()

    return redirect(url_for("index"))

if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)