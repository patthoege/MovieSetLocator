from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, TextAreaField, SelectField, FloatField, IntegerField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Optional, NumberRange
from models import User, db

class LoginForm(FlaskForm):
    username = StringField('Username or Email', validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(), 
        Length(min=3, max=80, message='Username must be between 3 and 80 characters')
    ])
    email = StringField('Email', validators=[DataRequired(), Email()])
    first_name = StringField('First Name', validators=[Length(max=50)])
    last_name = StringField('Last Name', validators=[Length(max=50)])
    password = PasswordField('Password', validators=[
        DataRequired(), 
        Length(min=6, message='Password must be at least 6 characters long')
    ])
    password2 = PasswordField('Confirm Password', validators=[
        DataRequired(), 
        EqualTo('password', message='Passwords do not match')
    ])
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken. Please choose a different one.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different one.')

class ProfileForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(), 
        Length(min=3, max=80)
    ])
    email = StringField('Email', validators=[DataRequired(), Email()])
    first_name = StringField('First Name', validators=[Length(max=50)])
    last_name = StringField('Last Name', validators=[Length(max=50)])
    theme_preference = SelectField('Theme Preference', 
                                 choices=[('dark', 'Dark'), ('light', 'Light')],
                                 default='dark')
    
    def __init__(self, original_username=None, original_email=None, *args, **kwargs):
        super(ProfileForm, self).__init__(*args, **kwargs)
        self.original_username = original_username
        self.original_email = original_email
    
    def validate_username(self, username):
        if username.data != self.original_username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('Username already taken. Please choose a different one.')
    
    def validate_email(self, email):
        if email.data != self.original_email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('Email already registered. Please use a different one.')

class VisitLocationForm(FlaskForm):
    rating = SelectField('Rating', 
                        choices=[(1, '1 Star'), (2, '2 Stars'), (3, '3 Stars'), (4, '4 Stars'), (5, '5 Stars')],
                        coerce=int,
                        validators=[Optional()])
    notes = TextAreaField('Notes about your visit', validators=[Length(max=500)])

class SuggestionForm(FlaskForm):
    movie_title = StringField('Movie/Series Title', validators=[
        DataRequired(), 
        Length(max=200)
    ])
    location_name = StringField('Location Name', validators=[
        DataRequired(), 
        Length(max=200)
    ])
    city = StringField('City', validators=[
        DataRequired(), 
        Length(max=100)
    ])
    country = StringField('Country', validators=[Length(max=100)])
    description = TextAreaField('Description')
    latitude = FloatField('Latitude', validators=[
        Optional(), 
        NumberRange(min=-90, max=90, message='Latitude must be between -90 and 90')
    ])
    longitude = FloatField('Longitude', validators=[
        Optional(), 
        NumberRange(min=-180, max=180, message='Longitude must be between -180 and 180')
    ])
    submitted_by = StringField('Email', validators=[Optional(), Email()])