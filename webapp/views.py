import uuid
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from webapp import admin
from webapp.models import Contributor, Plant


def home(request):
    try:
        pass
    except Exception as e:
        messages.error(request, e)
    return render(request, "home.html")


def registration(request):
    try:
        if request.method == "POST":
            name = request.POST.get("name")
            bio = request.POST.get("bio")
            address = request.POST.get("address")
            mobile = request.POST.get("mobile")
            password = request.POST.get("password")
            confirm_password = request.POST.get("confirm_password")
            photo = request.FILES.get("photo")

            if not all([name, mobile, password, confirm_password]):
                messages.error(request, "All required fields must be filled.")
                return redirect("registration")

            if password != confirm_password:
                messages.error(request, "Passwords do not match.")
                return redirect("registration")

            if Contributor.objects.filter(mobile=mobile).exists():
                messages.error(request, "Mobile number already registered.")
                return redirect("registration")

            if photo:
                ext = photo.name.split(".")[-1]
                photo.name = f"{uuid.uuid4()}.{ext}"

            Contributor.objects.create(
                name=name,
                bio=bio,
                address=address,
                mobile=mobile,
                password=password,
                photo=photo,
                is_active=True,
            )

            messages.success(
                request, "Contributor registered successfully. Please login."
            )
            return redirect("login")

    except Exception as e:
        messages.error(request, "Something went wrong. Please try again.")

    return render(request, "registration.html")


def login(request):
    try:
        if request.method == "POST":
            role = request.POST.get("role")
            mobile = request.POST.get("mobile")
            password = request.POST.get("password")
            if role == "ADMIN":
                if admin.mobile == mobile and admin.password == password:
                    request.session["role"] = "ADMIN"
                    return redirect("verify_plant")
            else:
                if Contributor.objects.filter(
                    mobile=mobile, password=password
                ).exists():
                    contributor = Contributor.objects.get(mobile=mobile)
                    request.session["Contributor"] = contributor.id
                    return redirect("add_plant")
            messages.error(request, "Invalid mobile number or password.")
    except Exception as e:
        messages.error(request, e)
    return render(request, "login.html")


def add_plant(request):
    try:
        contributor_id = request.session.get("Contributor")
        if not contributor_id:
            messages.error(request, "Please login to add plant.")
            return redirect("login")

        contributor = Contributor.objects.get(id=contributor_id)

        if request.method == "POST":
            plant_name = request.POST.get("plant_name")
            local_name = request.POST.get("local_name")
            season = request.POST.get("season")
            description = request.POST.get("description")
            nutritional_info = request.POST.get("nutritional_info")
            location = request.POST.get("location")
            plant_image = request.FILES.get("plant_image")

            if (
                not plant_name
                or not season
                or not description
                or not plant_image
                or not location
            ):
                messages.error(request, "All required fields must be filled.")
                return redirect("add_plant")

            Plant.objects.create(
                contributor=contributor,
                plant_name=plant_name,
                local_name=local_name,
                season=season,
                description=description,
                nutritional_info=nutritional_info,
                plant_image=plant_image,
                location=location,
            )

            messages.success(
                request, "Plant added successfully. Awaiting admin verification."
            )
            return redirect("add_plant")

    except Contributor.DoesNotExist:
        messages.error(request, "Invalid contributor session.")
        return redirect("login")

    except Exception as e:
        messages.error(request, f"Error: {e}")

    return render(request, "contributor/add_plant.html")


def my_plants(request):
    try:
        contributor_id = request.session.get("Contributor")
        if not contributor_id:
            messages.error(request, "Please login first.")
            return redirect("login")

        contributor = Contributor.objects.get(id=contributor_id)

        if request.method == "POST" and request.POST.get("action") == "delete":
            plant_id = request.POST.get("plant_id")
            plant = get_object_or_404(Plant, id=plant_id, contributor=contributor)
            plant.delete()
            messages.success(request, "Plant deleted successfully.")
            return redirect("my_plants")

        if request.method == "POST" and request.POST.get("action") == "update":
            plant_id = request.POST.get("plant_id")
            plant = get_object_or_404(Plant, id=plant_id, contributor=contributor)

            plant.plant_name = request.POST.get("plant_name")
            plant.local_name = request.POST.get("local_name")
            plant.season = request.POST.get("season")
            plant.description = request.POST.get("description")
            plant.nutritional_info = request.POST.get("nutritional_info")
            plant.location = request.POST.get("location")

            if request.FILES.get("plant_image"):
                plant.plant_image = request.FILES.get("plant_image")

            plant.is_verified = False
            plant.save()

            messages.success(
                request, "Plant updated successfully. Awaiting re-verification."
            )
            return redirect("my_plants")

        plants = Plant.objects.filter(contributor=contributor).order_by("-created_at")

    except Contributor.DoesNotExist:
        messages.error(request, "Invalid session.")
        return redirect("login")

    except Exception as e:
        messages.error(request, f"Error: {e}")

    return render(request, "contributor/my_plants.html", {"plants": plants})


