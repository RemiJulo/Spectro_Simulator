from xml.etree import ElementTree as ET

from scipy.stats import norm
from astropy.io import fits

import numpy as np

################################################################################################### Tools

xml_to_array = lambda s: np.array([[float(td.text) for td in tr if td.tag.endswith("TD")]
                         for _, tr in ET.iterparse(s, ("end",)) if tr.tag.endswith("TR")]).T

###################################################################################################
###################################################################################################

simulations = "Simu/"

################################################################################################### Data grid

grids = [

    [0.5 - 0.025 * i for i in range(41)],
    [-0.5 + 0.025 * i for i in range(41)],

    [6050 + i * 1.25 for i in range(2640)]

]

################################################################################################### Data header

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

################################################################################################### Emission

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

################################################################################################### Transmission

atmosphere = (lambda d: (d["lam"]*10, d["trans"]))(fits.getdata("Data/skytable.fits", 1))

################################################################################################### Observation

spectral_psf = np.array([[norm.pdf(grids[-1], loc = grids[-1][len(grids[-1]) // 2], scale = 1.25)
                          for y in range(len(grids[1]))] for x in range(len(grids[0]))])

non_spectral_psf = ("data/PSF_coeffs.npy", "data/PSF_basis.npy")

################################################################################################### Detection

noise = (0.0, 1E2)
