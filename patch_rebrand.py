import re
import sys
import os

"""
Foydalanish: python3 patch_rebrand.py <telegram-src papkasi> <yangi_app_id> <yangi_ilova_nomi>

Bu skript ilovani rasmiy Telegram'dan ANIQ ajratish uchun:
1. applicationId'ni almashtiradi (masalan org.telegram.messenger -> uz.a11ygram.messenger)
2. Ilova nomini (strings.xml ichidagi AppName) almashtiradi

Telegram'ning ochiq kod litsenziyasi shartlaridan biri shu: rasmiy nom/paket
identifikatorini forklarda ishlatmaslik kerak. Shuning uchun bu qadam
IXTIYORIY emas - build shu skriptsiz davom etmaydi.
"""

src_root = sys.argv[1]
new_app_id = sys.argv[2]
new_app_name = sys.argv[3]

changed_any = False

# ------------------------------------------------------------------
# 1) applicationId - TMessagesProj/build.gradle VA TMessagesProj_App/build.gradle
#    ichida bo'lishi mumkin. Haqiqiy APK'ni TMessagesProj_App yig'adi, shuning
#    uchun ikkalasini ham tekshiramiz - qaysi biri mos kelsa, o'sha o'zgaradi.
# ------------------------------------------------------------------
gradle_candidates = [
    os.path.join(src_root, "TMessagesProj_App", "build.gradle"),
    os.path.join(src_root, "TMessagesProj", "build.gradle"),
]

pattern = re.compile(r'applicationId\s+"org\.telegram\.messenger"')
gradle_changed = False

for gradle_path in gradle_candidates:
    if not os.path.isfile(gradle_path):
        continue
    with open(gradle_path, "r", encoding="utf-8") as f:
        gradle_content = f.read()

    if pattern.search(gradle_content):
        gradle_content = pattern.sub(f'applicationId "{new_app_id}"', gradle_content)
        with open(gradle_path, "w", encoding="utf-8") as f:
            f.write(gradle_content)
        changed_any = True
        gradle_changed = True
        print(f"{gradle_path} - applicationId '{new_app_id}' ga almashtirildi")

if not gradle_changed:
    checked = ", ".join(gradle_candidates)
    print(f"OGOHLANTIRISH: quyidagi fayllarning hech birida 'applicationId \"org.telegram.messenger\"' "
          f"topilmadi: {checked}. Iltimos applicationId'ni qo'lda tekshiring - aks holda ilova "
          f"rasmiy Telegram paket nomi bilan chiqadi.")

# ------------------------------------------------------------------
# 2) Ilova nomi - strings.xml ichidagi AppName (yoki app_name)
# ------------------------------------------------------------------
strings_path = os.path.join(src_root, "TMessagesProj", "src", "main", "res", "values", "strings.xml")
if os.path.isfile(strings_path):
    with open(strings_path, "r", encoding="utf-8") as f:
        strings_content = f.read()

    name_pattern = re.compile(r'(<string name="AppName">)([^<]*)(</string>)')
    if name_pattern.search(strings_content):
        strings_content = name_pattern.sub(rf'\g<1>{new_app_name}\g<3>', strings_content)
        with open(strings_path, "w", encoding="utf-8") as f:
            f.write(strings_content)
        changed_any = True
        print(f"strings.xml - ilova nomi '{new_app_name}' ga almashtirildi")
    else:
        print("OGOHLANTIRISH: strings.xml ichida 'AppName' resursi topilmadi. Ilova nomini qo'lda "
              "tekshiring (res/values/strings.xml) - aks holda ilova 'Telegram' nomi bilan chiqadi.")
else:
    print(f"OGOHLANTIRISH: {strings_path} topilmadi - ilova nomi o'zgartirilmadi.")

if not changed_any:
    print("XATO: Hech qanday rebrend o'zgarishi qo'llanilmadi. Build to'xtatilishi tavsiya etiladi "
          "toki applicationId va ilova nomi qo'lda tasdiqlanmaguncha.")
    sys.exit(1)
