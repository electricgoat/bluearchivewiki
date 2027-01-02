import collections
import collections.abc
import json
import orjson
import os
import re

BlueArchiveData = collections.namedtuple(
    'BlueArchiveData',
    ['characters', 'characters_ai', 'characters_localization', 'characters_profile_change', 'characters_skills', 'characters_stats', 'characters_cafe_tags', 'stat_level_interpolation',
     'costumes',
    'skills', 'skills_localization','skill_effects_localization','skill_additional_tooltip','skill_select_ex_tooltip','translated_characters','translated_skills',
    'weapons', 'gear',
    'character_potential', 'character_potential_stat',
    'character_engrave', 'engrave_info', 'engrave_tree', 'equipment_stats_detail',
    'currencies','translated_currencies',
    'items',
    'equipment',
    'recipes', 'recipes_ingredients', 
    'favor_levels', 'favor_rewards', 
    'memory_lobby', 'scenario_modes', 'etc_localization', 'localization', 
    'character_dialog','character_dialog_event','character_dialog_aux','character_dialog_subtitle','character_dialog_battlepass','character_dialog_emoji','character_voice','character_voice_subtitle','voice_mail','voice_mail_content','voice_mail_aux',
    'levelskill','logiceffectdata','logic_effects_npc',
    'guide_mission','guide_mission_season','localize_code',
    'furniture', 'furniture_group', 'furniture_template', 'furniture_template_element', 'cafe_interaction', 
    'campaign_stages', 'campaign_stage_rewards', 'campaign_strategy_objects', 'campaign_units', 
    'week_dungeon', 'week_dungeon_reward', 'week_dungeon_open_schedule', 'week_dungeon_group_buff',
    'const_event_common', 'event_content_seasons', 'event_content_stages', 'event_content_stage_rewards', 'event_content_stage_total_rewards', 'event_content_mission', 'event_content_character_bonus', 'event_content_currency', 'event_content_shop_info', 'event_content_shop', 'event_content_location_reward', 'event_content_zone', 'event_content_box_gacha_manage', 'event_content_box_gacha_shop', 'event_content_fortune_gacha', 'event_content_fortune_gacha_modify', 'event_content_fortune_gacha_shop', 'event_content_card', 'event_content_card_shop', 'event_content_treasure', 'event_content_treasure_round', 'event_content_treasure_reward', 'event_content_treasure_cell_reward', 'event_content_collection', 'event_content_dice_race', 'event_content_dice_race_node', 'event_content_dice_race_total_reward', 'event_content_clue_search', 'event_content_clue_search_reward', 'event_content_clue_search_round', 'event_content_clue',
    'minigame_mission',
    'minigame_dream_collection_scenario', 'minigame_dream_daily_point', 'minigame_dream_ending', 'minigame_dream_ending_reward', 'minigame_dream_info', 'minigame_dream_parameter', 'minigame_dream_replay_scenario', 'minigame_dream_schedule', 'minigame_dream_schedule_result', 'minigame_dream_timeline', 'minigame_dream_voice',
    'minigame_defense_info', 'minigame_defense_stage', 'minigame_defense_character_ban', 'minigame_defense_fixed_stat', 
    'minigame_roadpuzzle_info', 'minigame_roadpuzzle_railtile', 'minigame_roadpuzzle_map', 'minigame_roadpuzzle_roadround', 'minigame_roadpuzzle_reward',
    'minigame_ccg_card', 'minigame_ccg_character', 'minigame_ccg_enemy', 'minigame_ccg_info', 'minigame_ccg_reward_card', 'minigame_ccg_reward_card_rate', 'minigame_ccg_reward_item', 'minigame_ccg_skill', 'minigame_ccg_open_dialog',
    'minigame_janken_info', 'minigame_janken_stage', 'minigame_janken_character', 'minigame_janken_character_ai', 'minigame_janken_character_skill', 'minigame_janken_equipment', 'minigame_janken_fixed_echelon', 'minigame_janken_reward_score', 'minigame_janken_reward_score_item', 'minigame_janken_voice',
    'minigame_tank_stage', 'minigame_tank_character', 'minigame_tank_level', 'minigame_tank_voice',
    'ground', 'ground_module_reward',
    'gacha_elements', 'gacha_elements_recursive', 'gacha_groups',
    'strategymaps','goods', 'stages',
    'raid_stage', 'raid_stage_reward', 'raid_stage_season_reward', 'raid_ranking_reward', 'raid_skill_description_list',
    'world_raid_stage','world_raid_stage_reward', 'world_raid_boss_group', 
    'interactive_world_raid_stage', 'interactive_world_raid_status_preset', 'interactive_world_raid_boss_group', 'interactive_world_raid_condition', 'interactive_world_raid_skill_description_list',
    'eliminate_raid_stage', 'eliminate_raid_stage_reward', 'eliminate_raid_stage_season_reward', 'eliminate_raid_ranking_reward',
    'multi_floor_raid_stage', 'multi_floor_raid_reward', 'multi_floor_raid_stat_change',
    'time_attack_dungeon', 'time_attack_dungeon_geas', 'time_attack_dungeon_reward',
    'bgm','voice','voice_spine',
    'operator',
    'field_season', 'field_world_map_zone', 'field_quest', 'field_reward', 'field_evidence', 'field_keyword', 'field_date', 'field_interaction', 'field_content_stage', 'field_content_stage_reward',
    'emblem', 'student_frame'
    ]
)

OVERWRITE_CHECK_FIELDS = (
    'Jp',
    'SkillEffectNameKR', 'SkillEffectNameJP', 'SkillEffectDescriptionKR', 'SkillEffectDescriptionJP', 'SuffixTextKR', 'SuffixTextJP',
    #'NameJp', 'DescriptionJp', 'SkillInvokeLocalizeJp',
    #'Kr', 'NameKr', 'DescriptionKr', 'SkillInvokeLocalizeKr',
    #'SkillEffectList',
)

