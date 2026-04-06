from flask import Flask, render_template, request
from rekomendasi_logic import get_rekomendasi

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    hasil = []
    show_result = False

    if request.method == "POST":
        semester = int(request.form.get("semester", 1))
        history = request.form.get("history", "")
        minat = request.form.get("minat", "")
        hindari = request.form.get("hindari", "")

        hasil = get_rekomendasi(semester, history, minat, hindari)
        show_result = True

    return render_template(
        "index.html",
        hasil=hasil,
        show_result=show_result
    )

if __name__ == "__main__":
    app.run(debug=True)
