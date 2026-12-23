
from django.views.decorators.csrf import ensure_csrf_cookie
from django.core.mail import send_mail
from django.db import transaction, IntegrityError
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password, check_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.utils.dateparse import parse_date
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required

from .models import  UserRegistration, BrandAccount

from django.contrib.auth import get_user_model
from django.db import transaction
from django.contrib import messages
from django.shortcuts import render, redirect

from .models import BrandAccount

User = get_user_model()


@transaction.atomic
def brand_register(request):

    if request.method == 'GET':
        return render(request, 'brand_register.html')

    if request.method == 'POST':

        brand_name = request.POST.get('brand_name', '').strip()
        description = request.POST.get('description', '').strip()
        email = request.POST.get('official_email', '').strip().lower()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        # 1. Validate empty fields
        if not all([brand_name, description, email, password, confirm_password]):
            messages.error(request, "All fields are required.")
            return render(request, 'brand_register.html')

        # 2. Check password match
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'brand_register.html')

        # 3. Check existing email
        if User.objects.filter(email__iexact=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, 'brand_register.html')

        if BrandAccount.objects.filter(brand_name__iexact=brand_name).exists():
            messages.error(request, "Brand name already exists.")
            return render(request, 'brand_register.html')

        if BrandAccount.objects.filter(official_email__iexact=email).exists():
            messages.error(request, "Official email already registered.")
            return render(request, 'brand_register.html')

        # 4. Create user account
        user = User.objects.create_user(
            email=email,
            password=password,
            username=brand_name  # Using brand name as username
        )

        # IMPORTANT: Allow authentication at user level
        user.is_active = True
        user.save()

        # 5. Create brand account
        brand = BrandAccount.objects.create(
            user=user,
            brand_name=brand_name,
            description=description,
            official_email=email,
            approval_status='Pending'
        )

        messages.success(
            request,
            "Brand registration successful! Awaiting admin approval."
        )

        return redirect('accounts:brand_login')

from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.shortcuts import render, redirect

from .models import BrandAccount


from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.shortcuts import render, redirect

from .models import BrandAccount


from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import check_password

from .models import BrandAccount


def brand_login(request):

    if request.method == 'GET':
        return render(request, 'brand_login.html')

    email = request.POST.get('email', '').strip().lower()
    password = request.POST.get('password', '')

    if not email or not password:
        messages.error(request, "Email and password are required.")
        return render(request, 'brand_login.html')

    try:
        brand = BrandAccount.objects.select_related('user').get(
            official_email__iexact=email
        )

        user = brand.user

        # Verify password
        if not check_password(password, user.password):
            messages.error(request, "Invalid email or password.")
            return render(request, 'brand_login.html')

        # Check approval
        if brand.approval_status == 'Pending':
            messages.warning(
                request,
                "Your brand account is awaiting admin approval."
            )
            return render(request, 'brand_login.html')

        if brand.approval_status == 'Rejected':
            messages.error(
                request,
                "Your brand registration has been rejected."
            )
            return render(request, 'brand_login.html')

        if brand.approval_status != 'Approved':
            messages.error(
                request,
                "Your brand account is not approved."
            )
            return render(request, 'brand_login.html')

        # Create session
        request.session['brand_id'] = brand.id
        request.session['brand_name'] = brand.brand_name
        request.session['brand_email'] = brand.official_email
        request.session['user_id'] = user.id
        request.session['user_type'] = 'brand'

        return redirect('accounts:brand_home')

    except BrandAccount.DoesNotExist:
        messages.error(request, "Invalid email or password.")
        return render(request, 'brand_login.html')
# ==================================================
# BRAND HOME
# ==================================================

def brand_home(request):

    # Retrieve brand ID from session
    brand_id = request.session.get('brand_id')

    if not brand_id:
        messages.error(request, "Please login first.")
        return redirect('accounts:brand_login')

    try:

        # Retrieve brand details
        brand = BrandAccount.objects.select_related('user').get(
            id=brand_id
        )

        # Check approval status
        if brand.approval_status != 'Approved':

            messages.error(
                request,
                "Your brand account is not approved."
            )

            return redirect('accounts:brand_login')

        # Check account activation
        if not brand.user.is_active:

            messages.error(
                request,
                "Your account is inactive. Please contact the administrator."
            )

            return redirect('accounts:brand_login')

        return render(request, 'brand_home.html', {
            'brand': brand
        })

    except BrandAccount.DoesNotExist:

        messages.error(request, "Brand account not found.")
        return redirect('accounts:brand_login')


# ==================================================
# BRAND REGISTRATION
# ==================================================



# ==================================================
# WELCOME PAGE
# ==================================================

def welcome(request):

    return render(request, 'welcome.html')


# ==================================================
# COMMON LOGIN PAGE
# ==================================================

def login_page(request):

    account_type = request.GET.get('type', '')

    if account_type not in ['user', 'brand']:
        account_type = ''

    return render(request, 'brand_login.html', {
        'account_type': account_type
    })


# ==================================================
# CUSTOMER REGISTRATION
# ==================================================

