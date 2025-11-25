from django.core.management.base import BaseCommand
from django.contrib.sites.models import Site
from allauth.socialaccount.models import SocialApp
from metro.models import User
import os


class Command(BaseCommand):
    help = 'Initialize the metro system with all required data'

    def handle(self, *args, **kwargs):
        # 1. Create admin user if doesn't exist
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@metro.com', 'admin123', user_type='admin')
            self.stdout.write(self.style.SUCCESS('✓ Admin user created'))
        else:
            self.stdout.write('Admin user already exists')

        # 2. Setup Google OAuth (ALWAYS recreate to avoid duplicates)
        client_id = os.environ.get('GOOGLE_OAUTH_CLIENT_ID')
        secret = os.environ.get('GOOGLE_OAUTH_SECRET')
        
        if client_id and secret:
            # Delete ALL existing Google apps to prevent duplicates
            SocialApp.objects.filter(provider='google').delete()
            
            # Create exactly ONE Google app
            app = SocialApp.objects.create(
                provider='google',
                name='Google',
                client_id=client_id,
                secret=secret
            )
            
            # Link to current site
            site = Site.objects.get_current()
            app.sites.add(site)
            
            self.stdout.write(self.style.SUCCESS('✓ Google OAuth configured'))
        else:
            self.stdout.write(self.style.WARNING('Google OAuth credentials not found in environment'))
        
        # 3. Run populate_data if no stations exist
        from metro.models import Station
        if not Station.objects.exists():
            from django.core.management import call_command
            call_command('populate_data')
            self.stdout.write(self.style.SUCCESS('✓ Metro data populated'))
        else:
            self.stdout.write('Metro data already exists')
        
        self.stdout.write(self.style.SUCCESS('\n✅ System initialization complete!'))