def load_data(path_primary, path_secondary, path_translation):
    return BlueArchiveData(
        characters=                 load_generic(path_primary, 'CharacterExcelTable.json'),
        characters_ai=              load_generic(path_primary, 'CharacterAIExcelTable.json'),
        characters_localization=    load_generic(path_primary, 'LocalizeCharProfileExcelTable.json', key='CharacterId'),
        characters_profile_change=  load_generic(path_primary, 'LocalizeCharProfileChangeExcelTable.json', key='CharacterId'),
        characters_skills=          load_characters_skills(path_primary),
        characters_stats=           load_generic(path_primary, 'CharacterStatExcelTable.json', key='CharacterId'),
        characters_cafe_tags =      load_generic(path_primary, 'CharacterAcademyTagsExcelTable.json'),
        stat_level_interpolation=   load_generic(path_primary, 'StatLevelInterpolationExcelTable.json', key='Level'),
        costumes=                   load_generic(path_primary, 'CostumeExcelTable.json', key='CostumeGroupId'),
        skills=                     load_generic(path_primary, 'SkillExcelTable.json'),
        skills_localization=        load_combined_localization(path_primary, path_secondary, path_translation, 'LocalizeSkillExcelTable.json'),
        skill_effects_localization= load_combined_localization(path_primary, path_secondary, path_translation, 'LocalizeSkillEffectExcelTable.json'),
        skill_additional_tooltip =  load_file_grouped(path_primary, 'SkillAdditionalTooltipExcelTable.json', key='GroupId'),
        skill_select_ex_tooltip =   load_file_grouped(path_primary, 'SkillSelectExTooltipExcelTable.json', key='GroupId'),
        translated_characters =     load_file(os.path.join(path_translation, 'LocalizeCharProfile.json'), key='CharacterId', load_multipart=False),
        translated_skills =         load_file(os.path.join(path_translation, 'Skills.json'), key='GroupId', load_multipart=False),
        weapons =                   load_generic(path_primary, 'CharacterWeaponExcelTable.json', key='Id'),
        gear =                      load_gear(path_primary),
        character_potential=        load_file_grouped(path_primary, 'CharacterPotentialExcelTable.json', key='Id'),
        character_potential_stat=   load_file_grouped(path_primary, 'CharacterPotentialStatExcelTable.json', key='PotentialStatGroupId'),
        character_engrave=          load_generic(path_primary, 'CharacterEngraveExcelTable.json'),
        engrave_info=               load_generic(path_primary, 'EngraveInfoExcelTable.json', key='EngraveStage'),
        engrave_tree=               load_file_grouped(path_primary, 'EngraveTreeExcelTable.json'),
        equipment_stats_detail=     load_generic(path_primary, 'EquipmentStatsDetailExcelTable.json', key='DetailShowStats'),
        currencies=                 load_generic(path_primary, 'CurrencyExcelTable.json', key='ID'),
        translated_currencies=      load_file(os.path.join(path_translation, 'Currencies.json'), load_multipart=False),
        items=                      load_combined(path_primary, path_secondary, 'ItemExcelTable.json'),
        equipment=                  load_generic(path_primary, 'EquipmentExcelTable.json'),
        recipes=                    load_generic(path_primary, 'RecipeExcelTable.json'),
        recipes_ingredients=        load_generic(path_primary, 'RecipeIngredientExcelTable.json'),
        favor_levels=               load_favor_levels(path_primary),
        favor_rewards=              load_favor_rewards(path_primary),
        memory_lobby=               load_generic(path_primary, 'MemoryLobbyExcelTable.json', key='Id'),
        scenario_modes=             load_generic(path_primary, 'ScenarioModeExcelTable.json', key='ModeId'),
        etc_localization=           load_combined_localization(path_primary, path_secondary, path_translation, 'LocalizeEtcExcelTable.json'),
        localization=               load_combined_localization(path_primary, path_secondary, path_translation, 'LocalizeExcelTable.json'),
        character_dialog=           load_character_dialog(path_primary, path_secondary, 'CharacterDialogExcelTable.json'),
        character_dialog_event=     load_character_dialog(path_primary, path_secondary, 'CharacterDialogEventExcelTable.json', match_id='OriginalCharacterId'),
        character_dialog_aux=       load_character_dialog_aux(path_translation, 'dialog'),
        character_dialog_subtitle=  load_character_subtitle(path_primary, path_secondary, 'CharacterDialogSubtitleExcelTable.json', match_id='CharacterId'),
        character_dialog_battlepass=load_character_dialog(path_primary, path_secondary, 'CharacterDialogBattlePassExcelTable.json', match_id='OriginalCharacterId'),
        character_dialog_emoji=     load_character_subtitle(path_primary, path_secondary, 'CharacterDialogEmojiExcelTable.json', match_id='GroupId', line_id='DisplayOrder'),
        character_voice=            load_file_grouped(path_primary, 'CharacterVoiceExcelTable.json', key='CharacterVoiceGroupId'),
        character_voice_subtitle=   load_character_subtitle(path_primary, path_secondary, 'CharacterVoiceSubtitleExcelTable.json', match_id='CharacterVoiceGroupId'),
        voice_mail =                load_file_grouped(path_primary, 'VoiceMailExcelTable.json', key='CharacterId'),
        voice_mail_content =        load_character_subtitle(path_primary, path_secondary, 'VoiceMailContentExcelTable.json', match_id='VoiceMailId', line_id='GroupId'),
        voice_mail_aux =            load_character_dialog_aux(path_translation, 'voice_mail'),
        levelskill =                load_levelskill(path_primary),
        logiceffectdata =           load_skill_logiceffectdata(path_primary),
        logic_effects_npc =         load_logic_effects(path_primary, 'LogicEffect_NPC.json'),
        guide_mission =             load_generic(path_primary, 'GuideMissionExcelTable.json'),
        guide_mission_season =      load_generic(path_primary, 'GuideMissionSeasonExcelTable.json'),
        localize_code =             load_combined_localization(path_primary, path_secondary, path_translation, 'LocalizeCodeExcelTable.json'),
        furniture=                  load_generic(path_primary, 'FurnitureExcelTable.json'),
        furniture_group=            load_generic(path_primary, 'FurnitureGroupExcelTable.json'),
        furniture_template=         load_generic(path_primary, 'FurnitureTemplateExcelTable.json', key="FurnitureTemplateId"),
        furniture_template_element= load_file_grouped(path_primary, 'FurnitureTemplateElementExcelTable.json', key="FurnitureTemplateId"),
        cafe_interaction=           load_generic(path_primary, 'CafeInteractionExcelTable.json', key='CharacterId'),
        campaign_stages=            load_generic(path_primary, 'CampaignStageExcelTable.json'),
        campaign_stage_rewards=     load_file_grouped(path_primary, 'CampaignStageRewardExcelTable.json', 'GroupId'),
        campaign_strategy_objects=  load_generic(path_primary, 'CampaignStrategyObjectExcelTable.json'),
        campaign_units=             load_generic(path_primary, 'CampaignUnitExcelTable.json'),
        week_dungeon=               load_generic(path_primary, 'WeekDungeonExcelTable.json', key='StageId'),
        week_dungeon_reward=        load_file_grouped(path_primary, 'WeekDungeonRewardExcelTable.json', key='GroupId'),
        week_dungeon_open_schedule= load_generic(path_primary, 'WeekDungeonOpenScheduleExcelTable.json', key='WeekDay'),
        week_dungeon_group_buff=    load_generic(path_primary, 'WeekDungeonGroupBuffExcelTable.json', key='WeekDungeonBuffId'),
        const_event_common=         load_generic(path_primary, 'ConstEventCommonExcelTable.json', key=None)[0],
        event_content_seasons=      load_event_content_seasons(path_primary),
        event_content_stages=       load_generic(path_primary, 'EventContentStageExcelTable.json'),
        event_content_stage_rewards=load_file_grouped(path_primary, 'EventContentStageRewardExcelTable.json', 'GroupId'),
        event_content_stage_total_rewards= load_generic(path_primary, 'EventContentStageTotalRewardExcelTable.json'),
        event_content_mission=      load_generic(path_primary, 'EventContentMissionExcelTable.json'),
        event_content_character_bonus= load_file_grouped(path_primary, 'EventContentCharacterBonusExcelTable.json', 'EventContentId'),
        event_content_currency=     load_file_grouped(path_primary, 'EventContentCurrencyItemExcelTable.json', 'EventContentId'),
        event_content_shop_info=    load_file_grouped(path_primary, 'EventContentShopInfoExcelTable.json', 'EventContentId'),
        event_content_shop=         load_file_grouped(path_primary, 'EventContentShopExcelTable.json', 'EventContentId'),
        event_content_zone=         load_generic(path_primary, 'EventContentZoneExcelTable.json'),
        event_content_location_reward = load_generic(path_primary, 'EventContentLocationRewardExcelTable.json'),
        event_content_box_gacha_manage= load_file_grouped(path_primary, 'EventContentBoxGachaManageExcelTable.json', 'EventContentId'),
        event_content_box_gacha_shop= load_file_grouped(path_primary, 'EventContentBoxGachaShopExcelTable.json', 'EventContentId'),
        event_content_fortune_gacha=load_generic(path_primary, 'EventContentFortuneGachaExcelTable.json', key='FortuneGachaGroupId'),
        event_content_fortune_gacha_modify=load_file_grouped(path_primary, 'EventContentFortuneGachaModifyExcelTable.json', 'EventContentId'),
        event_content_fortune_gacha_shop= load_file_grouped(path_primary, 'EventContentFortuneGachaShopExcelTable.json', 'EventContentId'),
        event_content_card=         load_generic(path_primary, 'EventContentCardExcelTable.json', key='CardGroupId'),
        event_content_card_shop=    load_file_grouped(path_primary, 'EventContentCardShopExcelTable.json', 'EventContentId'),
        event_content_treasure=     load_generic(path_primary, 'EventContentTreasureExcelTable.json', key='EventContentId'),
        event_content_treasure_round= load_file_grouped(path_primary, 'EventContentTreasureRoundExcelTable.json', 'EventContentId'),
        event_content_treasure_reward= load_generic(path_primary, 'EventContentTreasureRewardExcelTable.json', key='Id'),
        event_content_treasure_cell_reward= load_generic(path_primary, 'EventContentTreasureCellRewardExcelTable.json', key='Id'),
        event_content_collection=   load_file_grouped(path_primary, 'EventContentCollectionExcelTable.json', 'EventContentId'),
        event_content_dice_race=    load_generic(path_primary, 'EventContentDiceRaceExcelTable.json', key='EventContentId'),
        event_content_dice_race_node= load_file_grouped(path_primary, 'EventContentDiceRaceNodeExcelTable.json', 'EventContentId'),
        event_content_dice_race_total_reward=load_file_grouped(path_primary, 'EventContentDiceRaceTotalRewardExcelTable.json', key='EventContentId'),
        event_content_clue_search=  load_generic(path_primary, 'EventContentClueSearchExcelTable.json', key='EventContentId'),
        event_content_clue_search_reward= load_generic(path_primary, 'EventContentClueSearchRewardExcelTable.json', key='Id'),
        event_content_clue_search_round= load_file_grouped(path_primary, 'EventContentClueSearchRoundExcelTable.json', key='EventContentId'),
        event_content_clue=         load_file_grouped(path_primary, 'EventContentClueExcelTable.json', key='EventContentId'),
        minigame_mission=           load_file_grouped(path_primary, 'MiniGameMissionExcelTable.json', 'EventContentId'),
        minigame_dream_collection_scenario= load_file_grouped(path_primary, 'MiniGameDreamCollectionScenarioExcelTable.json', 'EventContentId'),
        minigame_dream_daily_point= load_file_grouped(path_primary, 'MiniGameDreamDailyPointExcelTable.json', 'EventContentId'),
        minigame_dream_ending=      load_file_grouped(path_primary, 'MiniGameDreamEndingExcelTable.json', 'EventContentId'),
        minigame_dream_ending_reward= load_file_grouped(path_primary, 'MiniGameDreamEndingRewardExcelTable.json', 'EventContentId'),
        minigame_dream_info=        load_file_grouped(path_primary, 'MiniGameDreamInfoExcelTable.json', 'EventContentId'),
        minigame_dream_parameter=   load_file_grouped(path_primary, 'MiniGameDreamParameterExcelTable.json', 'EventContentId'),
        minigame_dream_replay_scenario= load_file_grouped(path_primary, 'MiniGameDreamReplayScenarioExcelTable.json', 'EventContentId'),
        minigame_dream_schedule=    load_file_grouped(path_primary, 'MiniGameDreamScheduleExcelTable.json', 'EventContentId'),
        minigame_dream_schedule_result= load_file_grouped(path_primary, 'MiniGameDreamScheduleResultExcelTable.json', 'EventContentId'),
        minigame_dream_timeline=    load_file_grouped(path_primary, 'MiniGameDreamTimelineExcelTable.json', 'EventContentId'),
        minigame_dream_voice=       load_file_grouped(path_primary, 'MinigameDreamVoiceExcelTable.json', 'EventContentId'),
        minigame_defense_info=      load_generic(path_primary, 'MiniGameDefenseInfoExcelTable.json', key='EventContentId'),
        minigame_defense_stage=     load_generic(path_primary, 'MiniGameDefenseStageExcelTable.json'),
        minigame_defense_character_ban= load_file_grouped(path_primary, 'MiniGameDefenseCharacterBanExcelTable.json', 'EventContentId'),
        minigame_defense_fixed_stat=load_generic(path_primary, 'MiniGameDefenseFixedStatExcelTable.json', key='MinigameDefenseFixedStatId'),
        minigame_roadpuzzle_info=   load_generic(path_primary, 'MiniGameRoadPuzzleInfoExcelTable.json', key='EventContentId'),
        minigame_roadpuzzle_railtile= load_generic(path_primary, 'MinigameRoadPuzzleRailTileExcelTable.json', key='GroupId'),
        minigame_roadpuzzle_map=   load_file_grouped(path_primary, 'MinigameRoadPuzzleMapExcelTable.json', key='EventContentId'),
        minigame_roadpuzzle_roadround= load_generic(path_primary, 'MinigameRoadPuzzleRoadRoundExcelTable.json', key=None),
        minigame_roadpuzzle_reward= load_file_grouped(path_primary, 'MiniGameRoadPuzzleRewardExcelTable.json', key='EventContentId'),
        minigame_ccg_card =         load_generic(path_primary, 'MinigameCCGCardExcelTable.json', key='Id'),
        minigame_ccg_character =    load_generic(path_primary, 'MinigameCCGCharacterExcelTable.json', key='Id'),
        minigame_ccg_enemy =        load_generic(path_primary, 'MinigameCCGEnemyExcelTable.json', key='Id'),
        minigame_ccg_info =         load_generic(path_primary, 'MinigameCCGInfoExcelTable.json', key='EventContentId'),
        minigame_ccg_reward_card =  load_generic(path_primary, 'MinigameCCGRewardCardExcelTable.json', key='Id'),
        minigame_ccg_reward_card_rate =    load_generic(path_primary, 'MinigameCCGRewardCardRateExcelTable.json', key=None),
        minigame_ccg_reward_item =  load_generic(path_primary, 'MinigameCCGRewardItemExcelTable.json', key='Id'),
        minigame_ccg_skill =        load_generic(path_primary, 'MinigameCCGSkillExcelTable.json', key='Id'),
        minigame_ccg_open_dialog =  load_generic(path_primary, 'MinigameCCGOpenDialogExcelTable.json', key=None),
        minigame_janken_info =      load_generic(path_primary, 'MinigameJankenInfoExcelTable.json', key='EventContentId'),
        minigame_janken_stage =     load_generic(path_primary, 'MinigameJankenStageExcelTable.json', key='Id'),
        minigame_janken_character = load_generic(path_primary, 'MinigameJankenCharacterExcelTable.json', key='Id'),
        minigame_janken_character_ai = load_file_grouped(path_primary, 'MinigameJankenCharacterAiExcelTable.json', key='GroupId'),
        minigame_janken_character_skill = load_generic(path_primary, 'MinigameJankenCharacterSkillExcelTable.json', key='Id'),
        minigame_janken_equipment = load_generic(path_primary, 'MinigameJankenEquipmentExcelTable.json', key='Id'),
        minigame_janken_fixed_echelon = load_file_grouped(path_primary, 'MinigameJankenFixedEchelonSetExcelTable.json', key='FixedEchelonID'),
        minigame_janken_reward_score = load_generic(path_primary, 'MinigameJankenRewardScoreExcelTable.json', key='EventContentId'),
        minigame_janken_reward_score_item = load_generic(path_primary, 'MinigameJankenRewardScoreItemExcelTable.json', key='Id'),
        minigame_janken_voice =     load_character_subtitle(path_primary, path_secondary, 'MinigameJankenVoiceExcelTable.json', match_id='CharacterId', line_id='Id'),
        minigame_tank_stage =       load_file_grouped(path_primary, 'MiniGameTankStageExcelTable.json', key='EventContentId'),
        minigame_tank_character =   load_file_grouped(path_primary, 'MiniGameTankCharacterExcelTable.json', key='EventContentId'),
        minigame_tank_level =       load_file_grouped(path_primary, 'MiniGameTankLevelExcelTable.json', key='EventContentId'),
        minigame_tank_voice =       load_character_subtitle(path_primary, path_secondary, 'MiniGameTankVoiceExcelTable.json', match_id='CharacterGroupId', line_id='UniqueId', text_field='SubtitleLocalize'),
        ground =                    load_generic(path_primary, 'GroundExcelTable.json'),
        ground_module_reward =      load_file_grouped(path_primary, 'GroundModuleRewardExcelTable.json', 'GroupId'),
        gacha_elements=             load_file_grouped(path_primary, 'GachaElementExcelTable.json', 'GachaGroupID'),
        gacha_elements_recursive=   load_file_grouped(path_primary, 'GachaElementRecursiveExcelTable.json', 'GachaGroupID'),
        gacha_groups=               load_generic(path_primary, 'GachaGroupExcelTable.json', key='ID'),
        strategymaps=               load_strategymaps(path_primary),
        goods=                      load_generic(path_primary, 'GoodsExcelTable.json'),
        stages=                     load_stages(path_primary),
        raid_stage=                 load_file_grouped(path_primary, 'RaidStageExcelTable.json', 'RaidBossGroup'),
        raid_stage_reward=          load_file_grouped(path_primary, 'RaidStageRewardExcelTable.json', 'GroupId'),
        raid_stage_season_reward=   load_generic(path_primary, 'RaidStageSeasonRewardExcelTable.json', key='SeasonRewardId'),
        raid_ranking_reward=        load_file_grouped(path_primary, 'RaidRankingRewardExcelTable.json', 'RankingRewardGroupId'),
        raid_skill_description_list={(x['BossGroup'], x['Difficulty']): x for x in load_generic(path_primary, 'RaidSkillDescriptionListExcelTable.json', key=None)},
        #world_raid_season=          load_generic(path_primary, 'WorldRaidSeasonManageExcelTable.json', key='SeasonId'),
        world_raid_stage=           load_file_grouped(path_primary, 'WorldRaidStageExcelTable.json', 'WorldRaidBossGroupId'),
        world_raid_stage_reward=    load_file_grouped(path_primary, 'WorldRaidStageRewardExcelTable.json', 'GroupId'),
        world_raid_boss_group=      load_generic(path_primary, 'WorldRaidBossGroupExcelTable.json', key='WorldRaidBossGroupId'),
        interactive_world_raid_stage=           load_file_grouped(path_primary, 'InteractiveWorldRaidStageExcelTable.json', 'WorldRaidBossGroupId'),
        interactive_world_raid_status_preset=   load_file_grouped(path_primary, 'InteractiveWorldRaidStatusPresetExcelTable.json', key='WorldRaidSeasonId'),
        interactive_world_raid_boss_group=      load_generic(path_primary, 'InteractiveWorldRaidBossGroupExcelTable.json', key='WorldRaidBossGroupId'),
        interactive_world_raid_condition=       load_file_grouped(path_primary, 'InteractiveWorldRaidConditionExcelTable.json', key='WorldRaidSeasonId'),
        interactive_world_raid_skill_description_list=load_generic(path_primary, 'InteractiveWorldRaidSkillDescriptionListExcelTable.json', key='Id'),
        eliminate_raid_stage=       load_file_grouped(path_primary, 'EliminateRaidStageExcelTable.json', 'RaidBossGroup'),#moved out to season data, deprecated 
        eliminate_raid_stage_reward=load_file_grouped(path_primary, 'EliminateRaidStageRewardExcelTable.json', 'GroupId'),
        eliminate_raid_stage_season_reward=load_generic(path_primary, 'EliminateRaidStageSeasonRewardExcelTable.json', key='SeasonRewardId'),
        eliminate_raid_ranking_reward=load_file_grouped(path_primary, 'EliminateRaidRankingRewardExcelTable.json', 'RankingRewardGroupId'),
        multi_floor_raid_stage=     load_file_grouped(path_primary, 'MultiFloorRaidStageExcelTable.json', 'BossGroupId'),
        multi_floor_raid_reward=    load_file_grouped(path_primary, 'MultiFloorRaidRewardExcelTable.json', key='RewardGroupId'),
        multi_floor_raid_stat_change=load_generic(path_primary, 'MultiFloorRaidStatChangeExcelTable.json', key='StatChangeId'),
        bgm=                        load_bgm(path_primary, path_translation),
        time_attack_dungeon=        load_generic(path_primary, 'TimeAttackDungeonExcelTable.json', key='Id'),
        time_attack_dungeon_geas=   load_generic(path_primary, 'TimeAttackDungeonGeasExcelTable.json', key='Id'),
        time_attack_dungeon_reward= load_generic(path_primary, 'TimeAttackDungeonRewardExcelTable.json', key='Id'),
        voice=                      load_generic(path_primary, 'VoiceExcelTable.json', key='Id'),
        #voice_common=               load_generic(path_primary, 'VoiceCommonExcelTable.json', key='VoiceEvent'),
        #voice_logic_effect=         load_generic(path_primary, 'VoiceLogicEffectExcelTable.json', key='LogicEffectNameHash'),
        voice_spine=                load_generic(path_primary, 'VoiceSpineExcelTable.json', key='Id'),
        operator=                   load_generic(path_primary, 'OperatorExcelTable.json', key='UniqueId'),
        
        field_season =              load_generic(path_primary, 'FieldSeasonExcelTable.json', key='UniqueId'),
        field_world_map_zone =      load_generic(path_primary, 'FieldWorldMapZoneExcelTable.json', key='Id'),
        field_quest =               load_file_grouped(path_primary, 'FieldQuestExcelTable.json', 'FieldSeasonId'),
        field_reward =              load_file_grouped(path_primary, 'FieldRewardExcelTable.json', 'GroupId'),
        field_evidence =            load_generic(path_primary, 'FieldEvidenceExcelTable.json', key='UniqueId'),
        field_keyword =             load_generic(path_primary, 'FieldKeywordExcelTable.json', key='UniqueId'),
        field_date =                load_generic(path_primary, 'FieldDateExcelTable.json', key='UniqueId'),
        field_interaction =         load_generic(path_primary, 'FieldInteractionExcelTable.json', key='UniqueId'),
        field_content_stage =       load_generic(path_primary, 'FieldContentStageExcelTable.json'),
        field_content_stage_reward= load_file_grouped(path_primary, 'FieldContentStageRewardExcelTable.json', 'GroupId'),
        emblem=                     load_generic(path_primary, 'EmblemExcelTable.json', key='Id'),
        student_frame=              load_generic(path_primary, 'StudentFrameExcelTable.json', key='Id'),
    )


