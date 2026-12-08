from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length


class PostForm(FlaskForm):
    title = StringField(
        "Заголовок",
        validators=[DataRequired(message="Введіть заголовок"), Length(min=3, max=150)]
    )
    content = TextAreaField(
        "Текст публікації",
        render_kw={"rows": 5, "cols": 40},
        validators=[DataRequired(message="Введіть текст публікації"), Length(min=5)]
    )
    image = FileField(
        "Зображення до публікації",
        validators=[FileAllowed(["jpg", "jpeg", "png", "webp"], "Тільки JPG, PNG або WEBP")]
    )
    submit = SubmitField("Опублікувати")