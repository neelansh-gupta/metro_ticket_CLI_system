from django.core.management.base import BaseCommand
from django.contrib.sites.models import Site
from allauth.socialaccount.models import SocialApp
import os


class Command(BaseCommand):
    help = 'Setup Google OAuth'

    def handle(self, *args, **kwargs):
        # Update site
        site = Site.objects.get_current()
        site.domain = 'localhost:8000'
        site.name = 'Metro System'
        site.save()
        
        # Get credentials from environment
        client_id = os.environ.get('GOOGLE_OAUTH_CLIENT_ID', '')
        secret = os.environ.get('GOOGLE_OAUTH_SECRET', '')
        
        if not client_id or not secret:
            self.stdout.write(self.style.WARNING(
                'Google OAuth credentials not found in environment variables.\n'
                'Set GOOGLE_OAUTH_CLIENT_ID and GOOGLE_OAUTH_SECRET to enable Google login.'
            ))
            return
        
        # Delete any existing Google apps to prevent duplicates
        existing_count = SocialApp.objects.filter(provider='google').count()
        if existing_count > 0:
            self.stdout.write(f'Found {existing_count} existing Google app(s), removing...')
            SocialApp.objects.filter(provider='google').delete()
        
        # Create a single Google OAuth app
        google_app = SocialApp.objects.create(
            provider='google',
            name='Google',
            client_id=client_id,
            secret=secret
        )
        
        # Add site to the app
        google_app.sites.add(site)
        
        self.stdout.write(self.style.SUCCESS('Google OAuth app configured successfully!'))
