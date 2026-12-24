"""The binary64 model of `unified::scale_bridge`: Scales 3 to 7 and the couplings' wrappers.

1.0.1's formulas in 1.0.1's operation order, with its guards in its order and its messages. Where the truth gate found one
wanting, the port's formula is here, marked with its row of ADR 007, and 1.0.1's is in v101.py.
"""
import math
from typing import NamedTuple

import rustsrc as R

from . import quantum as QU
from . import unified as UN
from .consts import ALPHA_MZ, ALPHA_S_MZ, M_Z_GEV
from .num import abs_, clamp, computation, ensure_finite, fmod, log10, max_, require_all_finite, require_finite

_table = {name: value for _, name, _, _, value, _ in R.consts("unified/scale_bridge.rs")}
SIGN_ELEMENT, SIGN_MODALITY = _table["SIGN_ELEMENT"], _table["SIGN_MODALITY"]
PLANET_WEIGHTS, ASPECT_ORB = _table["PLANET_WEIGHTS"], _table["ASPECT_ORB"]


class BridgeOutput(NamedTuple):
    intensity: float
    phase: float
    unity_param: float
    convergence_rate: float


def bridge_scale_6(p, z):
    return UN.manifestation_intensity(p, z)


bridge_scale_7 = bridge_scale_6


def bridge_at_redshift(p, z):
    """The unity parameter is the entropy ratio itself (row A2)."""
    return BridgeOutput(bridge_scale_6(p, z), bridge_scale_7(p, z), UN.entropy_ratio(p, z), UN.manifestation_intensity_slope(p, z))


def scale_coupling_qed(mu_gev):
    """From α̂(M_Z), the value at the scale it starts from (row A12)."""
    require_finite(mu_gev, "scale_coupling_qed")
    if mu_gev <= 0.0:
        raise computation("scale_coupling_qed: scale must be positive")
    return QU.running_coupling_qed_analytic(ALPHA_MZ, M_Z_GEV, mu_gev)


def scale_coupling_qcd(mu_gev, n_f):
    require_finite(mu_gev, "scale_coupling_qcd")
    if mu_gev <= 0.0:
        raise computation("scale_coupling_qcd: scale must be positive")
    return QU.running_coupling_qcd_analytic(ALPHA_S_MZ, M_Z_GEV, mu_gev, n_f)


# ── Scale 3 ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def sign_index(longitude_deg):
    """The 30-degree sign a longitude lies in, from the exact remainder: 1.0.1 rounds it into [0, 360) first (row A6)."""
    r = fmod(longitude_deg, 360.0)
    k = math.floor(r / 30.0)                             # never too small: an r on or past 30(k + 1) has a quotient there too
    if r < 30.0 * float(k):
        k -= 1
    return k + 12 if k < 0 else k


def _share(counts, context):
    total = 0.0
    for c in counts:
        total += c
    if total <= 0.0:
        raise computation(f"{context}: zero total weight")
    return tuple(c / total for c in counts)


def _balance(longitudes, table, size, context):
    require_all_finite(longitudes, context)
    counts = [0.0] * size
    for i, lon in enumerate(longitudes):
        counts[table[sign_index(lon)]] += PLANET_WEIGHTS[i]
    return _share(counts, context)


def element_balance(longitudes_deg):
    return _balance(longitudes_deg, SIGN_ELEMENT, 4, "element_balance")


def modality_balance(longitudes_deg):
    return _balance(longitudes_deg, SIGN_MODALITY, 3, "modality_balance")


def angular_separation(angle_deg):
    """The fold to [0, 180] of the exact remainder: exact, as 1.0.1's through rem_euclid is not (row A6)."""
    a = abs_(fmod(angle_deg, 360.0))
    return 360.0 - a if a > 180.0 else a


def aspect_tension_harmony(aspects):
    if not aspects:
        return 0.0, 0.0
    hard = soft = total = 0.0
    for angle, strength in aspects:
        require_finite(angle, "aspect_tension_harmony")
        require_finite(strength, "aspect_tension_harmony")
        s = clamp(strength, 0.0, 1.0)
        total += s
        a = angular_separation(angle)
        if abs_(a - 90.0) < ASPECT_ORB or abs_(a - 180.0) < ASPECT_ORB:
            hard += s
        if abs_(a - 60.0) < ASPECT_ORB or abs_(a - 120.0) < ASPECT_ORB:
            soft += s
    if total <= 0.0:
        return 0.0, 0.0
    return (clamp(ensure_finite(hard / total, "aspect_tension"), 0.0, 1.0),
            clamp(ensure_finite(soft / total, "aspect_harmony"), 0.0, 1.0))


def turn_order(a, b):
    """The sign of a's longitude minus b's, both in [0, 360), for two remainders in (−360, 360): decided exactly (row A6)."""
    if (a < 0.0) == (b < 0.0):
        return (a > b) - (a < b)
    if b < 0.0:
        return -turn_order(b, a)
    s = 360.0 - b                                        # a + 360 beside b is 360 − b, exactly s + e, beside −a
    e = (360.0 - s) - b
    return 1 if -a < s else -1 if -a > s else (e > 0.0) - (e < 0.0)


def house_of(lon, cusps):
    """The first house whose cusps hold the longitude; a house without width is empty, and a planet in none is in the first."""
    p = fmod(lon, 360.0)
    for h in range(12):
        start, end = fmod(cusps[h], 360.0), fmod(cusps[(h + 1) % 12], 360.0)
        width, after, before = turn_order(end, start), turn_order(p, start) >= 0, turn_order(p, end) < 0
        if width > 0 and after and before or width < 0 and (after or before):
            return h
    return 0


