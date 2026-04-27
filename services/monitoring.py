import requests
import socket
from datetime import datetime
from django.utils import timezone

from .models import (
    Service, Log,
    ServiceContact,
    Device, DeviceContact,
    PowerLog
)

# =========================
# CONFIG
# =========================
FONNTE_TOKEN = "ISI_TOKEN_KAMU_DI_SINI"


# =========================
# CHECK SERVICE (REAL STRICT)
# =========================
def check_service(url):
    try:
        # ambil hostname
        hostname = url.replace("https://", "").replace("http://", "").split("/")[0]

        # 1. DNS CHECK (wajib valid)
        try:
            socket.gethostbyname(hostname)
        except:
            return "DOWN"

        # 2. HTTP CHECK
        response = requests.get(
            url,
            timeout=5,
            allow_redirects=False,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        # 3. hanya 200-204 dianggap UP
        if response.status_code in [200, 201, 202, 204]:
            return "UP"

        return "DOWN"

    except requests.exceptions.RequestException:
        return "DOWN"


# =========================
# SEND WHATSAPP
# =========================
def send_whatsapp(message, number):
    url = "https://api.fonnte.com/send"

    headers = {
        "Authorization": FONNTE_TOKEN
    }

    data = {
        "target": number,
        "message": message
    }

    try:
        requests.post(url, headers=headers, data=data, timeout=5)
    except:
        print("Gagal kirim WA ke", number)


# =========================
# SERVICE MONITORING
# =========================
def run_service_monitoring():
    services = Service.objects.all()

    for service in services:

        old_status = service.last_status or "UNKNOWN"
        new_status = check_service(service.url)

        print(f"[CHECK] {service.name} | {old_status} -> {new_status}")

        # selalu log untuk grafik
        Log.objects.create(
            service=service,
            status=new_status,
            timestamp=timezone.now()
        )

        # hanya kirim WA kalau berubah
        if old_status != new_status:

            service.last_status = new_status
            service.last_checked = timezone.now()
            service.save()

            if new_status == "DOWN":
                message = f"""🚨 SERVICE DOWN
Nama: {service.name}
URL: {service.url}
Time: {datetime.now()}
"""
            else:
                message = f"""✅ SERVICE UP
Nama: {service.name}
URL: {service.url}
Time: {datetime.now()}
"""

            contacts = ServiceContact.objects.filter(service=service)

            for sc in contacts:
                if sc.contact.is_active:
                    send_whatsapp(message, sc.contact.phone_number)


# =========================
# POWER MONITORING
# =========================
def run_power_monitoring():
    devices = Device.objects.all()

    for device in devices:

        last_log = PowerLog.objects.filter(device=device).last()
        if not last_log:
            continue

        alert = False
        message = ""

        if last_log.voltage < device.threshold_voltage:
            alert = True
            message += "⚡ Voltage Drop\n"

        if last_log.current > device.threshold_current:
            alert = True
            message += "🔥 Arus Tinggi\n"

        if alert:
            message += f"""
Device: {device.name}
Voltage: {last_log.voltage}V
Current: {last_log.current}A
Time: {datetime.now()}
"""

            contacts = DeviceContact.objects.filter(device=device)

            for dc in contacts:
                if dc.contact.is_active:
                    send_whatsapp(message, dc.contact.phone_number)


# =========================
# RUN ALL
# =========================
def run_all_monitoring():
    run_service_monitoring()
    run_power_monitoring()