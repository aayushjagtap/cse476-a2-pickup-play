package com.aayushjagtap.pickupplay.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * A5 automated test 1: the location plausibility filter behind "Nearest first" (A3).
 * Verifies that ordinary movement is accepted, that a sudden impossible jump (MSU to Detroit
 * in seconds) is rejected so it can't reorder the list, and that the new position is accepted
 * once it has held steady for 10 seconds.
 */
class JumpFilterTest {

    private val beaumont = 42.7284 to -84.4822
    private val imEast = 42.7235 to -84.4651
    private val detroit = 42.3314 to -83.0458

    private fun fix(p: Pair<Double, Double>, seconds: Long) =
        GeoFix(p.first, p.second, accuracyMeters = 5f, timeMillis = seconds * 1000)

    @Test
    fun firstFixIsAlwaysAccepted() {
        val decision = JumpFilter().offer(fix(beaumont, 0))
        assertEquals(JumpFilter.Decision.Accepted(null), decision)
    }

    @Test
    fun walkingAcrossCampusIsAccepted() {
        val filter = JumpFilter()
        filter.offer(fix(beaumont, 0))
        // 1.5 km in 2 s is fast, but under the 10 km jump limit, so it's a normal update.
        assertEquals(JumpFilter.Decision.Accepted(null), filter.offer(fix(imEast, 2)))
    }

    @Test
    fun suddenLongJumpIsRejectedUntilItHoldsSteadyForTenSeconds() {
        val filter = JumpFilter()
        filter.offer(fix(beaumont, 0))

        // Detroit is ~126 km away; arriving 1 s later is far faster than any vehicle.
        val first = filter.offer(fix(detroit, 1))
        assertTrue("jump should be rejected", first is JumpFilter.Decision.Rejected)
        val jumpMeters = (first as JumpFilter.Decision.Rejected).jumpMeters
        assertEquals(125_706.0, jumpMeters, 500.0)

        // Still rejected while it has held steady for less than 10 s.
        for (t in 2L..10L) {
            assertTrue("t=$t s should still be rejected",
                filter.offer(fix(detroit, t)) is JumpFilter.Decision.Rejected)
        }

        // 10 s after it first appeared, the new position is confirmed and accepted.
        val confirmed = filter.offer(fix(detroit, 11))
        assertTrue("jump should be confirmed", confirmed is JumpFilter.Decision.Accepted)
        assertEquals(125_706.0, (confirmed as JumpFilter.Decision.Accepted).confirmedJumpMeters!!, 500.0)

        // After confirmation, small moves around the new position are normal updates again.
        assertEquals(JumpFilter.Decision.Accepted(null),
            filter.offer(fix(42.3320 to -83.0460, 12)))
    }

    @Test
    fun jumpThatDoesNotHoldSteadyIsNeverAccepted() {
        val filter = JumpFilter()
        filter.offer(fix(beaumont, 0))
        // A glitch that bounces between two far-away places never stays within 500 m for 10 s.
        for (t in 1L..20L) {
            val p = if (t % 2 == 0L) detroit else (41.8781 to -87.6298) // Chicago
            assertTrue("t=$t s glitch should be rejected",
                filter.offer(fix(p, t)) is JumpFilter.Decision.Rejected)
        }
        // The real position is still accepted as a normal update.
        assertEquals(JumpFilter.Decision.Accepted(null), filter.offer(fix(beaumont, 21)))
    }
}
