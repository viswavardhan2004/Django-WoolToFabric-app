# WoolTrack - Farm to Fabric Traceability

WoolTrack is a full-stack Django web application designed to monitor wool from farm to fabric, providing complete traceability throughout the supply chain. The application supports different user roles (farmers, manufacturers, retailers) with specific functionalities for each.

## Features

- **User Roles**: Different access levels and features for farmers, manufacturers, and retailers
- **Farm Management**: Register and manage farms
- **Wool Batch Tracking**: Record and monitor wool batches from production to final fabric
- **Processing Stages**: Track cleaning, spinning, dyeing, and weaving stages
- **Fabric Inventory**: Manage fabric inventory with status tracking
- **Complete Traceability**: View the entire journey of wool from farm to fabric
- **RESTful API**: Access data programmatically through a comprehensive API
- **MongoDB Integration**: Utilizes MongoDB Atlas for data storage

## Technology Stack

- **Backend**: Django, Django REST Framework
- **Frontend**: HTML, CSS, Bootstrap, JavaScript
- **Database**: MongoDB Atlas (via Djongo)
- **Authentication**: Django's built-in authentication system with role-based access control

## Installation

1. Clone the repository

2. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Configure MongoDB Atlas:
   - Create a MongoDB Atlas account and cluster
   - Update the `DATABASES` settings in `wooltrack/settings.py` with your MongoDB connection details

5. Run migrations:
   ```
   python manage.py makemigrations
   python manage.py migrate
   ```

6. Create a superuser:
   ```
   python manage.py createsuperuser
   ```

7. Run the development server:
   ```
   python manage.py runserver
   ```

8. Access the application at http://127.0.0.1:8000/

## User Roles and Functionality

### Farmers
- Register farms
- Record wool production details
- Track wool batches throughout the supply chain
- View complete traceability information

### Manufacturers
- Update processing stages for wool batches
- Record cleaning, spinning, dyeing, and weaving processes
- View batch information and history

### Retailers
- Manage fabric inventory
- Update fabric status (in stock, reserved, sold)
- Access complete traceability information

## API Endpoints

The application provides a RESTful API for programmatic access to data:

- `/api/users/` - User management
- `/api/farms/` - Farm operations
- `/api/woolbatches/` - Wool batch operations
- `/api/processingstages/` - Processing stage operations
- `/api/fabricinventory/` - Fabric inventory operations

## Project Structure

```
├── core/                  # Main application
│   ├── models.py          # Data models
│   ├── views.py           # Views for frontend and API
│   ├── serializers.py     # API serializers
│   ├── urls.py            # URL routing
│   └── admin.py           # Admin interface configuration
├── templates/             # HTML templates
│   ├── base.html          # Base template
│   └── core/              # Core app templates
├── static/                # Static files (CSS, JS, images)
│   └── css/
│       └── styles.css     # Custom styles
├── media/                 # User-uploaded files
├── wooltrack/            # Project settings
│   ├── settings.py        # Project settings
│   └── urls.py            # Project URL configuration
└── manage.py             # Django management script
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgements

- Django - The web framework used
- MongoDB Atlas - Database service
- Bootstrap - Frontend framework