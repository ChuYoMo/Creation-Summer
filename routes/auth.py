from uuid import uuid4

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from models import User, db
from utils.auth import USER_SESSIONS_KEY, create_user_session


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.status == "normal" and user.check_password(password):
            flash("登录成功。", "success")
            if user.role == "admin":
                session["admin_id"] = user.id
                return redirect(url_for("admin.dashboard"))
            user_session = uuid4().hex
            create_user_session(user.id, user_session)
            return redirect(url_for("user.index", user_session=user_session))
        flash("用户名或密码错误。", "danger")
    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        real_name = request.form.get("real_name", "").strip()
        phone = request.form.get("phone", "").strip()
        id_card = request.form.get("id_card", "").strip()
        if not username or not password or not real_name or not phone:
            flash("请填写完整注册信息。", "warning")
            return render_template("auth/register.html")
        if User.query.filter_by(username=username).first():
            flash("用户名已存在。", "warning")
            return render_template("auth/register.html")
        user = User(username=username, real_name=real_name, phone=phone, id_card=id_card, role="user")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("注册成功，请登录。", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html")


@auth_bp.route("/logout")
def logout():
    scope = request.args.get("scope", "all")
    if scope == "admin":
        session.pop("admin_id", None)
    elif scope == "user":
        user_session = request.args.get("user_session")
        user_sessions = dict(session.get(USER_SESSIONS_KEY, {}))
        if user_session:
            user_sessions.pop(user_session, None)
        else:
            user_sessions.clear()
        session[USER_SESSIONS_KEY] = user_sessions
    else:
        session.clear()
    flash("已退出登录。", "info")
    return redirect(url_for("auth.login"))