def load_generic(path, filename:str, key:str|None='Id', load_db:bool=True, load_multipart:bool=False):
    #DB files take priority if they are present
    file_path = os.path.join(path, 'DB', filename)
    if not load_db or not os.path.exists(file_path): file_path = os.path.join(path, 'Excel', filename)

    return load_file(file_path, key, load_multipart)


def load_file(file, key:str|None='Id', load_multipart:bool=False):
    multipart_file = file.rsplit('.',1)[0]+ '$.' + file.rsplit('.',1)[1]

    if load_multipart and os.path.exists(multipart_file.replace('$', str(1))):
        #print(f"Found multipart version of {file}")
        data = []
        i = 1
        while os.path.exists(multipart_file.replace('$', str(i))):
            with open(multipart_file.replace('$', str(i)), encoding="utf8") as f: data += orjson.loads(f.read())['DataList']
            i += 1
        if key is not None: return {item[key]: item for item in data}
        else: return data
        
    elif os.path.exists(file): 
        with open(file, encoding="utf8") as f:
            data = orjson.loads(f.read())
        if key is not None: return {item[key]: item for item in data['DataList']}
        else: return data['DataList']
    
    else:
        print(f'WARNING - file {file} is not present')
        return {}


def load_json(path, filename):
    with open(os.path.join(path, 'Excel', filename),encoding="utf8") as f:
        data = orjson.loads(f.read())

    return data['DataList']


