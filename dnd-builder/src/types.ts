// ---------- E5StatblockIn 输出格式（与给定 JSON Schema 一一对应） ----------

export type AbilityKey = 'STR' | 'DEX' | 'CON' | 'INT' | 'WIS' | 'CHA'

export interface LimitedUse {
  name: string
  description?: string | null
  uses: number
  resets?: string[]
}

export interface Action {
  name: string
  desc: string
  attack_bonus?: number | null
  stat_bonus?: AbilityKey[]
  damage_dice?: string | null
  limit?: LimitedUse | null
}

export interface ArmorClass {
  value: number
  special?: string | null
}

export interface Hitpoints {
  value: number
  hit_dice?: string | null
}

export interface Speed {
  walk?: number | null
  fly?: number | null
  swim?: number | null
  climb?: number | null
  burrow?: number | null
  hover?: number | null
  lightwalking?: number | null
  notes?: string | null
}

export interface Stats {
  strength?: number | null
  dexterity?: number | null
  constitution?: number | null
  intelligence?: number | null
  wisdom?: number | null
  charisma?: number | null
}

export interface SavingThrows {
  strength_save?: number | null
  dexterity_save?: number | null
  constitution_save?: number | null
  intelligence_save?: number | null
  wisdom_save?: number | null
  charisma_save?: number | null
}

export type SkillKey =
  | 'acrobatics' | 'animal_handling' | 'arcana' | 'athletics' | 'deception'
  | 'history' | 'insight' | 'intimidation' | 'investigation' | 'medicine'
  | 'nature' | 'perception' | 'performance' | 'persuasion' | 'religion'
  | 'sleight_of_hand' | 'stealth' | 'survival'

export type Skills = Partial<Record<SkillKey, number | null>>

export interface SpellSlots {
  level: number
  limit: LimitedUse
}

export interface E5Statblock {
  name: string
  about?: string | null
  size: string
  type: string
  subtype?: string | null
  group?: string | null
  alignment?: string
  armor_class: ArmorClass
  hp: Hitpoints
  speed: Speed
  stats: Stats
  saving_throws: SavingThrows
  perception?: number | null
  skills?: Skills | null
  damage_vulnerabilities?: string | null
  damage_resistances?: string | null
  damage_immunities?: string | null
  condition_immunities?: string | null
  senses?: string[]
  languages?: string[]
  items?: string[]
  challenge_rating?: string | null
  cr?: number | null
  actions?: Action[]
  bonus_actions?: Action[]
  reactions?: Action[]
  legendary_desc?: string | null
  legendary_actions?: Action[]
  special_abilities?: Action[]
  spell_slots?: SpellSlots[]
  spells?: string[]
  spell_dc?: string | null
  spell_attack?: string | null
  limits?: LimitedUse[]
  source?: string | null
}

// ---------- 从仓库解析出的内容数据 ----------

export interface TraitEntry {
  name: string
  desc: string
}

/** 亚种：与种族共通特质并存的一组附加特质（如谦卑林鸦族下的昏鸦族/煽鸦族） */
export interface SubraceEntry {
  name: string
  desc: string
  traits: TraitEntry[]
  /** 以「属性值提升/增加」形式给出的加值原文（该类段落不进特质列表，但加值仍需生效） */
  abilityBonusText: string
}

export interface SpeciesData {
  id: string
  nameCn: string
  nameEn: string
  creatureType: string
  sizeOptions: string[] // ['中型'] 或 ['中型', '小型']
  sizeNote: string
  speed: number
  traits: TraitEntry[] // 共通特质
  subraces: SubraceEntry[] // 可选亚种，空数组表示该种族无亚种
  /** 同 SubraceEntry.abilityBonusText，种族层级的加值原文 */
  abilityBonusText: string
  /** 「语言」段原文（2014/第三方种族直接给语言） */
  languageText: string
  desc: string
}

export interface BackgroundData {
  id: string
  nameCn: string
  nameEn: string
  abilities: AbilityKey[] // 可加值的三项属性
  feat: string
  skills: SkillKey[]
  skillsRaw: string
  tool: string
  equipmentOptions: string[]
  desc: string
}

export interface ClassLevelRow {
  level: number
  pb: number
  features: string[]
  cantrips?: number
  preparedSpells?: number
  slots?: Partial<Record<number, number>> // 环阶 -> 法术位数
  pactSlots?: { count: number; level: number }
  extras: Record<string, string>
}

export interface SubclassData {
  id: string
  nameCn: string
  nameEn: string
  desc: string
  features: TraitEntry[]
}

export interface ClassData {
  id: string
  nameCn: string
  nameEn: string
  flavor: string
  primaryAbility: string
  hitDie: number
  saves: AbilityKey[]
  skillChoiceCount: number
  skillChoices: SkillKey[] | 'any'
  skillChoicesRaw: string
  weaponProf: string
  armorTraining: string
  toolProf: string
  equipmentOptions: string[]
  spellAbility: AbilityKey | null
  /** 「作为兼职角色」段原文：兼职时获得的部分熟练，第三方职业还含兼职先决 */
  multiclassText: string
  levels: ClassLevelRow[]
  subclasses: SubclassData[]
}

export interface RepoMeta {
  sha: string
  shortSha: string
  branch: string
  commitDate: string
  fetchedAt: string
}

/** 万法大全速查表中的一个法术条目 */
export interface SpellEntry {
  ring: number // 0 = 戏法
  school: string
  name: string // 中文名+英文名
  source: string // 来源书缩写（PHB24 / XGE / TCE …）
  classes: string[] // 可用职业（中文全名，由速查表的单字缩写还原）
  castingTime: string
  components: string // 如 "V/S/M"
  ritual: boolean
  concentration: boolean
}

