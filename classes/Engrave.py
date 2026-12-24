from classes.Gear import get_recipe_materials
from shared.functions import hashkey
from shared.MissingTranslations import MissingTranslations

EX_SKILL_MAX_LEVEL = 5


class Engrave(object):
    """Mindscape Bloom (深層相談): one level per node of the character's tree"""
    missing_localization: MissingTranslations | None = None   # set by Character.from_data

    def __init__(self, levels, max_level, ex_skill_max_level):
        self.levels = levels
        self.max_level = max_level
        self.ex_skill_max_level = ex_skill_max_level

    @classmethod
    def from_data(cls, character_id, data):
        character_engrave = data.character_engrave[character_id]
        nodes = engrave_nodes(character_id, data)
        attainable = [x for x in nodes if x['IsUnlock'] or character_engrave['UnlockAllNode']]
        ex_skill_upgrade = sum(value for x in attainable for stat_type, value in zip(x['StatType'], x['StatValue']) if stat_type == 'ExSkillUpgrade')

        return cls(
            [EngraveLevel.from_data(x, data) for x in nodes],
            len(attainable),
            EX_SKILL_MAX_LEVEL + ex_skill_upgrade
        )


class EngraveLevel(object):
    def __init__(self, stage, title, stats, materials, quote_en, quote_jp):
        self.stage = stage
        self.title = title
        self.stats = stats
        self.materials = materials
        self.quote_en = quote_en
        self.quote_jp = quote_jp

    @property
    def bonus(self):
        return ', '.join(f'{name} +{value}' for name, value in self.stats)

    @classmethod
    def from_data(cls, node, data):
        #every node has a quote, only the last one's is shown
        quote = node['NodeType'] == 'Special' and data.localization.get(node['NodeDescription']) or None

        return cls(
            translate(data.engrave_info[node['EngraveStage']]['StageName'], data),
            translate(node['NodeName'], data),
            [(stat_name(stat_type, data), stat_value(stat_type, value, data)) for stat_type, value in zip(node['StatType'], node['StatValue'])],
            list(get_recipe_materials(node['Recipe'], data)),
            quote and translate(node['NodeDescription'], data).replace('\n', '<br>'),
            quote and quote['Jp'].replace('\n', '<br>')
        )


def engrave_nodes(character_id, data):
    """The nodes of the character's tree, by level"""
    return sorted(data.engrave_tree[data.character_engrave[character_id]['NodeTreeId']], key=lambda x: (x['NodeType'] == 'Special', x['NodeIndex']))


def translate(key, data):
    localized = data.localization[key]
    if not localized.get('En') and Engrave.missing_localization: Engrave.missing_localization.add_entry(localized)
    return localized.get('En') or localized['Jp']


def stat_name(stat_type, data):
    return 'EX Skill maximum level' if stat_type == 'ExSkillUpgrade' else translate(hashkey(f'EQUIPOPTION_{stat_type}'), data)


def stat_value(stat_type, value, data):
    """Coefficients and the stats listed as percentages are in 1/100 of a percent"""
    is_percent = stat_type.endswith('_Coefficient') or data.equipment_stats_detail.get(stat_type, {}).get('IsStatsPercent')
    return f'{value / 100:g}%' if is_percent else value
