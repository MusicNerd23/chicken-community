from flask_wtf import FlaskForm
from wtforms import TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length


class ResolveReportForm(FlaskForm):
    resolution_note = TextAreaField("Resolution note", validators=[DataRequired(), Length(max=2000)])
    submit = SubmitField("Mark as resolved")