def load_file_grouped(path, filename, key='Id'):
    #DB files take priority if they are present
    file_path = os.path.join(path, 'DB', filename)
    if not os.path.exists(file_path): file_path = os.path.join(path, 'Excel', filename)
    with open(file_path, encoding="utf8") as f:
        data = orjson.loads(f.read())
    groups = collections.defaultdict(list)
    for item in data['DataList']:
        groups[item[key]].append(item)

    return dict(groups)


# Even old JP script keeps getting tweaked, so clean out some formatting changes for better matching
# aggresive option removes ALL line breaks to hopefully match more lines, non-aggressively cleaned line is then actually used
def line_cleanup(text, aggresive = False): 
    text = text.replace('\n\r','\n').replace('\r','').replace(' \n','\n').replace('\n ','\n').strip()
    if (aggresive): 
        text = text.replace('\n','').replace(' ','').strip()
        text = re.sub(r'\[.*?\]', '', text)
        if (text.endswith('。')): text = text[:-1]
    return text


def load_characters_skills(path):
    data = load_generic(path, 'CharacterSkillListExcelTable.json', key=None, load_db=True)

    return {
        (character_skill['CharacterSkillListGroupId'], character_skill['MinimumGradeCharacterWeapon'], character_skill["MinimumTierCharacterGear"], character_skill['FormIndex']): character_skill
        for character_skill
        in data
    }


