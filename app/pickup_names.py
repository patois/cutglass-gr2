# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Stable pickup codes and migration of the former ACCURATE display name."""
PICKUPS=('DIGITAL','PHONO','PHONO II','PHONO III')
def normalize(value):
    if value in ('ACCURATE','PHONOII'):return 'PHONO II'
    return value if value in PICKUPS else 'DIGITAL'
def code(value):return PICKUPS.index(normalize(value))
