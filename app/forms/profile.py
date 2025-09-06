from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, TextAreaField, SubmitField
from wtforms.validators import Length, Optional, URL


class ProfileForm(FlaskForm):
    bio = TextAreaField("Bio", validators=[Length(max=1000)])
    is_public_profile = BooleanField("Make my profile public")
    avatar_url = StringField("Avatar URL", validators=[Optional(), URL()])
    submit = SubmitField("Save Profile")
