# Super Mega Awesome RAID Database

Standalone Android WebView app containing the champion archive as a local asset. The database itself runs offline; outbound HellHades/source links need internet access.

## Phone-only APK build using GitHub Actions

This project can be built without a PC or Mac by using GitHub's cloud build service from your phone browser.

1. Open the repository's **Actions** tab, select **Build Android APK**, and choose **Run workflow**.
2. When it finishes, open the run and download `Super-Mega-Awesome-RAID-Database-APK`.
3. Extract that ZIP on the phone, tap `app-debug.apk`, and approve the install prompt.

This is a debug build for installing and testing, not a Play Store release. See GAPS.md about updating an installed copy.

## Technical details
- App ID: `com.supermegaawesome.raiddatabase`
- Min Android API: 23
- Compile SDK: 35
- Java 17 / Gradle 8.9 / Android Gradle Plugin 8.7.3
- Champion archive bundled at `app/src/main/assets/index.html`
