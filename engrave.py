import os
import re
import argparse
from collections import Counter
from typing import NamedTuple

from jinja2 import Environment, FileSystemLoader

import shared.functions
from data import load_data, load_engrave_data, BlueArchiveData, BlueArchiveEngraveData
from classes.Character import Character
from classes.Engrave import Engrave, engrave_nodes, stat_name, stat_value, translate
from shared.MissingTranslations import MissingTranslations
from shared.standard_dictionaries import build_characters
from tactical_relay import STAGE_NAMES

missing_localization = MissingTranslations("translation/missing/LocalizeExcelTable.json")


#Node grades of each kind of level, by the LocalizeExcelTable key of its name, in the order the wiki's icons number them
KINDS = {741122841: ('Start', 'Normal'), 468645506: ('Rare',), 739426645: ('Unique',), 3305191911: ('KeyStone',)}

ROLES = ['Attacker', 'Tank', 'Healer', 'Support', 'Tactical Support']

#The terrain affinity that goes with a terrain's damage bonus
TERRAINS = {'AddStreetTerrainFactor_Base': 'StreetBattleAdaptation', 'AddOutdoorTerrainFactor_Base': 'OutdoorBattleAdaptation', 'AddIndoorTerrainFactor_Base': 'IndoorBattleAdaptation'}
AFFINITIES = ['D', 'C', 'B', 'A', 'S', 'SS']


class EngraveContext(NamedTuple):
    """The loaded game data and the students."""
    data: BlueArchiveData
    engrave: BlueArchiveEngraveData
    characters: dict[int, Character]


env = Environment(loader=FileSystemLoader(os.path.dirname(__file__)))


def generate(ctx: EngraveContext, outdir: str):
    path = levels(ctx)

    wikitext = env.get_template('templates/template_engrave.txt').render(
        unlock = unlock(ctx),
        levels = path,
        kinds = kinds(ctx, path),
        costs = costs(ctx, path),
        materials = materials(ctx),
        bonuses = bonuses(ctx),
        ex_skill_students = ex_skill_students(ctx, path),
        achievements = achievements(ctx),
        unique_quotes = sum(bool(x.engrave.levels[-1].quote_jp) for x in ctx.characters.values()),
    )

    os.makedirs(os.path.join(outdir, 'modes'), exist_ok=True)
    with open(os.path.join(outdir, 'modes', 'Mindscape_Bloom.txt'), 'w', encoding="utf8") as f:
        f.write(wikitext)


def unlock(ctx: EngraveContext) -> str:
    """The mission that opens the system."""
    stage = ctx.data.campaign_stages[ctx.engrave.open_condition['Engrave']['CampaignStageId']] #CHAPTER05_Normal_Main_Stage05
    return f"{int(stage['Name'].split('_')[0].removeprefix('CHAPTER'))}-{stage['StageNumber']}"


def levels(ctx: EngraveContext) -> list[dict]:
    """The levels, which every student's path has alike: stage, kind, theme and quotes. The last level's quotes are the students' own, so it has none here."""
    table = []
    for number, nodes in enumerate(zip(*(engrave_nodes(x, ctx.data) for x in ctx.characters), strict=True), 1):
        #A theme has a key for each of the level's quotes
        variants = list(dict.fromkeys((x['EngraveStage'], kind(x), localized(ctx, x['NodeName'])) for x in nodes))
        if len(variants) > 1: print(f"Level {number} isn't the same on every path, the page shows the first one of {variants}")
        stage, node_kind, theme = variants[0]
        info = ctx.data.engrave_info[stage]
        table.append({
            'number': number,
            'stage': localized(ctx, info['StageName']),
            'kind': node_kind,
            'icon': f"[[File:Engrave_NodeIcon_{info['Id']}_{list(KINDS).index(node_kind) + 1}.svg|28px|link=|{translate(node_kind, ctx.data)}]]",
            'theme': theme,
            'quotes': [quote(ctx, x) for x in dict.fromkeys(x['NodeDescription'] for x in nodes)] if nodes[0]['NodeType'] != 'Special' else [],
        })

    odd = [x['number'] for x in table[:-1] if [bool(quote['student']) for quote in x['quotes']] != ([True, True] if x['number'] <= 30 else [False])]
    if odd: print(f"The quotes of levels {odd} are signed otherwise than the page says")
    return table


