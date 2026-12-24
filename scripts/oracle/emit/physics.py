"""The golden modules of the numeric functions, one a Cyrius file, and the dispatcher that replays them (tests/parity_fns.cyr).

A function is one line of `FNS`: its Rust name, the port's, its golden module (the Cyrius file it is in), what it takes and gives,
its class (README.md) and its model. `ins` has a letter an argument: f an f64, i an integer, and a capital a record, which RECORDS
gives (V, a four-vector's four cells) or an array (E, three eigenvalues). `outs` has a letter a value of the result, f or i, after how it is given: nothing for a returned
value, `>` for an out-pointer, and `!` for an out-pointer of a function that can fail, which returns a code; a refusal's row holds the
error's variant and its Display text.

The arguments are the truth gate's own samples (truth/cases.py), so the formula that a row holds the port to has been held to the
exact value on arguments like it; and `EDGES`, the branch points on both sides, with what no formula makes. (brahmanda 2.1.0's
emit/physics.py.)
"""
import itertools
import math
import random
from typing import Callable, NamedTuple

import golden as G
import mpfr_ref as M
from emit import diagrams
from emit import error
from emit import jsonread as JR
from emit import planets
from model import bridge as B
from model import cosmology as CO
from model import quantum as QU
from model import relativity as RE
from model import unified as UN
from model.consts import ALPHA_MZ, C
from model.num import MimamsaError
from truth import cases as T


class Fn(NamedTuple):
    rust: str
    port: str
    module: str
    ins: str
    outs: str
    cls: str
    model: Callable
    draw: str = ""                          # whose arguments the samples are, where the truth gate has no case of the name


def member(enum, fn):
    """The model's answer, a variant's name, as the port's integer: its place in 1.0.1's declaration."""
    return lambda *a: JR.J.ENUMS[enum].index(fn(*a))


def state(p, z):
    """FixedPointState::at_redshift's four values, the phase as the port's integer."""
    s = UN.fixed_point_at_redshift(p, z)
    return (*s[:2], JR.J.ENUMS["CosmicPhase"].index(s.phase), s.entropy_ratio)


def cells(*a):
    """An array argument."""
    return a


def same(a, b):
    """1.0.1's derived PartialEq of a record of f64s."""
    return int(all(x == y for x, y in zip(a, b)))


