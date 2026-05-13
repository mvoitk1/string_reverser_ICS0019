from flask import Flask, render_template, request
from string_reverser import reverse_string

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        result = reverse_string(request.form["text"])
    return render_template("index.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)