def user_register(request):

    if request.method == 'POST':

        # Retrieve customer registration details
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        dob = request.POST.get('dob', '').strip()
        gender = request.POST.get('gender', '')

        # Preserve entered values
        context = {
            'username': username,
            'email': email,
            'dob': dob,
            'gender': gender
        }

        # 1. Check empty fields
        if not all([username, email, password, dob, gender]):

            messages.error(request, "All fields are required.")
            return render(request, 'user_register.html', context)

        # 2. Validate username
        if UserRegistration.objects.filter(
            username__iexact=username
        ).exists():

            messages.error(request, "Username already exists.")
            return render(request, 'user_register.html', context)

        # 3. Validate email format
        try:
            validate_email(email)

        except ValidationError:

            messages.error(request, "Enter a valid email address.")
            return render(request, 'user_register.html', context)

        # 4. Check duplicate email
        if UserRegistration.objects.filter(
            email__iexact=email
        ).exists():

            messages.error(request, "Email already registered.")
            return render(request, 'user_register.html', context)

        # 5. Validate DOB
        parsed_dob = parse_date(dob)

        if not parsed_dob:

            messages.error(request, "Enter a valid date of birth.")
            return render(request, 'user_register.html', context)

        if parsed_dob >= timezone.localdate():

            messages.error(
                request,
                "Date of birth must be earlier than today."
            )

            return render(request, 'user_register.html', context)

        # 6. Validate gender
        valid_genders = ['Male', 'Female', 'Other']

        if gender not in valid_genders:

            messages.error(request, "Select a valid gender.")
            return render(request, 'user_register.html', context)

        # 7. Create customer account and send email
        try:

            with transaction.atomic():

                # Save customer details
                user = UserRegistration.objects.create(
                    username=username,
                    email=email,
                    password=make_password(password),
                    dob=parsed_dob,
                    gender=gender
                )

                # Prepare confirmation email
                subject = "Account Registration Successful"

                message = f"""
Hello {username},

Your account has been successfully registered.

Registration Details:

Username: {username}
Email: {email}

Thank you for registering with us.

Regards,
Cosmetic Project Team
                """

                # Send confirmation email
                send_mail(
                    subject,
                    message,
                    'niranjanaobsqura@gmail.com',
                    [email],
                    fail_silently=False
                )

            # Success only after email sending succeeds
            messages.success(
                request,
                "Registration successful! Please log in."
            )

            return redirect('accounts:user_login')

        except IntegrityError as e:

            print("CUSTOMER DATABASE ERROR:", repr(e))

            messages.error(
                request,
                "Username or email already exists."
            )

        except Exception as e:

            print("CUSTOMER REGISTRATION ERROR:", repr(e))

            messages.error(
                request,
                "Registration failed because the confirmation email "
                "could not be sent. Please try again."
            )

        return render(request, 'user_register.html', context)

    return render(request, 'user_register.html')


# ==================================================
# CUSTOMER LOGIN
# ==================================================

@ensure_csrf_cookie
def user_login(request):

    # Display customer login page
    if request.method == 'GET':
        return render(request, 'user_login.html')

    if request.method == 'POST':

        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        # 1. Check empty fields
        if not email or not password:

            messages.error(request, "Email and password are required.")
            return render(request, 'user_login.html')

        try:

            # 2. Retrieve customer
            user = UserRegistration.objects.get(
                email__iexact=email
            )

            # 3. Verify hashed password
            if check_password(password, user.password):

                # 4. Store customer information in session
                request.session['user_username'] = user.username
                request.session['user_email'] = user.email

                messages.success(
                    request,
                    "Login successful!"
                )

                return redirect('accounts:user_home')

            else:

                messages.error(
                    request,
                    "Invalid email or password."
                )

        except UserRegistration.DoesNotExist:

            messages.error(
                request,
                "Invalid email or password."
            )

    return render(request, 'user_login.html')


# ==================================================
# CUSTOMER HOME
# ==================================================

def user_home(request):

    # Retrieve customer username from session
    username = request.session.get('user_username')

    if not username:

        messages.error(request, "Please login first.")
        return redirect('accounts:user_login')

    try:

        # Retrieve customer details
        user = UserRegistration.objects.get(
            username=username
        )

        return render(request, 'user_home.html', {
            'user': user
        })

    except UserRegistration.DoesNotExist:

        request.session.flush()

        messages.error(request, "User account not found.")
        return redirect('accounts:user_login')


# ==================================================
# BRAND LOGOUT
# ==================================================

def user_logout(request):

    # Clear brand session
    request.session.pop('brand_id', None)
    request.session.pop('brand_name', None)
    request.session.pop('brand_email', None)

    # End Django authentication session
    logout(request)

    messages.success(
        request,
        "Brand logged out successfully."
    )

    return redirect('accounts:welcome')


# ==================================================
# CUSTOMER LOGOUT
# ==================================================

def custom_user_logout(request):

    # Clear customer session
    request.session.pop('user_username', None)
    request.session.pop('user_email', None)

    messages.success(
        request,
        "You have been logged out successfully."
    )

    return redirect('accounts:welcome')