SR = "relativity::lorentz::"
GR = "relativity::metric::"
BH = "relativity::black_hole::"
GE = "relativity::geodesic::"
LE = "relativity::lensing::"
FR = "cosmology::friedmann::"
EX = "cosmology::expansion::"
QF = "quantum_field::FourMomentum::"
PR = "quantum_field::propagator::"
VA = "quantum_field::vacuum::"
CU = "quantum_field::coupling::"
FE = "quantum_field::feynman::"
HO = "unified::holographic::"
FP = "unified::fixed_point::"
SB = "unified::scale_bridge::"
FNS = [
    Fn(SR + "lorentz_factor", "mimamsa_lorentz_factor", "lorentz", "f", "!f", "B", RE.lorentz_factor),
    Fn(SR + "beta", "mimamsa_beta", "lorentz", "f", "!f", "B", RE.beta),
    Fn(SR + "time_dilation", "mimamsa_time_dilation", "lorentz", "ff", "!f", "B", RE.time_dilation),
    Fn(SR + "length_contraction", "mimamsa_length_contraction", "lorentz", "ff", "!f", "B", RE.length_contraction),
    Fn(SR + "kinetic_energy", "mimamsa_kinetic_energy", "lorentz", "ff", "!f", "B", RE.kinetic_energy),
    Fn(SR + "total_energy", "mimamsa_total_energy", "lorentz", "ff", "!f", "B", RE.total_energy),
    Fn(SR + "rest_energy", "mimamsa_rest_energy", "lorentz", "f", "!f", "B", RE.rest_energy),
    Fn(SR + "relativistic_momentum", "mimamsa_relativistic_momentum", "lorentz", "ff", "!f", "B", RE.relativistic_momentum),
    Fn(SR + "velocity_addition", "mimamsa_velocity_addition", "lorentz", "ff", "!f", "B", RE.velocity_addition),
    Fn(SR + "doppler_factor", "mimamsa_doppler_factor", "lorentz", "f", "!f", "B", RE.doppler_factor),
    Fn(SR + "FourVector::new", "mimamsa_four_vector_new", "lorentz", "ffff", "!ffff", "A", RE.four_vector_new, "lorentz.invariant_interval"),
    Fn(SR + "FourVector::new_unchecked", "mimamsa_four_vector_new_unchecked", "lorentz", "ffff", ">ffff", "A", RE.FourVector,
       "lorentz.invariant_interval"),
    Fn(SR + "FourVector::eq", "mimamsa_four_vector_eq", "lorentz", "VV", "i", "A", same, "pair"),
    Fn(SR + "FourVector::invariant_interval", "mimamsa_four_vector_invariant_interval", "lorentz", "V", "f", "B", RE.invariant_interval),
    Fn(SR + "FourVector::interval_type", "mimamsa_four_vector_interval_type", "lorentz", "V", "i", "B",
       member("IntervalType", RE.interval_type)),
    Fn(SR + "FourVector::boost_x", "mimamsa_four_vector_boost_x", "lorentz", "Vf", "!ffff", "B", RE.boost_x),
    Fn(GR + "schwarzschild_radius", "mimamsa_schwarzschild_radius", "metric", "f", "!f", "B", RE.schwarzschild_radius),
    Fn(GR + "gravitational_time_dilation", "mimamsa_gravitational_time_dilation", "metric", "ff", "!f", "B", RE.gravitational_time_dilation),
    Fn(GR + "gravitational_redshift", "mimamsa_gravitational_redshift", "metric", "ff", "!f", "B", RE.gravitational_redshift),
    Fn(GR + "schwarzschild_isco", "mimamsa_schwarzschild_isco", "metric", "f", "!f", "B", RE.schwarzschild_isco),
    Fn(GR + "photon_sphere_radius", "mimamsa_photon_sphere_radius", "metric", "f", "!f", "B", RE.photon_sphere_radius),
    Fn(GR + "schwarzschild_orbital_velocity", "mimamsa_schwarzschild_orbital_velocity", "metric", "ff", "!f", "B",
       RE.schwarzschild_orbital_velocity),
    Fn(BH + "hawking_temperature", "mimamsa_hawking_temperature", "black_hole", "f", "!f", "C", RE.hawking_temperature),
    Fn(BH + "bekenstein_hawking_entropy", "mimamsa_bekenstein_hawking_entropy", "black_hole", "f", "!f", "C", RE.bekenstein_hawking_entropy),
    Fn(BH + "evaporation_time", "mimamsa_evaporation_time", "black_hole", "f", "!f", "C", RE.evaporation_time),
    Fn(BH + "surface_gravity", "mimamsa_surface_gravity", "black_hole", "f", "!f", "C", RE.surface_gravity),
    Fn(BH + "BlackHoleProperties::from_mass", "mimamsa_black_hole_properties_from_mass", "black_hole", "f", "!ffffff", "C", RE.from_mass,
       "black_hole.from_mass"),
    Fn(GE + "schwarzschild_effective_potential", "mimamsa_schwarzschild_effective_potential", "geodesic", "fffi", "!f", "B",
       lambda rs, r, l, k: RE.schwarzschild_effective_potential(rs, r, l, KINDS[k] if 0 <= k < len(KINDS) else k)),
    Fn(GE + "light_deflection_weak_field", "mimamsa_light_deflection_weak_field", "geodesic", "ff", "!f", "B", RE.light_deflection_weak_field),
    Fn(GE + "shapiro_delay", "mimamsa_shapiro_delay", "geodesic", "ffff", "!f", "C", RE.shapiro_delay),
    Fn(LE + "einstein_ring_radius", "mimamsa_einstein_ring_radius", "lensing", "fff", "!f", "B", RE.einstein_ring_radius),
    Fn(LE + "point_lens_magnification", "mimamsa_point_lens_magnification", "lensing", "f", "!f", "B", RE.point_lens_magnification),
    Fn(LE + "critical_surface_density", "mimamsa_critical_surface_density", "lensing", "ff", "!f", "B", RE.critical_surface_density),
    Fn(FR + "CosmologicalParameters::planck2018", "mimamsa_cosmological_parameters_planck2018", "friedmann", "", ">fffff", "A", CO.planck2018),
    Fn(FR + "CosmologicalParameters::default", "mimamsa_cosmological_parameters_default", "friedmann", "", ">fffff", "A", CO.planck2018),
    Fn(FR + "CosmologicalParameters::is_flat", "mimamsa_cosmological_parameters_is_flat", "friedmann", "P", "i", "B",
       lambda p: int(CO.is_flat(p)), "friedmann.deceleration_parameter_now"),
    Fn(FR + "hubble_parameter", "mimamsa_hubble_parameter", "friedmann", "Pf", "!f", "B", CO.hubble_parameter),
    Fn(FR + "critical_density", "mimamsa_critical_density", "friedmann", "f", "!f", "B", CO.critical_density),
    Fn(FR + "deceleration_parameter_now", "mimamsa_deceleration_parameter_now", "friedmann", "P", "!f", "B", CO.deceleration_parameter_now),
    Fn(FR + "age_of_universe", "mimamsa_age_of_universe", "friedmann", "Pfi", "!f", "C", CO.age_of_universe),
    Fn(EX + "comoving_distance", "mimamsa_comoving_distance", "expansion", "Pfi", "!f", "C", CO.comoving_distance),
    Fn(EX + "transverse_comoving_distance", "mimamsa_transverse_comoving_distance", "expansion", "Pfi", "!f", "C", CO.transverse_comoving_distance),
    Fn(EX + "luminosity_distance", "mimamsa_luminosity_distance", "expansion", "Pfi", "!f", "C", CO.luminosity_distance),
    Fn(EX + "angular_diameter_distance", "mimamsa_angular_diameter_distance", "expansion", "Pfi", "!f", "C", CO.angular_diameter_distance),
    Fn(EX + "lookback_time", "mimamsa_lookback_time", "expansion", "Pfi", "!f", "C", CO.lookback_time),
    Fn(EX + "hubble_distance", "mimamsa_hubble_distance", "expansion", "P", "!f", "B", CO.hubble_distance),
    Fn(EX + "scale_factor", "mimamsa_scale_factor", "expansion", "f", "!f", "B", CO.scale_factor),
    Fn(EX + "redshift_from_scale_factor", "mimamsa_redshift_from_scale_factor", "expansion", "f", "!f", "B", CO.redshift_from_scale_factor),
    Fn(EX + "cmb_temperature", "mimamsa_cmb_temperature", "expansion", "f", "!f", "B", CO.cmb_temperature),
    Fn(QF + "new", "mimamsa_four_momentum_new", "quantum_field", "ffff", "!ffff", "B", QU.four_momentum_new, "quantum_field.invariant_mass_sq"),
    Fn(QF + "eq", "mimamsa_four_momentum_eq", "quantum_field", "MM", "i", "A", same, "momenta"),
    Fn(QF + "invariant_mass_sq", "mimamsa_four_momentum_invariant_mass_sq", "quantum_field", "M", "!f", "B", QU.invariant_mass_sq,
       "quantum_field.invariant_mass_sq"),
    Fn(QF + "spatial_magnitude", "mimamsa_four_momentum_spatial_magnitude", "quantum_field", "M", "!f", "B", QU.spatial_magnitude,
       "quantum_field.spatial_magnitude"),
    Fn(QF + "add", "mimamsa_four_momentum_add", "quantum_field", "MM", "!ffff", "B", QU.add, "quantum_field.dot"),
    Fn(QF + "sub", "mimamsa_four_momentum_sub", "quantum_field", "MM", "!ffff", "B", QU.sub, "quantum_field.dot"),
    Fn(QF + "dot", "mimamsa_four_momentum_dot", "quantum_field", "MM", "!f", "B", QU.dot, "quantum_field.dot"),
    Fn(PR + "scalar_propagator", "mimamsa_scalar_propagator", "propagator", "Mff", "!ff", "B", QU.scalar_propagator),
    Fn(PR + "fermion_propagator_scalar", "mimamsa_fermion_propagator_scalar", "propagator", "Mff", "!ff", "B", QU.fermion_propagator_scalar,
       "propagator.scalar_propagator"),
    Fn(PR + "gauge_boson_propagator", "mimamsa_gauge_boson_propagator", "propagator", "Mf", "!ff", "B", QU.gauge_boson_propagator),
    Fn(PR + "scalar_propagator_position_space", "mimamsa_scalar_propagator_position_space", "propagator", "ffif", "!ff", "C",
       QU.scalar_propagator_position_space),
    Fn(VA + "zero_point_energy", "mimamsa_zero_point_energy", "vacuum", "f", "!f", "B", QU.zero_point_energy),
    Fn(VA + "zero_point_energy_sum", "mimamsa_zero_point_energy_sum", "vacuum", "fi", "!f", "B", QU.zero_point_energy_sum),
    Fn(VA + "casimir_force_per_area", "mimamsa_casimir_force_per_area", "vacuum", "f", "!f", "B", QU.casimir_force_per_area),
    Fn(VA + "casimir_energy_per_area", "mimamsa_casimir_energy_per_area", "vacuum", "f", "!f", "B", QU.casimir_energy_per_area),
    Fn(VA + "regularized_vacuum_energy_density", "mimamsa_regularized_vacuum_energy_density", "vacuum", "f", "!f", "B",
       QU.regularized_vacuum_energy_density),
    Fn(VA + "vacuum_energy_density_dimreg", "mimamsa_vacuum_energy_density_dimreg", "vacuum", "ff", "!f", "C", QU.vacuum_energy_density_dimreg),
    Fn(CU + "beta_qed_one_loop", "mimamsa_beta_qed_one_loop", "coupling", "f", "!f", "B", QU.beta_qed_one_loop),
    Fn(CU + "beta_qcd_one_loop", "mimamsa_beta_qcd_one_loop", "coupling", "fi", "!f", "B", QU.beta_qcd_one_loop),
    Fn(CU + "is_asymptotically_free", "mimamsa_is_asymptotically_free", "coupling", "i", "i", "A", lambda n: int(QU.is_asymptotically_free(n)),
       "flavours"),
    Fn(CU + "running_coupling_qed", "mimamsa_running_coupling_qed", "coupling", "fffi", "!f", "C", QU.running_coupling_qed),
    Fn(CU + "running_coupling_qcd", "mimamsa_running_coupling_qcd", "coupling", "fffii", "!f", "C", QU.running_coupling_qcd),
    Fn(CU + "running_coupling_qed_analytic", "mimamsa_running_coupling_qed_analytic", "coupling", "fff", "!f", "C", QU.running_coupling_qed_analytic),
    Fn(CU + "running_coupling_qcd_analytic", "mimamsa_running_coupling_qcd_analytic", "coupling", "fffi", "!f", "C", QU.running_coupling_qcd_analytic),
    Fn(FE + "mandelstam_s", "mimamsa_mandelstam_s", "feynman", "MM", "!f", "B", QU.mandelstam_s),
    Fn(FE + "mandelstam_t", "mimamsa_mandelstam_t", "feynman", "MM", "!f", "B", QU.mandelstam_t),
    Fn(FE + "mandelstam_u", "mimamsa_mandelstam_u", "feynman", "MM", "!f", "B", QU.mandelstam_u, "feynman.mandelstam_t"),
    Fn(FE + "differential_cross_section_2to2", "mimamsa_differential_cross_section_2to2", "feynman", "ff", "!f", "B",
       QU.differential_cross_section_2to2),
    Fn(FE + "total_cross_section_2to2_massless", "mimamsa_total_cross_section_2to2_massless", "feynman", "ff", "!f", "B",
       QU.total_cross_section_2to2_massless),
    Fn(HO + "bekenstein_bound", "mimamsa_bekenstein_bound", "holographic", "ff", "!f", "B", UN.bekenstein_bound),
    Fn(HO + "holographic_bound", "mimamsa_holographic_bound", "holographic", "f", "!f", "C", UN.holographic_bound),
    Fn(HO + "information_content_bits", "mimamsa_information_content_bits", "holographic", "f", "!f", "C", UN.information_content_bits),
    Fn(HO + "black_hole_information_bits", "mimamsa_black_hole_information_bits", "holographic", "f", "!f", "C", UN.black_hole_information_bits),
    Fn(HO + "cosmological_horizon_entropy", "mimamsa_cosmological_horizon_entropy", "holographic", "f", "!f", "C", UN.cosmological_horizon_entropy),
    Fn(FP + "cosmic_phase", "mimamsa_cosmic_phase", "fixed_point", "Pf", "!i", "C", member("CosmicPhase", UN.cosmic_phase)),
    Fn(FP + "entropy_ratio", "mimamsa_entropy_ratio", "fixed_point", "Pf", "!f", "B", UN.entropy_ratio),
    Fn(FP + "manifestation_intensity", "mimamsa_manifestation_intensity", "fixed_point", "Pf", "!f", "B", UN.manifestation_intensity),
    Fn(FP + "manifestation_intensity_slope", "_mimamsa_manifestation_intensity_slope", "fixed_point", "Pf", "!f", "B",
       UN.manifestation_intensity_slope),
    Fn(FP + "unity_parameter", "mimamsa_unity_parameter", "fixed_point", "f", "!f", "B", UN.unity_parameter),
    Fn(FP + "FixedPointState::at_redshift", "mimamsa_fixed_point_state_at_redshift", "fixed_point", "Pf", "!ffif", "C", state, "fixed_point.at_redshift"),
    Fn(SB + "BridgeOutput::at_redshift", "mimamsa_bridge_output_at_redshift", "scale_bridge", "Pf", "!ffff", "B", B.bridge_at_redshift,
       "scale_bridge.at_redshift"),
    Fn(SB + "bridge_scale_6", "mimamsa_bridge_scale_6", "scale_bridge", "Pf", "!f", "B", B.bridge_scale_6, "fixed_point.manifestation_intensity"),
    Fn(SB + "bridge_scale_7", "mimamsa_bridge_scale_7", "scale_bridge", "Pf", "!f", "B", B.bridge_scale_7, "fixed_point.manifestation_intensity"),
    Fn(SB + "scale_coupling_qed", "mimamsa_scale_coupling_qed", "scale_bridge", "f", "!f", "C", B.scale_coupling_qed),
    Fn(SB + "scale_coupling_qcd", "mimamsa_scale_coupling_qcd", "scale_bridge", "fi", "!f", "C", B.scale_coupling_qcd),
    Fn(SB + "sign_index", "_mimamsa_sign_index", "scale_bridge", "f", "i", "B", B.sign_index),
    Fn(SB + "angular_separation", "_mimamsa_angular_separation", "scale_bridge", "f", "f", "B", B.angular_separation),
    Fn(SB + "element_balance", "mimamsa_element_balance", "scale_bridge", "T", "!ffff", "B", B.element_balance),
    Fn(SB + "modality_balance", "mimamsa_modality_balance", "scale_bridge", "T", "!fff", "B", B.modality_balance),
    Fn(SB + "house_emphasis", "mimamsa_house_emphasis", "scale_bridge", "TH", "!" + "f" * 12, "B", B.house_emphasis),
    Fn(SB + "bridge_scale_4", "mimamsa_bridge_scale_4", "scale_bridge", "fffff", "!fffffi", "C", B.bridge_scale_4),
    Fn(SB + "bridge_scale_5", "mimamsa_bridge_scale_5", "scale_bridge", "fffffEf", "!ffffffi", "B", B.bridge_scale_5, "galaxy"),
]
KINDS = JR.J.ENUMS["GeodesicType"]
# a record or array argument: its cells, the model's type and the port's
RECORDS = {"V": (4, RE.FourVector, "MimamsaFourVector"), "P": (5, CO.Params, "MimamsaCosmologicalParameters"),
           "M": (4, QU.FourMomentum, "MimamsaFourMomentum"), "T": (10, cells, "f64[10]"), "H": (12, cells, "f64[12]"), "E": (3, cells, "f64[3]")}


