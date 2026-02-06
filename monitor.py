import requests
import logging
from datetime import datetime
from models import Session, Settings, Device, DeviceStatusLog

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_sauce_data(username, access_key, region):
    # Determine API URL based on region
    # Original code used 'https://api.eu-central-1.saucelabs.com/v1/rdc/devices/status'
    # We should support switching or default to EU as per original, but make it configurable ideally.
    # For now, let's stick to the URL structure but use the region from settings if possible, or default to EU.
    
    # Simple mapping for now, can be expanded.
    if "us" in region.lower():
        base_url = "https://api.us-west-1.saucelabs.com"
    else:
        base_url = "https://api.eu-central-1.saucelabs.com"
        
    url = f"{base_url}/v1/rdc/devices/status"
    
    try:
        response = requests.get(url, auth=(username, access_key))
        if response.status_code == 200:
            return response.json()
        else:
            logger.error(f"Failed to fetch data: {response.status_code} {response.text}")
            return None
    except Exception as e:
        logger.error(f"Exception fetching data: {e}")
        return None

def update_device_data():
    session = Session()
    try:
        settings = session.query(Settings).first()
        if not settings or not settings.sauce_username or not settings.sauce_access_key:
            logger.warning("No credentials found in settings.")
            return

        data = get_sauce_data(settings.sauce_username, settings.sauce_access_key, settings.api_region or "eu-central-1")
        if not data:
            return

        devices_data = data.get("devices", [])
        # Filter for private devices
        public_devices = [d for d in devices_data if d.get("isPrivateDevice")] # Logic from original code: if device.get("isPrivateDevice")

        current_time = datetime.utcnow()

        for d_data in public_devices:
            descriptor = d_data.get("descriptor")
            if not descriptor:
                continue

            # Update or create Device record
            device = session.query(Device).filter_by(descriptor=descriptor).first()
            if not device:
                device = Device(
                    descriptor=descriptor,
                    name=d_data.get("name"),
                    os=d_data.get("os"),
                    os_version=d_data.get("osVersion"),
                    api_level=d_data.get("apiLevel"),
                    is_private=d_data.get("isPrivateDevice"),
                    is_tablet=d_data.get("isTablet"),
                    manufacturer=d_data.get("manufacturer")
                )
                session.add(device)
            else:
                # Update fields if changed
                device.name = d_data.get("name")
                device.os_version = d_data.get("osVersion")
                # ... update other fields as needed

            # Handle Status Logs
            new_status = d_data.get("state") # e.g. "AVAILABLE"
            
            # Get the last log for this device
            last_log = session.query(DeviceStatusLog).filter_by(device_descriptor=descriptor).order_by(DeviceStatusLog.timestamp.desc()).first()

            if not last_log:
                # First time seeing this device, create a log
                new_log = DeviceStatusLog(
                    device_descriptor=descriptor,
                    status=new_status,
                    timestamp=current_time
                )
                session.add(new_log)
            elif last_log.status != new_status:
                # Status changed!
                # Close the old log by setting duration
                duration = (current_time - last_log.timestamp).total_seconds()
                last_log.duration_seconds = int(duration)
                
                # Create new log
                new_log = DeviceStatusLog(
                    device_descriptor=descriptor,
                    status=new_status,
                    timestamp=current_time
                )
                session.add(new_log)
            else:
                # Status is same, do nothing (or we could update 'last_seen' if we had such a field, but duration is calculated on change)
                pass

        session.commit()
    except Exception as e:
        logger.error(f"Error in update_device_data: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    # Test run
    update_device_data()
