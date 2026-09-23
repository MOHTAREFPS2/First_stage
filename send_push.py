import os
import sys
import json
import urllib.parse
import requests

def send_notification(filepath):
    filepath = filepath.strip()
    # تجاهل الملفات الفارغة أو غير المرتبطة بالأسئلة
    if not filepath or not filepath.endswith('.json') or filepath == 'manifest.json':
        return

    # معالجة المسار واستخراج اسم المادة واسم المحاضرة
    parts = filepath.replace('\\', '/').split('/')
    if len(parts) < 2:
        return

    subject = parts[-2]
    filename = parts[-1].replace('.json', '')

    base_url = "https://second-stage-mcqs.pages.dev"
    quiz_url = f"{base_url}/?subject={urllib.parse.quote(subject)}&quiz={urllib.parse.quote(filename)}"

    app_id = os.environ.get("ONESIGNAL_APP_ID")
    rest_key = os.environ.get("ONESIGNAL_REST_KEY")

    if not app_id or not rest_key:
        print("خطأ: لم يتم العثور على مفاتيح OneSignal في Secrets.")
        return

    header = {
        "Content-Type": "application/json; charset=utf-8",
        "Authorization": f"Basic {rest_key}"
    }

    message_body = f"{subject} - {filename}\n\n{quiz_url}"

    payload = {
        "app_id": app_id,
        "included_segments": ["Total Subscriptions"],
        "headings": {"en": "تمت إضافة أسئلة جديدة! 📝", "ar": "تمت إضافة أسئلة جديدة! 📝"},
        "contents": {"en": message_body, "ar": message_body},
        "url": quiz_url
    }

    response = requests.post(
        "https://onesignal.com/api/v1/notifications",
        headers=header,
        data=json.dumps(payload)
    )

    print(f"نتيجة إرسال الإشعار لملف {filepath}: {response.status_code}")
    print(response.text)

if __name__ == "__main__":
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            files = f.read().splitlines()
    else:
        files = sys.argv[1:]

    for file in files:
        send_notification(file)
