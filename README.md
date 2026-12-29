# Shobdojhuli (শব্দঝুলি)

Collect words. Make them yours.

A small app for remembering new English and Bangla words noted while reading.

## Features
- Add words by typing, camera or gallery photo
- Look up missing meanings with Gemini
- Day-wise word list, split into English and Bangla
- A short article for each day that uses all the words
- Reference articles where each word appears

## Layout
- `web/word-diary.html`: the web app (made to run as a Claude artifact)
- `android/`: the Android app, a WebView generated from the web source

## Build the Android app
Needs Ubuntu packages `aapt apksigner zipalign dalvik-exchange android-sdk-platform-23`, a JDK and Python 3. No Gradle.

    cd android
    KS_PASS=your-password bash build.sh

Put your `key.jks` in `android/` to update an installed copy. Without it, the script makes a new key.
Never commit the key.

## Tests
From a built `android/` folder (needs Playwright): `python3 tests/test_layout.py` and `python3 tests/test_meaning.py`.
They print their results for you to check.

## API key
Add your own Gemini API key in the app's Settings. No key is stored in this repository.
