"""
Script to create a Django superuser non-interactively.
Run this script to create an admin user.
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'krishi_mitra.settings')
django.setup()

from accounts.models import User

def create_superuser():
    """Create a superuser with default credentials."""
    username = 'admin'
    email = 'admin@krishimitra.com'
    password = 'admin123'  # Change this in production!
    
    if User.objects.filter(username=username).exists():
        print(f"Superuser '{username}' already exists!")
        print("If you want to reset the password, use Django admin or delete the user first.")
        return
    
    try:
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            role='admin'
        )
        print("=" * 50)
        print("Superuser created successfully!")
        print("=" * 50)
        print(f"Username: {username}")
        print(f"Email: {email}")
        print(f"Password: {password}")
        print("=" * 50)
        print("\nIMPORTANT: Change the password after first login!")
        print("You can login at: http://127.0.0.1:8000/admin")
        print("=" * 50)
    except Exception as e:
        print(f"Error creating superuser: {e}")

if __name__ == '__main__':
    create_superuser()

