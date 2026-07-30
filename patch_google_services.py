import json
import sys
import os

"""
Foydalanish: python3 patch_google_services.py <google-services.json yo'li> <yangi_app_id>

google-services.json ichidagi har bir client'ning
client_info.android_client_info.package_name maydonini yangi applicationId
bilan almashtiradi. Bu applicationId rebrend qilingandan keyin
"No matching client found for package name ..." xatosini oldini oladi.

Agar faylda mos client topilmasa yoki fayl umuman bo'lmasa, xotirjam chiqib
ketadi (bu qadam ixtiyoriy - push xabarnomalari uchun kerak, build uchun
majburiy emas).
"""

gs_path = sys.argv[1]
new_app_id = sys.argv[2]

if not os.path.isfile(gs_path):
    print(f"OGOHLANTIRISH: {gs_path} topilmadi - google-services.json patch qilinmadi.")
    sys.exit(0)

with open(gs_path, "r", encoding="utf-8") as f:
    data = json.load(f)

changed = 0
for client in data.get("client", []):
    android_info = client.get("client_info", {}).get("android_client_info", {})
    if "package_name" in android_info:
        android_info["package_name"] = new_app_id
        changed += 1

if changed:
    with open(gs_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"google-services.json - {changed} ta client'ning package_name'i '{new_app_id}' ga almashtirildi")
else:
    print("OGOHLANTIRISH: google-services.json ichida client_info.android_client_info.package_name topilmadi.")
