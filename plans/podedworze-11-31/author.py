"""Builds public/projects/podedworze-11-31.json, traced by hand from the developer's raster plan (plan.jpg).

The plan is a JPEG, so the extractor cannot read it; every coordinate below is a plan.jpg pixel, converted with the
scale fitted to the plan's dimension lines (341.5, 294, 272, 361.5, 320.5, 427.5 and 339 cm).

Run from the repository root: python plans/podedworze-11-31/author.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.plan_extract.apartment import serialize  # noqa: E402
from tools.plan_extract.geometry import polygon_area  # noqa: E402
from tools.plan_extract.lamps import pendant_lamps  # noqa: E402

ID = 'podedworze-11-31'
PLAN = Path(__file__).with_name('plan.jpg')
OUTPUT = ROOT / 'public' / 'projects' / f'{ID}.json'
PLAN_IMAGE = f'projects/{ID}/pietro-1.png'
PLAN_CROP = (130, 20, 1690, 1270)

PX_PER_METRE = 83.7
ORIGIN = (150, 30)
FLOOR = 'pietro-1'
HEIGHT = 2.7
PAINT = 'paint-white'
WOOD = 'wood-oak-natural'
TILES = 'tile-grey-concrete'

LISTED_AREAS = {
    'room-przedpokoj': 13.88, 'room-pokoj-dzienny-2': 25.79, 'room-pokoj-3': 12.19, 'room-pokoj-4': 10.62,
    'room-pokoj-5': 9.00, 'room-wc': 1.92, 'room-pokoj-dzienny-7': 24.31, 'room-lazienka': 4.91,
}


def m(value: float) -> float:
    metres = round(value / PX_PER_METRE, 3)
    return int(metres) if metres == int(metres) else metres


def pt(x: float, y: float) -> list[float]:
    return [m(x - ORIGIN[0]), m(y - ORIGIN[1])]


# id: (start px, end px, thickness m)
WALLS = {
    'w-north': ((226, 581), (874, 581), 0.24),
    'w-corridor-east': ((874, 581), (874, 753), 0.24),
    'w-entrance-south': ((874, 753), (1146, 753), 0.24),
    'w-entrance-east': ((1146, 595), (1146, 753), 0.24),
    'w-hall-north': ((1146, 595), (1338, 595), 0.24),
    'w-living-west': ((1338, 595), (1338, 181), 0.24),
    'w-living-north': ((1338, 181), (1660, 181), 0.24),
    'w-living-east': ((1660, 181), (1660, 791), 0.24),
    'w-kitchen-south': ((1660, 791), (1393, 791), 0.24),
    'w-room-5-east': ((1393, 737), (1393, 1155), 0.24),
    'w-south-east': ((1393, 1155), (1035, 1155), 0.4),
    'w-bay-east': ((1035, 1155), (1035, 1240), 0.12),
    'w-bay-south': ((1035, 1240), (737, 1240), 0.29),
    'w-bay-west': ((737, 1240), (737, 1155), 0.12),
    'w-south-west': ((737, 1155), (170, 1155), 0.4),
    'w-west': ((170, 1155), (170, 833), 0.4),
    'w-loggia-south': ((170, 833), (350, 833), 0.12),
    'w-loggia-east': ((350, 833), (350, 581), 0.12),
    'w-balcony-pier': ((1385, 40), (1385, 181), 0.84),
    'w-room-2-east': ((615, 581), (615, 868), 0.12),
    'w-room-2-3': ((595, 868), (595, 1155), 0.1),
    'w-bathroom-south': ((615, 758), (874, 758), 0.12),
    'w-hall-south': ((595, 868), (1146, 868), 0.1),
    'w-closet-west': ((822, 868), (822, 918), 0.08),
    'w-closet-east': ((960, 868), (960, 918), 0.08),
    'w-closet-south': ((822, 918), (960, 918), 0.08),
    'w-room-3-4': ((886, 918), (886, 1240), 0.1),
    'w-room-4-5': ((1146, 868), (1146, 1155), 0.24),
    'w-room-5-north': ((1146, 868), (1246, 868), 0.1),
    'w-wc-west': ((1246, 737), (1246, 868), 0.1),
    'w-wc-north': ((1246, 737), (1393, 737), 0.12),
    'w-wc-south': ((1246, 850), (1393, 850), 0.12),
    'w-shaft-bathroom': ((615, 618), (711, 618), 0.66),
    'w-shaft-kitchen': ((1384, 756), (1460, 756), 0.6),
    'w-shaft-living': ((1625, 539), (1625, 617), 0.6),
}

GLAZED = {'kind': 'window', 'height': 2.2, 'sillHeight': 0}
WINDOW = {'kind': 'window', 'height': 1.5, 'sillHeight': 0.85}


def door(hinge: str, opens_to: str, width: float = 0.8) -> dict:
    return {'kind': 'door', 'width': width, 'height': 2.02, 'sillHeight': 0, 'door': {'hinge': hinge, 'opensTo': opens_to}}


def along(wall_id: str, px: float) -> float:
    """Distance in metres from the wall's start to the plan coordinate px measured along the wall's axis."""
    (x0, y0), (x1, y1), _ = WALLS[wall_id]
    return abs(px - (x0 if y0 == y1 else y0)) / PX_PER_METRE


def centred(opening_id: str, wall_id: str, centre_px: float, spec: dict) -> dict:
    return {'id': opening_id, 'wallId': wall_id,
            'offset': round(along(wall_id, centre_px) - spec['width'] / 2, 3), **spec}


def spanning(opening_id: str, wall_id: str, a_px: float, b_px: float, spec: dict) -> dict:
    near, far = sorted((along(wall_id, a_px), along(wall_id, b_px)))
    return {'id': opening_id, 'wallId': wall_id, 'offset': round(near, 3), 'width': round(far - near, 3), **spec}


OPENINGS = [
    centred('door-entrance-west', 'w-entrance-south', 928.5, door('end', 'right', 0.9)),
    centred('door-entrance-east', 'w-entrance-east', 654.5, door('start', 'left', 0.9)),
    centred('door-bathroom', 'w-bathroom-south', 768, door('start', 'right')),
    centred('door-room-2', 'w-room-2-east', 817, door('end', 'right')),
    centred('door-room-3', 'w-hall-south', 772, door('end', 'right')),
    spanning('closet-hall', 'w-hall-south', 826, 956, {'kind': 'door', 'height': 2.4, 'sillHeight': 0}),
    centred('door-room-4', 'w-hall-south', 1009.5, door('start', 'right')),
    centred('door-room-5', 'w-room-5-north', 1197.5, door('end', 'right')),
    centred('door-wc', 'w-wc-west', 784, door('start', 'right')),
    spanning('window-living-balcony', 'w-living-north', 1420, 1646, GLAZED),
    spanning('window-loggia-east', 'w-loggia-east', 827, 614, GLAZED),
    spanning('window-loggia-south', 'w-loggia-south', 190, 344, GLAZED),
    spanning('window-room-2-balcony', 'w-south-west', 352, 481, GLAZED),
    spanning('window-room-3', 'w-bay-west', 1226, 1172, GLAZED),
    spanning('window-room-4', 'w-bay-east', 1172, 1226, GLAZED),
    spanning('window-room-5', 'w-south-east', 1193, 1320, WINDOW),
]


def room(room_id: str, name: str, points: list[tuple[float, float]], material: str = WOOD,
         outdoor: bool = False) -> dict:
    result = {'id': room_id, 'name': name, 'polygon': [pt(x, y) for x, y in points], 'floorMaterial': material}
    return {**result, 'outdoor': True} if outdoor else result


ROOMS = [
    room('room-przedpokoj', 'Hall',
         [(621, 763), (1156, 763), (1156, 605), (1348, 605), (1348, 731), (1241, 731), (1241, 864), (956, 864),
          (956, 914), (826, 914), (826, 864), (621, 864)]),
    room('room-pokoj-dzienny-2', 'Day room',
         [(356, 591), (609, 591), (609, 873), (590, 873), (590, 1138), (186, 1138), (186, 839), (356, 839)]),
    room('room-pokoj-3', 'Room 3',
         [(600, 873), (818, 873), (818, 923), (881, 923), (881, 1228), (743, 1228), (743, 1138), (600, 1138)]),
    room('room-pokoj-4', 'Room 4',
         [(891, 923), (955, 923), (955, 873), (1136, 873), (1136, 1138), (1029, 1138), (1029, 1228), (891, 1228)]),
    room('room-pokoj-5', 'Room 5',
         [(1156, 873), (1251, 873), (1251, 856), (1383, 856), (1383, 1138), (1156, 1138)]),
    room('room-wc', 'WC', [(1251, 743), (1383, 743), (1383, 844), (1251, 844)], TILES),
    room('room-pokoj-dzienny-7', 'Living room with kitchenette',
         [(1348, 191), (1650, 191), (1650, 539), (1600, 539), (1600, 617), (1650, 617), (1650, 781), (1460, 781),
          (1460, 731), (1348, 731)]),
    room('room-lazienka', 'Bathroom',
         [(711, 591), (864, 591), (864, 752), (621, 752), (621, 647), (711, 647)], TILES),
    room('room-loggia', 'Balcony', [(215, 591), (344, 591), (344, 827), (158, 827), (158, 690), (215, 625)], TILES,
         outdoor=True),
    room('room-balkon-south', 'Balcony', [(158, 1175), (726, 1175), (726, 1250), (158, 1250)], TILES, outdoor=True),
    room('room-balkon-north', 'Balcony', [(1427, 34), (1668, 34), (1668, 169), (1427, 169)], TILES, outdoor=True),
]

RAILINGS = [
    {'id': 'railing-loggia', 'points': [pt(218, 593), pt(218, 626), pt(161, 692), pt(161, 825)]},
    {'id': 'railing-balkon-south', 'points': [pt(161, 1175), pt(161, 1247), pt(723, 1247), pt(723, 1175)]},
    {'id': 'railing-balkon-north', 'points': [pt(1430, 37), pt(1665, 37), pt(1665, 169)]},
]


def item(item_id: str, type_id: str, x: float, y: float, rotation: float = 0, elevation: float = 0,
         **params: float) -> dict:
    placed = {'id': item_id, 'type': type_id, 'position': pt(x, y), 'rotation': rotation, 'params': params,
              'materials': {}}
    return {**placed, 'elevation': elevation} if elevation else placed


SIDE_TABLE = {'width': 0.45, 'depth': 0.45, 'height': 0.5}
ARMCHAIR = {'width': 0.8, 'depth': 0.8, 'height': 0.8}

FURNITURE = [
    item('bed-room-2', 'bed', 271, 1018, 90, width=1.4, length=2.0),
    item('nightstand-room-2-n', 'table', 205, 938, **SIDE_TABLE),
    item('nightstand-room-2-s', 'table', 205, 1097, **SIDE_TABLE),
    item('desk-room-2-w', 'desk', 455, 612, width=1.2, depth=0.5),
    item('desk-room-2-e', 'desk', 555, 612, width=1.2, depth=0.5),
    item('chair-room-2-w', 'chair', 455, 650, 180),
    item('chair-room-2-e', 'chair', 555, 650, 180),
    item('wardrobe-room-2', 'wardrobe', 565, 1001, -90, width=3.2, depth=0.6, doors=4),
    item('armchair-room-2-n', 'sofa', 490, 905, -45, **ARMCHAIR),
    item('armchair-room-2-s', 'sofa', 455, 1024, 180, **ARMCHAIR),
    item('side-table-room-2', 'table', 455, 957, **SIDE_TABLE),
    item('wardrobe-room-3', 'wardrobe', 667, 897, width=1.6, depth=0.55, doors=2),
    item('bed-room-3', 'bed', 638, 1052, 180, width=0.9, length=2.0),
    item('desk-room-3', 'desk', 853, 1053, -90, width=1.2, depth=0.6),
    item('chair-room-3', 'chair', 810, 1053, 90),
    item('armchair-room-3', 'sofa', 852, 1180, -90, **ARMCHAIR),
    item('side-table-room-3', 'table', 785, 1180, **SIDE_TABLE),
    item('wardrobe-room-4', 'wardrobe', 1090, 897, width=1.05, depth=0.55, doors=2),
    item('bed-room-4', 'bed', 1098, 1052, 180, width=0.9, length=2.0),
    item('desk-room-4', 'desk', 920, 1053, 90, width=1.2, depth=0.6),
    item('chair-room-4', 'chair', 963, 1053, -90),
    item('armchair-room-4', 'sofa', 920, 1180, 90, **ARMCHAIR),
    item('side-table-room-4', 'table', 990, 1180, **SIDE_TABLE),
    item('wardrobe-room-5', 'wardrobe', 1314, 880, width=1.6, depth=0.55, doors=2),
    item('bed-room-5', 'bed', 1344, 1054, 180, width=0.9, length=2.0),
    item('desk-room-5', 'desk', 1203, 1112, 180, width=1.1, depth=0.6),
    item('chair-room-5', 'chair', 1203, 1070),
    item('bathtub-bathroom', 'bathtub', 835, 657, 90, width=1.6, depth=0.7),
    item('toilet-bathroom', 'toilet', 748, 620),
    item('washbasin-bathroom', 'washbasin', 705, 735, 180, width=0.55, depth=0.4),
    item('washer-bathroom', 'washing-machine', 648, 690, 90),
    item('toilet-wc', 'toilet', 1358, 796, -90),
    item('washbasin-wc', 'washbasin', 1283, 832, 180, width=0.45, depth=0.3),
    item('wardrobe-hall-closet', 'wardrobe', 891, 890, 180, width=1.55, depth=0.6, doors=2),
    item('wardrobe-hall-east', 'wardrobe', 1350, 706, 180, width=2.6, depth=0.6, doors=4),
    item('sofa-living', 'sofa', 1620, 333, -90, width=1.9, depth=0.75),
    item('armchair-living', 'sofa', 1535, 232, 0, **ARMCHAIR),
    item('coffee-table-living', 'table', 1545, 310, width=0.6, depth=0.6, height=0.45),
    item('tv-living', 'tv-unit', 1372, 305, 90, width=1.2, depth=0.4),
    item('table-living', 'table', 1449, 442, width=1.9, depth=0.8),
    *[item(f'chair-living-n{i}', 'chair', x, 405) for i, x in enumerate((1396, 1446, 1496), 1)],
    *[item(f'chair-living-s{i}', 'chair', x, 480, 180) for i, x in enumerate((1396, 1446, 1496), 1)],
    item('island-living', 'kitchen-counter', 1542, 593, width=1.3, depth=0.6),
    *[item(f'stool-living-{i}', 'chair', x, 553, seatHeight=0.75, height=1.0) for i, x in enumerate((1513, 1568), 1)],
    item('counter-east', 'kitchen-counter', 1625, 699, -90, width=1.96, hobOffset=0.36, sinkOffset=1.0),
    item('counter-south', 'kitchen-counter', 1555, 756, 180, width=1.08),
    item('fridge-kitchen', 'fridge', 1485, 755, 180),
    item('hood-kitchen', 'cooker-hood', 1630, 647, -90, 1.55, chimney=1.07),
    item('wall-cabinets-east', 'wall-cabinet', 1635.4, 728.5, -90, 1.45, width=1.25),
    item('wall-cabinets-south', 'wall-cabinet', 1565, 766.4, 180, 1.45, width=1.31),
]

VARIANTS = [
    {'id': 'warm-living', 'name': 'Walnut living room',
     'description': 'Walnut floor and sage kitchen fronts in the living room with the kitchenette.',
     'changes': [
         {'op': 'update', 'id': 'room-pokoj-dzienny-7', 'set': {'floorMaterial': 'wood-walnut'}},
         *({'op': 'update', 'id': unit, 'set': {'materials': {'fronts': 'paint-sage'}}}
           for unit in ('counter-east', 'counter-south', 'island-living', 'wall-cabinets-east',
                        'wall-cabinets-south')),
     ]},
]


def write_plan_image() -> dict:
    target = ROOT / 'public' / PLAN_IMAGE
    target.parent.mkdir(parents=True, exist_ok=True)
    Image.open(PLAN).convert('RGB').crop(PLAN_CROP).save(target, optimize=True)
    x0, y0, x1, y1 = PLAN_CROP
    return {'src': PLAN_IMAGE, 'bounds': [*pt(x0, y0), *pt(x1, y1)]}


def author() -> dict:
    floor = {
        'id': FLOOR,
        'name': 'First floor',
        'elevation': 0,
        'height': HEIGHT,
        'walls': [{'id': wall_id, 'start': pt(*start), 'end': pt(*end), 'thickness': thickness,
                   'materials': {'left': PAINT, 'right': PAINT}}
                  for wall_id, (start, end, thickness) in WALLS.items()],
        'openings': OPENINGS,
        'rooms': ROOMS,
        'furniture': FURNITURE,
        'railings': RAILINGS,
        'planImage': write_plan_image(),
    }
    floor['furniture'] = FURNITURE + pendant_lamps(floor)
    return {
        'schemaVersion': 1,
        'id': ID,
        'name': 'Podedworze 11 – Mieszkanie nr 31',
        'north': 213,
        'location': {'latitude': 50.033, 'longitude': 19.997, 'timeZone': 'Europe/Warsaw'},
        'floors': [floor],
        'variants': VARIANTS,
    }


def report(apartment: dict) -> None:
    total = 0.0
    for room_ in apartment['floors'][0]['rooms']:
        area = polygon_area([tuple(p) for p in room_['polygon']])
        listed = LISTED_AREAS.get(room_['id'])
        if listed is None:
            print(f"{room_['id']:22} {area:6.2f}")
            continue
        total += area
        print(f"{room_['id']:22} {area:6.2f} / {listed:6.2f} listed {(area / listed - 1) * 100:+.1f}%")
    print(f"{'indoor total':22} {total:6.2f} / {sum(LISTED_AREAS.values()):6.2f} listed")


if __name__ == '__main__':
    result = author()
    report(result)
    OUTPUT.write_text(serialize(result), encoding='utf-8', newline='\n')
    print(f'wrote {OUTPUT}')
