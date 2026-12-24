#!/usr/bin/env python3
"""Накладывает изменения Safenix на чистый исходный код Firefox."""
import pathlib, re, sys

app = pathlib.Path(sys.argv[1]) / "mobile/android/fenix/app"
gradle = next((p for p in (app / "build.gradle", app / "build.gradle.kts") if p.exists()), None)
if gradle is None:
    sys.exit("Не найден build.gradle приложения Fenix")

if "com.funrity.safenix" not in gradle.read_text():
    with gradle.open("a") as f:
        f.write('''
androidComponents {
    onVariants(selector().all()) { variant ->
        variant.applicationId.set("com.funrity.safenix")
    }
}
''')

# Схема ссылок задаётся и в манифесте, и в BuildConfig: меняем исходное значение
text, n = re.subn(r'(def deepLinkSchemeValue = )"[^"]*"', r'\1"safenix"', gradle.read_text())
if not n:
    sys.exit("Не найден deepLinkSchemeValue")
gradle.write_text(text)

# sharedUserId связывает пакет с подписью Mozilla
for m in app.glob("src/**/AndroidManifest.xml"):
    text = m.read_text()
    m.write_text(re.sub(r'\s+android:sharedUser(Id|Label)="[^"]*"', "", text))

renamed = 0
for x in app.glob("src/*/res/values*/*.xml"):
    text = x.read_text()
    new, n = re.subn(r'(<string name="app_name"[^>]*>)[^<]*(</string>)', r"\g<1>Safenix\g<2>", text)
    if n:
        x.write_text(new)
        renamed += n
if not renamed:
    sys.exit("Строка app_name не найдена: проверьте ресурсы Fenix")
print(f"Safenix: пакет настроен, app_name заменён ({renamed})")
