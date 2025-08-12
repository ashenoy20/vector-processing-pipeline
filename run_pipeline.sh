#!/bin/bash

# Vector Processing Pipeline - Nightly Cron Job
# This script runs the pipeline every night at midnight

# Set the working directory to the script's location
cd "$(dirname "$0")"

# Create logs directory if it doesn't exist
mkdir -p logs

# Activate virtual environment if using one (uncomment and modify if needed)
# source /path/to/your/venv/bin/activate

# Set environment variables if needed
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Set PATH to include common locations (including Homebrew)
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"

# Set Vector Pipeline Configuration
# Update these paths to match your actual setup
export VECTOR_PIPELINE_NOTES_DIR="/Users/ashishshenoy/GitHub Repositories/Notes"
export VECTOR_PIPELINE_STATE_FILE="/Users/ashishshenoy/GitHub Repositories/pipeline_state.json"
export VECTOR_PIPELINE_CHROMA_DIR="/Users/ashishshenoy/GitHub Repositories/chroma_store"
export VECTOR_PIPELINE_GOOGLE_CRED="/Users/ashishshenoy/GitHub Repositories/credentials.json"
export VECTOR_PIPELINE_DRIVE_FOLDER_ID="1iMJkTfLNNoBclJzYb02iKCzNsT9uDC5J"

# Run the pipeline using uv
echo "$(date): Starting nightly vector processing pipeline..." >> logs/pipeline.log
uv run pipeline.py >> logs/pipeline.log 2>&1
echo "$(date): Pipeline completed with exit code $?" >> logs/pipeline.log

# Optional: Clean up old logs (keep last 30 days)
find logs/ -name "*.log" -mtime +30 -delete 2>/dev/null || true
