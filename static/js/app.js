// ===== APPLICATION INITIALIZATION =====
document.addEventListener('DOMContentLoaded', function() {
    initializeMultiStepForm();
    initializeDynamicPersonLists();
    initializeImagePreviews();
    initializeTimeFormatting();
    initializeFormValidation();
});

// ===== MULTI-STEP FORM FUNCTIONALITY =====
function initializeMultiStepForm() {
    const steps = [...document.querySelectorAll('.step')];
    const nextBtn = document.getElementById('nextBtn');
    const prevBtn = document.getElementById('prevBtn');
    const form = document.getElementById('multiStepForm');
    let currentStep = 0;

    // Navigation event listeners
    if (nextBtn) {
        nextBtn.addEventListener('click', () => {
            if (validateCurrentStep()) {
                goToStep(currentStep + 1);
            }
        });
    }

    if (prevBtn) {
        prevBtn.addEventListener('click', () => {
            goToStep(currentStep - 1);
        });
    }

    // Form submission with loading modal
    form.addEventListener('submit', function(e) {
        if (!validateCurrentStep()) {
            e.preventDefault();
            return;
        }
        
        // Show loading modal
        showLoadingModal();
        
        // Process guidance person field
        processGuidancePerson();
    });

    function goToStep(stepIndex) {
        if (stepIndex < 0 || stepIndex >= steps.length) return;
        
        // Add transition effect
        steps[currentStep].style.opacity = '0';
        
        setTimeout(() => {
            steps[currentStep].classList.remove('active');
            currentStep = stepIndex;
            steps[currentStep].classList.add('active');
            steps[currentStep].style.opacity = '1';
            
            // Scroll to top smoothly
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }, 200);
    }

    function validateCurrentStep() {
        const currentStepElement = steps[currentStep];
        const requiredInputs = currentStepElement.querySelectorAll('input[required], select[required]');
        let isValid = true;

        requiredInputs.forEach(input => {
            if (!input.checkValidity()) {
                input.reportValidity();
                isValid = false;
                // Add error styling
                input.classList.add('error');
                setTimeout(() => input.classList.remove('error'), 3000);
            }
        });

        return isValid;
    }
}

// ===== DYNAMIC PERSON LISTS =====
function initializeDynamicPersonLists() {
    const personLists = document.querySelectorAll('.dynamic-person-list');
    
    // Add initial rows to each list
    personLists.forEach(addInitialPersonRow);
    
    // Event delegation for add/remove buttons
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('btn-dynamic-add')) {
            handleAddPerson(e);
        } else if (e.target.classList.contains('btn-dynamic-remove')) {
            handleRemovePerson(e);
        }
    });
}

function addInitialPersonRow(container) {
    const listName = container.id.split('-')[0]; // e.g., 'rrecl' from 'rrecl-people-list'
    const personRow = createPersonRowHTML(listName, true); // true for initial row (add button)
    container.appendChild(personRow);
}

function createPersonRowHTML(listName, isInitial = false) {
    const div = document.createElement('div');
    div.className = 'name-row';
    
    const buttonClass = isInitial ? 'btn-dynamic-add' : 'btn-dynamic-remove';
    const buttonSymbol = isInitial ? '+' : '×';
    const buttonTitle = isInitial ? 'Add person' : 'Remove person';
    
    div.innerHTML = `
        <select name="${listName}_prefix[]">
            <option>Mr.</option>
            <option>Mrs.</option>
            <option>Ms.</option>
            <option>Dr.</option>
            <option>Prof.</option>
        </select>
        <div class="inputs-wrapper">
            <input type="text" name="${listName}_name[]" placeholder="Enter name" required>
            <input type="text" name="${listName}_designation[]" placeholder="Enter designation" required>
        </div>
        <button type="button" class="btn-dynamic ${buttonClass}" title="${buttonTitle}">${buttonSymbol}</button>
    `;
    
    return div;
}

function handleAddPerson(e) {
    const container = e.target.closest('.dynamic-person-list');
    const listName = container.id.split('-')[0];
    const newRow = createPersonRowHTML(listName, false); // false for remove button
    
    // Insert after current row with animation
    const currentRow = e.target.closest('.name-row');
    newRow.style.opacity = '0';
    newRow.style.transform = 'translateY(-20px)';
    
    container.insertBefore(newRow, currentRow.nextSibling);
    
    // Animate in
    setTimeout(() => {
        newRow.style.transition = 'all 0.3s ease';
        newRow.style.opacity = '1';
        newRow.style.transform = 'translateY(0)';
    }, 10);
    
    // Focus on the name input
    newRow.querySelector('input[name*="_name"]').focus();
}

function handleRemovePerson(e) {
    const row = e.target.closest('.name-row');
    const container = e.target.closest('.dynamic-person-list');
    
    // Don't remove if it's the only row
    if (container.children.length <= 1) {
        showNotification('At least one person entry is required', 'warning');
        return;
    }
    
    // Animate out
    row.style.transition = 'all 0.3s ease';
    row.style.opacity = '0';
    row.style.transform = 'translateX(-20px)';
    
    setTimeout(() => {
        row.remove();
    }, 300);
}

// ===== IMAGE PREVIEW FUNCTIONALITY =====
function initializeImagePreviews() {
    document.addEventListener('change', function(e) {
        if (e.target.type === 'file' && e.target.dataset.previewId) {
            handleImagePreview(e.target);
        }
    });
}

