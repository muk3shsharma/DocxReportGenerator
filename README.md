# Training Report Generator

A Flask-based web application that generates professional training reports from Word document templates. Users can fill out a multi-step form with event details, upload images, and generate customized Word documents.

## Features

- 📝 **Multi-step Form Interface**: Clean, user-friendly form with step-by-step navigation
- 🖼️ **Image Gallery Support**: Upload up to 10 images with captions
- 👥 **Dynamic Person Lists**: Add multiple people with designations for different roles
- 📄 **Word Document Generation**: Automated replacement of placeholders in DOCX templates
- 🔒 **File Security**: Automatic cleanup of uploaded files after 1 hour
- 📱 **Responsive Design**: Works seamlessly on desktop and mobile devices
- 🚀 **Production Ready**: Configured for deployment on various platforms

## Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Document Processing**: python-docx
- **File Handling**: Werkzeug
- **Deployment**: Docker, Gunicorn
- **Styling**: Modern CSS with gradients and animations

## Quick Start

### Prerequisites

- Python 3.11+
- pip package manager
- Word template file (`word_template.docx`)

### Installation

1. **Clone or download this repository**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Place your Word template**:
   - Add your `word_template.docx` file to the root directory
   - Ensure it contains the required placeholders (see Template Format below)

5. **Run the application**:
   ```bash
   python app.py
   ```

6. **Open your browser** and navigate to `http://localhost:5000`

## Template Format

Your Word template (`word_template.docx`) should contain these placeholders:

### Text Placeholders
- `{{MAIN_TITLE}}` - Main report title
- `{{EVENT_DETAILS}}` - Event description
- `{{EVENT_DATE}}` - Event date
- `{{ADDRESS}}` - Event address
- `{{WORKSHOP_TYPE}}` - Type of workshop
- `{{ORGANIZER}}` - Organizing entity
- `{{VENUE}}` - Event venue
- `{{DATETIME}}` - Combined date and time
- `{{CELL_NAME}}` - Cell/department name
- `{{GUIDANCE_PERSON}}` - Guidance person with prefix
- `{{RRECL_PEOPLE}}` - List of RRECL personnel
- `{{GUEST_TRAINERS}}` - List of guest trainers
- `{{CHIEF_GUESTS}}` - List of chief guests

### Image Placeholders
- `{{GALLERY_IMAGE_1}}` through `{{GALLERY_IMAGE_10}}` - Image positions
- `{{gallery_caption_1}}` through `{{gallery_caption_10}}` - Image captions

## Project Structure

```
word-report-generator/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Docker Compose setup
├── Procfile               # Heroku deployment
├── runtime.txt            # Python version specification
├── .env.example           # Environment variables template
├── .gitignore             # Git ignore rules
├── README.md              # This file
├── word_template.docx     # Your Word template (add this)
├── static/
│   ├── css/
│   │   └── style.css      # Application styles
│   ├── js/
│   │   └── app.js         # Frontend JavaScript
│   ├── images/
│   │   └── d2o_logo.png   # Logo (add this)
│   └── uploads/           # Temporary upload storage
├── templates/
│   ├── index.html         # Main form template
│   ├── success.html       # Success page
│   └── error.html         # Error page
└── output/                # Generated documents (temporary)
```

## Deployment Options

### 1. Heroku Deployment

```bash
# Install Heroku CLI and login
heroku create your-app-name
git push heroku main
```

### 2. Docker Deployment

```bash
# Build and run with Docker
docker build -t word-report-generator .
docker run -p 5000:5000 word-report-generator
```

### 3. Docker Compose (Development)

```bash
docker-compose up --build
```

### 4. Traditional VPS/Server

```bash
# Install dependencies
pip install -r requirements.txt

# Run with Gunicorn
gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
```

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```bash
FLASK_DEBUG=false                    # Set to true for development
FLASK_HOST=0.0.0.0                  # Host to bind to
FLASK_PORT=5000                     # Port to run on
SECRET_KEY=your-secret-key-here     # Change this in production!
TEMPLATE_FILE=word_template.docx    # Path to your template
```

### File Upload Limits

- Maximum file size: 16MB
- Supported formats: PNG, JPG, JPEG, GIF, BMP, WEBP
- Files are automatically cleaned up after 1 hour

## API Endpoints

- `GET /` - Main form page
- `POST /generate` - Generate document
- `GET /download/<filename>` - Download generated file
- `GET /health` - Health check endpoint
- `POST /api/upload-status` - Check upload status

## Security Features

- ✅ **File Type Validation**: Only allowed image formats
- ✅ **File Size Limits**: Configurable upload limits
- ✅ **Secure Filenames**: Automatic filename sanitization
- ✅ **Temporary Storage**: Auto-cleanup of uploaded files
- ✅ **Input Validation**: Form validation on client and server
- ✅ **Error Handling**: Comprehensive error pages

## Development

### Local Development Setup

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\\Scripts\\activate
   ```

2. **Install development dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set debug mode**:
   ```bash
   export FLASK_DEBUG=true  # On Windows: set FLASK_DEBUG=true
   ```

4. **Run development server**:
   ```bash
   python app.py
   ```

### Adding New Features

1. **New form fields**: Update `templates/index.html` and `app.py`
2. **New placeholders**: Add to `text_replacements` in `generate_document()`
3. **New styles**: Modify `static/css/style.css`
4. **New JavaScript**: Update `static/js/app.js`

## Troubleshooting

### Common Issues

1. **Template not found**:
   - Ensure `word_template.docx` exists in the root directory
   - Check file permissions

2. **Import errors**:
   - Install requirements: `pip install -r requirements.txt`
   - Activate virtual environment

3. **File upload issues**:
   - Check file size (max 16MB)
   - Verify file format is supported
   - Ensure uploads directory has write permissions

4. **Image not appearing in document**:
   - Verify placeholder exists in template: `{{GALLERY_IMAGE_1}}`
   - Check image file is valid
   - Ensure sufficient disk space

### Logs

Application logs are written to:
- Console output (development)
- `app.log` file (production)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License. See LICENSE file for details.

## Support

For support and questions:
- Check the troubleshooting section above
- Review application logs
- Open an issue in the repository

---

**Note**: Remember to replace `word_template.docx` with your actual template file and update the logo at `static/images/d2o_logo.png` before deployment.