def load_gear(path):
    data = load_generic(path, 'CharacterGearExcelTable.json', key=None, load_db=True)

    return {
        (gear['CharacterId'], gear['Tier']): gear
        for gear
        in data
    }

def load_favor_levels(path):
    data = load_generic(path, 'FavorLevelRewardExcelTable.json', key=None, load_db=True)

    return {
        (favor_level['CharacterId'], favor_level['FavorLevel']): favor_level
        for favor_level
        in data
    }

def load_favor_rewards(path):
    data = load_generic(path, 'AcademyFavorScheduleExcelTable.json', key=None, load_db=True)

    return {
        (favor_rewards['CharacterId'], favor_rewards['FavorRank']): favor_rewards
        for favor_rewards
        in data
    }


def load_combined(path_primary, path_secondary, filename:str, key:str|None='Id', load_db:bool=True, load_multipart:bool=False):

    data_primary = load_generic(path_primary, filename, key, load_db=True, load_multipart=True)
    data_secondary = load_generic(path_secondary, filename, key, load_db=True, load_multipart=True)
    assert type(data_secondary) == dict, "Secondary data must be a dict for combining"

    for index in data_secondary.keys():
        if index not in data_primary:
            #print(f"   ...{filename} {index} is only in secondary data")
            data_primary[index] = data_secondary[index]
            data_primary[index]['SecondaryOnly'] = True

    return data_primary 
  

