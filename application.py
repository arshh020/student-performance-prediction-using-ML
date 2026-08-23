from flask import Flask, render_template, request

from src.pipeline.predict_pipeline import CustomData, PredictPipeline

# Elastic Beanstalk looks for a module-level object literally named
# "application", which is why the original code aliases it. Keeping both names
# means gunicorn application:application and gunicorn application:app both work.
application = Flask(__name__)
app = application


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return {"status": "ok"}, 200


@app.route("/predictdata", methods=["GET", "POST"])
def predict_datapoint():
    if request.method == "GET":
        return render_template("home.html")

    try:
        data = CustomData(
            gender=request.form.get("gender"),
            race_ethnicity=request.form.get("ethnicity"),
            parental_level_of_education=request.form.get(
                "parental_level_of_education"
            ),
            lunch=request.form.get("lunch"),
            test_preparation_course=request.form.get("test_preparation_course"),
            # The original code assigned the writing_score field to
            # reading_score and vice versa, silently swapping the two inputs
            # before they reached the model. Now mapped straight through.
            reading_score=float(request.form.get("reading_score")),
            writing_score=float(request.form.get("writing_score")),
        )

        prediction = PredictPipeline().predict(data.get_data_as_data_frame())
        return render_template(
            "home.html", results=round(float(prediction[0]), 2)
        )

    except Exception as exc:  # noqa: BLE001 - surface the reason in the UI
        app.logger.exception("Prediction failed")
        return render_template("home.html", error=str(exc)), 500


if __name__ == "__main__":
    import os

    # Local dev only. In production gunicorn serves the app and binds the port.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
