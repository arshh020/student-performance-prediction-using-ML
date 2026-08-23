import os
import sys

import pandas as pd

from src.exception import CustomException
from src.utils import load_object

# The original file called os.path.join without ever importing os, so every
# prediction raised NameError: name 'os' is not defined. That is fixed above.

# Resolve artifacts/ relative to this file rather than the working directory,
# so the app works no matter where gunicorn is launched from.
_PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
ARTIFACTS_DIR = os.path.join(_PROJECT_ROOT, "artifacts")

# Module-level cache. The original reloaded both pickles from disk on every
# single request, which is wasted work on a 0.1 CPU free instance.
_model = None
_preprocessor = None


def _load_artifacts():
    global _model, _preprocessor
    if _model is None or _preprocessor is None:
        _model = load_object(os.path.join(ARTIFACTS_DIR, "model.pkl"))
        _preprocessor = load_object(os.path.join(ARTIFACTS_DIR, "preprocessor.pkl"))
    return _model, _preprocessor


class PredictPipeline:
    def __init__(self):
        pass

    def predict(self, features):
        try:
            model, preprocessor = _load_artifacts()
            data_scaled = preprocessor.transform(features)
            return model.predict(data_scaled)
        except Exception as e:
            raise CustomException(e, sys)


class CustomData:
    def __init__(
        self,
        gender: str,
        race_ethnicity: str,
        parental_level_of_education,
        lunch: str,
        test_preparation_course: str,
        reading_score: int,
        writing_score: int,
    ):
        self.gender = gender
        self.race_ethnicity = race_ethnicity
        self.parental_level_of_education = parental_level_of_education
        self.lunch = lunch
        self.test_preparation_course = test_preparation_course
        self.reading_score = reading_score
        self.writing_score = writing_score

    def get_data_as_data_frame(self):
        try:
            # Column names and order must match what the preprocessor was fitted
            # on. Do not rename these.
            custom_data_input_dict = {
                "gender": [self.gender],
                "race_ethnicity": [self.race_ethnicity],
                "parental_level_of_education": [self.parental_level_of_education],
                "lunch": [self.lunch],
                "test_preparation_course": [self.test_preparation_course],
                "reading_score": [self.reading_score],
                "writing_score": [self.writing_score],
            }
            return pd.DataFrame(custom_data_input_dict)
        except Exception as e:
            raise CustomException(e, sys)