def house_emphasis(planet_longitudes, house_cusps):
    require_all_finite(planet_longitudes, "house_emphasis")
    require_all_finite(house_cusps, "house_emphasis")
    emphasis = [0.0] * 12
    for i, lon in enumerate(planet_longitudes):
        emphasis[house_of(lon, house_cusps)] += PLANET_WEIGHTS[i]
    return _share(emphasis, "house_emphasis")


def retrograde_fraction(daily_motions):
    if not daily_motions:
        return 0.0
    for m in daily_motions:
        require_finite(m, "retrograde_fraction")
    return ensure_finite(float(sum(m < 0.0 for m in daily_motions)) / float(len(daily_motions)), "retrograde_fraction")


def last_largest(values):
    """Rust's max_by: of equal values, the last."""
    best = 0
    for k, v in enumerate(values):
        if v >= values[best]:
            best = k
    return best


class PlanetaryField(NamedTuple):
    element_balance: tuple
    modality_balance: tuple
    aspect_tension: float
    aspect_harmony: float
    house_emphasis: tuple
    retrograde_fraction: float
    dominant_element: int
    dominant_modality: int


def bridge_scale_3(planet_longitudes, house_cusps, aspects, daily_motions):
    elem, modal = element_balance(planet_longitudes), modality_balance(planet_longitudes)
    tension, harmony = aspect_tension_harmony(aspects)
    houses, retro = house_emphasis(planet_longitudes, house_cusps), retrograde_fraction(daily_motions)
    return PlanetaryField(elem, modal, tension, harmony, houses, retro, last_largest(elem), last_largest(modal))


# ── Scale 4 ─────────────────────────────────────────────────────────────────────────────────────────────────────────

class StellarField(NamedTuple):
    lifecycle_fraction: float
    luminosity_intensity: float
    thermal_temperament: float
    compositional_complexity: float
    evolutionary_urgency: float
    spectral_archetype: int


def spectral_archetype_from_temperature(t):
    for k, bound in enumerate((30000.0, 10000.0, 7500.0, 6000.0, 5200.0, 3700.0)):
        if t >= bound:
            return k
    return 6


def bridge_scale_4(temperature_k, luminosity_solar, age_years, main_sequence_lifetime_years, metallicity_feh):
    context = "bridge_scale_4"
    require_all_finite((temperature_k, luminosity_solar, age_years, main_sequence_lifetime_years, metallicity_feh), context)
    if temperature_k <= 0.0 or luminosity_solar <= 0.0 or main_sequence_lifetime_years <= 0.0:
        raise computation(f"{context}: temperature, luminosity, and lifetime must be positive")
    tau = clamp(age_years / main_sequence_lifetime_years, 0.0, 1.0)
    luminosity = clamp((log10(max_(luminosity_solar, 0.01)) + 2.0) / 8.0, 0.0, 1.0)
    thermal = clamp((log10(temperature_k) - log10(2400.0)) / (log10(50000.0) - log10(2400.0)), 0.0, 1.0)
    complexity = clamp((metallicity_feh + 2.0) / 2.5, 0.0, 1.0)
    urgency = clamp(tau * tau * tau, 0.0, 1.0)
    return StellarField(tau, luminosity, thermal, complexity, urgency, spectral_archetype_from_temperature(temperature_k))


# ── Scale 5 ─────────────────────────────────────────────────────────────────────────────────────────────────────────

class GalacticField(NamedTuple):
    concentration: float
    density_pressure: float
    structure_growth: float
    cosmic_activity: float
    chemical_complexity: float
    filamentarity: float
    web_environment: int


def filamentarity(l1, l2, l3):
    """Halved first where the range itself passes the largest double: 1.0.1 returns a NaN with success (row A7)."""
    if l1 - l3 == math.inf:
        l1, l2, l3 = 0.5 * l1, 0.5 * l2, 0.5 * l3
    eigen_range = l1 - l3
    if eigen_range > 1e-12 * max_(abs_(l1), abs_(l3)):
        return clamp((l2 - l3) / eigen_range, 0.0, 1.0)
    return 0.5


def bridge_scale_5(halo_concentration, density_contrast, growth_factor, sfr_density, metallicity_12log_oh, tidal_eigenvalues,
                   tidal_threshold):
    require_all_finite((halo_concentration, density_contrast, growth_factor, sfr_density, metallicity_12log_oh, *tidal_eigenvalues,
                        tidal_threshold), "bridge_scale_5")
    concentration = clamp((halo_concentration - 3.0) / 17.0, 0.0, 1.0)
    density_ratio = max_(1.0 + density_contrast, 0.0)
    density_pressure = clamp(density_ratio / (1.0 + density_ratio), 0.0, 1.0)
    growth = clamp(growth_factor, 0.0, 1.0)
    activity = clamp(sfr_density / 0.1, 0.0, 1.0)
    chemistry = clamp((metallicity_12log_oh - 7.5) / 1.8, 0.0, 1.0)
    l1, l2, l3 = sorted(tidal_eigenvalues, key=lambda x: (x, math.copysign(1.0, x)), reverse=True)              # total_cmp
    return GalacticField(concentration, density_pressure, growth, activity, chemistry, filamentarity(l1, l2, l3),
                         sum(x > tidal_threshold for x in (l1, l2, l3)))
