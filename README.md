# Metro Ticket System

A comprehensive Django-based Metro Ticket Purchasing System with support for multiple user types, ticket management, and administrative controls.

## Features

### Phase 1: Basic Functionality ✅
- **Authentication System**: Three user types - Passengers, Admin, and Ticket Scanner
- **Database Design**: Comprehensive models for stations, lines, tickets, and users
- **Passenger Interface**: Buy tickets, view history, manage balance
- **Ticket Scanner Interface**: Scan tickets for entry/exit, create offline tickets
- **Admin Interface**: Add stations/lines, manage services, monitor footfall

### Phase 2: Enhanced Functionality ✅
- **Email Notifications**: Send confirmation emails on ticket purchase
- **OTP Verification**: Secure ticket purchases with OTP
- **Multiple Metro Lines**: Support for multiple lines with transfer stations
- **Shortest Path Algorithm**: Automatic route calculation

### Phase 3: Deployment Ready ✅
- **Docker Support**: Containerized application with Docker Compose
- **PostgreSQL Support**: Production-ready database configuration
- **Nginx Configuration**: Web server setup for production

## Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. Clone the repository:
```bash
cd metro_ticket_CLI_system
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run migrations:
```bash
python3 manage.py migrate
```

4. Populate initial data:
```bash
python3 manage.py populate_data
```

5. Create a superuser (optional, one is already created):
```bash
python3 manage.py createsuperuser
```

6. Run the server:
```bash
./run_server.sh
# OR
python3 manage.py runserver
```

### Default Credentials

**Admin Account:**
- Username: `admin`
- Password: `admin123`

## User Types

### 1. Passengers
- Buy tickets between stations
- View ticket history
- Add balance to wallet
- Edit profile

### 2. Ticket Scanner
- Scan tickets for entry/exit
- Create offline tickets for cash payments
- View daily scan statistics

### 3. Admin
- Add new metro stations and lines
- Manage metro services (start/stop lines)
- Monitor daily footfall at stations
- View system statistics

## Docker Deployment

### Local Development with Docker

```bash
# Optional: Set Google OAuth credentials
export GOOGLE_OAUTH_CLIENT_ID=your-client-id
export GOOGLE_OAUTH_SECRET=your-secret

# Run Docker
docker-compose up --build
```

Access at `http://localhost`

### Production Deployment (DigitalOcean)

#### Phase 3 Requirements Met:
✅ **Containerized with Docker** - Separate containers for Django app, PostgreSQL, and Nginx  
✅ **Nginx** - Reverse proxy and static file serving  
✅ **Gunicorn** - Production WSGI server  
✅ **PostgreSQL** - Production database  

#### Deployment Steps:

1. **Create DigitalOcean Droplet**
   - Ubuntu 22.04 LTS
   - At least 1GB RAM
   - SSH access configured

2. **Connect to Server**
   ```bash
   ssh root@your-server-ip
   ```

3. **Deploy Application**
   ```bash
   # Clone your repository
   git clone <your-repo-url>
   cd metro_ticket_CLI_system
   
   # Run deployment script
   chmod +x deploy.sh
   ./deploy.sh
   ```

4. **Configure Domain**
   - Point your domain to droplet IP
   - Update ALLOWED_HOSTS in settings.py

5. **Enable SSL with Let's Encrypt**
   ```bash
   sudo certbot --nginx -d yourdomain.com
   ```

The docker-compose.yml includes:
- **db**: PostgreSQL database container
- **web**: Django application with Gunicorn
- **nginx**: Nginx reverse proxy server

All containers are on the same network and volumes persist data.

## Project Structure

```
metro_ticket_CLI_system/
├── metro/                  # Main Django app
│   ├── models.py          # Database models
│   ├── views.py           # View functions
│   ├── forms.py           # Django forms
│   ├── urls.py            # URL routing
│   └── admin.py           # Admin interface
├── metro_system/          # Django project settings
├── templates/             # HTML templates
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
├── nginx.conf           # Nginx configuration
└── requirements.txt     # Python dependencies
```

## API Endpoints

- `/` - Home page
- `/signup/` - User registration
- `/login/` - User login
- `/dashboard/` - Passenger dashboard
- `/buy-ticket/` - Purchase tickets
- `/tickets/` - View tickets
- `/scanner/` - Scanner dashboard
- `/admin-dashboard/` - Admin dashboard

## Testing

Run the development server and visit:
- `http://127.0.0.1:8000/` - Main application
- `http://127.0.0.1:8000/admin/` - Django admin panel

## Features Implemented

- ✅ User authentication with multiple roles
- ✅ Dynamic ticket pricing based on distance
- ✅ Shortest path algorithm for route finding
- ✅ OTP verification for secure purchases
- ✅ Email notifications
- ✅ Station footfall tracking
- ✅ Service management (enable/disable lines)
- ✅ Offline ticket creation
- ✅ Wallet system for passengers
- ✅ Docker containerization
- ✅ PostgreSQL support
- ✅ Nginx configuration

## Future Enhancements

- [ ] Google OAuth integration
- [ ] Real-time ticket QR code generation
- [ ] Mobile app support
- [ ] Advanced analytics dashboard
- [ ] Multi-language support

## License

This project is created for educational purposes as part of DVM Backend Recruitment Task.