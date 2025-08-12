#!/usr/bin/env python3
"""
Vector Processing Pipeline Scheduler
Runs the pipeline every night at midnight
"""

import schedule
import time
import subprocess
import logging
from datetime import datetime
from pathlib import Path

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scheduler.log'),
        logging.StreamHandler()
    ]
)

def run_pipeline():
    """Run the vector processing pipeline"""
    try:
        logging.info("Starting nightly vector processing pipeline...")
        
        # Run the pipeline
        result = subprocess.run(
            ["python", "pipeline.py"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent
        )
        
        if result.returncode == 0:
            logging.info("Pipeline completed successfully")
            if result.stdout:
                logging.info(f"Pipeline output: {result.stdout}")
        else:
            logging.error(f"Pipeline failed with exit code {result.returncode}")
            if result.stderr:
                logging.error(f"Pipeline error: {result.stderr}")
                
    except Exception as e:
        logging.error(f"Failed to run pipeline: {e}")

def main():
    """Main scheduler function"""
    logging.info("Starting vector processing pipeline scheduler...")
    
    # Schedule the pipeline to run at midnight every day
    schedule.every().day.at("00:00").do(run_pipeline)
    
    # Also run once immediately for testing (comment out in production)
    # run_pipeline()
    
    logging.info("Scheduler started. Pipeline will run daily at midnight.")
    logging.info("Press Ctrl+C to stop the scheduler.")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        logging.info("Scheduler stopped by user")
    except Exception as e:
        logging.error(f"Scheduler error: {e}")

if __name__ == "__main__":
    main()
