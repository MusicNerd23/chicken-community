from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length, Optional


class ListingForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=200)])
    description = TextAreaField("Description", validators=[DataRequired()])
    category = StringField("Category", validators=[Optional(), Length(max=80)])
    price = StringField("Price", validators=[Optional(), Length(max=80)])
    location = StringField("Location", validators=[Optional(), Length(max=120)])
    images = StringField("Image URLs (comma-separated)", validators=[Optional(), Length(max=2000)])
    contact_method = StringField("Contact method", validators=[Optional(), Length(max=120)])
    submit = SubmitField("Publish Listing")

