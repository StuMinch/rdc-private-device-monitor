# RDC Private Device Monitor

A comprehensive dashboard to monitor the status and usage statistics of your Sauce Labs Private Real Devices.

![Dashboard](images/example.png)

## Features

- **Real-time Status**: View current state of all private devices.
- **Usage Statistics**: Track aggregated duration (in minutes) for each device state (Available, In Use, Cleaning, etc.).
- **Sortable Table**: Easily sort data to find utilization patterns.
- **Modern UI**: Dark-mode aesthetic with sticky headers and responsive design.
- **Persistent Storage**: SQLite database stores device history and configuration.
- **In-App Settings**: Configure Sauce Labs credentials directly in the UI.

## Prerequisites

- **Python** 3.9+
- **Node.js** 18+ (for building the frontend)

## Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd rdc-private-device-monitor
    ```

2.  **Backend Setup**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

3.  **Frontend Setup**:
    ```bash
    cd frontend
    npm install
    npm run build
    cd ..
    ```
    *Note: The `npm run build` step compiles the React app into `frontend/dist`, which is served by Flask.*

## Running the Application

1.  **Start the Server**:
    ```bash
    # Ensure venv is active
    source venv/bin/activate
    
    python app.py
    ```
    *The database (`rdc_monitor.db`) will be automatically created on the first run.*

2.  **Access the Dashboard**:
    Open [http://localhost:5000](http://localhost:5000) in your browser.

3.  **Configure Credentials**:
    - Go to the **Settings** page in the UI.
    - Enter your **Sauce Labs Username** and **Access Key**.
    - Select your **API Region**.
    - Click **Save**.

## Docker (Optional)

You can also build a Docker image (Dockerfile update may be required to include Node build stage or pre-built assets).

```bash
docker build -t rdc-monitor .
docker run -p 5000:5000 rdc-monitor
```
