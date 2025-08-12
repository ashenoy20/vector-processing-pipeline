# 🚀 Vector Processing Pipeline

> **Automated document processing and vector database management with Google Drive integration**

A pipeline that automatically processes documents, extracts text, and maintains a vector database for semantic search. Backs an MCP server which helps with the sematic search of ones personalized notes, which is then enriched my an LLM of your choice.

## ✨ Features

- 🔄 **Automated Processing** - Runs nightly via cron job
- 📄 **Multi-format Support** - PDFs, images, Google Docs, and more
- 🧠 **Vector Database** - ChromaDB integration for semantic search
- ☁️ **Google Drive Sync** - Automatic document discovery and processing
- 📊 **State Management** - Tracks changes and only processes new/updated files
- 🚀 **Production Ready** - Environment-based configuration, comprehensive logging
- 🛠️ **Easy Setup** - Interactive configuration script included

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Notes Dir     │    │  Google Drive    │    │  Vector DB      │
│   (Local/Cloud) │    │   (Documents)    │    │  (ChromaDB)     │
└─────────┬───────┘    └─────────┬────────┘    └─────────┬───────┘
          │                      │                       │
          └──────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────▼─────────────┐
                    │   Processing Pipeline     │
                    │                           │
                    │ • Text extraction         │
                    │ • Vector embedding        │
                    │ • Database updates        │
                    │ • Change detection        │
                    └───────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- Google API credentials
- Access to Google Drive

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd vector-processing-pipeline
   ```

2. **Install dependencies**
   ```bash
   uv sync
   ```

3. **Configure the pipeline**
   ```bash
   ./setup_env.sh
   ```

4. **Test the pipeline**
   ```bash
   ./run_pipeline.sh
   ```

## ⚙️ Configuration

### Environment Variables

The pipeline uses environment variables for all configuration:

| Variable | Description | Example |
|----------|-------------|---------|
| `VECTOR_PIPELINE_NOTES_DIR` | Local notes directory | `/Users/username/Documents/Notes` |
| `VECTOR_PIPELINE_STATE_FILE` | Pipeline state storage | `/Users/username/pipeline_state.json` |
| `VECTOR_PIPELINE_CHROMA_DIR` | Vector database location | `/Users/username/chroma_store` |
| `VECTOR_PIPELINE_GOOGLE_CRED` | Google API credentials | `/Users/username/.config/credentials.json` |
| `VECTOR_PIPELINE_DRIVE_FOLDER_ID` | Google Drive folder ID | `1iMJkTfLNNoBclJzYb02iKCzNsT9uDC5J` |

### Interactive Setup

Run the setup script to configure all paths:

```bash
./setup_env.sh
```

The script will:
- Ask for each configuration path
- Validate directory existence
- Offer to create missing directories
- Update `run_pipeline.sh` automatically

## 📅 Automation Setup

### Option 1: Cron Job (Recommended)

Set up nightly execution at midnight:

```bash
# Edit crontab
crontab -e

# Add this line
0 0 * * * /path/to/vector-processing-pipeline/run_pipeline.sh
```

## 📁 Project Structure

```
vector-processing-pipeline/
├── pipeline.py              # Main pipeline logic
├── config.py                # Configuration management
├── extractors.py            # Document text extraction
├── vector_db.py             # Vector database operations
├── utils.py                 # Utility functions
├── run_pipeline.sh          # Cron job executor
├── setup_env.sh             # Interactive configuration
├── scheduler.py             # Python-based scheduler
├── logs/                    # Pipeline logs
│   └── pipeline.log
├── pyproject.toml           # Project dependencies
└── README.md                # This file
```

## 🔧 Usage

### Manual Execution

```bash
# Run pipeline manually
./run_pipeline.sh

# Or using uv directly
uv run pipeline.py
```

### Monitoring

```bash
# Watch pipeline logs
tail -f logs/pipeline.log

# Check recent activity
tail -20 logs/pipeline.log
```

### Configuration Updates

```bash
# Reconfigure paths
./setup_env.sh

# Edit environment variables manually
nano run_pipeline.sh
```

## 📊 What Gets Processed

### Supported Formats

- **PDFs** - Text extraction with OCR fallback
- **Images** - OCR processing for text content
- **Google Docs** - Direct API integration
- **Text files** - Markdown, plain text, etc.

### Processing Logic

1. **Change Detection** - Compares current state with previous run
2. **New Files** - Extracts text and creates vector embeddings
3. **Updated Files** - Re-processes with new content
4. **Deleted Files** - Removes from vector database
5. **State Persistence** - Saves processing state for next run

## 🛠️ Development

### Adding New Extractors

```python
# In extractors.py
def extract_from_new_format(file_path: Path) -> str:
    """Extract text from new file format"""
    # Your extraction logic here
    return extracted_text

# Register in the main extraction function
EXTRACTORS = {
    '.newformat': extract_from_new_format,
    # ... existing extractors
}
```

### Customizing Embeddings

```python
# In config.py
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Change model here
```

### Adding New Vector Operations

```python
# In vector_db.py
def custom_vector_operation(query: str):
    """Custom vector database operation"""
    # Your logic here
    pass
```

## 🔍 Troubleshooting

### Common Issues

| Problem | Solution |
|---------|----------|
| `python: command not found` | Use `uv run` or ensure Python is in PATH |
| `credentials.json not found` | Download from Google Cloud Console |
| Permission denied | Check file permissions and ownership |
| Vector DB errors | Verify ChromaDB directory exists and is writable |

### Debug Mode

```bash
# Run with verbose logging
uv run pipeline.py --verbose

# Check environment variables
env | grep VECTOR_PIPELINE
```

### Log Analysis

```bash
# Search for errors
grep -i error logs/pipeline.log

# Check processing times
grep "Pipeline completed" logs/pipeline.log
```

## 📈 Performance

### Possible Optimization

- **Batch Processing** - Process multiple files together
- **Parallel Extraction** - Use multiple workers for large document sets
- **Caching** - Cache embeddings for unchanged files

## 🙏 Acknowledgments

- [ChromaDB](https://www.trychroma.com/) for vector database
- [Sentence Transformers](https://www.sbert.net/) for embeddings
- [Prefect](https://www.prefect.io/) for workflow management
- [Google APIs](https://developers.google.com/) for Drive integration

