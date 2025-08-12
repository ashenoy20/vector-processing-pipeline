#!/bin/bash

# Vector Processing Pipeline Environment Setup
# This script helps you configure the environment variables

echo "🔧 Vector Processing Pipeline Environment Setup"
echo "=============================================="
echo ""

# Get current directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PARENT_DIR="$(dirname "$SCRIPT_DIR")"

echo "📁 Detected parent directory: $PARENT_DIR"
echo ""

# Ask user to confirm or modify paths
echo "📁 Directory Configuration"
echo "=========================="
echo "You can choose ANY directory on your system. Just type the full path."
echo ""
echo "💡 Examples:"
echo "   • /Users/username/Documents/Notes"
echo "   • /Volumes/ExternalDrive/Data"
echo "   • /opt/data/vector_pipeline"
echo "   • /Users/ashishshenoy/Dropbox/Notes"
echo ""
echo "⚠️  Make sure the directories exist or can be created!"
echo ""

read -p "Notes directory path (full path): " notes_dir
if [[ -z "$notes_dir" ]]; then
    echo "❌ Notes directory path is required!"
    exit 1
fi

read -p "State file path (full path): " state_file
if [[ -z "$state_file" ]]; then
    echo "❌ State file path is required!"
    exit 1
fi

read -p "Chroma database directory (full path): " chroma_dir
if [[ -z "$chroma_dir" ]]; then
    echo "❌ Chroma directory path is required!"
    exit 1
fi

read -p "Google credentials file (full path): " google_cred
if [[ -z "$google_cred" ]]; then
    echo "❌ Google credentials path is required!"
    exit 1
fi

read -p "Google Drive folder ID: " drive_folder_id
if [[ -z "$drive_folder_id" ]]; then
    echo "❌ Drive folder ID is required!"
    exit 1
fi

# Validate and offer to create directories
echo ""
echo "🔍 Validating directories..."
echo "============================"

# Check Notes directory
if [[ ! -d "$notes_dir" ]]; then
    echo "⚠️  Notes directory doesn't exist: $notes_dir"
    read -p "Create it? (y/n): " create_notes
    if [[ "$create_notes" =~ ^[Yy]$ ]]; then
        mkdir -p "$notes_dir"
        echo "✅ Created: $notes_dir"
    else
        echo "❌ Notes directory must exist. Please create it manually and run setup again."
        exit 1
    fi
else
    echo "✅ Notes directory exists: $notes_dir"
fi

# Check Chroma directory
if [[ ! -d "$chroma_dir" ]]; then
    echo "⚠️  Chroma directory doesn't exist: $chroma_dir"
    read -p "Create it? (y/n): " create_chroma
    if [[ "$create_chroma" =~ ^[Yy]$ ]]; then
        mkdir -p "$chroma_dir"
        echo "✅ Created: $chroma_dir"
    else
        echo "❌ Chroma directory must exist. Please create it manually and run setup again."
        exit 1
    fi
else
    echo "✅ Chroma directory exists: $chroma_dir"
fi

# Check Google credentials file
if [[ ! -f "$google_cred" ]]; then
    echo "⚠️  Google credentials file doesn't exist: $google_cred"
    echo "❌ You need to download your Google API credentials file first."
    echo "   Visit: https://console.developers.google.com/"
    exit 1
else
    echo "✅ Google credentials exist: $google_cred"
fi

echo ""
echo "📋 Configuration Summary:"
echo "========================="
echo "Notes Directory: $notes_dir"
echo "State File: $state_file"
echo "Chroma Directory: $chroma_dir"
echo "Google Credentials: $google_cred"
echo "Drive Folder ID: $drive_folder_id"
echo ""

# Update run_pipeline.sh with the new paths
echo "🔄 Updating run_pipeline.sh with your configuration..."
sed -i.bak "s|export VECTOR_PIPELINE_NOTES_DIR=.*|export VECTOR_PIPELINE_NOTES_DIR=\"$notes_dir\"|" run_pipeline.sh
sed -i.bak "s|export VECTOR_PIPELINE_STATE_FILE=.*|export VECTOR_PIPELINE_STATE_FILE=\"$state_file\"|" run_pipeline.sh
sed -i.bak "s|export VECTOR_PIPELINE_CHROMA_DIR=.*|export VECTOR_PIPELINE_CHROMA_DIR=\"$chroma_dir\"|" run_pipeline.sh
sed -i.bak "s|export VECTOR_PIPELINE_GOOGLE_CRED=.*|export VECTOR_PIPELINE_GOOGLE_CRED=\"$google_cred\"|" run_pipeline.sh
sed -i.bak "s|export VECTOR_PIPELINE_DRIVE_FOLDER_ID=.*|export VECTOR_PIPELINE_DRIVE_FOLDER_ID=\"$drive_folder_id\"|" run_pipeline.sh

# Clean up backup files
rm -f run_pipeline.sh.bak

echo "✅ Configuration updated successfully!"
echo ""
echo "🚀 You can now run the pipeline with: ./run_pipeline.sh"
echo "📅 Or set up the cron job to run nightly at midnight"
echo ""
echo "📝 To verify your configuration, check run_pipeline.sh"
