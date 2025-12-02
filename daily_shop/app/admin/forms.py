from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, IntegerField, DateField, BooleanField, SubmitField, SelectField
from wtforms.validators import DataRequired, Length, Optional

class CouponForm(FlaskForm):
    code = StringField('Code', validators=[DataRequired(), Length(min=3, max=50)])
    discount_type = SelectField('Discount Type', choices=[('percentage', 'Percentage'), ('fixed', 'Fixed Amount')], default='percentage')
    discount_value = FloatField('Discount Value', validators=[DataRequired()])
    valid_from = DateField('Valid From', format='%Y-%m-%d', validators=[DataRequired()])
    valid_to = DateField('Valid To', format='%Y-%m-%d', validators=[Optional()])
    usage_limit = IntegerField('Usage Limit', default=100, validators=[DataRequired()])
    is_active = BooleanField('Active')
    submit = SubmitField('Save Coupon')

class BannerForm(FlaskForm):
    title = StringField('Title', validators=[Optional(), Length(max=100)])
    image_url = StringField('Image URL', validators=[DataRequired(), Length(max=200)])
    link_url = StringField('Link URL', validators=[Optional(), Length(max=200)])
    order = IntegerField('Display Order', default=0)
    is_active = BooleanField('Active')
    submit = SubmitField('Save Banner')