# ── arguments ───────────────────────────────────────────────────────────────────────────────────────────────────────

NAN, INF, TINY, MOST = math.nan, math.inf, 5e-324, 1.7976931348623157e308
# 1.0.1's tests/adversarial.rs: HOSTILE.
HOSTILE = [NAN, INF, -INF, 0.0, -0.0, -MOST, MOST, 2.0 ** -52, -1.0, 1e-300]
WILD = [*HOSTILE, TINY, -TINY, 2.0 ** -1022, 1.0]
M_SUN = 1.989e30


def about(x):
    """x and the doubles on either side."""
    return [math.nextafter(x, -INF), x, math.nextafter(x, INF)]


def tens(powers):
    """10^k, each rounded once: `10.0 ** k` is the C library's."""
    return [M.pow(10.0, k) for k in powers]


def product(*values):
    return list(itertools.product(*values))


SPEEDS = [*WILD, *about(C), *about(-C), 0.6 * C, -0.6 * C, 0.5 * C, 0.866 * C, 299792457.0, 2.0 * C, 30.0]
# On both sides of c/2 and a little off it, where 1 − v/c is taken another way; and two speeds on both sides of uv/c² = −½, and nearly opposite beside c.
HALVES = [*about(0.5 * C), *about(-0.5 * C), 0.495 * C, 0.4975 * C, 0.505 * C]
OPPOSITE = [*((u, -v) for u in about(math.sqrt(0.5) * C) for v in about(math.sqrt(0.5) * C)),
            *((s * (C - a), s * (b - C)) for a in (1.0, 1000.0, 1e6) for b in (2.0, 1001.0, 2e6) for s in (1.0, -1.0))]
RS = RE.schwarzschild_radius(M_SUN)


def vectors():
    """Each component wild, on both sides of the bound, and the classes' edges in several units."""
    big, k = RE.MAX_COMPONENT, C / 7.0
    out = [tuple(x if j == i else 1.0 for j in range(4)) for i in range(4) for x in [*WILD, *about(big), *about(-big)]]
    out += [(big, -big, 0.0, 0.0), (0.0, big, big, big), (big,) * 4, (NAN, INF, 1.0, MOST), (5.0 * k, 3.0 * k, 4.0 * k, 0.0), (C, C, 0.0, 0.0)]
    # |s²| beside 1e-12 of the squares: ct² = x²(1 + 2e-12), a few ulps to each side
    for sign in (1.0, -1.0):
        edge = math.sqrt(1.0 + sign * 2e-12)
        out += [(edge * (1.0 + j * 2.0 ** -50) * u, u, 0.0, 0.0) for j in range(-8, 9) for u in (1.0, 1e-200, 1e200)]
    for size in (RE.INTERVAL_LARGE, RE.INTERVAL_SMALL):
        out += [(x, s * x * t, 0.0, x * z) for x in about(size) for s in (1.0, -1.0) for t in (0.5, 1.0, 2.0) for z in (0.0, 1e-7)]
    return out


