// 统一推导模型：把「用户选择 + 已加载的规则数据」一次性算成一个完整的角色。
//
// 角色卡预览（statblock.ts）与面团导出（mianbuan.ts）都只消费这里的结果、只负责序列化。

import type {
  AbilityKey, CharacterChoices, LoadedEntities, SkillKey, SpellEntry, TraitEntry,
} from '../types'
import {
  ABILITY_CN, ABILITY_KEYS, RARE_LANGUAGES, SKILL_ABILITY, SKILL_KEYS, STANDARD_LANGUAGES, cnToSkill,
} from '../data/mappings'
import { subclassFeatureLevel } from '../data/parsers'
import {
  activeFeats, allFeatSlots, deriveAbilities, deriveHp, effectiveSubrace,
  gainedFeatures, isSpeciesBonusSuppressed, pendingBonuses, resolvePendingPicks, speciesTraits,
  type DerivedAbilities,
} from './build'
import {
  classInstances, parsePrereq, perClassSpellQuotas, proficiencySummary, spellAbilityOf,
  spellsForClass, spellSlotsFor, type ClassInstance, type ClassSpellQuota, type ProficiencySummary, type SlotResult,
} from './multiclass'
import {
  ARMORS, UNARMED_STRIKE, WEAPONS, armorClassValue, armorTrained, isMonkWeapon, martialArtsDie,
  proficiencyBonus, singleDieMax, weaponAttackAbility, weaponProficient, type ArmorDef, type WeaponDef,
} from './rules'
import {
  effectiveTraitOption, featSpellChoices, featSpellPicks, grantedSpells, parseTraitTable,
  type FeatSpellChoice, type GrantedSpell,
} from './spells'
import {
  applySkillPicks, expertiseSources, grantedLanguages, languagePicks, skillChoices, toolOptions,
  type ExpertiseSource, type SkillChoice,
} from './skills'
import { classResources, type ClassResources } from './resources'

export interface FeatEntry {
  slotKey: string
  kind: 'origin' | 'general' | 'style' | 'epic'
  tag: string
  name: string
  desc: string
}

export interface ClassFeatureGroup {
  inst: ClassInstance
  byLevel: [number, string[]][]
  subclassFeatures: { level: number; feature: TraitEntry }[]
}

export interface WeaponAttack {
  def: WeaponDef
  /** 实际使用的伤害骰（武僧武艺可能提升低阶骰） */
  dice: string
  ability: AbilityKey
  mod: number
  attackBonus: number
  damageBonus: number
  proficient: boolean
  heavyUnmet?: boolean
  mastery: string | null
  notes: string[]
}

export interface SpellPick {
  name: string
  entry: SpellEntry | undefined
  /** 特性/专长/职业来源说明 */
  source: string
  classUrl?: string
}

export interface CasterSummary {
  label: string
  ability: AbilityKey
  dc: number
  attack: number
  inst?: ClassInstance
}

export interface DerivedCharacter {
  c: CharacterChoices
  loaded: LoadedEntities
  instances: ClassInstance[]
  multiclassed: boolean
  level: number
  pb: number
  abilities: DerivedAbilities
  speciesBonusSuppressed: boolean
  spTraits: TraitEntry[]
  subraceName: string
  hp: ReturnType<typeof deriveHp>
  armor: ArmorDef
  ac: number
  acFormulaLabel: string
  hasMageArmor: boolean
  armorNotes: string[]
  saves: AbilityKey[]
  /** 守护灵光等对全部豁免的固定加值（圣武士 6 级+） */
  saveBonus: number
  saveBonusNote: string
  saveTotals: Record<AbilityKey, number>
  profSkills: Set<SkillKey>
  /** 背景与职业技能重复的条目（2024 规则应改选其他技能避免浪费） */
  duplicateSkills: SkillKey[]
  skillChoices: SkillChoice[]
  expertiseSources: ExpertiseSource[]
  expertiseCount: number
  expertiseBySource: Record<string, SkillKey[]>
  expertise: SkillKey[]
  jack: boolean
  skillBonus: Record<SkillKey, number>
  initiative: number
  grantedLanguages: string[]
  languagePicks: number
  languages: string[]
  tools: string
  passivePerception: number
  passiveInvestigation: number
  passiveInsight: number
  darkvision: number
  resistances: string[]
  otherSpeeds: { fly?: number; swim?: number; climb?: number; burrow?: number }
  hasHumanResourceful: boolean
  profs: ProficiencySummary
  slots: SlotResult
  classSpellQuotas: ClassSpellQuota[]
  /** 各施法职业分别已选的法术 */
  spellsByClass: Record<string, string[]>
  casters: { inst: ClassInstance; ability: AbilityKey }[]
  /** 含职业施法与专长自选施法（如魔法学徒）的完整施法 DC/攻击列表 */
  casterSummaries: CasterSummary[]
  feats: FeatEntry[]
  classFeatures: ClassFeatureGroup[]
  granted: GrantedSpell[]
  featSpellChoices: FeatSpellChoice[]
  featSpellPicks: Record<string, string[]>
  spells: SpellPick[]
  weapons: WeaponAttack[]
  resources: ClassResources
  masteryCount: number
  masteryIds: string[]
  equipment: string[]
  sizeCn: string
  speed: number
  /** 当前角色是否拥有牧师神圣职阶 / 德鲁伊原初职阶选择 */
  hasDivineOrder: boolean
  hasPrimalOrder: boolean
}

