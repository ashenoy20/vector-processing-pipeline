# Setting Up Nightly Cron Job for Vector Processing Pipeline

This guide shows you how to set up your vector processing pipeline to run automatically every night at midnight.

## Option 1: Traditional Cron Job (Recommended for macOS/Linux)

### Step 1: Configure Environment Variables
The script now uses environment variables for configuration. Update the paths in `run_pipeline.sh` to match your setup:

```bash
# Edit run_pipeline.sh and update these paths:
export VECTOR_PIPELINE_NOTES_DIR="/path/to/your/Notes"
export VECTOR_PIPELINE_STATE_FILE="/path/to/your/pipeline_state.json"
export VECTOR_PIPELINE_CHROMA_DIR="/path/to/your/chroma_store"
export VECTOR_PIPELINE_GOOGLE_CRED="/path/to/your/credentials.json"
export VECTOR_PIPELINE_DRIVE_FOLDER_ID="your_folder_id"
```

### Step 2: Make the script executable
```bash
chmod +x run_pipeline.sh
```

### Step 2: Test the script manually
```bash
./run_pipeline.sh
```

### Step 3: Set up the cron job

Open your crontab for editing:
```bash
crontab -e
```

Add this line to run the pipeline every night at midnight:
```bash
0 0 * * * /Users/ashishshenoy/GitHub\ Repositories/vector-processing-pipeline/run_pipeline.sh
```

**Note:** The backslashes escape the spaces in the path. Adjust the path to match your actual workspace location.

### Step 4: Verify the cron job
```bash
crontab -l
```

## Option 2: Python-based Scheduler

### Step 1: Install the schedule dependency
```bash
uv add schedule
```

### Step 2: Test the scheduler
```bash
python scheduler.py
```

### Step 3: Run as a background service
```bash
nohup python scheduler.py > scheduler.out 2>&1 &
```

### Step 4: Make it start automatically on boot (macOS)
Create a LaunchAgent plist file in `~/Library/LaunchAgents/`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.vector.pipeline.scheduler</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/Users/ashishshenoy/GitHub Repositories/vector-processing-pipeline/scheduler.py</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/Users/ashishshenoy/GitHub Repositories/vector-processing-pipeline/scheduler.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/ashishshenoy/GitHub Repositories/vector-processing-pipeline/scheduler.log</string>
</dict>
</plist>
```

Load the service:
```bash
launchctl load ~/Library/LaunchAgents/com.vector.pipeline.scheduler.plist
```

## Monitoring and Logs

### Log Directory Structure
All logs are now stored in the `logs/` directory:
```
logs/
├── pipeline.log      # Main pipeline execution logs
└── scheduler.log     # Scheduler logs (if using Option 2)
```

### Check pipeline logs
```bash
tail -f logs/pipeline.log
```

### Check scheduler logs (if using Option 2)
```bash
tail -f logs/scheduler.log
```

### Check cron logs (macOS)
```bash
grep CRON /var/log/system.log
```

## Troubleshooting

### Common Issues:

1. **Permission denied**: Make sure the script is executable (`chmod +x`)
2. **Path issues**: Use absolute paths in cron jobs
3. **Environment variables**: Cron runs with minimal environment, so set PYTHONPATH in the script
4. **Working directory**: The script changes to its own directory before running

### Testing:

1. **Test manually first**: Run `./run_pipeline.sh` to ensure it works
2. **Check logs**: Monitor the log files for any errors
3. **Verify timing**: The pipeline will run at exactly 00:00 (midnight) every day

### Security Notes:

- The script runs with your user permissions
- Logs are stored in the project directory
- Consider rotating logs if they grow large
- Ensure your Google API credentials are properly configured

## Environment Configuration

### Environment Variables
The pipeline now uses environment variables for all configuration:

- `VECTOR_PIPELINE_NOTES_DIR` - Path to your Notes directory
- `VECTOR_PIPELINE_STATE_FILE` - Path to store pipeline state
- `VECTOR_PIPELINE_CHROMA_DIR` - Path to Chroma vector database
- `VECTOR_PIPELINE_GOOGLE_CRED` - Path to Google API credentials
- `VECTOR_PIPELINE_DRIVE_FOLDER_ID` - Google Drive folder ID

### Benefits:
- **No user prompts** - perfect for cron jobs
- **Environment-specific config** - easy to deploy to different servers
- **Secure** - credentials and paths not hardcoded
- **Flexible** - can override defaults per environment

## Recommended Approach

For production use, I recommend **Option 1 (Traditional Cron)** because:
- It's more reliable and standard
- Easier to debug and monitor
- Less resource-intensive
- Better integration with system tools

The Python scheduler (Option 2) is great for development and testing, but cron is more robust for production environments.
