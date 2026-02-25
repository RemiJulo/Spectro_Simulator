from astropy.io import fits
from scipy import signal

import numpy as np
import os

import param

################################################################################################### Physical
################################################################################################### transformations

def spectrum(signal):

    if len(signal) == len(param.grids[-1]): return signal
    elif len(signal) == 1: return signal * np.ones_like(param.grids[-1])
    elif len(signal) == 2: return np.interp(param.grids[-1], signal[0], signal[1])

    else: raise ValueError("\x1B[31m" + f"Unsupported length list: {len(signal)}" + "\x1B[0m")

###################################################################################################

spectra = np.zeros(tuple(len(axis_grid) for axis_grid in param.grids))

print(f"\nObservation of {len(param.sources)} unresolved sources\n")

for source_number, (pos, src) in enumerate(param.sources.items()):
    
    print(f"  Source number {source_number}: position {pos}\n")

    # Retrieving of the coordinate of the pixel whose center is the closest to the source position
    idxs = tuple(np.argmin(np.abs(np.array(pos)[:, None] - np.array(param.grids[:-1])), axis = 1))
    # Construction of spectra as sums of multiple causes themselves as products of multiple fluxes
    spectra[idxs] = np.sum([np.prod([spectrum(s) for s in sr], axis = 0) for sr in src], axis = 0)

hdu = fits.PrimaryHDU(spectra.T, fits.Header(param.header))

if not os.path.exists(param.simulations): os.mkdir(param.simulations)

hdu.writeto(os.path.join(param.simulations, "Space_obs.fits"), overwrite = True)

###################################################################################################

print("Transmission through the atmosphere", end = '\r')

spectra *= spectrum(param.atmosphere)

hdu.writeto(os.path.join(param.simulations, "Sky_obs.fits"), overwrite = True)

################################################################################################### Instrumental
################################################################################################### transformations

def psf(signal):

    if isinstance(signal, np.ndarray): return signal
    elif isinstance(signal, list): return np.array(signal)

    elif isinstance(signal, tuple):
        return np.tensordot(psf(signal[0]), psf(signal[1]), axes = ([-1], [0]))

    elif isinstance(signal, str):

        if signal.endswith('.npy'): return np.load(signal)

        else:
            error_message = f"Unsupported extension: {signal.split('.')[-1]}"
            raise ValueError("\x1B[31m" + error_message + "\x1B[0m")

    else: raise ValueError("\x1B[31m" + f"Unsupported type: {type(signal)}" + "\x1B[0m")

###################################################################################################

data = np.zeros_like(spectra)

spectral_psf = psf(param.spectral_psf)
non_spectral_psf = psf(param.non_spectral_psf)

for wl in range(spectra.shape[-1]):
    print(f"Convolution with the non spectral PSF: {wl}", end = '\r')
    data[..., wl] = signal.fftconvolve(spectra[..., wl], non_spectral_psf[..., wl], mode = "same")

for pos in np.ndindex(spectra.shape[:-1]):
    print(f"Convolution with the spectral PSF: {pos}", end = '\r')
    data[pos] = signal.fftconvolve(data[pos], spectral_psf[pos], axes = -1, mode = "same")

hdu = fits.PrimaryHDU(data.T, fits.Header(param.header))

hdu.writeto(os.path.join(param.simulations, "Optical_obs.fits"), overwrite = True)

###################################################################################################

print("Writing on the detector grid", end = '\r')

data += np.random.normal(param.noise[0], param.noise[1], data.shape)

hdu.writeto(os.path.join(param.simulations, "Electronic_obs.fits"), overwrite = True)

###################################################################################################