export function featPrereqUnmet(
  desc: string,
  d: Pick<DerivedCharacter, 'level' | 'abilities' | 'profs' | 'casters' | 'slots'>
): string[] {
  const m = desc.match(/先决[：:]([^）)\n]+)/)
  if (!m) return []
  const out: string[] = []
  for (const part of m[1].split(/[，,；;]/).map(s => s.trim()).filter(Boolean)) {
    const lv = part.match(/等级\s*(\d+)/)
    const score = part.match(/(\d+)\s*\+?$/)
    const armor = part.match(/(轻甲|中甲|重甲|盾牌)受训/)
    if (lv) {
      if (d.level < +lv[1]) out.push(part)
    } else if (armor) {
      const key = ({ 轻甲: 'light', 中甲: 'medium', 重甲: 'heavy', 盾牌: 'shield' } as const)[armor[1] as '轻甲']
      if (!d.profs[key]) out.push(part)
    } else if (/施法|契约魔法/.test(part)) {
      if (!d.casters.length && !d.slots.pact) out.push(part)
    } else if (/战斗风格/.test(part)) {
      // 战斗风格先决由槽位或职业特性检查
    } else if (score) {
      const groups = parsePrereq(part)
      if (groups.length && !groups.every(g => g.some(k => d.abilities.total[k] >= +score[1]))) out.push(part)
    }
  }
  return out
}

function traitSkills(traits: TraitEntry[]): SkillKey[] {
  const out: SkillKey[] = []
  for (const t of traits) {
    const m = t.desc.match(/拥有(?:对)?([^\n。，]{1,6})技能的熟练|获得([^\n。，]{1,6})技能熟练/)
    const sk = m ? cnToSkill((m[1] ?? m[2]).trim()) : null
    if (sk) out.push(sk)
  }
  return out
}

let last: { c: CharacterChoices; loaded: LoadedEntities; d: DerivedCharacter } | null = null

export function deriveCharacter(c: CharacterChoices, loaded: LoadedEntities): DerivedCharacter {
  if (last?.c === c && last.loaded === loaded) return last.d
  const d = computeCharacter(c, loaded)
  last = { c, loaded, d }
  return d
}

