import os
import logging
import uuid
from datetime import datetime
from flask import Flask, render_template, request, send_from_directory, jsonify, flash, redirect, url_for
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from docx import Document
from docx.shared import Inches
import traceback

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not available, use system environment variables

# --- Configure Logging ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# --- Flask App Configuration ---
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload size

# --- Directory Configuration ---
UPLOAD_FOLDER = 'static/uploads'
OUTPUT_FOLDER = 'output'
TEMPLATE_FOLDER = 'templates'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Create directories if they don't exist
for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER, TEMPLATE_FOLDER]:
    os.makedirs(folder, exist_ok=True)

# --- Configuration Class ---
class Config:
    """Application configuration"""
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    HOST = os.environ.get('FLASK_HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5000))  # Render uses PORT environment variable
    TEMPLATE_FILE = os.environ.get('TEMPLATE_FILE', 'word_template.docx')


# --- Helper Functions ---

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_people_list(request, base_name):
    """
    Processes dynamic form lists for people (e.g., 'rrecl', 'guest', 'chief').
    Returns a formatted, comma-separated string.
    """
    try:
        prefixes = request.form.getlist(f'{base_name}_prefix[]')
        names = request.form.getlist(f'{base_name}_name[]')
        designations = request.form.getlist(f'{base_name}_designation[]')

        full_list = []
        # Use zip to iterate through all three lists simultaneously
        for prefix, name, designation in zip(prefixes, names, designations):
            # Only add the person if a name was actually entered
            if name and name.strip():
                # Format the string for one person, e.g., "Mr. John Doe (Engineer)"
                person_details = f"{prefix} {name} ({designation})"
                full_list.append(person_details)

        return ", ".join(full_list)
    except Exception as e:
        logger.error(f"Error processing people list for {base_name}: {str(e)}")
        return ""


def find_and_replace_text(doc, old_text, new_text):
    """
    Finds and replaces text in paragraphs and tables while preserving formatting.
    This is a non-destructive replacement that works on individual text runs.
    """
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for run in p.runs:
                        if old_text in run.text:
                            run.text = run.text.replace(old_text, new_text)
    for p in doc.paragraphs:
        for run in p.runs:
            if old_text in run.text:
                run.text = run.text.replace(old_text, new_text)


def find_and_replace_image(doc, placeholder_text, image_path, width=None):
    """
    Finds a placeholder paragraph and replaces it with an image.
    """
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if placeholder_text in p.text:
                        # Clear the placeholder paragraph and add the picture
                        p.text = ''
                        run = p.add_run()
                        run.add_picture(image_path, width=width)
                        return # Exit after finding and replacing

    for p in doc.paragraphs:
         if placeholder_text in p.text:
            p.text = ''
            run = p.add_run()
            run.add_picture(image_path, width=width)
            return


def save_uploaded_file(file_storage):
    """Saves an uploaded file with unique filename and returns its path, or None."""
    if file_storage and file_storage.filename != '':
        if not allowed_file(file_storage.filename):
            logger.warning(f"File type not allowed: {file_storage.filename}")
            return None
            
        # Generate unique filename to prevent conflicts
        file_ext = file_storage.filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{file_ext}"
        path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        try:
            file_storage.save(path)
            logger.info(f"File saved successfully: {path}")
            return path
        except Exception as e:
            logger.error(f"Error saving file: {str(e)}")
            return None
    return None

def cleanup_old_files():
    """Clean up old uploaded and output files"""
    try:
        current_time = datetime.now()
        
        # Clean uploads older than 1 hour
        for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
            if os.path.exists(folder):
                for filename in os.listdir(folder):
                    file_path = os.path.join(folder, filename)
                    if os.path.isfile(file_path):
                        file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                        if (current_time - file_time).total_seconds() > 3600:  # 1 hour
                            os.remove(file_path)
                            logger.info(f"Cleaned up old file: {file_path}")
    except Exception as e:
        logger.error(f"Error during cleanup: {str(e)}")

def format_datetime_field(request):
    """Combine date and time fields into a formatted datetime string"""
    try:
        date_value = request.form.get('date')
        time_from = request.form.get('time_from')
        time_to = request.form.get('time_to')
        
        if date_value and time_from and time_to:
            return f"{date_value} from {time_from} to {time_to}"
        return ""
    except Exception as e:
        logger.error(f"Error formatting datetime: {str(e)}")
        return ""


# --- Flask Routes ---

@app.route('/')
def index():
    """Main page route"""
    cleanup_old_files()  # Clean up old files on each visit
    return render_template('index.html')

@app.route('/health')
def health_check():
    """Health check endpoint for deployment monitoring"""
    try:
        # Check if template file exists
        template_exists = os.path.exists(Config.TEMPLATE_FILE)
        
        # Check if directories exist
        dirs_exist = all(os.path.exists(d) for d in [UPLOAD_FOLDER, OUTPUT_FOLDER])
        
        status = {
            'status': 'healthy' if template_exists and dirs_exist else 'degraded',
            'timestamp': datetime.now().isoformat(),
            'version': '1.0.0',
            'template_file': Config.TEMPLATE_FILE,
            'template_exists': template_exists,
            'directories_ready': dirs_exist,
            'python_version': f"{os.sys.version_info.major}.{os.sys.version_info.minor}.{os.sys.version_info.micro}"
        }
        
        return jsonify(status), 200 if status['status'] == 'healthy' else 503
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 503

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return render_template('error.html', 
                         error_title="File Too Large",
                         error_message="The uploaded file is too large. Please upload files smaller than 16MB."), 413

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return render_template('error.html',
                         error_title="Page Not Found",
                         error_message="The page you're looking for doesn't exist."), 404

@app.errorhandler(500)
def internal_error(e):
    """Handle internal server errors"""
    logger.error(f"Internal server error: {str(e)}")
    return render_template('error.html',
                         error_title="Internal Server Error",
                         error_message="Something went wrong on our end. Please try again later."), 500


@app.route('/generate', methods=['POST'])
def generate_document():
    """Generate Word document from template and form data"""
    try:
        # Check if template file exists
        template_path = Config.TEMPLATE_FILE
        if not os.path.exists(template_path):
            logger.error(f"Template file not found: {template_path}")
            return render_template('error.html',
                                 error_title="Template Not Found",
                                 error_message="The Word template file is missing. Please contact the administrator."), 400
        
        logger.info("Starting document generation")
        doc = Document(template_path)

        # --- Process Dynamic Lists and Other Text ---
        text_replacements = {
            '{{MAIN_TITLE}}': request.form.get('main_title', ''),
            '{{EVENT_DETAILS}}': request.form.get('event_details_line1', ''),
            '{{EVENT_DATE}}': request.form.get('event_date', ''),
            '{{ADDRESS}}': request.form.get('address', ''),
            '{{WORKSHOP_TYPE}}': request.form.get('workshop_type', ''),
            '{{ORGANIZER}}': request.form.get('organizer', ''),
            '{{VENUE}}': request.form.get('venue', ''),
            '{{DATETIME}}': format_datetime_field(request),
            '{{CELL_NAME}}': request.form.get('cell_name', ''),
            '{{GUIDANCE_PERSON}}': request.form.get('guidance_person', ''),
            # Use the helper function for dynamic lists
            '{{RRECL_PEOPLE}}': process_people_list(request, 'rrecl'),
            '{{GUEST_TRAINERS}}': process_people_list(request, 'guest'),
            '{{CHIEF_GUESTS}}': process_people_list(request, 'chief'),
        }

        # Apply text replacements
        for placeholder, value in text_replacements.items():
            if value:
                find_and_replace_text(doc, placeholder, value)
                logger.debug(f"Replaced {placeholder} with {value[:50]}...")

        # --- Handle File Uploads and Image Replacement (Up to 10 images) ---
        gallery_images = []
        for i in range(1, 11):
            file_key = f'gallery_image_{i}'
            uploaded_file = request.files.get(file_key)
            saved_path = save_uploaded_file(uploaded_file)
            gallery_images.append(saved_path)

        # Process images
        for i, img_path in enumerate(gallery_images):
            if img_path:
                img_num = i + 1
                try:
                    # Replace the image placeholder
                    find_and_replace_image(doc, f'{{{{GALLERY_IMAGE_{img_num}}}}}', img_path, width=Inches(3.0))
                    logger.info(f"Added image {img_num}: {img_path}")

                    # Replace the corresponding caption placeholder
                    caption = request.form.get(f'gallery_caption_{img_num}', '')
                    if caption:
                        find_and_replace_text(doc, f'{{{{gallery_caption_{img_num}}}}}', caption)
                        logger.info(f"Added caption {img_num}: {caption}")
                except Exception as e:
                    logger.error(f"Error processing image {img_num}: {str(e)}")
                    # Continue processing other images

        # --- Save the Final Document ---
        event_date_str = request.form.get('event_date', datetime.now().strftime('%Y%m%d')).replace('-', '')
        address_str = request.form.get('address', 'location').replace(' ', '_').replace(',', '')[:20]  # Limit length
        filename = f"{event_date_str}_{address_str}_report.docx"
        
        # Ensure filename is safe
        filename = secure_filename(filename)
        output_path = os.path.join(OUTPUT_FOLDER, filename)
        
        doc.save(output_path)
        logger.info(f"Document saved successfully: {output_path}")
        
        return render_template('success.html', 
                             filename=filename,
                             download_url=url_for('download_file', filename=filename))
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {str(e)}")
        return render_template('error.html',
                             error_title="Template File Missing",
                             error_message="The Word template file was not found. Please ensure 'word_template.docx' exists in the application directory."), 400
    except Exception as e:
        logger.error(f"Unexpected error during document generation: {str(e)}")
        logger.error(traceback.format_exc())
        return render_template('error.html',
                             error_title="Document Generation Failed",
                             error_message="An error occurred while generating your document. Please try again or contact support if the problem persists."), 500


@app.route('/download/<filename>')
def download_file(filename):
    """Serves the generated file for download with security checks"""
    try:
        # Security check: ensure filename is safe and file exists
        safe_filename = secure_filename(filename)
        file_path = os.path.join(OUTPUT_FOLDER, safe_filename)
        
        if not os.path.exists(file_path):
            logger.warning(f"Download requested for non-existent file: {safe_filename}")
            return render_template('error.html',
                                 error_title="File Not Found",
                                 error_message="The requested file was not found or may have been deleted."), 404
        
        logger.info(f"File download: {safe_filename}")
        return send_from_directory(OUTPUT_FOLDER, safe_filename, as_attachment=True)
        
    except Exception as e:
        logger.error(f"Error serving download: {str(e)}")
        return render_template('error.html',
                             error_title="Download Error",
                             error_message="There was an error downloading your file. Please try again."), 500

@app.route('/api/upload-status', methods=['POST'])
def upload_status():
    """API endpoint to check upload status"""
    try:
        files = request.files
        status = {}
        
        for key, file in files.items():
            if file and file.filename:
                if allowed_file(file.filename):
                    status[key] = {'status': 'valid', 'size': len(file.read())}
                    file.seek(0)  # Reset file pointer
                else:
                    status[key] = {'status': 'invalid', 'error': 'File type not allowed'}
            else:
                status[key] = {'status': 'empty'}
                
        return jsonify(status)
        
    except Exception as e:
        logger.error(f"Error checking upload status: {str(e)}")
        return jsonify({'error': 'Status check failed'}), 500


# --- Application Entry Point ---
if __name__ == '__main__':
    # Ensure template file exists
    if not os.path.exists(Config.TEMPLATE_FILE):
        logger.warning(f"Template file '{Config.TEMPLATE_FILE}' not found!")
        print(f"⚠️  Please ensure '{Config.TEMPLATE_FILE}' exists in the application directory")
    
    logger.info("Starting Word Report Generator application")
    logger.info(f"Debug mode: {Config.DEBUG}")
    logger.info(f"Host: {Config.HOST}:{Config.PORT}")
    
    app.run(
        debug=Config.DEBUG,
        host=Config.HOST,
        port=Config.PORT
    )
