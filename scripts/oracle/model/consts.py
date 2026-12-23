"""The port's constants as the model uses them: constants.py's values, each its source's exact expression rounded once."""
import constants as K

C, C2, G, HBAR, K_B = (K.value(n) for n in ("C", "C2", "G", "HBAR", "K_B"))
ALPHA, ALPHA_MZ, ALPHA_S_MZ, M_Z_GEV = (K.value(n) for n in ("ALPHA", "ALPHA_MZ", "ALPHA_S_MZ", "M_Z_GEV"))
MPC_IN_KM, H0_KM_S_MPC, H0 = (K.value(n) for n in ("MPC_IN_KM", "H0_KM_S_MPC", "H0"))
