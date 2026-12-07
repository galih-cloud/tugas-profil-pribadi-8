import os
from functools import wraps
from flask import Flask, render_template, redirect, url_for, flash, request, session, abort
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
)
from config import Config
from forms import KontakForm, TambahDataForm

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__)))
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)
app.config.from_object(Config)
jwt = JWTManager(app)

USERS = {
    "admin": {
        "password": generate_password_hash("admin123"),
        "role": "admin",
    },
    "mahasiswa": {
        "password": generate_password_hash("mhs1234"),
        "role": "mahasiswa",
    },
}

statistik = [
    {"label": "Total Mahasiswa", "nilai": 128, "warna": "primary"},
    {"label": "Mata Kuliah", "nilai": 7, "warna": "success"},
    {"label": "SKS Aktif", "nilai": 20, "warna": "warning"},
]

tabel_admin = [
    {"kode": "14823333", "matkul": "Algoritma dan Struktur Data", "sks": 3, "status": "Aktif"},
    {"kode": "14823313", "matkul": "Sistem Basis Data", "sks": 3, "status": "Aktif"},
    {"kode": "14823274", "matkul": "Pemrograman Berorientasi Objek", "sks": 4, "status": "Aktif"},
]


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if session.get("role") not in roles:
                abort(403)
            return f(*args, **kwargs)
        return wrapper
    return decorator


@app.route("/login", methods=["GET", "POST"])
def login():
    if "username" in session:
        if session.get("role") == "admin":
            return redirect(url_for("admin_dashboard"))
        return redirect(url_for("index"))

    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "")
        user = USERS.get(u)
        if user and check_password_hash(user["password"], p):
            session.clear()
            session["username"] = u
            session["role"] = user["role"]
            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            return redirect(url_for("index"))
        return render_template("login.html", error="Username atau password salah")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/", methods=["GET", "POST"])
@login_required
def index():
    form = KontakForm()
    if form.validate_on_submit():
        flash("Pesan kontak berhasil dikirim!", "success")
        return redirect(url_for("index"))

    return render_template("index.html", form=form)


@app.route("/admin", methods=["GET", "POST"])
@login_required
@role_required("admin")
def admin_dashboard():
    form = TambahDataForm()
    if form.validate_on_submit():
        tabel_admin.append({
            "kode": form.catatan.data.strip() if form.catatan.data else "MK-BARU",
            "matkul": form.mata_kuliah.data.strip(),
            "sks": form.nilai.data,
            "status": "Aktif",
        })
        flash("Data berhasil ditambahkan!", "success")
        return redirect(url_for("admin_dashboard"))

    return render_template(
        "admin/dashboard.html",
        statistik=statistik,
        tabel_admin=tabel_admin,
        form=form,
    )


@app.post("/api/login")
def api_login():
    data = request.get_json(silent=True) or {}
    u = data.get("username", "")
    p = data.get("password", "")
    user = USERS.get(u)
    if not user or not check_password_hash(user["password"], p):
        return {"msg": "Login gagal"}, 401
    token = create_access_token(identity=u, additional_claims={"role": user["role"]})
    return {"access_token": token}


@app.get("/api/data-akademik")
@jwt_required()
def api_data_akademik():
    claims = get_jwt()
    return {
        "user": get_jwt_identity(),
        "role": claims.get("role"),
        "data": tabel_admin,
    }


if __name__ == "__main__":
    app.run(debug=True)