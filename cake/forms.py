from django import forms
from .models import User, Feedback


class UserRegistrationForm(forms.ModelForm):
    full_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={"class": "log-label input"}),
        label="Full name",
    )
    username = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "log-label input"}),
        label="Email address",
    )
    phone_number = forms.IntegerField(
        widget=forms.TextInput(attrs={"class": "log-label input"}), label="Phone number"
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "log-label input"}), label="Password"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "log-label input"}),
        label="Confirm Password",
    )

    class Meta:
        model = User  # Replace with your User model
        fields = [
            "full_name",
            "username",
            "phone_number",
        ]  # Fields to include in the form

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match.")


class LoginForm(forms.Form):
    username = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "log-label input"}),
        label="Email address",
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "log-label input"}),
        label="*************",
    )

class ContactForm(forms.ModelForm):
    name = forms.CharField(
        widget=forms.TextInput(attrs={"placeholder": "Name", "class": "con-in"}),
        max_length=255  # Adjust the max_length as needed
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"placeholder": "Email", "class": "con-in"})
    )
    phone_number = forms.CharField(
        widget=forms.TextInput(attrs={"placeholder": "Phone number", "class": "con-in"}),required=False,
        max_length=20  # Adjust the max_length as needed
    )
    how_did_you_find_us = forms.ChoiceField(
        choices=[
            ("", "How did you find us?"),
            ("searchEngine", "Search Engine"),
            ("socialMedia", "Social Media"),
            ("friend", "Friend/Family Recommendation"),
            ("other", "Other"),
        ],
        widget=forms.Select(attrs={"class": "con-in sel"}),
        required=False  # Make this field required
    )

    message = forms.CharField(
        widget=forms.Textarea(attrs={"placeholder": "Message", "class": "con-in"}),
        max_length=1000  # Adjust the max_length as needed
    )

    class Meta:
        model = Feedback
        fields = ["name", "email", "phone_number", "how_did_you_find_us", "message"]

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["full_name", "username", "phone_number"]
