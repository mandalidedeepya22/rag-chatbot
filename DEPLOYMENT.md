# Deployment Guide for Hybrid RAG Chatbot

This guide provides step-by-step instructions for deploying the RAG Chatbot to various cloud platforms.

## Table of Contents
1. [Local Deployment](#local-deployment)
2. [Docker Deployment](#docker-deployment)
3. [AWS EC2](#aws-ec2)
4. [Azure Virtual Machine](#azure-vm)
5. [Google Compute Engine](#gce)
6. [Production Checklist](#production-checklist)

## Local Deployment

### Prerequisites
- Python 3.11+
- Groq API key
- 4GB+ RAM
- Internet connection

### Installation Steps

```bash
# 1. Clone repository
git clone <repo-url>
cd RAG-chatbot

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env and add your Groq API key

# 5. Add sample documents
# Place PDF, DOCX, TXT, or MD files in data/documents/

# 6. Run FastAPI backend
uvicorn app:app --host 0.0.0.0 --port 8000

# 7. In another terminal, run Streamlit frontend
streamlit run frontend/streamlit_app.py --server.port=8501

# 8. Access services
# API: http://localhost:8000
# UI: http://localhost:8501
# API Docs: http://localhost:8000/docs
```

## Docker Deployment

### Prerequisites
- Docker
- Docker Compose
- Groq API key

### Installation Steps

```bash
# 1. Clone repository
git clone <repo-url>
cd RAG-chatbot

# 2. Configure environment
cp .env.example .env
# Edit .env and add your Groq API key

# 3. Build and start containers
docker-compose up -d

# 4. Verify services are running
docker-compose ps

# 5. Access services
# API: http://localhost:8000
# UI: http://localhost:8501

# 6. View logs
docker-compose logs -f fastapi-backend
docker-compose logs -f streamlit-frontend

# 7. Stop services
docker-compose down
```

### Docker Troubleshooting

```bash
# Rebuild images
docker-compose build --no-cache

# Remove containers and volumes
docker-compose down -v

# Check container health
docker-compose ps

# Inspect logs
docker logs <container-id>
```

## AWS EC2

### Prerequisites
- AWS Account
- EC2 instance (t3.xlarge or larger)
- Ubuntu 22.04 LTS
- Inbound rules: 22 (SSH), 80 (HTTP), 443 (HTTPS), 8000, 8501

### Step-by-Step Deployment

#### 1. Launch EC2 Instance

```bash
# In AWS Console:
# - AMI: Ubuntu 22.04 LTS
# - Instance type: t3.xlarge or larger
# - Storage: 50GB
# - Security Group: Allow 22, 80, 443, 8000, 8501
# - Key pair: Create or use existing
```

#### 2. Connect to Instance

```bash
chmod 400 your-key.pem
ssh -i your-key.pem ubuntu@<public-ip>
```

#### 3. Install Dependencies

```bash
sudo apt update
sudo apt install -y python3.11 python3-pip git curl

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
newgrp docker

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

#### 4. Clone Repository

```bash
git clone <repo-url>
cd RAG-chatbot
```

#### 5. Configure Environment

```bash
cp .env.example .env

# Edit .env with your Groq API key
nano .env
# GROQ_API_KEY=your_key_here
```

#### 6. Deploy with Docker Compose

```bash
docker-compose up -d

# Verify services
docker-compose ps

# Check logs
docker-compose logs -f
```

#### 7. Set Up Reverse Proxy (Optional)

Install and configure Nginx for production:

```bash
sudo apt install -y nginx

# Create Nginx config
sudo tee /etc/nginx/sites-available/rag-chatbot > /dev/null <<EOF
upstream fastapi {
    server localhost:8000;
}

upstream streamlit {
    server localhost:8501;
}

server {
    listen 80;
    server_name _;

    # API proxy
    location /api/ {
        proxy_pass http://fastapi/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    # Streamlit proxy
    location / {
        proxy_pass http://streamlit/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/rag-chatbot /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

#### 8. Set Up SSL with Let's Encrypt (Optional)

```bash
sudo apt install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo systemctl enable certbot.timer
```

#### 9. Monitor and Maintain

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f fastapi-backend

# Restart services
docker-compose restart

# Update application
git pull
docker-compose build --no-cache
docker-compose up -d
```

## Azure VM

### Prerequisites
- Azure Account
- VM instance (D4s_v3 or larger)
- Ubuntu 22.04 LTS
- Network Security Group rules: Allow 22, 80, 443, 8000, 8501

### Step-by-Step Deployment

#### 1. Create Virtual Machine

```bash
# Using Azure CLI
az vm create \
  --resource-group myResourceGroup \
  --name rag-chatbot-vm \
  --image UbuntuLTS \
  --size Standard_D4s_v3 \
  --admin-username azureuser \
  --generate-ssh-keys
```

#### 2. Configure Network Security Group

```bash
# Allow ports
az network nsg rule create \
  --resource-group myResourceGroup \
  --nsg-name rag-chatbot-vmNSG \
  --name Allow-HTTP \
  --priority 1000 \
  --direction Inbound \
  --access Allow \
  --protocol Tcp \
  --destination-port-ranges 80 8000 8501

az network nsg rule create \
  --resource-group myResourceGroup \
  --nsg-name rag-chatbot-vmNSG \
  --name Allow-HTTPS \
  --priority 1001 \
  --direction Inbound \
  --access Allow \
  --protocol Tcp \
  --destination-port-ranges 443
```

#### 3. Connect and Deploy

```bash
# SSH into VM
ssh -i ~/.ssh/id_rsa azureuser@<public-ip>

# Follow Docker deployment steps (same as AWS)
```

#### 4. Managed Identity Access (Optional)

```bash
# Configure Managed Identity for Azure services
az vm identity assign \
  --resource-group myResourceGroup \
  --name rag-chatbot-vm
```

## GCE

### Prerequisites
- Google Cloud Account
- Compute Instance (n1-standard-4 or larger)
- Ubuntu 22.04 LTS
- Firewall rules: Allow 22, 80, 443, 8000, 8501

### Step-by-Step Deployment

#### 1. Create Compute Instance

```bash
# Using gcloud CLI
gcloud compute instances create rag-chatbot \
  --zone=us-central1-a \
  --machine-type=n1-standard-4 \
  --image-family=ubuntu-2204-lts \
  --image-project=ubuntu-os-cloud \
  --boot-disk-size=50GB
```

#### 2. Configure Firewall

```bash
# Create firewall rule
gcloud compute firewall-rules create rag-chatbot-allow \
  --allow tcp:22,tcp:80,tcp:443,tcp:8000,tcp:8501 \
  --source-ranges 0.0.0.0/0
```

#### 3. Connect and Deploy

```bash
# SSH into instance
gcloud compute ssh rag-chatbot --zone=us-central1-a

# Follow Docker deployment steps (same as AWS)
```

#### 4. Use Cloud Storage (Optional)

```bash
# Store documents in Google Cloud Storage
gsutil mb gs://rag-chatbot-documents

# Mount bucket
mkdir ~/documents
gcsfuse rag-chatbot-documents ~/documents

# Link to app
ln -s ~/documents /app/data/documents
```

## Production Checklist

### Before Going Live

- [ ] Set strong Groq API key with rate limiting
- [ ] Enable HTTPS/SSL certificates
- [ ] Configure firewall rules (whitelist IPs if possible)
- [ ] Set up monitoring and logging
- [ ] Configure auto-scaling if needed
- [ ] Set up backups for vector store and indexes
- [ ] Enable authentication/authorization
- [ ] Configure rate limiting appropriately
- [ ] Test with production data
- [ ] Document access procedures
- [ ] Set up alerting for failures

### Monitoring Setup

#### CloudWatch (AWS)

```bash
# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i -E ./amazon-cloudwatch-agent.deb

# Configure metrics
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
    -a fetch-config -m ec2 -s -c file:/opt/aws/amazon-cloudwatch-agent/etc/config.json
```

#### Application Monitoring

```bash
# Set up structured logging
tail -f logs/query_analytics.jsonl | jq .

# Monitor performance
docker stats

# Alert on failures
watch -n 10 "curl -s http://localhost:8000/health | jq ."
```

### Scaling Considerations

#### Horizontal Scaling

```bash
# Use load balancer
# - AWS ELB
# - Azure Load Balancer
# - Google Cloud Load Balancing

# Configuration example (nginx):
upstream backend {
    server instance1:8000;
    server instance2:8000;
    server instance3:8000;
}
```

#### Vertical Scaling

```bash
# Increase instance resources
# - More vCPUs
# - More RAM
# - SSD storage

# Adjust config.py:
EMBEDDING_BATCH_SIZE = 200  # Increase for more RAM
```

### Backup and Recovery

```bash
# Backup indexes
aws s3 sync vector_store/ s3://rag-chatbot-backups/vector_store/
aws s3 sync data/processed/ s3://rag-chatbot-backups/processed/

# Restore
aws s3 sync s3://rag-chatbot-backups/vector_store/ vector_store/
aws s3 sync s3://rag-chatbot-backups/processed/ data/processed/
```

### Security Best Practices

1. **API Key Management**
   - Use secret managers (AWS Secrets Manager, Azure Key Vault, GCP Secret Manager)
   - Rotate keys regularly
   - Never commit keys to repository

2. **Network Security**
   - Use VPC/VNet for isolation
   - Enable encryption in transit (HTTPS)
   - Restrict inbound IPs

3. **Application Security**
   - Validate all inputs
   - Use CORS appropriately
   - Implement authentication/authorization
   - Rate limit API calls

4. **Data Security**
   - Encrypt data at rest
   - Encrypt data in transit
   - Secure backups
   - Regular security audits

## Troubleshooting

### Common Issues

#### Service Won't Start
```bash
# Check logs
docker-compose logs fastapi-backend

# Verify environment variables
docker-compose exec fastapi-backend env | grep GROQ

# Rebuild
docker-compose build --no-cache
```

#### Out of Memory
```bash
# Reduce batch size in config.py
EMBEDDING_BATCH_SIZE = 50

# Increase instance memory
# AWS: Upgrade instance type
# Azure: Resize VM
# GCE: Create new instance with more RAM
```

#### Rate Limiting Issues
```bash
# Adjust config.py
RATE_LIMIT_REQUESTS = 20  # Increase limit
RATE_LIMIT_PERIOD = 120   # Increase period

# Restart services
docker-compose restart
```

## Support

For deployment issues:
1. Check logs: `docker-compose logs -f`
2. Verify environment variables: `.env` file
3. Test connectivity: `curl http://localhost:8000/health`
4. Review documentation: `README.md`