function handleImagePreview(input) {
    const file = input.files[0];
    const previewId = input.dataset.previewId;
    
    if (!file) return;
    
    // File size validation (5MB limit)
    if (file.size > 5 * 1024 * 1024) {
        showNotification('File size must be less than 5MB', 'error');
        input.value = '';
        return;
    }
    
    // File type validation
    if (!file.type.startsWith('image/')) {
        showNotification('Please select a valid image file', 'error');
        input.value = '';
        return;
    }
    
    const reader = new FileReader();
    
    reader.onload = function(event) {
        const previewImg = document.getElementById(`preview_${previewId}`);
        const plusIcon = document.getElementById(`plus_${previewId}`);
        
        if (previewImg && plusIcon) {
            previewImg.src = event.target.result;
            previewImg.style.display = 'block';
            plusIcon.style.display = 'none';
            
            // Add animation
            previewImg.style.opacity = '0';
            setTimeout(() => {
                previewImg.style.transition = 'opacity 0.3s ease';
                previewImg.style.opacity = '1';
            }, 10);
        }
    };
    
    reader.readAsDataURL(file);
}

// ===== TIME FORMATTING =====
function initializeTimeFormatting() {
    const timeInputs = document.querySelectorAll('#time_from, #time_to');
    
    timeInputs.forEach(input => {
        input.addEventListener('blur', function() {
            formatTo12Hour(this);
        });
        
        input.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                formatTo12Hour(this);
            }
        });
    });
}

function formatTo12Hour(input) {
    let value = input.value.trim();
    if (!value) return;
    
    // Parse various time formats
    const timeRegex = /^(\d{1,2}):(\d{2})\s*([AaPp][Mm])?$/;
    const match = value.match(timeRegex);
    
    if (!match) {
        showNotification('Please enter time in format: HH:MM AM/PM', 'warning');
        return;
    }
    
    let hour = parseInt(match[1], 10);
    const minute = match[2];
    let ampm = match[3];
    
    // Convert 24-hour to 12-hour if no AM/PM specified
    if (!ampm) {
        ampm = hour >= 12 ? 'PM' : 'AM';
        hour = hour % 12 || 12;
    } else {
        ampm = ampm.toUpperCase();
        hour = hour % 12 || 12;
    }
    
    input.value = `${hour.toString().padStart(2, '0')}:${minute} ${ampm}`;
}

// ===== FORM VALIDATION =====
function initializeFormValidation() {
    const form = document.getElementById('multiStepForm');
    
    // Real-time validation
    form.addEventListener('input', function(e) {
        if (e.target.hasAttribute('required')) {
            validateField(e.target);
        }
    });
    
    // Email validation for any email fields
    form.addEventListener('blur', function(e) {
        if (e.target.type === 'email') {
            validateEmail(e.target);
        }
    }, true);
}

function validateField(field) {
    const isValid = field.checkValidity();
    
    if (isValid) {
        field.classList.remove('error');
        field.classList.add('valid');
    } else {
        field.classList.remove('valid');
        field.classList.add('error');
    }
}

function validateEmail(emailField) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const isValid = emailRegex.test(emailField.value);
    
    if (!isValid && emailField.value) {
        showNotification('Please enter a valid email address', 'warning');
    }
}

// ===== UTILITY FUNCTIONS =====
function processGuidancePerson() {
    const guidancePrefix = document.querySelector('select[name="guidance_prefix"]');
    const guidanceNameInput = document.querySelector('input[name="guidance_person"]');
    
    if (guidanceNameInput && guidanceNameInput.value && guidancePrefix) {
        guidanceNameInput.value = `${guidancePrefix.value} ${guidanceNameInput.value}`;
    }
}

function showLoadingModal() {
    const modal = document.getElementById('loadingModal');
    if (modal) {
        modal.style.display = 'block';
        document.body.style.overflow = 'hidden';
    }
}

function hideLoadingModal() {
    const modal = document.getElementById('loadingModal');
    if (modal) {
        modal.style.display = 'none';
        document.body.style.overflow = 'auto';
    }
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <span>${message}</span>
        <button type="button" class="notification-close">&times;</button>
    `;
    
    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        color: white;
        font-weight: 500;
        z-index: 1001;
        max-width: 300px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        transform: translateX(400px);
        transition: transform 0.3s ease;
    `;
    
    // Set background color based on type
    const colors = {
        success: '#10b981',
        error: '#ef4444',
        warning: '#f59e0b',
        info: '#3b82f6'
    };
    
    notification.style.backgroundColor = colors[type] || colors.info;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => {
        notification.style.transform = 'translateX(0)';
    }, 10);
    
    // Close button functionality
    const closeBtn = notification.querySelector('.notification-close');
    closeBtn.addEventListener('click', () => removeNotification(notification));
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        removeNotification(notification);
    }, 5000);
}

function removeNotification(notification) {
    notification.style.transform = 'translateX(400px)';
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 300);
}

// ===== KEYBOARD SHORTCUTS =====
document.addEventListener('keydown', function(e) {
    // Enter key on buttons
    if (e.key === 'Enter' && e.target.type === 'button') {
        e.target.click();
    }
    
    // Escape key to close modals
    if (e.key === 'Escape') {
        hideLoadingModal();
    }
});

// ===== ERROR HANDLING =====
window.addEventListener('error', function(e) {
    console.error('Application error:', e.error);
    hideLoadingModal();
    showNotification('An unexpected error occurred. Please try again.', 'error');
});

// ===== PERFORMANCE OPTIMIZATION =====
// Debounce function for input events
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Apply debouncing to search/filter inputs if needed
const debouncedValidation = debounce(validateField, 300);
