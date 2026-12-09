from classes.RewardParcel import RewardParcel
from events.common import EventContext, template_env
from shared.functions import hashkey

env = template_env()

OMIKUJI_TIERS = {
    5: 'Great Blessing (大吉)',
    4: 'Blessing (吉)',
    3: 'Modest Blessing (中吉)',
    2: 'Small Blessing (小吉)',
    1: 'Future Blessing (末吉)',
    0: 'Misfortune (凶)',
}

#By original event id
OMIKUJI_SEASONS = [809, 820]
COOKING_SEASONS = [832]

TIER_NAMES = {
    851: {4: 'Thermite White', 3: 'Thermite Pink', 2: 'Era', 1: 'Stanag', 0: 'Silver Plate'}, #851, names are in English on card graphics
}

#Events whose result images have text, which the client names with the language (_Jp)
LOCALIZED_IMAGES = [851]


class FortuneTier:
    def __init__(self, wiki_title: str, entries: list[dict]):
        self.wiki_title = wiki_title
        self.entries = entries
        self.total_prob = sum(x['Prob'] for x in entries)
        self.total_modifier = sum(x['ProbModifyValue'] for x in entries)
        self.total_mod_limit = sum(x['ProbModifyLimit'] for x in entries)


def tier_name(grade: int, entries: list[dict], names: dict[int, str]) -> str:
    """The grade's name in names, else the name all its results share, else its number."""
    shared = {x['name'] for x in entries}
    return names.get(grade) or (shared.pop() if len(shared) == 1 else '') or f"Grade {grade}"


def get_mode_fortunegachashop(ctx: EventContext, season_id: int) -> str:
    data = ctx.data
    event_id = ctx.season_data['jp'].event_content_season[(season_id, 'FortuneGachaShop')]['OriginalEventContentId']
    omikuji = event_id in OMIKUJI_SEASONS
    shop_params = data.event_content_fortune_gacha_modify[season_id][0]

    localized_title = data.localization[hashkey(shop_params['TitleLocalizeKey'])]
    if 'En' not in localized_title: ctx.missing_localization.add_entry(localized_title)
    title = localized_title.get('En') or localized_title['Jp']
    wikitext = {'title':f"=={title}==", 'table':''}

    fortune_gacha = [dict(x) for x in data.event_content_fortune_gacha_shop[season_id]]
    grades = {}
    for box in fortune_gacha:
        fortune_gacha_group = data.event_content_fortune_gacha[box['FortuneGachaGroupId']]
        localization = data.etc_localization[fortune_gacha_group['LocalizeEtcId']]
        if '' in (localization.get('NameEn', ''), localization.get('DescriptionEn', '')):
            ctx.missing_etc_localization.add_entry(localization)

        box['localization'] = localization
        box['name'] = localization.get('NameEn') or localization.get('NameJp', '')
        box['icon'] = fortune_gacha_group['IconPath'].rsplit('/',1)[-1]
        box['rewards'] = [RewardParcel(parcel_type, parcel_id, amount, 10000, data=data, wiki_card=ctx.wiki_card)
                          for parcel_type, parcel_id, amount in zip(box['RewardParcelType'], box['RewardParcelId'], box['RewardParcelAmount'])]

        grades.setdefault(box['Grade'], []).append(box)

    cost_good = data.goods[fortune_gacha[0]['CostGoodsId']]
    wiki_price = ctx.wiki_card('Item', cost_good['ConsumeParcelId'][0], quantity = cost_good['ConsumeParcelAmount'][0])

    if event_id in COOKING_SEASONS:
        tiers = [FortuneTier(f"Grade {grade}", boxes) for grade, boxes in grades.items()]
        wikitext['table'] = env.get_template('template_fortunegacha_cooking.txt').render(fortune_tiers=tiers, shop_params=shop_params, wiki_price=wiki_price)
    else:
        names = OMIKUJI_TIERS if omikuji else TIER_NAMES.get(event_id, {})
        tiers = {grade: FortuneTier(tier_name(grade, boxes, names), boxes) for grade, boxes in sorted(grades.items(), reverse=True)}
        suffix = '_Jp' if event_id in LOCALIZED_IMAGES else ''
        gallery = [] if omikuji else list(dict.fromkeys(x['icon'] + suffix for tier in tiers.values() for x in tier.entries))
        wikitext['table'] = env.get_template('template_fortunegacha.txt').render(title=title, omikuji=omikuji, gallery=gallery, fortune_tiers=tiers.values(),
                                                                                  target=tiers[shop_params['TargetGrade']], shop_params=shop_params, wiki_price=wiki_price)

    return '\n'.join(wikitext.values())
