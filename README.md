# ADRIFT: Adaptive Drift-Aware Recovery Framework for Intelligent Streaming Pipelines

ADRIFT studies drift detection and recovery in streaming pipelines. Protocol A characterizes organic drift. Protocol B compares the rule engine and PPO on matched fault injections.

[Accepted manuscript](paper/) · [Reproduce the analysis](REPRODUCIBILITY.md) · [Repository audit](ADRIFT_REPOSITORY_AUDIT.md)

## Main result

Across 70 paired trials, mean recovery success was 96.11% for the rule engine and 97.11% for PPO. The two-sided Wilcoxon test found no statistically significant overall difference (W = 28, p = 0.3845). The engines tied in 58 pairs. See the [paired data](evaluation/results/camera_ready_reproducible/raw_trials_20261012T230042Z.csv) and [regression check](tests/test_archived_crn.py).

| Research material | Location |
|---|---|
| Protocol A and detector provenance | [Protocol A audit](docs/history/FINAL_PROTOCOL_A_PROVENANCE_AUDIT.md) |
| Protocol B, multi-seed training and SHAP | [Trials](evaluation/results/camera_ready_reproducible/), [training](evaluation/results/camera_ready_phase2/), [attributions](evaluation/results/camera_ready_phase3_shap/) |
| Container recovery | [Docker trials](evaluation/results/camera_ready_phase4_docker/) |
| Research history | [Technical reports](docs/history/), [legacy results](evaluation/results/legacy/) |

## Streaming pipeline setup

The following instructions cover the initial Kafka, SQLite and Streamlit services.

## Architecture Diagram
```mermaid
graph TD
    A[Synthetic Data Generator] -->|Produces JSON| B(Kafka Producer)
    B -->|Publishes| C((Kafka Topic: adrift_events))
    C -->|Subscribes| D(Kafka Consumer)
    D -->|Processes & Stores| E[(SQLite Metrics DB)]
    F[Streamlit Dashboard] -->|Reads real-time| E
```

## Folder Structure
```text
ADRIFT/
│
├── config/              # Centralized configuration and logging setup
├── consumer/            # Kafka consumer service script
├── dashboard/           # Streamlit dashboard application
├── data/                # Local SQLite DB and sample dataset storage
├── docker/              # Additional Docker scripts (if any)
├── docs/                # Project documentation
├── logs/                # Application log outputs
├── monitoring/          # Metrics tracking service module
├── producer/            # Kafka producer service script
├── tests/               # Unit tests
│
├── .env                 # Environment variables configuration
├── docker-compose.yml   # Docker compose for Kafka and Zookeeper
├── requirements.txt     # Python dependencies
└── README.md            # This documentation file
```

## Installation Steps
1. **Clone the repository** (or navigate to the folder if generated locally).
   ```bash
   cd ADRIFT
   ```

2. **Create a Python virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Docker Setup (Kafka & Zookeeper)
You must have Docker and Docker Compose installed.

1. Start the Kafka infrastructure in the background:
   ```bash
   docker-compose up -d
   ```
2. Wait a few seconds for Zookeeper and Kafka to initialize. You can check the status using:
   ```bash
   docker-compose ps
   ```

## Running the Pipeline

You need to run the Producer, Consumer, and Dashboard in separate terminal windows. Make sure your virtual environment is activated in each window.

### 1. Running the Producer
The Producer generates synthetic streaming data and pushes it to Kafka.
```bash
python producer/producer.py
```

### 2. Running the Consumer
The Consumer reads from Kafka, computes pipeline metrics, and logs data to the SQLite database.
```bash
python consumer/consumer.py
```

### 3. Running the Dashboard
The Streamlit Dashboard reads the SQLite database and presents real-time charts.
```bash
streamlit run dashboard/app.py
```
*The dashboard will automatically open in your default web browser (usually http://localhost:8501).*

## Troubleshooting Guide
- **`NoBrokersAvailable` error in Producer/Consumer:**
  This means Kafka is not ready yet or the container failed to start. Run `docker-compose ps` to ensure the `kafka` container is `Up`. If it's not, try restarting with `docker-compose restart kafka`.
- **Dashboard not updating:**
  Ensure both the `producer.py` and `consumer.py` scripts are actively running without errors. Check the `logs/producer.log` and `logs/consumer.log` files for any tracebacks.
- **`ModuleNotFoundError: No module named ...`:**
  Make sure you have activated your virtual environment and run `pip install -r requirements.txt` from the project root.
- **Port Conflicts:**
  If ports `9092` (Kafka), `2181` (Zookeeper), or `8501` (Streamlit) are in use, you can update them in the `docker-compose.yml` and `.env` files respectively.
