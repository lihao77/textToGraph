# textToGraph - Disaster Knowledge Graph Processing Pipeline

[中文文档](README_zh.md) | English

## Project Overview

textToGraph is a knowledge graph construction system designed specifically for flood disaster domain. This project leverages Large Language Models (LLM) to precisely extract entities, states, and relationships from disaster documents, and stores structured data into a Neo4j graph database, enabling visualization and analysis of disaster evolution processes.

## Key Features

1. **Intelligent Document Parsing** (`get_json.py`) - Extract structured JSON data from disaster documents using LLM
2. **Batch Validation** (`batch_validate_results.py`) - Validate output file structure integrity and format correctness
3. **Precision Evaluation** (`precision_evaluation.py`) - Evaluate extraction accuracy and recall by comparing with ground truth data
4. **Spatial Data Storage** (`spatial_data_storage.py`) - Import validated data into Neo4j and build spatial knowledge graph
5. **Complete Pipeline** (`run_pipeline.py`) - Execute the entire processing workflow with one command

## Technical Architecture

- **LLM Model**: DeepSeek Reasoner (with reasoning chain support)
- **Graph Database**: Neo4j
- **Core Dependencies**: 
  - [`llmjson`](https://github.com/lihao77/llmjson) - Document processing library
  - [`json2graph-for-review`](https://github.com/lihao77/json2graph-for-review) - Graph construction tool

## Directory Structure

```
textToGraph/
├── config.example.json              # LLM configuration template
├── config.json                      # LLM configuration file (needs to be created manually, excluded in .gitignore)
├── template.json                    # Information extraction template
├── get_json.py                      # Document extraction script
├── batch_validate_results.py       # Batch validation script
├── precision_evaluation.py         # Precision evaluation script
├── spatial_data_storage.py         # Data storage script
├── run_pipeline.py                 # Complete pipeline script
├── data/                           # Data directory
├── logs/                           # Log directory
├── llmjson/                        # Document processing library
└── json2graph-for-review/          # Graph construction tool
```

## Quick Start

### 1. Clone the Project

```bash
# Clone main project
git clone https://github.com/lihao77/textToGraph.git
cd textToGraph
```

### 2. Clone and Install Dependency Modules

```bash
# Clone llmjson module
git clone https://github.com/lihao77/llmjson.git
cd llmjson
pip install -e .
cd ..

# Clone json2graph-for-review module
git clone https://github.com/lihao77/json2graph-for-review.git
cd json2graph-for-review
pip install -e .
cd ..

# Install other project dependencies (if requirements.txt exists)
# pip install -r requirements.txt
```

### 3. Configure API

Copy the configuration template and set your DeepSeek API key:

```bash
cp config.example.json config.json
```

Then edit `config.json` file and replace `your-api-key-here` with your actual API key:

```json
{
  "llm": {
    "api_key": "your-api-key-here",
    "base_url": "https://api.deepseek.com/v1",
    "model": "deepseek-reasoner"
  }
}
```

> **⚠️ Security Notice**: `config.json` contains sensitive information (API key) and is excluded in `.gitignore`. Do not commit it to version control.

### 4. Run Complete Pipeline

```bash
python run_pipeline.py
```

Or run individual steps:

```bash
# Step 1: Extract data
python get_json.py

# Step 2: Validate results
python batch_validate_results.py

# Step 3: Evaluate precision
python precision_evaluation.py

# Step 4: Store to Neo4j
python spatial_data_storage.py
```

## Data Format

### Input
- Raw disaster documents (PDF, Word, text, etc.)
- Stored in `data/` directory

### Output
- Structured data in JSON format, containing:
  - **Base Entities**: Events, Locations, Facilities
  - **State Entities**: Independent States, Joint States
  - **State Relations**: Cause, Indirect Cause, Trigger

## Knowledge Graph Entity Definition

### Base Entities

| Entity Type | Description | Example |
|------------|-------------|---------|
| Event | Disaster phenomena with unique identification | `23·7 Haihe Extraordinary Flood` |
| Location | Natural geographic entities or administrative regions | `Yangtze River`, `Wuhan City, Hubei Province` |
| Facility | Man-made structures with proper names | `Three Gorges Dam`, `Beijing-Hong Kong-Macau Expressway` |

### State Relations

| Relation Type | Description | Example |
|--------------|-------------|---------|
| Cause | Direct causality | `Continuous Heavy Rain` → `River Over Warning Level` |
| Indirect Cause | Indirect modulation effect | `Hardened Ground Surface` → `Waterlogging Intensification` |
| Trigger | Program activation | `Water Level Over Guarantee` → `Emergency Response` |

## Performance Metrics

- **Precision**: Accuracy of extraction results
- **Recall**: Completeness of extraction results
- **F1 Score**: Comprehensive evaluation metric

## Configuration

### LLM Configuration (`config.json`)

Complete configuration file example:

```json
{
  "llm": {
    "api_key": "your-api-key-here",
    "base_url": "https://api.deepseek.com/v1",
    "model": "deepseek-reasoner",
    "temperature": 1,
    "max_tokens": 65536,
    "timeout": 60,
    "max_retries": 3,
    "retry_delay": 1.0,
    "stream": true,
    "force_json": false,
    "extra_body": {
      "enable_thinking": true
    }
  },
  "processing": {
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "max_workers": 10,
    "enable_parallel": true
  }
}
```

#### Configuration Parameters

**LLM Configuration**:
- `api_key`: DeepSeek API key (required)
- `base_url`: API base URL
- `model`: Model name (recommended: `deepseek-reasoner`)
- `temperature`: Generation temperature (0-2, higher is more random)
- `max_tokens`: Maximum generation tokens
- `timeout`: Request timeout (seconds)
- `max_retries`: Maximum retry attempts
- `retry_delay`: Retry delay (seconds)
- `stream`: Whether to use streaming output
- `force_json`: Whether to force JSON format output
- `extra_body.enable_thinking`: Enable reasoning chain feature

**Processing Configuration**:
- `chunk_size`: Document chunk size (characters)
- `chunk_overlap`: Chunk overlap size (characters)
- `max_workers`: Maximum parallel processing threads
- `enable_parallel`: Whether to enable parallel processing

## Important Notes

1. **Dependencies**: Need to manually clone `llmjson` and `json2graph-for-review` repositories and install with `pip install -e .`
2. **First Use**: Must copy `config.example.json` to `config.json` and configure your API key
3. **Database**: Ensure Neo4j database is installed and running
4. **API Quota**: API key needs sufficient call quota
5. **Security**: `config.json` contains sensitive information and is excluded in `.gitignore`, do not commit to version control
6. **Directories**: `llmjson/` and `json2graph-for-review/` directories are excluded in `.gitignore`

## Developer

This project is designed for automated construction of flood disaster knowledge graphs, supporting the complete process from documents to graph database.

## License

Please refer to the project license file.

## Contact

For questions or suggestions, please submit an Issue or Pull Request.
