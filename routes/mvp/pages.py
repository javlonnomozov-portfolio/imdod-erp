from flask import Blueprint, render_template, session, redirect, url_for

page_bp = Blueprint("mvp", __name__, template_folder="../../templates/pages")


@page_bp.route("/")
def home():
    # Agar login qilmagan bo‘lsa → login sahifaga redirect
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))

    username = session.get("username")
    return render_template("home.html", username=username)
