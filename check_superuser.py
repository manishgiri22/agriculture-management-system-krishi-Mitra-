"""Check if superuser exists."""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'krishi_mitra.settings')
django.setup()

from accounts.models import User

admin = User.objects.filter(username='admin').first()
if admin:
    print("=" * 50)
    print("Superuser Status:")
    print("=" * 50)
    print(f"Username: {admin.username}")
    print(f"Email: {admin.email}")
    print(f"Is Superuser: {admin.is_superuser}")
    print(f"Is Staff: {admin.is_staff}")
    print("=" * 50)
    print("\nLogin Credentials:")
    print(f"Username: admin")
    print(f"Password: admin123")
    print("\nAdmin Panel: http://127.0.0.1:8000/admin")
    print("=" * 50)
else:
    print("No admin user found. Run create_superuser.py first.")