def load_combined_localization(path_primary, path_secondary, path_translation, filename, key='Key'):

    data_primary = load_generic(path_primary, filename, key, load_db=True, load_multipart=True)
    data_secondary = load_generic(path_secondary, filename, key, load_db=True, load_multipart=True)
    data_aux = load_file(os.path.join(path_translation, filename), key, load_multipart=False)
    assert type(data_primary) == dict, "Primary data must be a dict for combining"
    assert type(data_secondary) == dict, "Secondary data must be a dict for combining"

    combined_keys = set(data_primary.keys()).union(data_secondary.keys())
    if data_aux:
        assert type(data_aux) == dict, "Auxiliary data must be a dict for combining"
        combined_keys = combined_keys.union(data_aux.keys())
        #print(f'Loading additional translations from {os.path.join(path_translation, filename)}')

    for index in combined_keys:
        if data_aux and index in data_aux:
            for field, text in data_aux[index].items():
                if field in OVERWRITE_CHECK_FIELDS and field in data_primary.get(index, {}) and text != data_primary[index][field]:
                    print(f"Warning - overwriting {field} text {index}:\n{data_primary[index][field]}\n{text}")
            data_primary[index] = data_primary.get(index, {}) | data_aux[index]
            if index in data_secondary and data_secondary[index].get('En') is not None and data_aux[index]['En'] != data_secondary[index]['En']:
                #print(f"Warning - superseding official En text {index}, secondary kept as EnGlobal:\n{data_aux[index]['En']}")\n{data_secondary[index]['En']}
                data_primary[index]['EnGlobal'] = data_secondary[index]['En']

        elif index in data_secondary:
            #Extend primary data with the secondary, don't overwrite existing primary fields. GL has multiple errors there.
            data_primary[index] = data_secondary[index] | data_primary.get(index, {})

    return data_primary


def load_character_dialog(path_primary, path_secondary, filename, match_id = 'CharacterId')->list:
    ds = {}
    data = []

    data_primary = load_generic(path_primary, filename, key=None)
    data_secondary = load_generic(path_secondary, filename, key=None)

    for line in data_secondary:
        ds[(line[match_id], line['DialogCategory'], line_cleanup(line['LocalizeJP'], aggresive=True))] = line

    for line in data_primary:
        try:
            line['LocalizeJP'] = line_cleanup(line['LocalizeJP'])

            if (line[match_id], line['DialogCategory'], line_cleanup(line['LocalizeJP'], aggresive=True)) in ds: line['LocalizeEN'] = line_cleanup(ds[(line[match_id], line['DialogCategory'], line_cleanup(line['LocalizeJP'], aggresive=True))]['LocalizeEN'])
            elif 'LocalizeEN' not in line: line['LocalizeEN'] = ''

        except KeyError:
            line['LocalizeEN'] = ''

        data.append(line)

    return data


def load_character_subtitle(path_primary, path_secondary, filename, match_id = 'CharacterId', line_id = 'LocalizeCVGroup', text_field = 'Localize'):
    text_jp, text_en = f'{text_field}JP', f'{text_field}EN'
    ds = {}
    data = []

    data_primary = load_generic(path_primary, filename, key=None)
    data_secondary = load_generic(path_secondary, filename, key=None)

    for line in data_secondary:
        ds[(line[match_id], line[line_id])] = line

    for line in data_primary:
        try:
            line[text_jp] = line_cleanup(line[text_jp])

            if (line[match_id], line[line_id]) in ds: line[text_en] = line_cleanup(ds[(line[match_id], line[line_id])][text_en])
            elif text_en not in line: line[text_en] = ''

        except KeyError:
            line[text_en] = ''

        data.append(line)

    return data


def load_character_dialog_aux(path_translation, prefix) -> dict[int, dict[str, dict]]:
    """Text the published wiki pages show for character dialog ('dialog') or MomoCalls ('voice_mail') in place of the game data's, by CharacterId and lowercased clip path. dialog_scrape.py writes it."""
    data = {}
    path = os.path.join(path_translation, 'audio')
    if not os.path.isdir(path): return data

    for file in os.listdir(path):
        if not file.startswith(f'{prefix}_') or not file.endswith('.json'): continue
        with open(os.path.join(path, file), encoding="utf8") as f:
            for line in orjson.loads(f.read())['DataList']:
                data.setdefault(line['CharacterId'], {})[line['Path'].lower()] = line

    return data


# case-folded filenames must match SkillDataKey values or this will stop working
class LazyLevelSkill(collections.abc.Mapping):
    def __init__(self, path):
        self.skill_path = os.path.join(path, 'LevelSkill')
        self.files = None
        self.skills = {}

    @property
    def index(self):
        if self.files is None:
            self.files = {file.removesuffix('.json').lower(): file
                          for file in os.listdir(self.skill_path) if file.endswith('.json')}

        return self.files

    def __getitem__(self, key):
        lookup = key.lower()
        if lookup not in self.skills:
            file = self.index[lookup]
            with open(os.path.join(self.skill_path, file), encoding="utf8") as f:
                skill_info = orjson.loads(f.read())

            if (type(skill_info) is list): self.skills[lookup] = skill_info[0] #pre-1.35
            elif (type(skill_info) is dict): self.skills[lookup] = skill_info
            else:
                print(f"ERROR - file {file} with unknown data of type {type(skill_info)}")
                raise KeyError(key)

        return self.skills[lookup]

    def __contains__(self, key):
        return key.lower() in self.index

    def __iter__(self):
        keys = []
        for name in self.index:
            skill = self[name]
            keys.append(skill['SkillDataKey'] if 'SkillDataKey' in skill else skill['GroupName'])

        return iter(keys)

    def __len__(self):
        return len(self.index)


def load_levelskill(path):
    return LazyLevelSkill(path)


def load_skill_logiceffectdata(path):
    with open(os.path.join(path, 'DB', 'LogicEffectData.json'), encoding="utf8") as f:
        data = orjson.loads(f.read())

    return {item['StringId']: convert_boolean_strings(item) for item in data}

def load_logic_effects(path, filename):
    """A LogicEffect_*.json table, a list of effects, by GroupId: an effect group has an effect for each level"""
    with open(os.path.join(path, 'DB', filename), encoding="utf8") as f:
        data = orjson.loads(f.read())

    groups = collections.defaultdict(list)
    for item in data:
        groups[item['GroupId']].append(item)

    return dict(groups)


def convert_boolean_strings(obj):
    if isinstance(obj, dict):
        for key, value in obj.items():
            obj[key] = convert_boolean_strings(value)
    elif isinstance(obj, list):
        for i in range(len(obj)):
            obj[i] = convert_boolean_strings(obj[i])
    elif isinstance(obj, str):
        if obj.lower() == "true":
            return True
        elif obj.lower() == "false":
            return False
    return obj


def load_event_content_seasons(path):
    # with open(os.path.join(path, 'Excel', 'EventContentSeasonExcelTable.json'),encoding="utf8") as f:
    #     data = orjson.loads(f.read())
    #     f.close()
    data = load_generic(path, 'EventContentSeasonExcelTable.json', key=None)

    return {
        (season['EventContentId'], season['EventContentType']): season
        for season
        in data
    }
  

