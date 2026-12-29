set -e
cd "$(dirname "$0")"
: "${KS_PASS:?Set KS_PASS to your signing key password}"
J=/usr/lib/android-sdk/platforms/android-23/android.jar
mkdir -p assets
python3 build_page.py
rm -rf out && mkdir -p out/classes
mkdir -p out/gen
aapt package -f -m -J out/gen -M AndroidManifest.xml -S res -I $J
javac -nowarn -source 8 -target 8 -classpath $J -d out/classes java/app/worddiary/*.java out/gen/app/worddiary/R.java
dalvik-exchange --dex --min-sdk-version=29 --output=out/classes.dex out/classes
aapt package -f -M AndroidManifest.xml -S res -A assets -I $J -F out/u.apk
(cd out && aapt add u.apk classes.dex >/dev/null)
zipalign -f 4 out/u.apk out/a.apk
[ -f key.jks ] || keytool -genkeypair -keystore key.jks -storepass "$KS_PASS" -keypass "$KS_PASS" -alias k -keyalg RSA -keysize 2048 -validity 10000 -dname CN=WordDiary
apksigner sign --ks key.jks --ks-pass env:KS_PASS --out WordDiary.apk out/a.apk
apksigner verify WordDiary.apk && ls -l WordDiary.apk && aapt dump badging WordDiary.apk | head -5
