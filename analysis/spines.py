"""What is lost if lengths and areas are stored without their spine IDs?

Two public source tables from Tamada et al. (doi:10.7554/eLife.56384).
Resistance is inferred geometrically. The steady-state circuit is a site example.
"""
from math import isclose
from statistics import mean, median

from openpyxl import load_workbook

from common import files, publish

INPUTS = {
    "elife-56384-fig2-data1.xlsx": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC7748412.1/elife-56384-fig2-data1.xlsx",
        "91c8766f9b6e9c2e90279b4eb6e1c7266fd33f2074dc4289a32dec6472ea1406",
    ),
    "elife-56384-fig5-data1.xlsx": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC7748412.1/elife-56384-fig5-data1.xlsx",
        "95e6155d4012fcc36e5e0a761a9579d80f32cf2217baea97fc78b4149805a39d",
    ),
}


def sheet(path):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        return list(book.active.values)
    finally:
        book.close()


def resistance(length, area):
    # rho = 109 ohm cm, length in µm, cross section in µm², result in MΩ.
    return 1.09 * length / area


def rearrange(lengths, areas):
    """Sharp bounds on mean R for all pairings of the given margins."""
    assert len(areas) == len(lengths) and min(areas) > 0 and min(lengths) > 0
    ordered_lengths = sorted(lengths)
    ordered_areas = sorted(areas)

    def average(seq):
        return mean(resistance(l, a) for l, a in zip(ordered_lengths, seq))

    return dict(
        lower=average(ordered_areas),
        upper=average(reversed(ordered_areas)),
        random_expected=1.09 * mean(lengths) * mean(1 / a for a in areas),
        actual=mean(resistance(l, a) for l, a in zip(lengths, areas)),
        representative=resistance(mean(lengths), mean(areas)),
    )


def divider(resistances, g):
    # Fraction of the ideal no-neck current with a clamped dendrite,
    # ohmic synapse of conductance g nS, no leak or capacitive current.
    fractions = [1 / (1 + g * r / 1000) for r in resistances]
    return dict(g_nS=g, mean_fraction=mean(fractions),
                using_mean_resistance=1 / (1 + g * mean(resistances) / 1000),
                below_90pct=sum(f < .9 for f in fractions),
                below_80pct=sum(f < .8 for f in fractions))


def analyse(t2, t5, column, count, animals):
    assert t2[3][column].strip() == t5[4][column].strip()
    assert t2[159][column] == animals
    lengths, areas, estimates, errors = [], [], [], []
    for i in range(count):
        morphology, check = t2[4 + i], t5[5 + i]
        assert morphology[0] == morphology[16] == check[0] == i + 1
        area = morphology[column]
        length = morphology[16 + column]
        r = resistance(length, area)
        assert isclose(area, check[5 + 4 * (column - 1)], abs_tol=5e-8)
        assert isclose(r, check[column], abs_tol=5.1e-7, rel_tol=0)
        lengths.append(length)
        areas.append(area)
        estimates.append(r)
        errors.append(abs(r - check[column]))
    assert t2[4 + count][column] is None and t5[5 + count][column] is None
    return dict(mice=animals, spines=count, mean_length_um=mean(lengths),
                mean_area_um2=mean(areas), mean_Mohm=rearrange(lengths, areas),
                max_table_error_Mohm=max(errors), median_Mohm=median(estimates),
                above_100_Mohm=sum(r > 100 for r in estimates),
                above_200_Mohm=sum(r > 200 for r in estimates),
                steady=[divider(estimates, g) for g in (.1, .5, 1, 2, 5)])


if __name__ == "__main__":
    inputs = files(__doc__, INPUTS)
    fig2, fig5 = [sheet(inputs[name]) for name in INPUTS]
    publish(dict(cryo=analyse(fig2, fig5, 1, 116, 5),
                 chemical=analyse(fig2, fig5, 2, 150, 3)))
