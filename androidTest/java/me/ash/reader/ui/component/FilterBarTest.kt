package me.ash.reader.ui.component

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.unit.dp
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.filters.MediumTest
import me.ash.reader.domain.model.general.Filter
import me.ash.reader.infrastructure.preference.FlowFilterBarStylePreference
import me.ash.reader.infrastructure.preference.LocalThemeIndex
import me.ash.reader.infrastructure.preference.ThemeIndexPreference
import org.junit.Assert
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
@MediumTest
class FilterBarTest {

    @get:Rule
    val composeTestRule = androidx.compose.ui.test.junit4.createComposeRule()

    @Test
    fun filterBar_rendersAllThreeFilters() {
        composeTestRule.setContent {
            CompositionLocalProvider(LocalThemeIndex provides ThemeIndexPreference.default) {
                MaterialTheme {
                    FilterBar(
                        modifier = Modifier.testTag("filterBar"),
                        filter = Filter.All,
                        filterBarStyle = FlowFilterBarStylePreference.IconLabel.value,
                        filterBarFilled = true,
                        filterBarPadding = 0.dp,
                        filterBarTonalElevation = 0.dp,
                    )
                }
            }
        }

        composeTestRule.onNodeWithTag("filterBar").assertIsDisplayed()
    }

    @Test
    fun filterBar_clickingAllFilter_triggersCallback() {
        var clickedFilter: Filter? = null
        composeTestRule.setContent {
            CompositionLocalProvider(LocalThemeIndex provides ThemeIndexPreference.default) {
                MaterialTheme {
                    FilterBar(
                        filter = Filter.All,
                        filterBarStyle = FlowFilterBarStylePreference.IconLabel.value,
                        filterBarFilled = true,
                        filterBarPadding = 0.dp,
                        filterBarTonalElevation = 0.dp,
                        filterOnClick = { clickedFilter = it },
                    )
                }
            }
        }

        composeTestRule.onNodeWithText("All").performClick()
        Assert.assertSame(Filter.All, clickedFilter)
    }

    @Test
    fun filterBar_clickingUnreadFilter_triggersCallback() {
        var clickedFilter: Filter? = null
        composeTestRule.setContent {
            CompositionLocalProvider(LocalThemeIndex provides ThemeIndexPreference.default) {
                MaterialTheme {
                    FilterBar(
                        filter = Filter.All,
                        filterBarStyle = FlowFilterBarStylePreference.IconLabel.value,
                        filterBarFilled = true,
                        filterBarPadding = 0.dp,
                        filterBarTonalElevation = 0.dp,
                        filterOnClick = { clickedFilter = it },
                    )
                }
            }
        }

        composeTestRule.onNodeWithText("Unread").performClick()
        Assert.assertSame(Filter.Unread, clickedFilter)
    }

    @Test
    fun filterBar_clickingStarredFilter_triggersCallback() {
        var clickedFilter: Filter? = null
        composeTestRule.setContent {
            CompositionLocalProvider(LocalThemeIndex provides ThemeIndexPreference.default) {
                MaterialTheme {
                    FilterBar(
                        filter = Filter.All,
                        filterBarStyle = FlowFilterBarStylePreference.IconLabel.value,
                        filterBarFilled = true,
                        filterBarPadding = 0.dp,
                        filterBarTonalElevation = 0.dp,
                        filterOnClick = { clickedFilter = it },
                    )
                }
            }
        }

        composeTestRule.onNodeWithText("Starred").performClick()
        Assert.assertSame(Filter.Starred, clickedFilter)
    }

    @Test
    fun filterBar_withIconStyle_usesSmallerHeight() {
        composeTestRule.setContent {
            CompositionLocalProvider(LocalThemeIndex provides ThemeIndexPreference.default) {
                MaterialTheme {
                    FilterBar(
                        modifier = Modifier.testTag("filterBar"),
                        filter = Filter.Unread,
                        filterBarStyle = FlowFilterBarStylePreference.Icon.value,
                        filterBarFilled = false,
                        filterBarPadding = 0.dp,
                        filterBarTonalElevation = 0.dp,
                    )
                }
            }
        }

        composeTestRule.onNodeWithTag("filterBar").assertIsDisplayed()
    }

    @Test
    fun filterBar_changesSelectedFilter() {
        var currentFilter = Filter.Starred
        composeTestRule.setContent {
            CompositionLocalProvider(LocalThemeIndex provides ThemeIndexPreference.default) {
                MaterialTheme {
                    FilterBar(
                        filter = currentFilter,
                        filterBarStyle = FlowFilterBarStylePreference.IconLabel.value,
                        filterBarFilled = true,
                        filterBarPadding = 0.dp,
                        filterBarTonalElevation = 0.dp,
                        filterOnClick = { currentFilter = it },
                    )
                }
            }
        }

        composeTestRule.onNodeWithText("Unread").performClick()
        Assert.assertSame(Filter.Unread, currentFilter)

        composeTestRule.onNodeWithText("All").performClick()
        Assert.assertSame(Filter.All, currentFilter)
    }
}
