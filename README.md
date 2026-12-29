# Shobdojhuli (শব্দঝুলি)

Collect words. Make them yours.

A small app for remembering new English and Bangla words noted while reading.

## Features
- Add words by typing, camera or gallery photo
- Look up missing meanings with Gemini
- Day-wise word list, split into English and Bangla, with history
- Today's word, an "I used it" tick and your own practice sentences
- A short article for each day that uses all the words
- Reference articles where each word appears
- A daily notification with one word, its meaning, a new article and a web search button (Android)

## Layout
- `web/word-diary.html`: the web app (made to run as a Claude artifact)
- `android/`: the Android app, a WebView around `android/page.html`, with a day and night theme

## Build the Android app
Needs Ubuntu packages `aapt apksigner zipalign dalvik-exchange android-sdk-platform-23`, a JDK and Python 3. No Gradle.

    cd android
    KS_PASS=your-password bash build.sh

Put your `key.jks` in `android/` to update an installed copy. Without it, the script makes a new key.
Never commit the key.

## Tests
From a built `android/` folder (needs Playwright): `python3 tests/test_app.py`.

Word and article picking (needs `libandroid-json-org-java`), from `android/`:

    javac -encoding utf8 -d /tmp/pt -cp /usr/share/java/json-android.jar java/app/worddiary/Picker.java tests/PickerTest.java
    java -cp /tmp/pt:/usr/share/java/json-android.jar app.worddiary.PickerTest

## API key
Add your own Gemini API key in the app's Settings. No key is stored in this repository.