def orbits(*multiples):
    """A mass and radii at and beside these multiples of its r_s, and each argument wild."""
    out = product(WILD, WILD) + [(M_SUN, x) for x in WILD] + [(x, 1e9) for x in WILD]
    return out + [(m, r) for m in (M_SUN, 5.972e24, 1.0, 1e-30) for k in multiples for r in about(k * RE.schwarzschild_radius(m))]


def each_wild(base, *others):
    """`base` with each argument in turn wild, one of `others`' values, or both of two neighbours wild."""
    out = [(*base[:i], x, *base[i + 1:]) for i in range(len(base)) for x in [*WILD, *others]]
    return out + [(*base[:i], x, y, *base[i + 2:]) for i in range(len(base) - 1) for x in WILD for y in WILD]


def kinds(rows):
    """Each row with each GeodesicType after it, and two numbers that are none."""
    return [(*row, k) for row in rows for k in range(-1, len(KINDS) + 1)]


PLANCK, BOUNCE = tuple(CO.planck2018()), (70.0, 0.01, 0.0, 1.79, -0.8)                            # H² < 0 for z of 0.5101 to 78.97
# H² < 0 for z of 1.2215 to 1.2836, which few rules have a node in; the same towards the future; and by each root of the slope with radiation
STEPPED_OVER = [((70.0, 0.3, 0.0, 1.7137, -1.0137), 1100.0), ((70.0, 0.3, 0.0, 1.72, -1.02), 3.0), ((70.0, 2.0, 0.0, 0.01, -1.01), -0.99),
                ((70.0, 0.3, 1e-4, 1.714, -1.0141), 1100.0), ((70.0, -0.5, 0.01, 1.0, 0.49), 1100.0), ((70.0, 1.5, -0.05, 1.0, -1.45), 40.0)]
# Planck's universe with each parameter wild; sums that overflow and refuse nothing, or h0 alone; and other universes.
UNIVERSES = [*each_wild(PLANCK), (67.4, MOST, MOST, 0.0, 0.0), (67.4, MOST, MOST, -MOST, 1.0), (0.0, MOST, MOST, 0.0, 0.0), (-67.4, MOST, MOST, 0.0, 0.0),
             (67.4, INF, -INF, 0.0, 0.0), (70.0, 1.0, 0.0, 0.0, 0.0), (70.0, 0.3, 0.0, 0.0, 0.7), (70.0, 1.3, 0.0, 0.0, -0.3), (70.0, 2.0, 0.0, 0.0, -1.0),
             (70.0, 0.0, 0.0, 1.0, 0.0), (70.0, 0.0, 1.0, 0.0, 0.0), (70.0, 0.0, 0.0, 0.0, 1.0), (70.0, 0.0, 0.0, 0.0, 0.0), BOUNCE,
             (70.0, 0.3, 0.0, 0.6, 0.1), *((70.0, 0.3, 0.0, 0.7 + s * 1e-6, 0.0) for s in (-1.5, -1.0, 1.0, 1.5)),
             *((70.0, 0.3, 0.0, 0.7, x) for x in [*about(1e-6), *about(-1e-6)])]
REDSHIFTS = [*WILD, *about(-1.0), -0.5, -0.999, 1e-9, 0.5, 2.0, 10.0, 1100.0, 1e75, 1e78, 1e155, -2.0]
STEPS = [-2 ** 63, -1, 0, 1, 2, 3, 15, 16, 17, 31, 32, 33, 48, 49, 100, 1000]                       # about the 16 after which a node is afresh
# E² past the largest double at the last node, at some and at most, with what is then an ordinary integrand and with none
FAR_PATHS = [(70.0, m, r, l, k, z, n) for m, r, l, k in ((0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.5, 0.5), (0.0, 0.0, 1.0, 0.0), (0.3, 0.0, 0.0, 0.7),
             (0.0, 1e-4, 0.0, 1.0)) for z in (1.3e154, 1.4e154, 1e160, 1e300, MOST) for n in (1, 2, 40)]
PATHS = [*FAR_PATHS, *((*p, z, 20) for p in UNIVERSES for z in (1.0, 1100.0)), *((*PLANCK, z, 10) for z in REDSHIFTS),
         *((*p, z, n) for p in (PLANCK, (70.0, 0.3, 0.0, 0.0, 0.7), (70.0, 1.3, 0.0, 0.0, -0.3)) for z in (1100.0, 1.0, -0.5) for n in STEPS),
         *((*p, z, n) for p in (BOUNCE, (NAN, 1.0, 1.0, 1.0, 1.0), (0.0, 1.0, 0.0, 0.0, 0.0)) for z in (NAN, -1.0, 2.0, 100.0) for n in (0, 10)),
         (*PLANCK, 1100.0, 10000), *((*p, z, n) for p, z in STEPPED_OVER for n in (1, 2, 3, 10, 100, 1000)),
         # and one that all but stops, on both sides of it
         *((70.0, 0.3, 0.0, x, 0.7 - x, 1100.0, n) for x in (1.7134, 1.7135) for n in (1, 10, 100))]
def momenta():
    """Each component wild, on both sides of the bound and of the sizes past which |p| is scaled, and squares whose sum overflows."""
    big = QU.MAX_MOMENTUM_COMPONENT
    out = [tuple(x if j == i else y for j in range(4)) for i in range(4) for x in [*WILD, *about(big), *about(-big)] for y in (0.0, 1.0)]
    out += [(big, big, 0.0, 0.0), (0.0, big, big, big), (big,) * 4, (big, 1e153, 1e153, 0.0), (NAN, INF, 1.0, MOST), (10.0, 10.0, 0.0, 0.0),
            (5.0, 3.0, 0.0, 4.0), (0.000511, 0.0, 0.0, 0.0), (1.0, NAN, 1e-200, 0.0), (1.0, NAN, NAN, NAN), (0.0, 1e200, 1e200, 0.0)]
    return out + [(1.0, *p) for size in (RE.INTERVAL_LARGE, RE.INTERVAL_SMALL, 1e-162, 5e-324) for x in about(size)
                  for p in ((x, 0.5 * x, 0.0), (0.0, x, -x), (0.3 * x, x, x), (x, 0.0, 0.0))]


BIG_P, AT_REST = QU.MAX_MOMENTUM_COMPONENT, (0.00051099895069, 0.0, 0.0, 0.0)
MOMENTA = [(5.0, 3.0, 1.0, 2.0), (-0.0, 0.0, -0.0, 0.0), AT_REST, (NAN, 1.0, 1.0, 1.0), (1.0, 1.0, INF, 1.0), (BIG_P,) * 4, (0.0, BIG_P, BIG_P, BIG_P),
           (1e-170,) * 4, (2e77, 0.0, 0.0, 0.0), (1e100, 0.0, 0.0, 0.0), (10.0, 5.0, 0.0, 0.0), (1.0, 1.0, 0.0, 0.0), (0.0, 0.0, 0.0, 91.0)]
REGULATORS = [*WILD, 1e-10, -1e-10, 1e10, 1e200, 1e-200]
FIELD_MASSES = [*WILD, AT_REST[0], 1e154, 1.4e154, 1e160, 91.1876, -1.0]
NODES = [-2 ** 63, -1, 0, 1, 2, 3, 16, 100]
TIMES = [
    *((m, t, n, cut) for x in WILD for n in (0, 1, 3) for m, t, cut in ((x, 0.5, 10.0), (1.0, x, 10.0), (1.0, 0.5, x))),
    *((x, 0.5, 3, y) for x in WILD for y in WILD), *((1.0, 0.5, n, 10.0) for n in NODES), *((x, 0.5, n, 10.0) for x in (0.0, NAN) for n in (-1, 0)),
    *((1.0, 0.7, 8, x) for x in about(1.0)), (1.5, 0.7, 3, 3.0), (1.0, 0.0, 16, 1e4), (1.0, 0.0, 16, 1e17), (0.139, 0.0, 16, 0.13900000001),
    *((1.0, 0.0, 16, x) for x in (*about(1.0), *about(3.0))), (1.0, -1.0, 256, 50.0), (1.0, 1.0, 256, 50.0),
    (1.0, 1.0, 4096, 50.0), (2.0, 3.0, 2000, 1000.0), (1e-300, 1e300, 8, 1e-299), (1e-300, 1e10, 8, 1e10), (1e300, 1e-300, 8, 1e301), (1e-309, 1.0, 4, 1.0),
    (1e308, 1.0, 4, 1.7e308), (5e-324, 0.0, 2, 1e-323), (1.0, 1e300, 5, 1e10), (1.0, 1e22, 5, 50.0)]
