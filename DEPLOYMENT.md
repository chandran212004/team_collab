# Deployment Guide

## Production Deployment Checklist

### Pre-Deployment

- [ ] Update environment variables for production
- [ ] Change SECRET_KEY to a strong random value
- [ ] Configure production database
- [ ] Set up SSL/TLS certificates
- [ ] Configure CORS for production domain
- [ ] Set up file storage (S3, Azure Blob, etc.)
- [ ] Configure email service for notifications
- [ ] Set up monitoring and logging
- [ ] Prepare backup strategy

### Backend Deployment (FastAPI)

#### Option 1: Traditional Server (VPS/EC2)

1. **Install Dependencies**
```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx mysql-server
```

2. **Setup Application**
```bash
cd /var/www/team-collab-backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Configure Environment**
```bash
# Create .env file
nano .env

# Add production values
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/team_collab_prod
SECRET_KEY=your-super-secret-production-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
UPLOAD_DIR=/var/www/uploads
```

4. **Setup Gunicorn**
```bash
pip install gunicorn

# Create systemd service
sudo nano /etc/systemd/system/teamcollab.service
```

```ini
[Unit]
Description=Team Collab FastAPI
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/team-collab-backend
Environment="PATH=/var/www/team-collab-backend/venv/bin"
ExecStart=/var/www/team-collab-backend/venv/bin/gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:8000

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl start teamcollab
sudo systemctl enable teamcollab
```

5. **Configure Nginx**
```bash
sudo nano /etc/nginx/sites-available/teamcollab
```

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /ws {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/teamcollab /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

6. **Setup SSL with Let's Encrypt**
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d api.yourdomain.com
```

#### Option 2: Docker

1. **Create Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

2. **Create docker-compose.yml**
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=mysql+pymysql://root:password@db:3306/team_collab
      - SECRET_KEY=${SECRET_KEY}
    depends_on:
      - db
    volumes:
      - ./uploads:/app/uploads

  db:
    image: mysql:8.0
    environment:
      - MYSQL_ROOT_PASSWORD=password
      - MYSQL_DATABASE=team_collab
    volumes:
      - mysql_data:/var/lib/mysql
    ports:
      - "3306:3306"

volumes:
  mysql_data:
```

3. **Deploy**
```bash
docker-compose up -d
```

#### Option 3: Cloud Platforms

**Heroku**
```bash
# Install Heroku CLI
heroku login
heroku create team-collab-api

# Add MySQL addon
heroku addons:create jawsdb:kitefin

# Set environment variables
heroku config:set SECRET_KEY=your-secret-key

# Deploy
git push heroku main
```

**AWS Elastic Beanstalk**
```bash
eb init -p python-3.9 team-collab-api
eb create team-collab-env
eb deploy
```

**Google Cloud Run**
```bash
gcloud run deploy team-collab-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Frontend Deployment (React)

#### Option 1: Static Hosting (Netlify, Vercel)

1. **Build for Production**
```bash
cd frontend
npm run build
```

2. **Deploy to Netlify**
```bash
# Install Netlify CLI
npm install -g netlify-cli

# Deploy
netlify deploy --prod --dir=dist
```

3. **Configure Environment**
- Add environment variables in Netlify dashboard
- Set `VITE_API_URL` to production API URL

**Deploy to Vercel**
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel --prod
```

#### Option 2: Nginx Static Hosting

1. **Build Application**
```bash
npm run build
```

2. **Copy to Server**
```bash
scp -r dist/* user@server:/var/www/teamcollab
```

3. **Configure Nginx**
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    root /var/www/teamcollab;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

#### Option 3: Docker

```dockerfile
# Build stage
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### Database Setup

#### MySQL Production Configuration

```sql
-- Create production database
CREATE DATABASE team_collab_prod CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create dedicated user
CREATE USER 'teamcollab'@'localhost' IDENTIFIED BY 'strong-password';
GRANT ALL PRIVILEGES ON team_collab_prod.* TO 'teamcollab'@'localhost';
FLUSH PRIVILEGES;

-- Optimize for production
SET GLOBAL max_connections = 200;
SET GLOBAL innodb_buffer_pool_size = 1073741824; -- 1GB
```

#### Database Migrations

```bash
# Install Alembic
pip install alembic

# Initialize
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial migration"

# Apply migration
alembic upgrade head
```

### Security Hardening

1. **Environment Variables**
```bash
# Never commit .env files
# Use secrets management (AWS Secrets Manager, Azure Key Vault)
```

2. **HTTPS Only**
```python
# In main.py
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
app.add_middleware(HTTPSRedirectMiddleware)
```

3. **Rate Limiting**
```bash
pip install slowapi

# Add to main.py
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)
```

4. **CORS Configuration**
```python
# Update CORS for production
origins = [
    "https://yourdomain.com",
    "https://www.yourdomain.com",
]
```

### Monitoring & Logging

#### Setup Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/teamcollab/app.log'),
        logging.StreamHandler()
    ]
)
```

#### Monitoring Tools

- **Sentry** - Error tracking
- **New Relic** - Application performance
- **Prometheus + Grafana** - Metrics
- **CloudWatch** - AWS monitoring
- **Google Cloud Monitoring** - GCP monitoring

### Backup Strategy

```bash
# Daily MySQL backup
mysqldump -u teamcollab -p team_collab_prod > backup_$(date +%Y%m%d).sql

# Backup uploads directory
tar -czf uploads_backup_$(date +%Y%m%d).tar.gz /var/www/uploads

# Upload to S3
aws s3 cp backup_$(date +%Y%m%d).sql s3://your-backup-bucket/
```

### Performance Optimization

1. **Enable Gzip Compression**
```nginx
gzip on;
gzip_types text/plain text/css application/json application/javascript;
```

2. **Database Indexing**
```sql
CREATE INDEX idx_messages_channel ON messages(channel_id, created_at);
CREATE INDEX idx_tasks_team ON tasks(team_id, status);
CREATE INDEX idx_team_members ON team_members(team_id, user_id);
```

3. **CDN for Static Assets**
- Use CloudFlare, AWS CloudFront, or similar
- Configure for frontend static files

4. **Caching**
```bash
pip install redis

# Add Redis caching for frequently accessed data
```

### CI/CD Pipeline

#### GitHub Actions Example

```yaml
name: Deploy

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy Backend
        run: |
          ssh user@server 'cd /var/www/backend && git pull && systemctl restart teamcollab'
      
      - name: Deploy Frontend
        run: |
          cd frontend
          npm install
          npm run build
          scp -r dist/* user@server:/var/www/frontend
```

### Health Checks

```python
# Add to main.py
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected",
        "timestamp": datetime.utcnow()
    }
```

### Post-Deployment

- [ ] Test all features in production
- [ ] Monitor error logs
- [ ] Check performance metrics
- [ ] Verify SSL certificates
- [ ] Test WebSocket connections
- [ ] Verify file uploads work
- [ ] Check email notifications
- [ ] Test with multiple users
- [ ] Monitor database performance
- [ ] Set up alerts for downtime

### Maintenance

```bash
# Regular updates
sudo apt update && sudo apt upgrade

# Monitor logs
tail -f /var/log/teamcollab/app.log

# Database optimization
mysqlcheck -o team_collab_prod

# Clear old uploads (optional)
find /var/www/uploads -mtime +90 -delete
```

## Support

For deployment issues, check:
- Application logs
- Nginx error logs: `/var/log/nginx/error.log`
- System logs: `journalctl -u teamcollab`
- Database logs: `/var/log/mysql/error.log`