def quote(ctx: EngraveContext, key: int) -> dict:
    """A quote in both languages. The signature links the student's page, which goes by the given name."""
    en, jp = localized(ctx, key)
    text, student = re.subn(r'\n~(.+ (\S+))~$', r'\n~[[\2|\1]]~', en)
    return {'en': shared.functions.nl2br(text), 'jp': shared.functions.nl2br(jp), 'student': student}


def kinds(ctx: EngraveContext, path: list[dict]) -> list[dict]:
    """The kinds of levels with their icons, one a stage, and the levels of each, the last aside."""
    return [{
        'name': localized(ctx, x),
        'icons': list(dict.fromkeys(level['icon'] for level in path if level['kind'] == x)),
        'levels': [level['number'] for level in path[:-1] if level['kind'] == x],
    } for x in KINDS]


def costs(ctx: EngraveContext, path: list[dict]) -> dict:
    """The cost of each stage, of the three together and of the last level by kind of material. It's the same for every student, which the run checks."""
    *path, last = path
    groups = [(stage, [x['number'] for x in path if x['stage'] == stage]) for stage in dict.fromkeys(x['stage'] for x in path)]
    groups += [(('Total', None), [x['number'] for x in path]), (last['theme'], [last['number']])]

    rows = []
    for name, numbers in groups:
        amounts = [cost(x.engrave.levels[numbers[0] - 1:numbers[-1]]) for x in ctx.characters.values()]
        if any(x != amounts[0] for x in amounts): print(f"The cost of levels {numbers[0]} to {numbers[-1]} depends on the student, the page shows the first one's")
        rows.append({'name': name, 'levels': '–'.join(str(x) for x in dict.fromkeys((numbers[0], numbers[-1]))), 'amounts': {x: number(amount) for x, amount in amounts[0].items()}})

    #Credits come last
    return {'materials': sorted(dict.fromkeys(x for row in rows for x in row['amounts']), key=lambda x: x == 'Credits'), 'rows': rows}


def cost(levels: list) -> Counter:
    """The materials of levels by kind, which is the name without the color or the student: Worry Note (Red), Haruna's Eleph"""
    amounts = Counter()
    for name, amount in (x for level in levels for x in level.materials):
        amounts['Eleph' if name.endswith(' Eleph') else name.partition(' (')[0]] += amount
    return amounts


def materials(ctx: EngraveContext) -> list[tuple[str, str, list[str]]]:
    """The materials of each attack type's students, and the stage of the Virtual Aptitude Test giving them."""
    table = []
    for type, key in STAGE_NAMES.items():
        attack_type = shared.functions.damage_type(type)
        paths = [x.engrave.levels[:-1] for x in ctx.characters.values() if x.damage_type == attack_type]
        table.append((attack_type, translate(key, ctx.data), list(dict.fromkeys(name for path in paths for level in path for name, _ in level.materials if name != 'Credits'))))

    return table


def bonuses(ctx: EngraveContext) -> list[tuple[str, list[list[str]]]]:
    """What all levels but the last give together, by role and kind of level: the range among the role's students, the most common bonus first."""
    amounts = {}
    for id, character in ctx.characters.items():
        totals = Counter()
        for node in engrave_nodes(id, ctx.data)[:-1]:
            for stat_type, value in zip(node['StatType'], node['StatValue']): totals[(kind(node), stat_type)] += value

        for (x, stat_type), value in totals.items(): amounts.setdefault((character.role, x), {}).setdefault(stat_type, []).append(value)

        affinities = {x: AFFINITIES.index(ctx.data.characters_stats[id][adaptation]) for x, adaptation in TERRAINS.items()}
        if any(affinities[x] < max(affinities.values()) for _, x in totals if x in TERRAINS): print(f"{character.wiki_name} has a damage bonus for another terrain than their best, unlike what the page says")

    return [(role, [[bonus(ctx, *x) for x in sorted(amounts[(role, kind)].items(), key=lambda x: -len(x[1]))] for kind in KINDS]) for role in ROLES]