LENGTHS = [*WILD, *tens(range(-320, 309, 8)), 1e-6, 2e-6, 1e-9, 1e-80, 1e-81, 1e-82, 1e-107, 1e-108, 1e-109, 1e76, 1e77, 3e77, 1e78]
MODES = [-2 ** 63, -1, 0, 1, 2, 10, 1000, 10 ** 6, 2 ** 53 - 1, 2 ** 53, 2 ** 53 + 1, 2 ** 63 - 513, 2 ** 63 - 512, 2 ** 63 - 1]
FLAVOURS = [-2 ** 63, -1, 0, 1, 5, 6, 16, 17, 18, 255, 256, 2 ** 63 - 1]
AT_Z = (0.1179, 91.1876, 1000.0)


def poles(slope, flavours=()):
    """Runs from 91.1876 GeV whose end is beside the Landau pole, where 1 + slope·α₀·ln(μ/μ₀) is 0, and on either side of it."""
    out = []
    for a in (0.1179, 0.5, 1.0 / 137.0):
        end = 91.1876 * M.exp(-1.0 / (slope * a))
        out += [(a, 91.1876, x, *flavours) for x in (*about(end), 0.999999 * end, 1.000001 * end, 0.5 * end, 2.0 * end)]
    return out


QED_SLOPE, QCD_SLOPE = -2.0 / (3.0 * math.pi), 23.0 / (6.0 * math.pi)
RUNS = [*each_wild(AT_Z, *about(91.1876)), (0.1, 1e200, 1e-200), (0.1, 1e-200, 1e200), (0.1179, 5e-324, MOST), (0.1179, MOST, 5e-324), (1e200, 91.0, 1.0),
        (1e200, 1.0, 91.0), (1e60, 91.0, 1.0), (0.1179, 91.1876, 2.0), (1.0 / 137.0, 91.1876, 1e16), (1e-300, 91.0, 200.0), (MOST, 91.0, 91.0)]
QED_RUNS, QCD_RUNS = [*RUNS, *poles(QED_SLOPE)], [*((*x, 5) for x in RUNS), *poles(QCD_SLOPE, (5,)), *((*AT_Z, k) for k in FLAVOURS), (NAN, 1.0, 1.0, 256),
                                                  (-1.0, 1.0, 1.0, -1), *((0.1179, 91.1876, x, k) for x in (0.01, 1e30) for k in FLAVOURS)]
COUNTS = [-2 ** 63, -1, 0, 1, 2, 3, 100, 1000]
LAMBDA, NO_MATTER = (70.0, 0.0, 0.0, 1.0, 0.0), (70.0, 0.0, 1e-4, 0.9999, 0.0)                    # past 10¹⁰² and 10¹⁵⁴, 0 · ∞ in 1.0.1
FAR = [*about(1e76), 1e77, 1.3e77, 1e102, *about(5.6e102), 1e103, 1.3e154, 1.4e154, 1e160, 1e300, MOST, -1.0 + 2.0 ** -53, -1.0 + 1e-9, -0.999999]
EPOCHS = [*((*p, z) for p in UNIVERSES for z in (0.0, 1.0)), *((*PLANCK, z) for z in about(1.0 / 3.0)), (NAN, 1.0, 0.0, 0.0, 0.0, -2.0),
          *((*p, z) for p in (PLANCK, BOUNCE, LAMBDA, NO_MATTER, (70.0, 0.3, 0.0, 0.7, 0.0), (70.0, 0.0, 0.0, 0.0, 1.0), (70.0, 0.0, 0.0, -1.0, 2.0),
                              (70.0, 1.0, 1e-110, 0.0, 0.0), (70.0, 0.0, 0.0, 0.0, 0.0)) for z in (*REDSHIFTS, *FAR, 0.1, 0.5, 0.51, 0.5102, 0.7, 72.0, 78.97, 78.98)),
          # two terms equal, all three, and a ratio of one half; and each a little off
          *((70.0, m, r, l, 0.0, z) for m, r, l in ((0.25, 0.125, 0.5), (0.25, 0.125, 2.0), (0.25, 0.0, 2.0), (0.0, 0.125, 2.0), (0.25, 0.0, 0.25),
                                                   (0.5, 0.0, 4.0)) for z in (*about(0.0), *about(1.0))),
          *((70.0, x, 0.0, 0.5, 0.0, 0.0) for x in about(0.5)), *((70.0, 0.25, x, 1.0, 0.0, 1.0) for x in about(0.125))]
ENERGIES = [*WILD, 1e-302, 1e-200, 1e200, 1e264, 1e265, 1e266, 1e300, 1e-39, 1e30]
MASSES_KG = [*WILD, M_SUN, *tens(range(-320, 309, 8))]
MASSES = product(MASSES_KG)
KPC, AU = 3.086e19, 1.496e11
MU = [*WILD, *about(91.1876), 0.000511, 1.0, 1000.0, 1e16, 1e19, 1e-300, 1e200, 1e264, 1e300]
QED_END = 91.1876 * M.exp(1.5 * math.pi / ALPHA_MZ)                                                    # ln(μ/M_Z) = 602


def strong_end(n_f):
    """Below M_Z, the scale of QCD's Landau pole with n_f flavours; above it, with more than 16."""
    return 91.1876 * M.exp(-6.0 * math.pi / ((33.0 - 2.0 * n_f) * 0.1179))


TEN, CUSPS = planets.LONGITUDES, planets.CUSPS
TURNS = [x for k in range(-25, 26) for x in about(30.0 * k)]                                              # each sign's edge, two turns round
FINITE = [x for x in WILD if math.isfinite(x)]
ANGLES = product([*TURNS, *FINITE, 1e300, -1e300, 45.0, -45.0, 82.0, 98.0, 172.0, 188.0, 359.99999999999994, *about(3600000.0)])
SKIES = [TEN, (0.0,) * 10, (360.0,) * 10, (0.0, 120.0) * 5, *((*TEN[:i], x, *TEN[i + 1:]) for i in range(10) for x in WILD),
         *(tuple(TURNS[(i + j) % len(TURNS)] for j in range(10)) for i in range(0, len(TURNS), 10))]


def houses():
    """Longitudes and cusps: each wild; cusps in order, from any longitude, backwards, all one, and several turns away; a planet on each."""
    out = [(*sky, *CUSPS) for sky in SKIES] + [(*TEN, *CUSPS[:i], x, *CUSPS[i + 1:]) for i in range(12) for x in WILD]
    rings = [tuple(30.0 * k + s for k in range(12)) for s in (15.0, -180.0, 345.5, -1e-14, 720.0, -7200.0)]
    rings += [CUSPS[::-1], (10.0,) * 12, (0.0, 0.0, *(60.0,) * 10), (350.0, 10.0, *(20.0,) * 10), (-10.0, 10.0, *(20.0,) * 10), (0.0, 359.99999999999994) * 6]
    for ring in rings:
        out += [(*TEN, *ring), *((*(y for x in ring[i:i + 3] for y in about(x)), 5.0, *ring) for i in range(0, 12, 3))]
    for ring in (tuple(30.0 * k + s for k in range(12)) for s in (0.1, 0.3, 0.7)):                       # a turn away by a rounded 360: which side is exact
        back = [-(360.0 - x) for x in ring]
        out += [(*back[:10], *ring), (*ring[:10], *back), (*(y for x in back[:3] for y in about(x)), 5.0, *ring)]
    return out + [(*(x - 360.0 for x in TEN), *CUSPS), (*(x + 360.0 for x in TEN), *CUSPS), (*(-1e-20,) * 5, *(-1e-300,) * 5, *CUSPS)]


