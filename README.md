# SPECTRO-SIMULATOR

## > Overview

### Prerequisites

This project is currently being  
developed with `Python` `3.12.10`,  
using only the 3 following libraries:

- `numpy` `2.3.3`
- `scipy` `1.16.2`
- `astropy` `7.1.0`

If you encounter a compatibility issue,  
please update to these verified versions.

### List of code files

This repository only consists in 2 files:

- `param.py` is the file to modify.
- `main.py` is the file to execute.

### Licence

GNU General Public License v3.0

### Contact

Feel free to contact me at  
`remi.julo@univ-grenoble-alpes.fr`  
with any question, request or even simple remark.

## EXAMPLE

Simulation of an observation of the PDS 70 system with the MUSE instrument

### INSTRUMENT

Information from https://www.eso.org/sci/facilities/develop/instruments/muse.html

```Python
grids = [

    [0.5 - 0.025 * i for i in range(41)],
    [-0.5 + 0.025 * i for i in range(41)],

    [6050 + i * 1.25 for i in range(2640)]

]

header = {

    'BITPIX': -32,
    'SIMPLE': True,

    'NAXIS': len(grids),
    'NAXIS1': len(grids[0]),
    'NAXIS2': len(grids[1]),
    'NAXIS3': len(grids[2]),

    'CTYPE1': 'RA---TAN',
    'CTYPE2': 'DEC--TAN',
    'CUNIT1': 'arcsec',
    'CUNIT2': 'arcsec',
    'CRPIX1': len(grids[0]) / 2.0,
    'CRPIX2': len(grids[1]) / 2.0,
    'CRVAL1': + 2.12042743E+2,
    'CRVAL2': - 4.13980600E+1,
    'CDELT1': - 0.025,
    'CDELT2': + 0.025,

    'CTYPE3': 'WAVE',
    'CUNIT3': 'angstrom',
    'CRPIX3': 1.0,
    'CRVAL3': grids[2][0],
    'CDELT3': 1.25,

    'BUNIT': 'erg/s/cm2/angstrom'

}
```

### SYSTEM

Spectra downloaded at https://svo2.cab.inta-csic.es/theory/newov2/index.php (air wavelengths)

```Python
sources = {
    
    (0.0, 0.0):
    
        [
            [[1E20 * ((1.26 * 2.253962E-8)**2 / 112.4**2)],
             xml_to_array("Data/lte040-3.5-0.0a+0.0.BT-NextGen.7.dat.xml")],

            [[1E7], norm.pdf(grids[-1], loc = 6562.8, scale = 1.25)]
        ],

    (0.10, -0.15):

        [
            [[1E20 * ((19.6 * 2.2657E-9)**2 / 112.4**2)],
             xml_to_array("Data/lte012-3.5-0.0.BT-Settl.7.dat.xml")],

            [[1E4], norm.pdf(grids[-1], loc = 6562.8, scale = 1.25)]
        ],

    (-0.30, 0.05):

        [
            [[1E20 * ((19.8 * 2.2657E-9)**2 / 112.4**2)],
             xml_to_array("Data/lte012-3.5-0.0.BT-Settl.7.dat.xml")],

            [[1E3], norm.pdf(grids[-1], loc = 6562.8, scale = 1.25)]
        ]

}
```

### ATMOSPHERE 

Spectrum downloaded at https://www.eso.org/observing/etc/bin/gen/form?INS.MODE=swspectr+INS.NAME=SKYCALC

```Python
atmosphere = (lambda d: (d["lam"]*10, d["trans"]))(fits.getdata("Data/skytable.fits", 1))
```

```
Observatory Height : 2640m above sea level

Altitude : 70.0
Airmass  : 1.06

Season      : Jun/Jul
Time Period : 1/3 of Night
PWV         : 2.50 mm

Monthly Averaged Solar Radio Flux : 72.70 sfu

Components included in the radiance model:

    Scattered Moonlight:
        separation of Sun and Moon       : 84 degrees
        separation of Moon and object    : 59 degrees
        altitude of Moon above horizon   : 51 degrees
        distance to Moon                 : 0.965

    Scattered Starlight

    Zodiacal Light:
        heliocentric ecliptic longitude of object : 137 degrees
        ecliptic latitude of object               : -27 degrees

    Molecular Emission of Lower Atmosphere
    Emission Lines of Upper Atmosphere
    Airglow/Residual Continuum

Wavelength grid:
    Range: 465.00 nm - 930.00 nm
    Fixed wavelength step delta=0.10 nm

Wavelengths in Air or Vacuum : Air

LSF convolution kernel: none
```

###  IMPULSE RESPONSE

Non-spectral PSF estimated with [PDS 70 (VLT/MUSE)](https://github.com/RemiJulo/Stellar_Subtractor/releases/tag/MUSE) data and code

```Python
spectral_psf = np.array([[norm.pdf(grids[-1], loc = grids[-1][len(grids[-1]) // 2], scale = 1.25)
                          for y in range(len(grids[1]))] for x in range(len(grids[0]))])

non_spectral_psf = ("data/PSF_coeffs.npy", "data/PSF_basis.npy")
```

### NOISE

```Python
noise = (0.0, 1E2)
```
