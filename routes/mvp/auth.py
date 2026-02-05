from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from db import get_session
from models import User

auth_bp = Blueprint("auth", __name__, template_folder="../../templates/auth")


# ===============================
# LOGIN
# ===============================
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # Agar user allaqachon login qilgan bo'lsa → bosh sahifaga redirect
    if session.get("user_id"):
        return redirect(url_for("mvp.home"))

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        with get_session() as db:
            user = db.query(User).filter(User.username == username).first()
            if user and user.check_password(password):
                # Login muvaffaqiyatli
                session["user_id"] = user.id
                session["username"] = user.username
                flash("Login muvaffaqiyatli!", "success")
                return redirect(url_for("mvp.home"))
            else:
                flash("Username yoki parol noto‘g‘ri", "danger")

    return render_template("login.html")


# ===============================
# LOGOUT
# ===============================

@auth_bp.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("Siz tizimdan chiqdingiz", "success")
    return redirect(url_for("auth.login"))