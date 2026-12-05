package com.aayushjagtap.pickupplay.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/**
 * A5 automated test 2: the processing that turns a location fix into the "Nearest first" list
 * (A3). Verifies the haversine distance against independently computed values, the
 * meters-to-miles and walking-time conversion, the Walkable / Bikeable / Drive thresholds, and
 * that sessions are sorted nearest first with sessions of unknown location last.
 */
class DistanceRankingTest {

    private val beaumont = GeoFix(42.7284, -84.4822, accuracyMeters = 5f, timeMillis = 0)

    private fun session(id: Long, title: String, lat: Double?, lng: Double?) = PickupSession(
        id = id, sport = Sport.BASKETBALL, title = title, location = "Somewhere",
        day = Day.TODAY, time = TimeSlot.EVENING, skill = SkillLevel.CASUAL,
        maxPlayers = 10, playerCount = 2, hostName = "Host", notes = "",
        latitude = lat, longitude = lng,
    )

    @Test
    fun haversineMatchesIndependentlyComputedDistances() {
        // Reference values computed separately (spherical earth, R = 6,371 km).
        assertEquals(353.9, Geo.haversineMeters(42.7284, -84.4822, 42.7310, -84.4797), 1.0)
        assertEquals(1499.3, Geo.haversineMeters(42.7284, -84.4822, 42.7235, -84.4651), 1.0)
        assertEquals(111_194.9, Geo.haversineMeters(0.0, 0.0, 1.0, 0.0), 1.0) // 1 degree of latitude
        assertEquals(0.0, Geo.haversineMeters(42.7, -84.4, 42.7, -84.4), 1e-6)
    }

    @Test
    fun unitConversionAndTravelBandThresholds() {
        assertEquals(1.0, Geo.metersToMiles(1609.344), 1e-9)
        assertEquals(20, Geo.walkMinutes(1.0))   // 3 mph
        assertEquals(1, Geo.walkMinutes(0.01))   // never "0 min"

        assertEquals(TravelBand.WALKABLE, TravelBand.forMiles(0.22))
        assertEquals(TravelBand.WALKABLE, TravelBand.forMiles(1.0))   // boundary is inclusive
        assertEquals(TravelBand.BIKEABLE, TravelBand.forMiles(1.01))
        assertEquals(TravelBand.BIKEABLE, TravelBand.forMiles(3.0))
        assertEquals(TravelBand.DRIVE, TravelBand.forMiles(3.01))
        assertEquals(TravelBand.DRIVE, TravelBand.forMiles(78.1))     // MSU to Detroit
    }

    @Test
    fun sessionsAreSortedNearestFirstWithUnknownLocationsLast() {
        val sessions = listOf(
            session(1, "IM East", 42.7235, -84.4651),      // ~1499 m
            session(2, "Created in app", null, null),      // no coordinates
            session(3, "IM Circle", 42.7310, -84.4797),    // ~354 m
            session(4, "IM West", 42.7271, -84.4879),      // ~488 m
        )

        val ranked = Geo.rankByDistance(sessions, beaumont)

        assertEquals(listOf("IM Circle", "IM West", "IM East", "Created in app"),
            ranked.map { it.session.title })
        assertEquals(353.9, ranked[0].distanceMeters!!, 1.0)
        assertNull(ranked[3].distanceMeters)
    }

    @Test
    fun withoutALocationFixTheOriginalOrderIsKept() {
        val sessions = listOf(
            session(1, "A", 42.7235, -84.4651),
            session(2, "B", 42.7310, -84.4797),
        )
        val ranked = Geo.rankByDistance(sessions, null)
        assertEquals(listOf("A", "B"), ranked.map { it.session.title })
        assertNull(ranked[0].distanceMeters)
    }
}