export interface SpellList {
  classTitle: string
  spells: SpellEntry[] // 该职业可选的法术
  all: SpellEntry[] // 未按职业过滤的全表（种族/专长赋予的法术不受职业列表限制）
}

/** 专长速查中的一页（一页含多个专长） */
export interface FeatPage {
  title: string
  feats: TraitEntry[]
}

/** 兼职职业对应的已解析实体（以 classUrl 为键，见 LoadedEntities.multiclasses） */
export interface LoadedMulticlass {
  cls: ClassData | null
  subclass: SubclassData | null
}

/** 当前选中并已解析完成的实体集合 */
export interface LoadedEntities {
  cls: ClassData | null // 起始职业
  subclass: SubclassData | null // 起始职业的子职
  species: SpeciesData | null
  background: BackgroundData | null
  spellList: SpellList | null
  /** 以兼职职业的 classUrl 为键：按 url 查找，增删兼职时异步加载也不会错位 */
  multiclasses: Record<string, LoadedMulticlass>
}

// ---------- 车卡过程中的用户选择 ----------

export type AbilityMethod = 'array' | 'pointbuy' | 'roll' | 'custom'

/** 生命值取值方式：固定平均值 / 逐级投骰 / 手动指定 */
export type HpMethod = 'average' | 'roll' | 'manual'

/** 一个兼职职业（起始职业仍由 classUrl/subclassUrl 表示） */
export interface MulticlassPick {
  classUrl: string
  subclassUrl: string
  level: number // 该职业的等级
  skill: SkillKey | null // 兼职时该职业提供的一项自选技能（若有）
}

export interface CharacterChoices {
  name: string
  alignment: string
  level: number
  classUrl: string // 起始职业：仓库内页面路径，即 TOC 索引中的 url
  subclassUrl: string
  /** 兼职职业。level 为角色总等级，起始职业等级 = level − Σ兼职等级 */
  multiclasses: MulticlassPick[]
  speciesUrl: string
  subraceChoice: string // 亚种名称（种族无亚种时为空）
  sizeChoice: string
  backgroundUrl: string
  bgBonusMode: '2+1' | '1+1+1'
  bgPlus2: AbilityKey | null // 2+1 模式下 +2 的属性
  bgPlus1: AbilityKey | null // 2+1 模式下 +1 的属性
  abilityPicks: Record<string, AbilityKey | null> // 待分配加值槽位键 -> 指定的属性
  bonusSchemes: Record<string, number> // 加值来源键 -> 所选方案索引（原文含「或者」时）
  traitOptions: Record<string, string> // 选项式特质（精灵血系、邪魔遗赠…）-> 所选行名
  abilityMethod: AbilityMethod
  /** 2024 规则下忽略旧版/第三方种族的属性加值；开启此项则允许叠加（房规兼容） */
  useLegacySpeciesBonus: boolean
  /** 2024 职业内置分支选项（如牧师神圣职阶 protector/thaumaturge、德鲁伊原初职阶 warden/magician） */
  classOrders: Record<string, string>
  hpMethod: HpMethod
  hpRolls: number[] // 旧版扁平投骰（向后兼容）
  /** 按职业 url 分存的逐级生命骰（索引 0 为该职业首个按升级算的等级），避免升级/兼职错位 */
  hpRollsByClass: Record<string, number[]>
  hpManual: number | null // 手动指定的生命值上限
  baseScores: Record<AbilityKey, number | null>
  rolledSets: number[][] // 投骰生成的 5 组候选数组
  rollSetIndex: number // 当前选用的组索引（-1 表示未选）
  classSkills: SkillKey[]
  /** 种族/专长自选技能：SkillChoice.key -> 所选技能 */
  skillPicks: Record<string, SkillKey[]>
  /** 专精：ExpertiseSource.key -> 所选技能（须已熟练；超出名额的保留但不生效） */
  expertisePicks: Record<string, SkillKey[]>
  classEquipChoice: number
  bgEquipChoice: number
  armorId: string
  shield: boolean
  /** 若角色习得法师护甲且未穿甲，是否启用 13+敏捷 计算 AC */
  mageArmorActive: boolean
  weaponIds: string[]
  /** 武器精通选择的武器 id（超出名额的保留但不生效） */
  masteryIds: string[]
  languages: string[]
  /** 背景工具为「选择一种赌具」之类时的具体选择 */
  toolChoice: string
  spells: string[] // 旧版扁平法术列表（向后兼容）
  /** 按职业 classUrl 分开准备的法术列表（符合 5E 兼职分职业准备规则） */
  spellsByClass: Record<string, string[]>
  /** 魔契师 11/13/15/17 级玄奥秘法（6–9 环各 1 道） */
  mysticArcanum: Record<number, string>
  /** 特性或房规解锁的额外跨职法术列表（如魔法奥秘、神圣之魂、特殊子职等） */
  extraSpellLists?: string[]
  /** 职业可选菜单资源选择项（超魔法、魔能祈唤、战技、血咒等）：resourceUrl -> 已选条目 */
  featurePicks?: Record<string, TraitEntry[]>
  spellsText: string // 额外自由输入的法术
  /** 专长/种族自选法术：FeatSpellChoice.key -> 所选列表、法术与施法属性 */
  featSpells: Record<string, { list: string; spells: string[]; ability?: AbilityKey }>
  feats: Record<string, TraitEntry> // 槽位 key（origin/style/lv4/lv19epic…）-> 已选专长快照
  heroicInspiration: boolean
  about: string
}
