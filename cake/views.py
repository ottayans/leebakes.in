from django.shortcuts import render, redirect
from .forms import UserRegistrationForm, LoginForm, ContactForm
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.urls import reverse
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required

# Import your User model


def signup(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()

            messages.success(request, "you have signed up successfully!")
            return redirect("cake:log_in")
        else:
            return render(request, "cake/signup.html", {"form": form})
    form = UserRegistrationForm()

    return render(request, "cake/signup.html", {"form": form})


def log_in(request):
    if request.method == "POST":
        login_form = LoginForm(request.POST)
        if login_form.is_valid():
            username = login_form.cleaned_data["username"]
            password = login_form.cleaned_data["password"]
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect(
                    "main:index"
                )  # Redirect to the 'index' page on successful login
            else:
                # Authentication failed, display an error message to the user
                login_form.add_error(
                    None, "Invalid credentials"
                )  # Add non-field error to the form
    else:
        login_form = LoginForm()

    return render(request, "cake/login.html", {"login_form": login_form})


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request, 'Your feedback has been submitted successfully.')
            # Redirect to the same page to clear the form
            return redirect('cake:contact')
    else:
        form = ContactForm()

    return render(request, 'cake/contact.html', {'form': form})


@login_required
def userprofile(request):
    user = request.user

    if request.method == "POST":
        form = UserRegistrationForm(request.POST, instance=user)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(
                request, user
            )  # Update the session to prevent the user from being logged out
            messages.success(request, "Your profile was successfully updated!")
            return redirect(
                "cake:userprofile"
            )  # Redirect to the user's profile page after saving
        else:
            messages.error(
                request,
                "There was an error updating your profile. Please check the form.",
            )
    else:
        form = UserRegistrationForm(instance=user)

    return render(request, "cake/user_profile.html", {"form": form})


def signout(request):
    logout(request)
    return redirect(reverse("main:index"))


def customer_support(request):
    return render(request, 'cake/customer_support.html')


def terms(request):
    return render(request, 'cake/terms_and_conditions.html')


def privacy(request):
    return render(request, 'cake/privacy_policy.html')


def refund(request):
    return render(request, 'cake/refund.html')