STARS = [*each_wild((5772.0, 1.0, 4.6e9, 1e10, 0.0)), *((t, 1.0, 4.6e9, 1e10, 0.0) for b in (30000.0, 10000.0, 7500.0, 6000.0, 5200.0, 3700.0, 2400.0, 50000.0)
                                                       for t in about(b)),
         *((5772.0, x, 4.6e9, 1e10, 0.0) for b in (0.01, 1e6) for x in about(b)), *((5772.0, 1.0, x, 1e10, 0.0) for b in (1e10, 5e9) for x in about(b)),
         *((5772.0, 1.0, 4.6e9, 1e10, x) for b in (-2.0, 0.5) for x in about(b)), (5772.0, 1.0, MOST, 1e-300, 0.0), (5772.0, 1.0, -MOST, 1e-300, 0.0),
         (5772.0, 1.0, 1e-300, MOST, 0.0), (0.0, 0.0, 0.0, 0.0, 0.0), (-1.0, NAN, 1.0, 1.0, 1.0), (40000.0, 1e6, 1e6, 5e6, 0.0), (3000.0, 0.001, 1e9, 1e12, -1.0)]
GALAXY = (10.0, 0.0, 1.0, 0.01, 8.7)
SHAPES = [*itertools.permutations((1.0, 0.3, -0.5)), *itertools.permutations((1.0, 0.0, -0.0)), *itertools.permutations((0.0, -0.0, -1.0)),
          *product((0.0, -0.0), (0.0, -0.0), (0.0, -0.0)), (1.0, 1.0, -1.0), (1.0, -1.0, -1.0), (1.0, 1.0, 1.0), (MOST, 0.0, -MOST), (MOST, 1.0, -MOST),
          (MOST, MOST, -MOST), (-MOST, -MOST, MOST), (MOST, MOST, MOST), (MOST, 1e300, 0.0), (0.9 * MOST, 0.0, -0.1 * MOST), (TINY, 0.0, 0.0), (TINY, TINY, -TINY),
          # a range beside a part in 10¹² of the largest
          *((1.0, 1.0 - 0.5e-12, x) for x in (*about(1.0 - 1e-12), 1.0 - 0.9e-12, 1.0 - 1.1e-12)), (-1.0, -1.0 + 1.1e-12, -1.0 + 0.3e-12),
          *((1.875, 1.875, x) for x in about(1.874999999998125)),
          # ... and that part itself: of the largest, whether it is above 0 or below
          (5e15, 4999999999995000.0, 4999999999995000.0), (-4999999999995000.0, -4999999999995000.0, -5e15)]
GALAXIES = [*each_wild((*GALAXY, 1.0, 0.3, -0.5, 0.0)), *((*GALAXY, *s, t) for s in SHAPES for t in (0.0, -0.0, 0.3, 1.0, -0.5)),
            *((c, 0.0, 1.0, 0.01, 8.7, 1.0, 0.3, -0.5, 0.0) for b in (3.0, 20.0) for c in about(b)),
            *((10.0, d, 1.0, 0.01, 8.7, 1.0, 0.3, -0.5, 0.0) for d in (*about(-1.0), 1e16, 10.0, 100.0, -2.0)),
            *((10.0, 0.0, g, 0.01, 8.7, 1.0, 0.3, -0.5, 0.0) for g in about(1.0)), *((10.0, 0.0, 1.0, s, 8.7, 1.0, 0.3, -0.5, 0.0) for s in (*about(0.1), 1.0)),
            *((10.0, 0.0, 1.0, 0.01, m, 1.0, 0.3, -0.5, 0.0) for b in (7.5, 9.3) for m in about(b))]