function computeCharacter(c: CharacterChoices, loaded: LoadedEntities): DerivedCharacter {
  const species = loaded.species ?? undefined
  const bg = loaded.background ?? undefined
  const instances = classInstances(c, loaded)
  const abilities = deriveAbilities(c, loaded.background, species, loaded)
  const speciesBonusSuppressed = isSpeciesBonusSuppressed(c, loaded.background, species)
  const pb = proficiencyBonus(c.level)
  const spTraits = speciesTraits(species, c.subraceChoice)
  const mods = abilities.mods

  const armor = ARMORS.find(a => a.id === c.armorId) ?? ARMORS[0]
  const gained = instances.map(inst => ({ inst, names: gainedFeatures(inst.cls, inst.level).map(f => f.name) }))
  const allClassFeatureNames = gained.flatMap(g => g.names)

  const hasDivineOrder = instances.some(i => /牧师/.test(i.cls.nameCn)) || allClassFeatureNames.some(n => /神圣职阶/.test(n))
  const hasPrimalOrder = instances.some(i => /德鲁伊/.test(i.cls.nameCn)) || allClassFeatureNames.some(n => /原初职阶/.test(n))
  const divineOrder = hasDivineOrder ? (c.classOrders?.divineOrder ?? '') : ''
  const primalOrder = hasPrimalOrder ? (c.classOrders?.primalOrder ?? '') : ''

  // ---- 技能重复检测 + 熟练集合 ----
  const bgSkillSet = new Set<SkillKey>(bg?.skills ?? [])
  const duplicateSkills: SkillKey[] = []
  const seenBaseSkills = new Set<SkillKey>(bg?.skills ?? [])
  for (const s of c.classSkills) {
    if (seenBaseSkills.has(s) && !duplicateSkills.includes(s)) duplicateSkills.push(s)
    seenBaseSkills.add(s)
  }
  for (const m of c.multiclasses ?? []) {
    if (m.skill) {
      if (seenBaseSkills.has(m.skill) && !duplicateSkills.includes(m.skill)) duplicateSkills.push(m.skill)
      seenBaseSkills.add(m.skill)
    }
  }

  const profSkills = new Set<SkillKey>([
    ...bgSkillSet,
    ...c.classSkills,
    ...(c.multiclasses ?? []).map(m => m.skill).filter((x): x is SkillKey => !!x),
    ...traitSkills(spTraits),
  ])
  const choicesOfSkills = skillChoices(c, loaded)
  const picked = applySkillPicks(choicesOfSkills, c.skillPicks, profSkills)
  for (const s of picked.proficient) profSkills.add(s)

  // ---- 专长：起源 + 仍存在的升级槽位 ----
  const live = activeFeats(c, loaded)
  const feats: FeatEntry[] = []
  if (bg?.feat) {
    const origin = live.origin
    feats.push(origin
      ? { slotKey: 'origin', kind: 'origin', tag: '起源', name: origin.name, desc: origin.desc }
      : { slotKey: 'origin', kind: 'origin', tag: '起源', name: bg.feat, desc: `来自背景「${bg.nameCn}」。` })
  }
  for (const slot of allFeatSlots(c, loaded)) {
    const f = live[slot.key]
    if (!f) continue
    const tag =
      slot.kind === 'style' ? '战斗风格' :
      slot.kind === 'epic' ? '传奇恩惠' :
      slot.label.replace(/ · .*$/, '')
    feats.push({ slotKey: slot.key, kind: slot.kind, tag, name: f.name, desc: f.desc })
  }
  const featNames = feats.map(f => f.name)
  const hasFeat = (re: RegExp) => featNames.some(n => re.test(n))

  // ---- 熟练汇总（职业 + 兼职 + 神圣/原初职阶 + 子职 + 专长） ----
  const baseProfs = proficiencySummary(instances)
  const weaponProfParts = new Set(baseProfs.weapons.split(/[、，,]/).map(s => s.trim()).filter(Boolean))
  const profs: ProficiencySummary = { ...baseProfs }
  if (divineOrder === 'protector') {
    profs.heavy = true
    weaponProfParts.add('军用武器')
  }
  if (primalOrder === 'warden') {
    profs.medium = true
    weaponProfParts.add('军用武器')
  }
  // 勇气学院吟游诗人（3级）：中甲、盾牌、军用武器
  for (const inst of instances) {
    if (inst.subclass && inst.level >= 3 && /勇气学院|College of Valor/i.test(inst.subclass.nameCn + inst.subclass.nameEn)) {
      profs.medium = true
      profs.shield = true
      weaponProfParts.add('军用武器')
    }
  }
  // 2024 护甲专长
  if (hasFeat(/轻甲受训|Lightly Armored/i)) { profs.light = true; profs.shield = true }
  if (hasFeat(/中甲受训|Moderately Armored/i)) { profs.medium = true }
  if (hasFeat(/重甲受训|Heavily Armored/i)) { profs.heavy = true }
  if (weaponProfParts.has('军用武器')) weaponProfParts.delete('军用远程武器')
  profs.weapons = [...weaponProfParts].join('、')

  // ---- 职业特性 ----
  const classFeatures: ClassFeatureGroup[] = instances.map(inst => {
    const map = new Map<number, string[]>()
    for (const f of gainedFeatures(inst.cls, inst.level)) {
      map.set(f.level, [...(map.get(f.level) ?? []), f.name])
    }
    return {
      inst,
      byLevel: [...map.entries()].sort((a, b) => a[0] - b[0]),
      subclassFeatures: (inst.subclass?.features ?? [])
        .map(feature => ({ level: subclassFeatureLevel(feature.name), feature }))
        .filter(x => x.level <= inst.level),
    }
  })

  // ---- 豁免熟练与加成（起始职业 + 强韧专长 + 游荡者15级圆滑心智 + 武僧14级自律求存 + 圣武士6级守护灵光） ----
  const saveSet = new Set<AbilityKey>(loaded.cls?.saves ?? [])
  const pbs = pendingBonuses(c, loaded)
  const { valid: validPicks } = resolvePendingPicks(pbs, c.abilityPicks)
  for (const f of feats) {
    if (/强健身心|强韧|Resilient/i.test(f.name)) {
      const k = validPicks[`feat:${f.slotKey}:0`]
      if (k) saveSet.add(k)
    }
  }
  for (const { inst, names } of gained) {
    if (inst.level >= 15 && (/游荡者/.test(inst.cls.nameCn) || names.some(n => /圆滑心智/.test(n)))) {
      saveSet.add('WIS')
      saveSet.add('CHA')
    }
    if (inst.level >= 14 && (/武僧/.test(inst.cls.nameCn) || names.some(n => /自律求存/.test(n)))) {
      for (const k of ABILITY_KEYS) saveSet.add(k)
    }
  }
  const saves = ABILITY_KEYS.filter(k => saveSet.has(k))
  const paladinInst = instances.find(i => /圣武士/.test(i.cls.nameCn) && i.level >= 6)
  const saveBonus = paladinInst ? Math.max(1, mods.CHA) : 0
  const saveBonusNote = paladinInst ? `守护灵光 +${saveBonus}` : ''
  const saveTotals = Object.fromEntries(
    ABILITY_KEYS.map(k => [k, mods[k] + (saveSet.has(k) ? pb : 0) + saveBonus])
  ) as Record<AbilityKey, number>

  // ---- 法术（分职业准备 + 玄奥秘法 + 特性赋予 + 专长自选 + 手动补充） ----
  const byName = new Map(
    (loaded.spellList?.all ?? loaded.spellList?.spells ?? []).map(s => [s.name, s])
  )
  const casters = instances
    .map(inst => ({ inst, ability: spellAbilityOf(inst) }))
    .filter((x): x is { inst: ClassInstance; ability: AbilityKey } => !!x.ability)
  const classSpellQuotas = perClassSpellQuotas(instances, c.classOrders)
  const casterInsts = casters.map(x => x.inst)
  const spellsByClass: Record<string, string[]> = {}
  for (const q of classSpellQuotas) {
    spellsByClass[q.inst.cls.id] = spellsForClass(c, q.inst, casterInsts, byName)
  }

  const granted = grantedSpells(c, loaded)
  const fsChoices = featSpellChoices(c, loaded, pb)
  const fsPicks = featSpellPicks(fsChoices, c.featSpells, loaded.spellList?.all ?? [])
  const seenSpell = new Set<string>()
  const spells: SpellPick[] = []
  const addSpell = (name: string, source: string, classUrl?: string) => {
    const key = classUrl ? `${classUrl}:${name}` : name
    if (seenSpell.has(key) || seenSpell.has(name)) return
    seenSpell.add(name)
    seenSpell.add(key)
    spells.push({ name, entry: byName.get(name), source, classUrl })
  }

  // 分职业准备的法术
  if (classSpellQuotas.length > 0) {
    for (const q of classSpellQuotas) {
      const src = classSpellQuotas.length > 1 ? q.inst.cls.nameCn : ''
      for (const name of spellsByClass[q.inst.cls.id] ?? []) addSpell(name, src, q.inst.cls.id)
      // 魔契师玄奥秘法（6-9环）
      for (const ring of q.arcanumRings) {
        const pickedName = c.mysticArcanum?.[ring]
        if (pickedName) addSpell(pickedName, `玄奥秘法（${ring}环）`, q.inst.cls.id)
      }
    }
  } else {
    for (const name of c.spells) addSpell(name, '')
  }
  for (const g of granted) addSpell(g.name, g.source)
  for (const ch of fsChoices) {
    for (const name of fsPicks[ch.key] ?? []) addSpell(name, ch.source)
  }
  for (const name of c.spellsText.split('\n').map(s => s.trim()).filter(Boolean)) {
    // 尝试从法术速查表回查完整元数据（修复导入法术变为 0 环的问题）
    const exact = byName.get(name) ?? [...byName.values()].find(s => s.name.startsWith(name))
    addSpell(exact?.name ?? name, '')
  }

  // 施法 DC/攻击汇总（含职业施法 + 专长自选施法属性）
  const casterSummaries: CasterSummary[] = casters.map(({ inst, ability }) => ({
    label: inst.cls.nameCn,
    ability,
    dc: 8 + pb + mods[ability],
    attack: pb + mods[ability],
    inst,
  }))
  for (const ch of fsChoices) {
    const ab = c.featSpells?.[ch.key]?.ability
    if (ab && !casterSummaries.some(s => s.label === ch.source)) {
      casterSummaries.push({
        label: ch.source,
        ability: ab,
        dc: 8 + pb + mods[ab],
        attack: pb + mods[ab],
      })
    }
  }

  // ---- 武器：熟练、战斗风格、精通、2024 重型 13+、武僧武艺 ----
  const masteryCount =
    gained.reduce((n, { inst, names }) => {
      const col = inst.cls.levels.find(r => r.level === inst.level)?.extras['武器精通']
      return n + (col && /^\d+$/.test(col) ? parseInt(col, 10) : names.includes('武器精通') ? 2 : 0)
    }, 0) + featNames.filter(n => /武器大师/.test(n)).length
  const masteryIds = (c.masteryIds ?? []).filter(id => {
    const w = WEAPONS.find(x => x.id === id)
    return !!w && weaponProficient(w, profs.weapons)
  }).slice(0, masteryCount)

  const archery = hasFeat(/箭术|Archery/i)
  const dueling = hasFeat(/对决|Dueling/i)
  const thrownStyle = hasFeat(/投掷武器战斗|Thrown Weapon/i)
  const gwf = hasFeat(/巨武器战斗|Great Weapon/i)
  const monkInst = instances.find(i => /武僧/.test(i.cls.nameCn))
  const maActive = !!monkInst && armor.id === 'none' && !c.shield
  const maDie = monkInst ? martialArtsDie(monkInst.level) : null

  const buildWeapon = (def: WeaponDef, isUnarmed = false): WeaponAttack => {
    const monkCanUseDex = maActive && (isUnarmed || isMonkWeapon(def))
    const ability: AbilityKey = monkCanUseDex
      ? (mods.DEX > mods.STR ? 'DEX' : 'STR')
      : weaponAttackAbility(def, mods.STR, mods.DEX)
    const mod = mods[ability]
    const proficient = isUnarmed ? true : weaponProficient(def, profs.weapons)
    const notes: string[] = []
    let damageBonus = mod
    let dice = def.dice
    if (monkCanUseDex && maDie && (isUnarmed || singleDieMax(def.dice) < singleDieMax(maDie))) {
      dice = maDie
      notes.push(`武艺骰 ${maDie}`)
    }
    if (!proficient) notes.push('未熟练：攻击不加熟练加值')
    // 2024 箭术适用于所有远程武器（包含飞镖）
    const applyArchery = archery && !!def.ranged
    if (applyArchery) notes.push('箭术 +2 命中')
    if (dueling && !isUnarmed && !def.ranged && !def.twoHanded) {
      damageBonus += 2
      notes.push('对决 +2 伤害（单手持用、未持其他武器时）')
    }
    if (thrownStyle && def.thrown) notes.push('投掷武器战斗：投掷命中 +2 伤害')
    if (gwf && !def.ranged && (def.twoHanded || def.versatile)) notes.push('巨武器战斗：双手持握时伤害骰 1、2 视为 3')
    // 2024 重型武器属性要求：近战力量 ≥13，远程敏捷 ≥13
    let heavyUnmet = false
    if (def.heavy) {
      if (def.ranged && abilities.total.DEX < 13) {
        heavyUnmet = true
        notes.push('重型远程武器需敏捷 ≥13，否则攻击检定劣势')
      } else if (!def.ranged && abilities.total.STR < 13) {
        heavyUnmet = true
        notes.push('重型近战武器需力量 ≥13，否则攻击检定劣势')
      }
    }
    return {
      def, dice, ability, mod, damageBonus, proficient, heavyUnmet, notes,
      attackBonus: mod + (proficient ? pb : 0) + (applyArchery ? 2 : 0),
      mastery: !isUnarmed && masteryIds.includes(def.id) ? def.mastery : null,
    }
  }

  const weapons: WeaponAttack[] = c.weaponIds
    .map(id => WEAPONS.find(w => w.id === id))
    .filter((w): w is WeaponDef => !!w)
    .map(w => buildWeapon(w))
  if (monkInst && !weapons.some(w => w.def.id === 'unarmed')) {
    weapons.unshift(buildWeapon(UNARMED_STRIKE, true))
  }

  // ---- 技能：专精、万事通、神圣/原初职阶加成、先攻、被动检定 ----
  const expSources = expertiseSources(instances, live)
  const expertiseCount = expSources.reduce((n, s) => n + s.count, 0)
  const expertise: SkillKey[] = [...picked.expertise]
  const expertiseBySource: Record<string, SkillKey[]> = {}
  for (const src of expSources) {
    const ok = (c.expertisePicks?.[src.key] ?? [])
      .filter(s => profSkills.has(s) && (!src.options || src.options.includes(s)) && !expertise.includes(s))
      .slice(0, src.count)
    expertiseBySource[src.key] = ok
    expertise.push(...ok)
  }
  const jack = gained.some(g => g.names.includes('万事通'))
  const wisOrderBonus = Math.max(1, mods.WIS)
  const skillBonus = Object.fromEntries(SKILL_KEYS.map(s => {
    const prof = expertise.includes(s) ? 2 * pb : profSkills.has(s) ? pb : jack ? Math.floor(pb / 2) : 0
    let orderExtra = 0
    if (divineOrder === 'thaumaturge' && (s === 'arcana' || s === 'religion')) orderExtra += wisOrderBonus
    if (primalOrder === 'magician' && (s === 'arcana' || s === 'nature')) orderExtra += wisOrderBonus
    return [s, mods[SKILL_ABILITY[s]] + prof + orderExtra]
  })) as Record<SkillKey, number>
  const initiative = mods.DEX + (hasFeat(/^警戒|Alert/i) ? pb : 0)

  // ---- 语言与工具 ----
  const langsGranted = grantedLanguages(
    species?.languageText ?? '', allClassFeatureNames, [...STANDARD_LANGUAGES, ...RARE_LANGUAGES.map(r => r.name)]
  ).filter(l => l !== '通用语')
  const langPicks = languagePicks(allClassFeatureNames)
  const freeLangs = c.languages.filter(l => l !== '通用语' && !langsGranted.includes(l)).slice(0, langPicks)
  const languages = [...new Set(['通用语', ...langsGranted, ...freeLangs])]
  const toolOpts = bg ? toolOptions(bg.tool) : null
  const bgTool = toolOpts?.includes(c.toolChoice) ? c.toolChoice : bg?.tool ?? ''
  const tools = [...new Set([bgTool, ...profs.tools.split(/[、，,]/).map(s => s.trim())].filter(Boolean))].join('、')

  // ---- 护甲等级（2024 RAW：兼职不重复获得无甲防御；防御风格修正；法师护甲启用开关） ----
  const armorNotes: string[] = []
  const trained = armorTrained(armor, profs)
  const shieldOk = c.shield && profs.shield
  if (!trained) armorNotes.push(`未受训${armor.category}：力量/敏捷相关 D20 检定劣势，且无法施法`)
  if (c.shield && !profs.shield) armorNotes.push('未受训盾牌：不提供 AC 加值')
  if (armor.stealthDisadv) armorNotes.push('隐匿检定劣势')
  const slowed = !!armor.strReq && abilities.total.STR < armor.strReq
  if (slowed) armorNotes.push(`力量低于 ${armor.strReq}：速度 −10 尺`)

  const formulas: { label: string; ac: number }[] = [
    { label: armor.id === 'none' ? '10+敏捷' : armor.nameCn, ac: armorClassValue(armor, mods.DEX, false) },
  ]
  const hasMageArmor = spells.some(s => /^法师护甲|Mage Armor/i.test(s.name))
  if (armor.id === 'none') {
    // 2024 兼职规则：若你已拥有「无甲防御」特性，则无法从另一职业再次获得它（只取最先获得的那个职业）
    const firstUnarmored = gained.find(({ names }) => names.some(n => /无甲防御/.test(n)))
    if (firstUnarmored) {
      if (/武僧/.test(firstUnarmored.inst.cls.nameCn)) {
        if (!c.shield) formulas.push({ label: '无甲防御（感知）', ac: 10 + mods.DEX + mods.WIS })
      } else {
        formulas.push({ label: '无甲防御（体质）', ac: 10 + mods.DEX + mods.CON })
      }
    }
    // 子职无甲 AC 公式（如龙族体魄 10+敏捷+魅力、舞蹈学院 10+敏捷+魅力）
    for (const { inst } of gained) {
      if (inst.subclass && inst.level >= 3 && /舞蹈学院|College of Dance/i.test(inst.subclass.nameCn + inst.subclass.nameEn) && !c.shield) {
        formulas.push({ label: '炫目舞步（魅力）', ac: 10 + mods.DEX + mods.CHA })
      }
      for (const f of inst.subclass?.features ?? []) {
        if (subclassFeatureLevel(f.name) > inst.level) continue
        const m = f.desc.match(/(?:基础\s*)?AC\s*等于\s*10\s*[+＋]\s*你的敏捷调整值\s*[+＋]\s*你的(\S{2})调整值/)
        const ab = m && (Object.entries(ABILITY_CN).find(([, cn]) => cn === m[1])?.[0] as AbilityKey | undefined)
        if (ab) formulas.push({ label: `${f.name.replace(/^\d+\s*级\s*[：:]/, '').replace(/\s*[A-Za-z].*$/, '')}（${m![1]}）`, ac: 10 + mods.DEX + mods[ab] })
      }
    }
    if (hasMageArmor && c.mageArmorActive) {
      formulas.push({ label: '法师护甲', ac: 13 + mods.DEX })
    }
  }
  const best = formulas.reduce((a, b) => (b.ac > a.ac ? b : a))
  if (best !== formulas[0]) armorNotes.push(best.label)
  const defense = hasFeat(/防御|Defense/i) && armor.id !== 'none'
  if (defense) armorNotes.push('防御战斗风格 +1')
  const ac = best.ac + (shieldOk ? 2 : 0) + (defense ? 1 : 0)
  if (armor.id === 'none' && hasMageArmor && !c.mageArmorActive) {
    armorNotes.push(`法师护甲生效时 AC ${Math.max(ac, 13 + mods.DEX + (shieldOk ? 2 : 0))}`)
  }

  // ---- 种族特质表带来的速度/黑暗视觉修正 + 其他移动速度 + 抗性 ----
  let speed = species?.speed || 30
  let darkvision = 0
  const resistances: string[] = []
  const otherSpeeds: DerivedCharacter['otherSpeeds'] = {}

  for (const t of spTraits) {
    const dvM = (t.name + t.desc).match(/(\d+)\s*英?尺.{0,6}黑暗视觉|黑暗视觉.{0,10}?(\d+)\s*英?尺/)
    if (/黑暗视觉/.test(t.name + t.desc) && dvM) {
      darkvision = Math.max(darkvision, parseInt(dvM[1] ?? dvM[2], 10))
    }
    // 选项表当前选中行（如木精灵速度提升至 35 尺、卓尔黑暗视觉提升至 120 尺）
    const tb = parseTraitTable(t)
    if (tb) {
      const chosen = effectiveTraitOption(tb, c.traitOptions[t.name])
      const row = tb.rows.find(r => r.name === chosen)
      if (row) {
        const rowText = row.cells.join(' ')
        const spM = rowText.match(/速度(?:提升|增加|变为|改为)至?\s*(\d+)\s*英?尺/)
        if (spM) speed = Math.max(speed, parseInt(spM[1], 10))
        const rDvM = rowText.match(/黑暗视觉[^。；]*?(\d+)\s*英?尺/)
        if (rDvM) darkvision = Math.max(darkvision, parseInt(rDvM[1], 10))
      }
    }
    // 飞行 / 游泳 / 攀爬速度
    const flyM = t.desc.match(/飞行速度[：:为]?\s*(\d+)\s*英?尺|等于你的(?:步行)?速度的飞行速度/)
    if (flyM) otherSpeeds.fly = flyM[1] ? parseInt(flyM[1], 10) : speed
    const swimM = t.desc.match(/游泳速度[：:为]?\s*(\d+)\s*英?尺|等于你的(?:步行)?速度的游泳速度/)
    if (swimM) otherSpeeds.swim = swimM[1] ? parseInt(swimM[1], 10) : speed
    const climbM = t.desc.match(/攀爬速度[：:为]?\s*(\d+)\s*英?尺|等于你的(?:步行)?速度的攀爬速度/)
    if (climbM) otherSpeeds.climb = climbM[1] ? parseInt(climbM[1], 10) : speed
    // 伤害抗性
    const resM = t.desc.match(/(?:对)?([\u4e00-\u9fa5、和与]{1,12})伤害(?:具有|拥有)?抗性/)
    if (resM && !resistances.includes(resM[1])) resistances.push(resM[1])
  }

  for (const { inst, names } of gained) {
    const row = inst.cls.levels.find(r => r.level === inst.level)
    const unarmored = row?.extras['无甲移动']?.match(/\d+/)
    if (unarmored && armor.id === 'none' && !c.shield) speed += parseInt(unarmored[0], 10)
    if (names.some(n => /快速移动/.test(n)) && armor.category !== '重甲') speed += 10
  }
  if (slowed) speed -= 10

  const hasHumanResourceful = spTraits.some(t => /足智多谋|Resourceful/i.test(t.name))

  const cls = loaded.cls
  const equipment: string[] = []
  if (cls && cls.equipmentOptions[c.classEquipChoice]) {
    equipment.push(`职业装备：${cls.equipmentOptions[c.classEquipChoice]}`)
  }
  if (bg && bg.equipmentOptions[c.bgEquipChoice]) {
    equipment.push(`背景装备：${bg.equipmentOptions[c.bgEquipChoice]}`)
  }

  return {
    c,
    loaded,
    instances,
    multiclassed: instances.length > 1,
    level: c.level,
    pb,
    abilities,
    speciesBonusSuppressed,
    spTraits,
    subraceName: effectiveSubrace(species, c.subraceChoice),
    hp: deriveHp(c, loaded, spTraits, abilities.mods.CON),
    armor,
    ac,
    acFormulaLabel: best.label + (shieldOk ? ' + 盾牌' : '') + (defense ? ' + 防御' : ''),
    hasMageArmor,
    armorNotes,
    saves,
    saveBonus,
    saveBonusNote,
    saveTotals,
    profSkills,
    duplicateSkills,
    skillChoices: choicesOfSkills,
    expertiseSources: expSources,
    expertiseCount,
    expertiseBySource,
    expertise,
    jack,
    skillBonus,
    initiative,
    grantedLanguages: langsGranted,
    languagePicks: langPicks,
    languages,
    tools,
    passivePerception: 10 + skillBonus.perception,
    passiveInvestigation: 10 + skillBonus.investigation,
    passiveInsight: 10 + skillBonus.insight,
    darkvision,
    resistances,
    otherSpeeds,
    hasHumanResourceful,
    profs,
    slots: spellSlotsFor(instances),
    classSpellQuotas,
    spellsByClass,
    casters,
    casterSummaries,
    feats,
    classFeatures,
    granted,
    featSpellChoices: fsChoices,
    featSpellPicks: fsPicks,
    spells,
    weapons,
    resources: classResources(instances, abilities.mods),
    masteryCount,
    masteryIds,
    equipment,
    sizeCn: c.sizeChoice || species?.sizeOptions[0] || '中型',
    speed,
    hasDivineOrder,
    hasPrimalOrder,
  }
}
