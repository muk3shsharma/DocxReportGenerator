# Render Deployment Guide

## 🚀 Deploy to Render

Follow these steps to deploy your Word Report Generator to Render:

### Step 1: Prepare Your Repository

1. **Create a GitHub repository** (if not already done):
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Word Report Generator"
   git branch -M main
   git remote add origin https://github.com/yourusername/word-report-generator.git
   git push -u origin main
   ```

### Step 2: Create Render Service

1. **Go to [Render Dashboard](https://dashboard.render.com/)**
2. **Click "New +" → "Web Service"**
3. **Connect your GitHub repository**
4. **Configure the service:**

   **Basic Settings:**
   - Name: `word-report-generator` (or your preferred name)
   - Region: Choose closest to your users
   - Branch: `main`
   - Runtime: `Python 3`

   **Build & Deploy:**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn --bind 0.0.0.0:$PORT --workers 4 --timeout 120 app:app`

### Step 3: Environment Variables

Add these environment variables in Render Dashboard:

**Required:**
- `SECRET_KEY`: Generate a secure secret key (e.g., use Python: `import secrets; secrets.token_urlsafe(32)`)

**Optional:**
- `FLASK_DEBUG`: `false` (for production)
- `TEMPLATE_FILE`: `word_template.docx`

### Step 4: Upload Template File

Since Render doesn't support file uploads through Git for security, you have options:

**Option A: Include in Repository (Recommended)**
- Add your `word_template.docx` to the repository
- Commit and push: `git add word_template.docx && git commit -m "Add template" && git push`

**Option B: Environment-based Template**
- Store template content as base64 in environment variable
- Decode at runtime (for very sensitive templates)

### Step 5: Deploy

1. **Click "Create Web Service"**
2. **Wait for deployment** (usually 2-5 minutes)
3. **Your app will be available at:** `https://your-app-name.onrender.com`

## 🔧 Render Configuration Details

### Automatic Features:
- ✅ **HTTPS**: Automatically provided
- ✅ **Scaling**: Auto-scaling based on traffic
- ✅ **Health Checks**: Built-in monitoring
- ✅ **Logs**: Real-time application logs
- ✅ **Domain**: Custom domain support

### File Storage Notes:
- ⚠️ **Ephemeral Storage**: Uploaded files are temporary
- ✅ **Auto-cleanup**: Files deleted after 1 hour (perfect for this use case)
- 💡 **Persistent Storage**: Consider cloud storage for permanent files

## 🐛 Troubleshooting

### Common Issues:

1. **Build Fails**:
   ```
   Check requirements.txt has correct package versions
   Ensure word_template.docx is in repository
   ```

2. **App Crashes**:
   ```
   Check Render logs for error messages
   Verify environment variables are set
   Ensure SECRET_KEY is configured
   ```

3. **Template Not Found**:
   ```
   Verify word_template.docx is in root directory
   Check file permissions
   Ensure file is committed to Git
   ```

4. **Slow Response**:
   ```
   Render free tier has cold starts
   Consider upgrading to paid tier for better performance
   ```

### View Logs:
1. Go to Render Dashboard
2. Click your service
3. Go to "Logs" tab
4. Monitor real-time application logs

## 💰 Pricing

**Free Tier:**
- 750 hours/month (enough for small usage)
- Cold starts after inactivity
- Shared resources

**Paid Tier ($7+/month):**
- Always-on service
- Better performance
- More resources

## 🔄 Continuous Deployment

After initial setup:
1. Make changes to your code
2. Commit and push to GitHub
3. Render automatically deploys new version
4. Zero-downtime deployments

## 📊 Monitoring

Render provides:
- **Health Checks**: Automatic monitoring
- **Metrics**: CPU, Memory, Response times
- **Alerts**: Email notifications for issues
- **Logs**: Searchable application logs

## 🌐 Custom Domain

To use custom domain:
1. Go to Settings → Custom Domains
2. Add your domain
3. Configure DNS records
4. Render handles SSL certificates

---

**Your Word Report Generator is now live on Render! 🎉**