PAIRS = product(WILD, SPEEDS)
EDGES = {
    "lorentz_factor": product([*SPEEDS, *HALVES]), "beta": product(SPEEDS), "doppler_factor": product([*SPEEDS, *HALVES]),
    "rest_energy": product(WILD),
    **{f: PAIRS for f in ("time_dilation", "length_contraction", "total_energy", "relativistic_momentum")},
    "kinetic_energy": PAIRS + [(1.0, 1.0), (1.0, 30.0), (1e300, 1e-160), (1e-30, 1e-150)],
    "velocity_addition": product(SPEEDS, SPEEDS) + OPPOSITE,
    "FourVector::new": vectors(), "FourVector::new_unchecked": vectors(), "FourVector::invariant_interval": vectors(),
    "FourVector::interval_type": vectors(),
    "FourVector::eq": [(*a, *b) for a in ((1.0, 2.0, 3.0, 4.0), (0.0, -0.0, NAN, 1.0), (0.0, 0.0, 0.0, 0.0), (NAN,) * 4, (INF, -INF, 1.0, 1.0))
                       for b in ((1.0, 2.0, 3.0, 4.0), (0.0, -0.0, NAN, 1.0), (-0.0,) * 4, (INF, -INF, 1.0, 1.0), (INF, INF, 1.0, 1.0))],
    "FourVector::boost_x": [(*p, v) for p in ((1.0, 1.0, 0.0, 0.0), (3.0, 2.0, -0.0, 5.0), (RE.MAX_COMPONENT, -RE.MAX_COMPONENT, 0.0, 0.0),
                                              (NAN, 1.0, 1.0, 1.0), (1.0, 1.0, INF, 1.0), (MOST, MOST, 0.0, 0.0)) for v in SPEEDS]
    # ... and a small difference on both sides of c/2 and a little off it, and one of half its first term
    + [(a, s * b, 0.0, 0.0, s * v) for a, b, vs in ((3.9, 8.1, HALVES[:3] + HALVES[-3:]), (0.6, 0.5, (0.6 * C,))) for v in vs for s in (1.0, -1.0)],
    "schwarzschild_radius": product([*WILD, M_SUN]), "schwarzschild_isco": product([*WILD, M_SUN]),
    "photon_sphere_radius": product([*WILD, M_SUN]),
    "gravitational_time_dilation": orbits(1.0, 1.5, 3.0), "gravitational_redshift": orbits(1.0, 1.5, 3.0),
    # ... and on both sides of a GM/r, and of a GM, of 2^-1022
    "schwarzschild_orbital_velocity": [*orbits(1.0, 1.2, 1.5, 3.0), *((1.0, x) for x in about(RE.G / 2.0 ** -1022)),
                                       *((x, 1.0) for x in about(2.0 ** -1022 / RE.G)), (1.0, 1e300), (1e-30, 1e290), (1e-307, 1e-270)],
    **{f: MASSES for f in ("hawking_temperature", "bekenstein_hawking_entropy", "evaporation_time", "surface_gravity",
                           "BlackHoleProperties::from_mass")},
    "schwarzschild_effective_potential": kinds([*each_wild((2953.0, 1e10, 1e5)), *((2953.0, r, 1e4) for k in (1.0, 1.5) for r in about(k * 2953.0)),
                                                (0.0, 1e155, 1e150), (0.0, 1e-170, 1e-170), (1.0, 1e-200, 1e200), (0.0, 7.0, 7.0),
                                                # on both sides of r_s/r = ½, and of the largest double's root for ℓ/r beside the horizon
                                                *((1.0, r, 3.0) for r in about(2.0)), *((1.0, 1.0 + 2.0 ** -52, x) for x in about(math.sqrt(MOST))),
                                                (1.0, 1.0, 1e155), (1.0, 1.0 + 2.0 ** -52, 1e155),
                                                # and of |(ℓ/r)² − 1| = ½
                                                *((1.0, 15.5, x) for k in (0.5, 1.5) for x in about(15.5 * math.sqrt(k)))]),
    "light_deflection_weak_field": [*each_wild((M_SUN, 6.957e8)), (1e300, 1e292), (1e300, 1e-10), (M_SUN, -6.957e8), (-M_SUN, 6.957e8)],
    "shapiro_delay": [*each_wild((M_SUN, AU, AU, 6.957e8)), *((M_SUN, a, b, x) for a, b in ((1e9, 1e12), (1e12, 1e9)) for x in about(1e9)),
                      (M_SUN, 1e300, 1e300, 1e-300), (M_SUN, 1e9, 1e12, 5e9), (M_SUN, 1e-200, 1e-200, 1e-200),
                      # on both sides of a 4r₁r₂/b² of the largest double
                      *((M_SUN, x, x, 1.0) for x in about(0.5 * math.sqrt(MOST))), (M_SUN, AU, AU, 1e-143), (M_SUN, 1e300, 1.0, 1e-100)],
    "einstein_ring_radius": [*each_wild((M_SUN, 10.0 * KPC, 20.0 * KPC), *about(10.0 * KPC), *about(20.0 * KPC)),
                             (M_SUN, 20.0 * KPC, 10.0 * KPC), (1.0, 1e300, 1.5e300), (1.0, 1e-300, 1.5e-300)],
    "point_lens_magnification": product([*WILD, *about(1.0), *about(1.0 / MOST), 1e-320, 1e-309, 1e-160, 1e155, 1e200, 100.0, 1e-10, -0.5]),
    "critical_surface_density": [*each_wild((10.0 * KPC, 20.0 * KPC), *about(10.0 * KPC), *about(20.0 * KPC)), (20.0 * KPC, 10.0 * KPC),
                                 (1e300, 1.5e300), (1e-300, 1.5e-300)],
    "CosmologicalParameters::planck2018": [()], "CosmologicalParameters::default": [()], "CosmologicalParameters::is_flat": UNIVERSES,
    "hubble_parameter": [*((*p, z) for p in UNIVERSES for z in (0.0, 1.0)), *((*p, z) for p in (PLANCK, BOUNCE) for z in REDSHIFTS),
                         *((*BOUNCE, z) for z in (0.51, 0.5102, 78.97, 78.98)), (NAN, 1.0, 0.0, 0.0, 0.0, -2.0)],
    "critical_density": product([*WILD, 2.2e-18, 1e-158, 1e-170, 1e160]), "deceleration_parameter_now": UNIVERSES, "hubble_distance": UNIVERSES,
    **{f: PATHS for f in ("age_of_universe", "comoving_distance", "transverse_comoving_distance", "luminosity_distance", "angular_diameter_distance",
                          "lookback_time")},
    "scale_factor": product(REDSHIFTS), "cmb_temperature": product(REDSHIFTS), "redshift_from_scale_factor": product([*REDSHIFTS, *about(1.0), *about(0.5), *about(2.0), 0.499, 2.007, 1e-309]),
    "FourMomentum::new": momenta(), "FourMomentum::invariant_mass_sq": momenta(), "FourMomentum::spatial_magnitude": momenta(),
    "FourMomentum::eq": [(*a, *b) for a in ((1.0, 2.0, 3.0, 4.0), (0.0, -0.0, NAN, 1.0), (0.0,) * 4, (NAN,) * 4, (INF, -INF, 1.0, 1.0))
                         for b in ((1.0, 2.0, 3.0, 4.0), (0.0, -0.0, NAN, 1.0), (-0.0,) * 4, (INF, -INF, 1.0, 1.0), (INF, INF, 1.0, 1.0))],
    **{"FourMomentum::" + f: [(*a, *b) for a in MOMENTA for b in MOMENTA] for f in ("add", "sub", "dot")},
    **{f: [*((*p, m, 1e-10) for p in MOMENTA for m in FIELD_MASSES), *((*p, m, e) for p in (MOMENTA[0], AT_REST) for m in (1.0, NAN, AT_REST[0])
                                                                       for e in REGULATORS)]
       for f in ("scalar_propagator", "fermion_propagator_scalar")},
    "gauge_boson_propagator": [(*p, e) for p in MOMENTA for e in REGULATORS], "scalar_propagator_position_space": TIMES,
    "zero_point_energy": product([*LENGTHS, 1e15]), "zero_point_energy_sum": product([*WILD, 1e-6, 1e302, 1e-310, 2.0], MODES),
    **{f: product(LENGTHS) for f in ("casimir_force_per_area", "casimir_energy_per_area", "regularized_vacuum_energy_density")},
    "vacuum_energy_density_dimreg": [*product(WILD, WILD), *each_wild((1.0, 1.0)), (1.2e77, 1.2e77), (1.0, 1e-170), (1.0, 1e170), (1e-160, 1e155),
                                     (1e-160, 1e148), (1e160, 1e-150), (1e-200, 1e108), (1e-200, 1e107), *((1.0, x) for x in about(M.exp(-0.75)))],
    "beta_qed_one_loop": product([*WILD, 0.1179, -0.1179, 1e-160, 1e160, 1e154]), "is_asymptotically_free": product(FLAVOURS),
    "beta_qcd_one_loop": product([*WILD, 0.1179, -0.1179, 1e-160, 1e160, 1e153], FLAVOURS),
    "running_coupling_qed_analytic": QED_RUNS, "running_coupling_qcd_analytic": QCD_RUNS,
    "running_coupling_qed": [*((*x, 2) for x in QED_RUNS), *((*x, n) for x in (AT_Z, (0.1179, 91.1876, 0.5), (-1.0, 1.0, 1.0), (0.5, 1.0, 1e9),
                                                                              (1.0, 1e16, 0.001)) for n in COUNTS)],
    "running_coupling_qcd": [*((*x, 2) for x in QCD_RUNS), (*AT_Z, 5, 10000), (0.1179, 91.1876, 0.5, 5, 100),
                             *((0.1179, 91.1876, 1e16, 6, n) for n in COUNTS),
                             *((*x, k, n) for x in (AT_Z, (0.1179, 91.1876, 0.01), (-1.0, 1.0, 1.0)) for k in (-1, 5, 256) for n in COUNTS)],
    **{f: [(*a, *b) for a in MOMENTA for b in MOMENTA] for f in ("mandelstam_s", "mandelstam_t", "mandelstam_u")},
    **{f: [*product([*WILD, 100.0], [*WILD, 100.0]), (1e300, 1e306), (1e300, 1e307), (1e-300, 1e-306), (1e300, 1e-10), (-0.5, 0.0), (1e-160, 1e160)]
       for f in ("differential_cross_section_2to2", "total_cross_section_2to2_massless")},
    "bekenstein_bound": [*product(ENERGIES, ENERGIES), *each_wild((1.0, 1.0)), (NAN, INF), (-1.0, -1.0), (0.0, 0.0)],
    "holographic_bound": product([*LENGTHS, 1.7e285, 1.3e261, 1e250]), "information_content_bits": product([*LENGTHS, 1.3806e-23, 1.7e285, 1.8e285, -1e-300]),
    "black_hole_information_bits": product([*MASSES_KG, *tens(range(144, 153)), *tens(range(-160, -140, 2))]),
    "cosmological_horizon_entropy": product([*LENGTHS, 2.184285241085502e-18, 1e-87, 1e-88, 1e-86, 1e182, 1e183, 1e194]),
    **{f: EPOCHS for f in ("cosmic_phase", "entropy_ratio", "manifestation_intensity", "manifestation_intensity_slope", "FixedPointState::at_redshift")},
    "unity_parameter": product([*WILD, *about(1.0), *about(0.5), 0.315, 1e-17, 1.5, -0.1]),
    **{f: EPOCHS for f in ("BridgeOutput::at_redshift", "bridge_scale_6", "bridge_scale_7")},
    "scale_coupling_qed": product([*MU, *about(QED_END), 0.99 * QED_END, 1.01 * QED_END]),
    "scale_coupling_qcd": [*product(MU, FLAVOURS), *((x, k) for k in (0, 5, 16) for x in (*about(strong_end(k)), 0.99 * strong_end(k), 1.01 * strong_end(k)))],
    "sign_index": ANGLES, "angular_separation": ANGLES, "element_balance": SKIES, "modality_balance": SKIES, "house_emphasis": houses(),
    "bridge_scale_4": STARS, "bridge_scale_5": GALAXIES,
}


