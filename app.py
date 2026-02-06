import os
from flask import Flask, jsonify, request, send_from_directory
from apscheduler.schedulers.background import BackgroundScheduler
import monitor
from models import init_db, Session, Settings, Device, DeviceStatusLog
from datetime import datetime, timedelta
import logging

app = Flask(__name__, static_folder='frontend/dist', static_url_path='/')
logging.basicConfig(level=logging.INFO)

# Initialize Database
init_db()

# Start Scheduler
scheduler = BackgroundScheduler()
scheduler.add_job(func=monitor.update_device_data, trigger="interval", seconds=60)
scheduler.start()

# API Endpoints
@app.route('/api/status', methods=['GET'])
def get_status():
    session = Session()
    devices = session.query(Device).all()
    result = []
    for d in devices:
        # Get current status (last log)
        last_log = session.query(DeviceStatusLog).filter_by(device_descriptor=d.descriptor).order_by(DeviceStatusLog.timestamp.desc()).first()
        status = last_log.status if last_log else "UNKNOWN"
        duration = 0
        if last_log:
            # Calculate duration since start of this state until now
             duration = (datetime.utcnow() - last_log.timestamp).total_seconds()

        result.append({
            "descriptor": d.descriptor,
            "name": d.name,
            "os": d.os,
            "os_version": d.os_version,
            "manufacturer": d.manufacturer,
            "status": status,
            "current_state_duration": int(duration),
            "last_state_change": last_log.timestamp.isoformat() if last_log else None
        })
    session.close()
    return jsonify(result)

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    session = Session()
    devices = session.query(Device).all()
    result = []
    
    for d in devices:
        # Initialize stats map
        stats = {
            "AVAILABLE": 0.0,
            "IN_USE": 0.0,
            "CLEANING": 0.0,
            "MAINTENANCE": 0.0,
            "REBOOTING": 0.0,
            "OFFLINE": 0.0
        }
        
        # 1. Sum up closed logs
        logs = session.query(DeviceStatusLog).filter_by(device_descriptor=d.descriptor).all()
        for log in logs:
            if log.duration_seconds is not None:
                s = log.status.strip().upper()
                stats[s] = stats.get(s, 0.0) + log.duration_seconds

        # 2. Add current state duration (open log)
        last_log = session.query(DeviceStatusLog).filter_by(device_descriptor=d.descriptor).order_by(DeviceStatusLog.timestamp.desc()).first()
        if last_log:
            current_duration = (datetime.utcnow() - last_log.timestamp).total_seconds()
            s = last_log.status.strip().upper()
            stats[s] = stats.get(s, 0.0) + current_duration

        # 3. Format result (convert seconds to minutes)
        # Using "Device ID" as Name per request: "In the DEVICE_ID column will be the name of the device"
        final_stats = {k: int(v // 60) for k, v in stats.items()}
        
        result.append({
            "device_id": d.name or d.descriptor, 
            "descriptor": d.descriptor, # Keep descriptor just in case
            "stats": final_stats
        })

    session.close()
    return jsonify(result)

@app.route('/api/history', methods=['GET'])
def get_history():
    session = Session()
    # Get logs for the last 24 hours (or configurable)
    cutoff = datetime.utcnow() - timedelta(hours=24)
    logs = session.query(DeviceStatusLog).filter(DeviceStatusLog.timestamp >= cutoff).order_by(DeviceStatusLog.timestamp.asc()).all()
    
    # Structure for frontend timeline
    # Group by device? Or just flat list?
    # Flat list is fine, frontend can filter.
    data = []
    for log in logs:
        data.append({
            "device_descriptor": log.device_descriptor,
            "status": log.status,
            "timestamp": log.timestamp.isoformat(),
            "duration": log.duration_seconds
        })
    session.close()
    return jsonify(data)

@app.route('/api/settings', methods=['GET', 'POST'])
def handle_settings():
    session = Session()
    if request.method == 'POST':
        data = request.json
        settings = session.query(Settings).first()
        if not settings:
            settings = Settings()
            session.add(settings)
        
        if 'sauce_username' in data:
            settings.sauce_username = data['sauce_username']
        if 'sauce_access_key' in data:
            settings.sauce_access_key = data['sauce_access_key']
        if 'api_region' in data:
            settings.api_region = data['api_region']
            
        session.commit()
        
        # Trigger an immediate update check with new creds
        try:
            scheduler.add_job(monitor.update_device_data, trigger='date', run_date=datetime.now() + timedelta(seconds=1))
        except Exception:
            pass # Job might already be running or scheduler issue
            
        session.close()
        return jsonify({"success": True})
    
    else: # GET
        settings = session.query(Settings).first()
        result = {
            "sauce_username": settings.sauce_username if settings else "",
            "sauce_access_key": settings.sauce_access_key if settings else "", # Should we hide this? Maybe obscure it.
            "api_region": settings.api_region if settings else "eu-central-1"
        }
        # Mask the key for security in UI if needed, but for now return as is or masked.
        # result['sauce_access_key'] = "******" if result['sauce_access_key'] else ""
        session.close()
        return jsonify(result)

# Serve React App
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(app.static_folder + '/' + path):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    # Shutdown scheduler on exit?
    try:
        app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False) # use_reloader=False to avoid dup scheduler
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
