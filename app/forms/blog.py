from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length, URL, Optional


class BlogPostForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=200)])
    body = TextAreaField("Body", validators=[DataRequired()])
    hero_image_url = StringField("Hero image URL", validators=[Optional(), URL()])
    meta_description = StringField("Meta description", validators=[Optional(), Length(max=300)])
    submit = SubmitField("Save Draft")

