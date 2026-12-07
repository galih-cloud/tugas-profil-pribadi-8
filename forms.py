from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, Email, NumberRange, Optional


class KontakForm(FlaskForm):
    nama = StringField(
        "Nama Lengkap",
        validators=[
            DataRequired(message="Nama wajib diisi."),
            Length(min=3, max=50, message="Nama harus 3–50 karakter."),
        ],
    )
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Email wajib diisi."),
            Email(message="Format email tidak valid."),
        ],
    )
    pesan = TextAreaField(
        "Pesan",
        validators=[
            DataRequired(message="Pesan wajib diisi."),
            Length(min=10, max=500, message="Pesan minimal 10 karakter dan maksimal 500 karakter."),
        ],
    )
    submit = SubmitField("Kirim Pesan")


class TambahDataForm(FlaskForm):
    mata_kuliah = StringField(
        "Nama Mata Kuliah / Item",
        validators=[
            DataRequired(message="Nama data wajib diisi."),
            Length(min=2, max=60, message="Panjang teks harus 2–60 karakter."),
        ],
    )
    kategori = SelectField(
        "Kategori",
        choices=[
            ("Akademik", "Akademik"),
            ("Proyek", "Proyek"),
            ("Sertifikasi", "Sertifikasi"),
        ],
        validators=[DataRequired(message="Pilih kategori.")],
    )
    nilai = IntegerField(
        "SKS (1-6)",
        validators=[
            DataRequired(message="SKS wajib diisi berupa angka."),
            NumberRange(min=1, max=6, message="SKS harus di antara 1 sampai 6."),
        ],
    )
    catatan = StringField(
        "Catatan Tambahan (Opsional)",
        validators=[
            Optional(),
            Length(max=120, message="Catatan maksimal 120 karakter."),
        ],
    )
    submit = SubmitField("Tambah Data")