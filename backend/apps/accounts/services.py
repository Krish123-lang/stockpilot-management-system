from .models import User


def register_user(email, password, **extra_fields):
    return User.objects.create_user(email=email, password=password, **extra_fields)


def change_password(user, new_password):
    user.set_password(new_password)
    user.save(update_fields=["password"])
    return user
