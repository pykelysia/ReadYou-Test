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

## Running Tests

```shell
# Unit tests
./gradlew test

# Android instrumentation tests
./gradlew connectedAndroidTest

# All tests
./gradlew test connectedAndroidTest
```

## License

GNU GPL v3.0 — same as the original [Read You](https://github.com/ReadYouApp/ReadYou) project.