def pair(rng, draw=T.event):
    """Two records of four: the same, or one component apart."""
    a = list(draw(rng))
    b = list(a)
    k = rng.randrange(4)
    b[k] = rng.choice((a[k], math.nextafter(a[k], INF), -a[k], NAN))
    return (*a, *b)


CASES = {c.name: c for c in T.CASES}
SAMPLES = {"galaxy": lambda rng: (*CASES["scale_bridge.bridge_scale_5"].sample(rng), CASES["scale_bridge.web_environment"].sample(rng)[3]), "pair": pair, "momenta": lambda rng: pair(rng, T.momentum), "flavours": lambda rng: rng.randrange(-20, 300)}


def sample(fn, rng):
    """One set of flat arguments as the truth gate draws them."""
    name = fn.draw or ".".join(fn.rust.split("::")[1:]).replace("FourVector.", "")
    x = SAMPLES[name](rng) if name in SAMPLES else CASES[name].sample(rng)
    if fn.ins == "Pfi":                                                               # the truth gate has the step count first
        x = (*x[1:], x[0])
    if name == "propagator.scalar_propagator_position_space":                         # ... and here last
        x = (x[0], x[1], x[3], x[2])
    return tuple(KINDS.index(y) if isinstance(y, str) else y for y in (x if isinstance(x, tuple) else (x,)))


# ── rows ────────────────────────────────────────────────────────────────────────────────────────────────────────────

def call(fn, flat):
    """The model's answer to flat arguments, as a list of cells."""
    args, k = [], 0
    for kind in fn.ins:
        width, make = RECORDS.get(kind, (1, None))[:2]
        args.append(make(*flat[k:k + width]) if make else flat[k])
        k += width
    assert k == len(flat), (fn.rust, flat)
    return spread(fn.model(*args))


def spread(x):
    return [c for y in x for c in spread(y)] if isinstance(x, (tuple, list)) else [x]


def token(kind, x):
    return G.i(x) if kind == "i" else G.f(x)


COUNT = 200                                 # samples a function, beside its edges


def module(name):
    """The golden module of one Cyrius file."""
    m = G.Module(name)
    for fn in (f for f in FNS if f.module == name):
        rng = random.Random(fn.rust)
        kinds = "".join("f" * RECORDS[k][0] if k in RECORDS else k for k in fn.ins)
        outs = fn.outs.lstrip("!>")
        for flat in [*EDGES[fn.rust.split("::", 1 if fn.rust.startswith(QF) else 2)[-1]], *(sample(fn, rng) for _ in range(COUNT if fn.ins else 0))]:
            ins = [token(k, x) for k, x in zip(kinds, flat, strict=True)]
            try:
                got = call(fn, flat)
            except MimamsaError as e:
                if fn.outs[0] != "!":
                    raise
                m.row(fn.rust, fn.cls, ins, error.refusal(e))
                continue
            m.row(fn.rust, fn.cls, ins, [token(k, x) for k, x in zip(outs, got, strict=True)])
    if name == "feynman":
        diagrams.rows(m)
    if name == "scale_bridge":
        planets.rows(m)
    return m


MODULES = [lambda name=name: module(name) for name in dict.fromkeys(f.module for f in FNS)]


# ── tests/parity_fns.cyr ────────────────────────────────────────────────────────────────────────────────────────────

def parity_fns(mark):
    most = 0                                                                         # the cells an f64 argument comes from
    for f in FNS:
        k = 0
        for kind in f.ins:
            k += RECORDS.get(kind, (1,))[0]
            most = max(most, k) if kind == "f" else most
    cells = max(len(f.outs.lstrip("!>")) for f in FNS)
    lines = [mark, "#", "# The replay's calls of the numeric functions (scripts/oracle/emit/physics.py), for tests/parity.tcyr.", "",
             "# Calls the function that the `n` bytes at `p` name on the row's inputs and records what it gives: 1, or 0 for no such",
             "# function. One that can fail starts with 7.0 in each cell of its output, which a refusal has to leave, and refuses the",
             "# same without a record for its error. One that fills a record is called again with that record laid over its argument.",
             "fn _par_fn(p, n, err: *MimamsaError, text: *MimamsaBuf): i64 {", f"    var out: f64[{cells}];", f"    var again: f64[{cells}];",
             "    var in_at = _par_in_val;", "    var k = 0;", f"    while (k < {cells}) {{", "        out[k] = 7.0;", "        again[k] = 7.0;",
             "        k = k + 1;", "    }", *(f"    var x{k}: f64 = load64(in_at + {8 * k});" for k in range(most))]
    for f in FNS:
        args, records, k = [], [], 0
        for kind in f.ins:
            if kind in RECORDS:
                records.append((k, kind))
                args.append(f"&r{k}")
            else:
                args.append(f"x{k}" if kind == "f" else f"load64(in_at + {8 * k})")
            k += RECORDS.get(kind, (1,))[0]
        lines.append(f'    if (_par_eq(p, n, "{f.rust}") == 1) {{')
        for r, kind in records:
            lines += [f"        var r{r}: {RECORDS[kind][2]};", f"        memcpy(&r{r}, in_at + {8 * r}, {8 * RECORDS[kind][0]});"]
        given = "".join(", " + a for a in args)
        if f.outs[0] in "!>":
            kinds = f.outs[1:]
            lines.append(f"        var code = {f.port}(&out{given}{', err' if f.outs[0] == '!' else ''});")
            if f.outs[0] == "!":
                lines.append(f"        _par_silent(code, {f.port}(&again{given}, 0), &out, &again, {len(kinds)});")
            for r, kind in records:
                if len(kinds) == RECORDS[kind][0]:
                    lines += [f"        var placed{r} = {f.port}(&r{r}{given}{', 0' if f.outs[0] == '!' else ''});",
                              f"        _par_in_place(code, placed{r}, &out, &r{r}, in_at + {8 * r}, {len(kinds)});"]
                    if (r, kind) != records[-1]:                                     # the next call reads it again
                        lines.append(f"        memcpy(&r{r}, in_at + {8 * r}, {8 * RECORDS[kind][0]});")
            lines.append(f'        return 1 + _par_got_code(code, &out, "{kinds}", err, text);')
        else:
            lines.append(f"        return 1 + {'_par_got(105, ' if f.outs == 'i' else '_par_got_f('}{f.port}({', '.join(args)}));")
        lines.append("    }")
    return "\n".join([y for x in lines for y in wrapped(x)] + ["    return 0;", "}"]) + "\n"


def wrapped(line):
    """A line of code in pieces of at most 120 columns, broken after a comma and indented as `cyrius fmt` has it."""
    if len(line) <= 120:
        return [line]
    cut = line.rindex(", ", 0, 119) + 1
    return [line[:cut], " " * (len(line) - len(line.lstrip()) + 2) + line[cut + 1:]]
