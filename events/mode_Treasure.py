from typing import NamedTuple

import shared.functions
from events.common import EventContext, template_env

env = template_env()


class TreasureReward(NamedTuple):
    """A treasure hidden on a round's board, with its name and reward cards resolved."""
    name_en: str
    width: int
    height: int
    image: str
    cards: list[str]

    def wikitext_items(self) -> list[str]:
        return self.cards


def parse_treasure(ctx: EventContext, treasure: dict) -> TreasureReward:
    return TreasureReward(
        treasure_name(ctx, treasure),
        treasure['CellUnderImageWidth'],
        treasure['CellUnderImageHeight'],
        treasure['CellUnderImagePath'].rsplit('/',1)[-1],
        [ctx.wiki_card(parcel_type, parcel_id, quantity=amount, text='', probability=None, block=True, size='48px')
         for parcel_type, parcel_id, amount in zip(treasure['RewardParcelType'], treasure['RewardParcelId'], treasure['RewardParcelAmount'])],
    )


def treasure_name(ctx: EventContext, treasure: dict) -> str:
    key = shared.functions.hashkey(treasure['LocalizeCodeID'])
    if key not in ctx.data.localization:
        print(f"Missing localize key {key} for treasure reward {treasure['Id']} ({treasure['LocalizeCodeID']})")
        return treasure['LocalizeCodeID']

    localization = ctx.data.localization[key]
    if 'En' not in localization: ctx.missing_localization.add_entry(localization)

    return localization.get('En') or localization.get('Jp') or treasure['LocalizeCodeID']


def goods_price(ctx: EventContext, rounds: list[dict], field: str) -> str:
    """Card with the price of the goods, if all rounds have the same one."""
    goods_ids = {x[field] for x in rounds}
    if len(goods_ids) > 1: return 'varies depending on round'
    goods = ctx.data.goods[goods_ids.pop()]
    return ctx.wiki_card('Item', goods['ConsumeParcelId'][0], quantity = goods['ConsumeParcelAmount'][0])


def get_mode_treasure(ctx: EventContext, season_id: int) -> str:
    data = ctx.data
    wikitext = {'title':'===Inventory Management===', 'rounds':''}
    treasure = data.event_content_treasure[season_id]

    rounds = [dict(x) for x in sorted(data.event_content_treasure_round[season_id], key=lambda x: x['TreasureRound'])]
    for round in rounds:
        round['treasures'] = [parse_treasure(ctx, data.event_content_treasure_reward[x]) for x in round['RewardID']]

    wiki_price = goods_price(ctx, rounds, 'CellCheckGoodsId')
    certain_open_price = goods_price(ctx, rounds, 'CertainOpenGoodsId') if treasure['IsCertainOpen'] else None

    cell_reward_ids = [x['CellRewardId'] for x in rounds]
    if len(set(cell_reward_ids)) == 1: #all rounds have the same cell reveal reward
        cell_reward = data.event_content_treasure_cell_reward[cell_reward_ids[0]]
        wiki_cell_reward = ", ".join(ctx.wiki_card(parcel_type, parcel_id, quantity=amount, probability=None)
                                     for parcel_type, parcel_id, amount in zip(cell_reward['RewardParcelType'], cell_reward['RewardParcelId'], cell_reward['RewardParcelAmount']))
    else:
        wiki_cell_reward = 'varies depending on round'

    template = env.get_template('template_treasure_rounds.txt')
    wikitext['rounds'] = template.render(rounds=rounds, loop_round=treasure['LoopRound'], wiki_price=wiki_price, wiki_cell_reward=wiki_cell_reward, certain_open_price=certain_open_price)

    return '\n'.join(wikitext.values()) + '\n'
