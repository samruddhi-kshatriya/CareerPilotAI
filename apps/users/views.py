from django.contrib.auth import get_user_model, authenticate, login as django_login
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt 
import json
from django.http import JsonResponse
from .ai_assistant import get_ai_response
from .models import UserProfile
User = get_user_model()


@csrf_exempt
def register(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            if not isinstance(data, dict):
                return JsonResponse(
                    {"error": "Invalid JSON"},
                    status=400
                )

            full_name = data.get("full_name")
            email = data.get("email")
            password = data.get("password")

            if not full_name or not email or not password:
                return JsonResponse(
                    {"error": "All fields are required"},
                    status=400
                )

            if User.objects.filter(email=email).exists():
                return JsonResponse(
                    {"error": "Email already registered"},
                    status=400
                )

            name_parts = full_name.split(" ", 1)

            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ""

            user = User.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            django_login(request, user)
            UserProfile.objects.get_or_create(user=user)

            return JsonResponse(
                {
                    "message": "Account created successfully",
                    "redirect_url": "/profile/",
                    "user": {
                        "id": user.id,
                        "email": user.email,
                        "name": user.get_full_name()
                    }
                },
                status=201
            )

        except json.JSONDecodeError:
            return JsonResponse(
                {"error": "Invalid JSON"},
                status=400
            )

    return JsonResponse(
        {"error": "Only POST requests are allowed"},
        status=405
    )

@csrf_exempt
def login(request):

    if request.method == "POST":

        try:
            data = json.loads(request.body)
            if not isinstance(data, dict):
                return JsonResponse(
                    {"error": "Invalid JSON"},
                    status=400
                )

            email = data.get("email")
            password = data.get("password")

            if not email or not password:
                return JsonResponse(
                    {"error": "Email and password are required"},
                    status=400
                )

            user = authenticate(
                request,
                username=email,
                password=password
            )

            if user is None:
                return JsonResponse(
                    {"error": "Invalid email or password"},
                    status=401
                )

            django_login(request, user)

            return JsonResponse(
                {
                    "message": "Login successful",
                    "user": {
                        "id": user.id,
                        "email": user.email,
                        "name": user.get_full_name()
                    }
                },
                status=200
            )

        except json.JSONDecodeError:
            return JsonResponse(
                {"error": "Invalid JSON"},
                status=400
            )

    return JsonResponse(
        {"error": "Only POST requests are allowed"},
        status=405
    )

def ai_assistant(request):
    if request.method != "POST":
        return JsonResponse({
            "response": "Invalid request."
        }, status=400)

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({
            "error": "Invalid JSON"
        }, status=400)
    if not isinstance(data, dict):
        return JsonResponse({
            "error": "Invalid JSON"
        }, status=400)

    question = str(data.get("question", "")).strip()

    if not question:
        return JsonResponse({
            "response": "Please enter a question."
        })

    try:
        response = get_ai_response(question)
    except Exception:
        response = "The AI assistant is unavailable right now. Please try again later."

    return JsonResponse({
        "response": response
    })