def bonus(ctx: EngraveContext, stat_type: str, values: list[int]) -> str:
    """A bonus and its range: Attack +3.3–5%"""
    low, high = (x if isinstance(x, str) else number(x) for x in (stat_value(stat_type, end(values), ctx.data) for end in (min, max)))
    amount = high if low == high else f"{low.removesuffix('%')}–{high}"
    return f"{stat_name(stat_type, ctx.data)} +{amount}"


def ex_skill_students(ctx: EngraveContext, path: list[dict]) -> list[str]:
    """The students who can unlock the last level."""
    students = [x.wiki_name for x in ctx.characters.values() if x.engrave.max_level == len(path)]
    if len(students) > 4: print(f"{len(students)} students can unlock level {len(path)}, more than the initial batch the page speaks of")
    return students


def achievements(ctx: EngraveContext) -> dict:
    """The achievements of unlocking levels: the numbers of levels each reward is for, and what they give in all."""
    missions = sorted(ctx.engrave.missions, key=lambda x: x['CompleteConditionCount'])
    counts, totals = {}, Counter()
    for x in missions:
        rewards = list(zip(x['MissionRewardParcelType'], x['MissionRewardParcelId'], x['MissionRewardAmount']))
        counts.setdefault(cards(ctx, rewards), []).append(x['CompleteConditionCount'])
        for type, id, amount in rewards: totals[(type, id)] += amount

    return {
        'count': len(missions),
        'rewards': [(reward, steps(x)) for reward, x in counts.items()],
        'total': cards(ctx, [(*x, amount) for x, amount in totals.items()]),
    }


def cards(ctx: EngraveContext, rewards: list[tuple[str, int, int]]) -> str:
    return ' '.join(shared.functions.wiki_card(type, id, ctx.data, ctx.characters, None, None, None, quantity=amount) for type, id, amount in rewards)


def steps(counts: list[int]) -> list[str]:
    """Numbers as text, long runs of even steps as one: every 100 from 200 to 1 000"""
    result = []
    while counts:
        run = next((i for i in range(2, len(counts)) if counts[i] - counts[i - 1] != counts[1] - counts[0]), len(counts))
        if run < 6: run = 1
        result.append(f"every {number(counts[1] - counts[0])} from {number(counts[0])} to {number(counts[run - 1])}" if run > 1 else number(counts[0]))
        counts = counts[run:]

    return result


def kind(node: dict) -> int:
    return next(x for x, grades in KINDS.items() if node['GradeType'] in grades)


def number(amount: int) -> str:
    """A number with its thousands apart, on one line"""
    return shared.functions.format_thousands(amount).replace(' ', '&nbsp;')


def localized(ctx: EngraveContext, key: int) -> tuple[str, str]:
    """A LocalizeExcelTable text in English and Japanese"""
    return translate(key, ctx.data), ctx.data.localization[key]['Jp']


def init(args: dict) -> EngraveContext:
    data = load_data(args['data_primary'], args['data_secondary'], args['translation'])
    characters = build_characters(data)
    Engrave.missing_localization = missing_localization

    return EngraveContext(
        data = data,
        engrave = load_engrave_data(args['data_primary']),
        characters = characters,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('-data_primary',    metavar='DIR', default='../ba-data/jp',     help='Fullest (JP) game version data')
    parser.add_argument('-data_secondary',  metavar='DIR', default='../ba-data/global', help='Secondary (Global) version data to include localisation from')
    parser.add_argument('-translation',     metavar='DIR', default='../bluearchivewiki/translation', help='Additional translations directory')
    parser.add_argument('-outdir',          metavar='DIR', default='out', help='Output directory')

    args = vars(parser.parse_args())
    print(args)

    ctx = init(args)
    generate(ctx, args['outdir'])
    missing_localization.write()


if __name__ == '__main__':
    main()
