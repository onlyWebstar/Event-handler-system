from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

User = get_user_model()

class EmailBackend(ModelBackend):
    """
    Custom authentication backend that allows authenticating with email 
    instead of username, while still maintaining password hashing security.
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        # The 'username' parameter will actually contain the email from your login form
        email = username or kwargs.get('email')
        try:
            # Look up the user by email
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return None

        # check_password handles the PBKDF2 hashing comparison correctly
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None