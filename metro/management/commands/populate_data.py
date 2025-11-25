from django.core.management.base import BaseCommand
from metro.models import Station, MetroLine, StationConnection


class Command(BaseCommand):
    help = 'Populate initial metro data'

    def handle(self, *args, **kwargs):
        # Create Metro Lines (or get existing)
        red_line, _ = MetroLine.objects.get_or_create(name='Red Line', defaults={'color': 'red'})
        blue_line, _ = MetroLine.objects.get_or_create(name='Blue Line', defaults={'color': 'blue'})
        green_line, _ = MetroLine.objects.get_or_create(name='Green Line', defaults={'color': 'green'})
        
        # Check if stations already exist
        if Station.objects.exists():
            self.stdout.write(self.style.WARNING('Stations already exist, skipping...'))
            return
        
        # Create Stations
        # Red Line Stations
        station1 = Station.objects.create(name='Central Station')
        station1.lines.add(red_line, blue_line)  # Transfer station
        
        station2 = Station.objects.create(name='Park Street')
        station2.lines.add(red_line)
        
        station3 = Station.objects.create(name='Museum')
        station3.lines.add(red_line)
        
        station4 = Station.objects.create(name='Airport')
        station4.lines.add(red_line)
        
        # Blue Line Stations
        station5 = Station.objects.create(name='City Center')
        station5.lines.add(blue_line)
        
        station6 = Station.objects.create(name='Tech Park')
        station6.lines.add(blue_line, green_line)  # Transfer station
        
        station7 = Station.objects.create(name='University')
        station7.lines.add(blue_line)
        
        # Green Line Stations
        station8 = Station.objects.create(name='Stadium')
        station8.lines.add(green_line)
        
        station9 = Station.objects.create(name='Mall')
        station9.lines.add(green_line)
        
        station10 = Station.objects.create(name='Beach')
        station10.lines.add(green_line)
        
        # Create Connections
        # Red Line Connections
        StationConnection.objects.create(from_station=station1, to_station=station2, line=red_line)
        StationConnection.objects.create(from_station=station2, to_station=station1, line=red_line)
        
        StationConnection.objects.create(from_station=station2, to_station=station3, line=red_line)
        StationConnection.objects.create(from_station=station3, to_station=station2, line=red_line)
        
        StationConnection.objects.create(from_station=station3, to_station=station4, line=red_line)
        StationConnection.objects.create(from_station=station4, to_station=station3, line=red_line)
        
        # Blue Line Connections
        StationConnection.objects.create(from_station=station1, to_station=station5, line=blue_line)
        StationConnection.objects.create(from_station=station5, to_station=station1, line=blue_line)
        
        StationConnection.objects.create(from_station=station5, to_station=station6, line=blue_line)
        StationConnection.objects.create(from_station=station6, to_station=station5, line=blue_line)
        
        StationConnection.objects.create(from_station=station6, to_station=station7, line=blue_line)
        StationConnection.objects.create(from_station=station7, to_station=station6, line=blue_line)
        
        # Green Line Connections
        StationConnection.objects.create(from_station=station6, to_station=station8, line=green_line)
        StationConnection.objects.create(from_station=station8, to_station=station6, line=green_line)
        
        StationConnection.objects.create(from_station=station8, to_station=station9, line=green_line)
        StationConnection.objects.create(from_station=station9, to_station=station8, line=green_line)
        
        StationConnection.objects.create(from_station=station9, to_station=station10, line=green_line)
        StationConnection.objects.create(from_station=station10, to_station=station9, line=green_line)
        
        self.stdout.write(self.style.SUCCESS('Successfully populated metro data'))
