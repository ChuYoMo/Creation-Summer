from functools import wraps

from flask import flash, redirect, request, session, url_for

from models import User


USER_SESSIONS_KEY = "user_sessions"


def create_user_session(user_id, session_id):
    user_sessions = dict(session.get(USER_SESSIONS_KEY, {}))
    user_sessions[session_id] = user_id
    session[USER_SESSIONS_KEY] = user_sessions


def current_user_session_id():
    session_id = request.values.get("user_session")
    user_sessions = session.get(USER_SESSIONS_KEY, {})
    if session_id and session_id in user_sessions:
        return session_id
    return None


def user_session_url_args():
    session_id = current_user_session_id()
    return {"user_session": session_id} if session_id else {}


def current_user():
    session_id = current_user_session_id()
    if not session_id:
        return None
    user_id = session.get(USER_SESSIONS_KEY, {}).get(session_id)
    if not user_id:
        return None
    return User.query.get(user_id)


def current_admin():
    admin_id = session.get("admin_id")
    if not admin_id:
        return None
    return User.query.get(admin_id)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            flash("请先登录。", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        admin = current_admin()
        if not admin:
            flash("请先登录。", "warning")
            return redirect(url_for("auth.login"))
        if admin.role != "admin":
            flash("无权访问管理员页面。", "danger")
            return redirect(url_for("user.index"))
        return view(*args, **kwargs)

    return wrapped
