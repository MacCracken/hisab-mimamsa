"""Random sizes that come out the same on every machine: the golden corpus is drawn again wherever the gate runs, and has recorded digests.

The C library does not round exp, log, pow, cos and the like correctly, so their last digit is the library's and the machine's: cosh is not the
same in glibc 2.43 and 2.44, nor exp and pow in one glibc with and without FMA. A draw takes MPFR's, or plain arithmetic. `portable.py` holds the
corpus to that.
"""
import mpfr_ref as M


def lg(r, lo, hi):
    """Between lo and hi, with its logarithm uniform."""
    return M.exp(r.uniform(M.log(lo), M.log(hi)))
