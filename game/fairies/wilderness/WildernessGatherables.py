# the five ingredients that only grow out in the wilderness

import random
from dataclasses import dataclass
from typing import List

from game.fairies.ai import FairiesConstants as fc


@dataclass(frozen=True)
class Gatherable:
    itemId: int
    displayName: str
    weight: int


GATHERABLES = (
    Gatherable(fc.TRUFFLES, "Truffles", 24),
    Gatherable(fc.FEATHERS, "Feathers", 12),
    Gatherable(fc.YELLOW_GEMS, "Yellow Gems", 8),
    Gatherable(fc.BLUE_GEMS, "Blue Gems", 8),
    Gatherable(fc.BITS_OF_METAL, "Bits of Metal", 3),
)

# roughly how many stacks each stretch of cave between two barriers holds
PER_CHAMBER = 3
# how close together two stacks may sit and how far they keep off a creature
MIN_SPACING = 260.0
# only the gems have bunch art, see spawnableIdRemaps in spawnableAssets.xml
# a bunch waits out a countdown for company, so a fairy on their own gets a plain pile
BUNCH_ITEM_IDS = (fc.YELLOW_GEMS, fc.BLUE_GEMS)


# the pile left by the far exit sign once the last creature falls
REWARD_BASE_STACKS = 4
REWARD_STACKS_PER_EXTRA_FAIRY = 2
REWARD_MAX_STACKS = 10
# how far from the sign the pile spreads, and how tightly it packs
REWARD_RADIUS = 360.0
REWARD_SPACING = 110.0
# keeps stacks off the sign itself so they don't cover its click target
REWARD_SIGN_CLEARANCE = 130.0
# share of reward stacks that are the biome ingredient, the rest are rolled
REWARD_BIOME_SHARE = 0.5


def stackCount(chambers: int) -> int:
    return max(PER_CHAMBER, PER_CHAMBER * max(1, chambers))


# what a run's worth of stacks turns out to be
def roll(count: int) -> List[Gatherable]:
    if count <= 0:
        return []
    weights = [g.weight for g in GATHERABLES]
    return random.choices(GATHERABLES, weights=weights, k=count)


def rewardCount(partySize: int) -> int:
    extra = max(0, partySize - 1) * REWARD_STACKS_PER_EXTRA_FAIRY
    return min(REWARD_MAX_STACKS, REWARD_BASE_STACKS + extra)


# biome stacks are counted first so even a short pile has some
def rollReward(count: int, biomeItem: Gatherable) -> List[Gatherable]:
    if count <= 0:
        return []
    biome = max(1, round(count * REWARD_BIOME_SHARE))
    pile = [biomeItem] * min(biome, count) + roll(count - biome)
    random.shuffle(pile)
    return pile
