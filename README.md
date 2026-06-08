# Read You — Test Suite

This repository contains the **test suite** for [Read You](https://github.com/ReadYouApp/ReadYou), an Android RSS reader presented in Material You style.

[![GitHub](https://img.shields.io/github/license/ReadYouApp/ReadYou?color=c3e7ff&style=flat-square)](https://github.com/ReadYouApp/ReadYou/blob/main/LICENSE)

## Overview

Dedicated test project covering unit tests and Android instrumentation tests for the Read You app. The tests are split into two modules:

### Unit Tests (`test/`)

| Test class | Coverage |
|---|---|
| `AccountTypeTest` | Account type ID mapping (Local=1, Fever=2, GoogleReader=3, FreshRSS=4, Feedly=5, Inoreader=6), type converters, and invalid-ID validation |
| `FilterTest` | Filter enum predicates (`isStarred()`, `isUnread()`, `isAll()`), values ordering, index mapping, and identity |
| `MarkAsReadConditionsTest` | `toDate()` behavior: returns null for `All`, returns a past `Date` for all other conditions |
| `VersionTest` | Version string parsing (full, partial, null, empty, invalid), comparisons, `whetherNeedUpdate()` logic, and the `toVersion()` extension |
| `GoogleReaderIdTest` | Google Reader API `shortId` parsing and `dollarLast()` extension |
| `OPMLDataSourceTest` | OPML import parsing: empty titles, top-level flat feeds, multiple groups and feeds |
| `RssHelperTest` | Thumbnail extraction from HTML/enclosure tags: enclosure fallback, img fallback, null/empty handling, media namespace |

### Android Instrumentation Tests (`androidTest/`)

| Test class | Coverage |
|---|---|
| `MainActivityTest` | `getLaunchAction()` intent parsing (Subscribe, OpenArticle, OpenArticleList), consumption semantics, and `ActivityScenario` launch smoke tests |
| `FilterBarTest` | `FilterBar` Compose component: rendering, click callbacks for each filter, icon-only style, and selected filter state changes |
| `MarkAsReadBarTest` | `MarkAsReadBar` Compose component: click callback returns the correct `MarkAsReadConditions` |
| `SearchBarTest` | `SearchBar` Compose component: placeholder display, input value, text input callback, and close button |

### E2E Tests (`uiautomator2/`)

Python + uiautomator2 end-to-end tests that run against a real device or emulator.

| Test class | Coverage |
|---|---|
| `TestStartupPage` | Welcome screen → Agree → enter main screen |
| `TestFeedsPage` | Main screen elements, filter bar switching (All / Unread / Starred) |
| `TestSettingsNavigation` | Navigate to settings, verify options, navigate back |
| `TestUserFlow` | Full user flow: agree → switch filters → open settings → return |

### Monkey Stress Test (`uiautomator2/monkey_test.py`)

Injects 5000 random UI events via `adb shell monkey` and automatically detects ANR and crash signals.

```shell
python uiautomator2/monkey_test.py
python uiautomator2/monkey_test.py --events 10000
```

### APK Static Analysis (`test/androguard_analysis_readyou.py`)

Androguard-based permission and component analysis for the ReadYou APK.

```shell
pip install androguard
python test/androguard_analysis_readyou.py
python test/androguard_analysis_readyou.py --apk /path/to/app.apks
```

## Running Tests

```shell
# Unit tests
./gradlew test

# Android instrumentation tests
./gradlew connectedAndroidTest

# All tests
./gradlew test connectedAndroidTest

# E2E tests (device required)
pip install -r uiautomator2/requirements.txt
pytest uiautomator2/test_readyou.py

# Monkey stress test (device required)
python uiautomator2/monkey_test.py
```

## License

GNU GPL v3.0 — same as the original [Read You](https://github.com/ReadYouApp/ReadYou) project.