def load_strategymaps(path_primary):
    data = {}
    
    for file in os.listdir(path_primary + '/HexaMap/'):
        if not file.endswith('.json') or not file.startswith('strategymap_'):
            continue
        
        with open(os.path.join(path_primary, 'HexaMap', file), encoding="utf8") as f:
            data[file[12:file.index('.')]] = orjson.loads(f.read())

    return data


# builds key list from the directory listing and parses each file the first time that stage is actually called for
class LazyStages(collections.abc.Mapping):
    def __init__(self, path_primary):
        self.stage_path = os.path.join(path_primary, 'Stage')
        self.files = None
        self.stages = {}

    @property
    def index(self):
        if self.files is None:
            self.files = {}
            for file in os.listdir(self.stage_path):
                if not file.endswith('.json') or "newleveltest" in file:
                    #print(f'Skipping {file} as it contains "newleveltest" in the name.')
                    continue

                self.files[file[:file.index('.')]] = file

        return self.files

    def __getitem__(self, key):
        if key not in self.stages:
            file_path = os.path.join(self.stage_path, self.index[key])
            with open(file_path, "rb") as f:
                self.stages[key] = orjson.loads(f.read())

        return self.stages[key]

    # Mapping would answer this by parsing the file, the directory listing is enough
    def __contains__(self, key):
        return key in self.index

    def __iter__(self):
        return iter(self.index)

    def __len__(self):
        return len(self.index)


def load_stages(path_primary):
    return LazyStages(path_primary)


def load_bgm(path_primary, path_translation):
    #data_primary = load_file(os.path.join(path_primary, 'Excel', 'BGMExcelTable.json'))
    data_primary = load_file(os.path.join(path_primary, 'DB', 'BGMExcelTable.json'))
    data_aux = None

    if os.path.exists(os.path.join(path_translation, 'BGM.json')):
        print(f'Loading additional translations from {path_translation}/BGM.json')
        data_aux = load_file(os.path.join(path_translation, 'BGM.json'))
        assert type(data_aux) == dict, "Auxiliary BGM data must be a dict for combining"

        for id in data_aux.keys():
            if id in data_primary: data_primary[id] |= (data_aux[id])
            else: 
                #print(f'   ...track {id} is not listed in the BGMExcelTable.json')
                data_primary[id] = data_aux[id]
    
    return data_primary



#TODO switch to using new DB scenario_script everywhere
BlueArchiveScenarioData = collections.namedtuple(
    'BlueArchiveScenarioData',
    ['scenario_script', 'scenario_character_name']
)


def load_scenario_data(path_primary, path_secondary, path_translation):
    return BlueArchiveScenarioData(
        scenario_script=load_db_scenario_script(path_primary, path_secondary, path_translation),
        scenario_character_name=load_combined_localization(path_primary, path_secondary, path_translation, 'ScenarioCharacterNameExcelTable.json', key='CharacterName')
    )


def load_db_scenario_script(path_primary, path_secondary, path_translation):
    ds = {}
    da = {}
    data = []
    data_aux = []

    data_primary = load_file(os.path.join(path_primary, 'DB', 'ScenarioScriptExcelTable.json'), key=None, load_multipart=True)
    #print(f'Loaded primary script data from ScenarioScriptExcelTable.json, {len(data_primary)} entries')

    data_secondary = load_file(os.path.join(path_secondary, 'DB', 'ScenarioScriptExcelTable.json'), key=None, load_multipart=True)
    #print(f'Loaded secondary script data from ScenarioScriptExcelTable.json, {len(data_secondary)} entries')
        
    for file in os.listdir(path_translation + '/scenario/'):
        if not file.endswith('.json'):
            continue
        #print(f'Loading additional scenario translations from {path_translation}/scenario/{file}')
        with open(os.path.join(path_translation + '/scenario/', file), encoding="utf8") as f:
            data_aux += orjson.loads(f.read())['DataList']

    for line in data_secondary:
        ds[(line['GroupId'], line_cleanup(line['ScriptKr'], aggresive=True),  line_cleanup(line['TextJp'], aggresive=True))] = line 

    for line in data_aux:
        da[(line['GroupId'], line_cleanup(line['ScriptKr'], aggresive=True),  line_cleanup(line['TextJp'], aggresive=True))] = line 

    for line in data_primary:
        try: 
            line['ScriptKr'] = line_cleanup(line['ScriptKr'])
            line['TextJp'] = line_cleanup(line['TextJp'])
            if (line['GroupId'], line_cleanup(line['ScriptKr'], aggresive=True),  line_cleanup(line['TextJp'], aggresive=True)) in da:               
                line['TextEn'] = da[(line['GroupId'], line_cleanup(line['ScriptKr'], aggresive=True), line_cleanup(line['TextJp'], aggresive=True))]['TextEn']
            elif (line['GroupId'], line_cleanup(line['ScriptKr'], aggresive=True),  line_cleanup(line['TextJp'], aggresive=True)) in ds: 
                line['TextEn'] = ds[(line['GroupId'], line_cleanup(line['ScriptKr'], aggresive=True), line_cleanup(line['TextJp'], aggresive=True))]['TextEn']
            elif 'TextEn' not in line: line['TextEn'] = ''

        except KeyError:
            #print (f"Localization not found {dp[(line['GroupId'], line['ScriptKr'], line['TextJp'])]}")
            line['TextEn'] = ''
            pass

        data.append(line)

    return data


# Deprecated game-native multipart file loading
# def load_multipart_file(path, filename, entries: list):
#     data = []
#     for i in entries: 
#         with open(os.path.join(path, 'Excel', filename.replace('$', str(i))), encoding="utf8") as f: data += orjson.loads(f.read())['DataList']
#     return data
    



BlueArchiveSeasonData = collections.namedtuple(
    'BlueArchiveSeasonData',
    ['raid_season', 'world_raid_season', 'interactive_world_raid_season', 'eliminate_raid_season', 'eliminate_raid_stage', 'multi_floor_raid_season',
     'raid_ranking_reward', 'eliminate_raid_ranking_reward',
     'event_content_season', 'guide_mission_season',
     'time_attack_dungeon_season',
     'shop_recruit', 'shop_recruit_mileage', 'gacha_select_pickup_group',
     'shop_info', 'shop', 'shop_refresh', 'shop_filter']
)

