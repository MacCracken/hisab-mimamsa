"""What the examples print (docs/examples/*.expected): 1.0.1's four examples, transcribed on the accurate models.

Python's `f` and `e` formats round a double's exact value half to even, as Rust's do; `sci` writes the exponent as Rust does, with no
`+` and no zero before it. `{:?}` of a unit variant is its name. Two lines differ from 1.0.1's by more than the constants' last digits,
both from ADR 007 row A12: qft.rs called α's value at zero energy α(M_Z), and ran the coupling from it.
"""
from model import bridge as B
from model import cosmology as CO
from model import quantum as QU
from model import relativity as RE
from model import unified as UN
from model.consts import ALPHA_MZ, ALPHA_S_MZ, C, M_Z_GEV, MPC_IN_KM
from model.num import sqrt

M_SUN = 1.989e30


def sci(x, places):
    digits, _, power = f"{x:.{places}e}".partition("e")
    return f"{digits}e{int(power)}"


def relativity():
    gamma, observed = RE.lorentz_factor(0.994 * C), RE.time_dilation(2.2e-6, 0.994 * C)
    hole = RE.from_mass(M_SUN)
    return [f"Muon at 0.994c: γ = {gamma:.2f}, observed lifetime = {sci(observed, 2)} s",
            "", "Solar mass black hole:", f"  Schwarzschild radius: {hole.radius_m:.0f} m",
            f"  Hawking temperature:  {sci(hole.temperature_k, 2)} K", f"  Evaporation time:     {sci(hole.evaporation_time_s, 2)} s",
            "", f"Gravitational time dilation at Earth surface: {RE.gravitational_time_dilation(5.972e24, 6.371e6):.10f}"]


def cosmology():
    p = CO.planck2018()
    gyr, gpc = 365.25 * 24.0 * 3600.0 * 1e9, MPC_IN_KM * 1e6
    return [f"Age of the universe: {CO.age_of_universe(p, 1100.0, 10000) / gyr:.1f} Gyr",
            f"Deceleration parameter q₀: {CO.deceleration_parameter_now(p):.3f} (< 0 → accelerating)",
            f"CMB temperature today: {CO.cmb_temperature(0.0):.4f} K", f"CMB at decoupling (z=1100): {CO.cmb_temperature(1100.0):.0f} K",
            "", "Distances to z=1:", f"  Comoving:   {CO.comoving_distance(p, 1.0, 1000) / gpc:.2f} Gpc",
            f"  Luminosity: {CO.luminosity_distance(p, 1.0, 1000) / gpc:.2f} Gpc"]


def qft():
    def size(e):
        re, im = QU.scalar_propagator(QU.four_momentum_new(e, 0.0, 0.0, 0.0), 0.511e-3, QU.DEFAULT_EPSILON)
        return sqrt(re * re + im * im)
    runs = [(mu, QU.running_coupling_qed_analytic(ALPHA_MZ, M_Z_GEV, mu), QU.running_coupling_qcd_analytic(ALPHA_S_MZ, M_Z_GEV, mu, 6))
            for mu in (200.0, 500.0, 1000.0)]
    return ["Scalar propagator (electron):", f"  On-shell  |Δ| = {sci(size(0.511e-3), 2)}", f"  Off-shell |Δ| = {sci(size(100.0), 2)}",
            "", "Running coupling constants:", f"  α(M_Z)   = {ALPHA_MZ:.6f}", f"  α_s(M_Z) = {ALPHA_S_MZ:.4f}",
            *(f"  α({mu:>6.0f} GeV) = {qed:.6f}  α_s = {qcd:.4f}" for mu, qed, qcd in runs),
            "", f"Casimir force at {sci(1e-6, 0)} m separation: {sci(QU.casimir_force_per_area(1e-6), 4)} N/m²"]


def unified():
    p = CO.planck2018()
    now = B.bridge_at_redshift(p, 0.0)
    return [f"Solar mass BH information: {sci(UN.black_hole_information_bits(M_SUN), 2)} bits",
            f"Cosmological horizon entropy: {sci(UN.cosmological_horizon_entropy(p.h0 / MPC_IN_KM), 2)} J/K",
            "", "Cosmic phases:", *(f"  {label:>8}: {UN.cosmic_phase(p, z)}, intensity = {UN.manifestation_intensity(p, z):.4f}"
                                   for z, label in ((10000.0, "z=10000"), (10.0, "z=10"), (0.0, "now"))),
            "", "bhava Scale 6/7 bridge (now):", f"  Intensity:        {now.intensity:.4f}", f"  Unity parameter:  {now.unity_param:.4f}",
            f"  Phase:            {now.phase:.4f}", f"  Convergence rate: {sci(now.convergence_rate, 4)}"]


NAMES = {"relativity": relativity, "cosmology": cosmology, "qft": qft, "unified": unified}


def text(name):
    return "".join(f"{line}\n" for line in NAMES[name]())
