"""Parcel pricing in whole cents."""


def extra_blocks(grams, included, block):
    """Count started blocks above the included allowance."""
    if grams < 0 or included < 0 or block <= 0:
        raise ValueError("invalid weight or rate")
    if grams <= included:
        return 0
    return (grams - included) // block


def postage(grams):
    return 425 + 75 * extra_blocks(grams, 500, 250)
