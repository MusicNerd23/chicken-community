from flask_wtf import FlaskForm
from wtforms import TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length


class ReportForm(FlaskForm):
    reason = TextAreaField("Why are you reporting?", validators=[DataRequired(), Length(max=1000)])
    submit = SubmitField("Submit Report")