def load_season_data(path):
    return BlueArchiveSeasonData(
        raid_season=                    load_generic(path, 'RaidSeasonManageExcelTable.json', key='SeasonId'),
        world_raid_season=              load_generic(path, 'WorldRaidSeasonManageExcelTable.json', key='SeasonId'),
        interactive_world_raid_season=  load_generic(path, 'InteractiveWorldRaidSeasonManageExcelTable.json', key='SeasonId'),
        eliminate_raid_season=          load_generic(path, 'EliminateRaidSeasonManageExcelTable.json', key='SeasonId'),
        eliminate_raid_stage=           load_file_grouped(path, 'EliminateRaidStageExcelTable.json', 'RaidBossGroup'),
        multi_floor_raid_season=        load_generic(path, 'MultiFloorRaidSeasonManageExcelTable.json', key='SeasonId'),
        raid_ranking_reward=            load_file_grouped(path, 'RaidRankingRewardExcelTable.json', 'RankingRewardGroupId'),
        eliminate_raid_ranking_reward=  load_file_grouped(path, 'EliminateRaidRankingRewardExcelTable.json', 'RankingRewardGroupId'),
        event_content_season=           load_event_content_seasons(path),
        guide_mission_season=           load_generic(path, 'GuideMissionSeasonExcelTable.json'),
        time_attack_dungeon_season=     load_generic(path, 'TimeAttackDungeonSeasonManageExcelTable.json', key=None),
        shop_recruit =                  load_generic(path, 'ShopRecruitExcelTable.json'),
        shop_recruit_mileage =          load_generic(path, 'ShopRecruitMileageExcelTable.json', key=None),
        gacha_select_pickup_group =     load_file_grouped(path, 'GachaSelectPickupGroupExcelTable.json', 'GachaGroupId'),
        shop_info =                     load_generic(path, 'ShopInfoExcelTable.json', key='CategoryType'),
        shop =                          load_generic(path, 'ShopExcelTable.json'),
        shop_refresh =                  load_generic(path, 'ShopRefreshExcelTable.json'),
        shop_filter =                   load_file_grouped(path, 'ShopFilterClassifiedExcelTable.json', 'CategoryType'),
    )


BlueArchiveCashShopData = collections.namedtuple(
    'BlueArchiveCashShopData',
    ['shop_cash', 'products', 'shop_cash_stepup', 'product_selection_group', 'product_auto_selection_group', 'content_enter_cost_reduce']
)

#The product table of each ShopCashExcelTable PackageType
PRODUCT_TABLES = {
    'Product':              'ProductExcelTable.json',
    'ProductGooglePoint':   'ProductExcelTable.json',
    'ProductMonthly':       'ProductMonthlyExcelTable.json',
    'ProductSelect':        'ProductSelectExcelTable.json',
    'ProductBattlePass':    'ProductBattlePassExcelTable.json',
    'ProductDailyRecord':   'ProductDailyRecordExcelTable.json',
    'ProductStreakRecord':  'ProductStreakRecordExcelTable.json',
}

def load_cash_shop_data(path):
    tables = {file: load_generic(path, file) for file in set(PRODUCT_TABLES.values())}

    return BlueArchiveCashShopData(
        shop_cash =                     load_generic(path, 'ShopCashExcelTable.json'),
        products =                      {type: tables[file] for type, file in PRODUCT_TABLES.items()},
        shop_cash_stepup =              load_generic(path, 'ShopCashStepupExcelTable.json', key=None),
        product_selection_group =       load_file_grouped(path, 'ProductSelectionGroupExcelTable.json', 'ProductSelectionGroupId'),
        product_auto_selection_group =  load_file_grouped(path, 'ProductAutoSelectionGroupExcelTable.json', 'ProductAutoSelectionGroupId'),
        content_enter_cost_reduce =     load_file_grouped(path, 'ContentEnterCostReduceExcelTable.json', 'EnterCostReduceGroupId'),
    )


BlueArchiveBattlePassData = collections.namedtuple(
    'BlueArchiveBattlePassData',
    ['info', 'levels', 'exp_limits', 'missions', 'rewards', 'flavor_text', 'products', 'shop_cash', 'localization']
)

def load_battle_pass_data(path):
    return BlueArchiveBattlePassData(
        info =          load_generic(path, 'BattlePassInfoExcelTable.json'),
        levels =        load_file_grouped(path, 'BattlePassLevelExcelTable.json', 'BattlePassId'),
        exp_limits =    load_file_grouped(path, 'BattlePassExpLimitExcelTable.json', 'BattlePassId'),
        missions =      load_file_grouped(path, 'BattlePassMissionExcelTable.json', 'BattlePassId'),
        rewards =       load_file_grouped(path, 'BattlePassRewardExcelTable.json', 'RewardGroupId'),
        flavor_text =   load_file_grouped(path, 'BattlePassFlavorTextExcelTable.json', 'GroupId'),
        products =      load_file_grouped(path, 'ProductBattlePassExcelTable.json', 'BattlePassProductGroupId'),
        #The pass's rows of the cash shop, by the Id of their product: product Ids are unique within a product table only
        shop_cash =     {x['CashProductId']: x for x in load_generic(path, 'ShopCashExcelTable.json', key=None) if x['CategoryType'] == 'BattlePass'},
        #The region's own texts: load_data's combined localization has GL's Japanese where GL has the key
        localization =  load_generic(path, 'LocalizeExcelTable.json', key='Key', load_multipart=True),
    )


BlueArchiveTacticalRelayData = collections.namedtuple(
    'BlueArchiveTacticalRelayData',
    ['seasons', 'stages', 'rewards', 'missions', 'level_adjustment', 'apc_slots', 'favor_bonus', 'open_condition', 'damage_factors', 'etc_localization']
)

def load_tactical_relay_data(path):
    return BlueArchiveTacticalRelayData(
        seasons =           load_generic(path, 'TacticalRelaySeasonManageExcelTable.json', key='SeasonId'),
        stages =            load_file_grouped(path, 'TacticalRelayStageExcelTable.json', 'SeasonId'),
        rewards =           load_file_grouped(path, 'TacticalRelayStageRewardExcelTable.json', 'GroupId'),
        #The achievements of clearing the mode's battles, whatever the stage and season
        missions =          load_file_grouped(path, 'MissionExcelTable.json', 'CompleteConditionType')['Achieve_ClearTacticalRelayCount'],
        level_adjustment =  {x['Difficulty']: x for x in load_generic(path, 'CharacterLeveladjustmentExcelTable.json', key=None) if x['ContentType'] == 'TacticalRelay'},
        apc_slots =         load_generic(path, 'ApcSlotDefineExcelTable.json', key='ApcSlotDefineId'),
        favor_bonus =       load_generic(path, 'FavorCollectionScoreBonusExcelTable.json'),
        open_condition =    load_generic(path, 'OpenConditionExcelTable.json', key='OpenConditionContentType'),
        damage_factors =    load_generic(path, 'BulletArmorDamageFactorExcelTable.json', key=None),
        #The game's own texts, to tell which translations are of an earlier season's
        etc_localization =  load_generic(path, 'LocalizeEtcExcelTable.json', key='Key'),
    )


BlueArchiveEngraveData = collections.namedtuple(
    'BlueArchiveEngraveData',
    ['missions', 'open_condition']
)

def load_engrave_data(path):
    return BlueArchiveEngraveData(
        #The achievements of unlocking levels, whoever the student
        missions =          load_file_grouped(path, 'MissionExcelTable.json', 'CompleteConditionType')['Achieve_EngraveLevelUpCount'],
        open_condition =    load_generic(path, 'OpenConditionExcelTable.json', key='OpenConditionContentType'),
    )