def verify_plant(request):
    try:
        if request.session.get("role") != "ADMIN":
            messages.error(request, "Unauthorized access.")
            return redirect("login")

        if request.method == "POST":
            plant_id = request.POST.get("plant_id")
            action = request.POST.get("action")

            plant = get_object_or_404(Plant, id=plant_id)

            if action == "approve":
                plant.is_verified = True
                plant.save()
                messages.success(request, "Plant verified successfully.")

            elif action == "reject":
                plant.delete()
                messages.success(request, "Plant rejected and removed.")

            return redirect("verify_plant")

        plants = Plant.objects.filter(is_verified=False).order_by("-created_at")

    except Exception as e:
        messages.error(request, f"Error: {e}")

    return render(request, "admin/verify_plant.html", {"plants": plants})


def all_plants(request):
    try:
        if request.session.get("role") != "ADMIN":
            messages.error(request, "Unauthorized access.")
            return redirect("login")

        if request.method == "POST" and request.POST.get("action") == "delete":
            plant_id = request.POST.get("plant_id")
            plant = get_object_or_404(Plant, id=plant_id)
            plant.delete()
            messages.success(request, "Plant deleted successfully.")
            return redirect("all_plants")

        if request.method == "POST" and request.POST.get("action") == "verify":
            plant_id = request.POST.get("plant_id")
            plant = get_object_or_404(Plant, id=plant_id)
            plant.is_verified = True
            plant.save()
            messages.success(request, "Plant verified successfully.")
            return redirect("all_plants")

        if request.method == "POST" and request.POST.get("action") == "unverify":
            plant_id = request.POST.get("plant_id")
            plant = get_object_or_404(Plant, id=plant_id)
            plant.is_verified = False
            plant.save()
            messages.success(request, "Plant marked as unverified.")
            return redirect("all_plants")

        if request.method == "POST" and request.POST.get("action") == "update":
            plant_id = request.POST.get("plant_id")
            plant = get_object_or_404(Plant, id=plant_id)

            plant.plant_name = request.POST.get("plant_name")
            plant.local_name = request.POST.get("local_name")
            plant.season = request.POST.get("season")
            plant.description = request.POST.get("description")
            plant.nutritional_info = request.POST.get("nutritional_info")
            plant.location = request.POST.get("location")

            if request.FILES.get("plant_image"):
                plant.plant_image = request.FILES.get("plant_image")

            plant.is_verified = True
            plant.save()

            messages.success(request, "Plant updated successfully.")
            return redirect("all_plants")

        plants = Plant.objects.select_related("contributor").order_by("-created_at")

    except Exception as e:
        messages.error(request, f"Error: {e}")
        plants = []

    return render(request, "admin/all_plants.html", {"plants": plants})


def view_plants(request):
    try:
        plants = Plant.objects.filter(is_verified=True).select_related("contributor")

        plant_name = request.GET.get("plant_name")
        season = request.GET.get("season")
        contributor = request.GET.get("contributor")

        if plant_name:
            plants = plants.filter(plant_name__icontains=plant_name)

        if season:
            plants = plants.filter(season=season)

        if contributor:
            plants = plants.filter(contributor__name__icontains=contributor)

        plants = plants.order_by("-created_at")

    except Exception as e:
        messages.error(request, f"Error: {e}")
        plants = []

    return render(
        request,
        "view_plants.html",
        {
            "plants": plants,
            "seasons": Plant.SEASON_CHOICES,
        },
    )


def view_contributors(request):
    try:
        contributors = Contributor.objects.filter(is_active=True)

        search = request.GET.get("search")
        if search:
            contributors = (
                contributors.filter(name__icontains=search)
                | contributors.filter(address__icontains=search)
                | contributors.filter(mobile__icontains=search)
            )

        contributors = contributors.order_by("name")

    except Exception as e:
        messages.error(request, f"Error: {e}")
        contributors = []

    return render(request, "view_contributors.html", {"contributors": contributors})
