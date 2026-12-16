"""Kotlin declarations and member ranges. Run: python3 tests/test_kotlin.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'skills', 'app-map', 'scripts'))
from languages import language_for  # noqa: E402

SOURCE = b'''package example.routes

data class Region(val name: String, val stops: Int)

/** Builds routes within a region. */
class TripPlanner(private val region: Region) {
    val title = region.name

    /** A stored route. */
    class Route(val id: Int)

    fun countStops(): Int {
        val bonus = 1
        return region.stops + bonus
    }
}

fun planStops(region: Region): Int = TripPlanner(region).countStops()
'''


def test_kotlin_declarations():
    path = 'sample/TripPlanner.kt'
    language = language_for(path)
    assert language is not None and language.name == 'kotlin', language

    declarations = language.declarations(path, SOURCE)
    assert [entry['name'] for entry in declarations] == ['Region', 'TripPlanner', 'planStops']
    assert all(entry['file'] == path for entry in declarations)
    region, planner, plan_stops = declarations
    assert region['kind'] == 'data class'
    assert region['members'] == {'name': [3, 3], 'stops': [3, 3]}

    assert planner['kind'] == 'class'
    assert (planner['from'], planner['to']) == (5, 16)
    # The nested class is a member, including its doc comment in the range.
    # Local variables and parameters of nested members do not leak into this map.
    assert planner['members'] == {
        'region': [6, 6],
        'title': [7, 7],
        'Route': [9, 10],
        'countStops': [12, 15],
    }

    assert plan_stops['kind'] == 'function'
    assert (plan_stops['from'], plan_stops['to']) == (18, 18)
    assert plan_stops['members'] == {}


if __name__ == '__main__':
    test_kotlin_declarations()
    print('kotlin: OK')
