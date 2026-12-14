// 角色规则的基础构件：属性值、生命值、专长槽位、种族特质/亚种、属性加值分配。
// 完整角色由 character.ts 的 deriveCharacter 组装，statblock.ts / mianbuan.ts 只做序列化。

import { subclassFeatureLevel } from '../data/parsers'
import type {
  AbilityKey, BackgroundData, CharacterChoices, ClassData, LoadedEntities,
  SpeciesData, SubclassData, TraitEntry,
} from '../types'
import {
  ABILITY_KEYS, mergeAbilityBonus, parseAbilityBonus, type AbilityBonusSpec,
} from '../data/mappings'
import { abilityMod, hpPerLevelAverage } from './rules'
import { classInstances, hitDieSequence } from './multiclass'

export interface DerivedAbilities {
  base: Record<AbilityKey, number>
  /** 种族 + 背景加值（角色创建时确定） */
  bonus: Record<AbilityKey, number>
  /** 成长：专长、升级属性值提升与 20 级职业顶点带来的增长 */
  growth: Record<AbilityKey, number>
  total: Record<AbilityKey, number>
  mods: Record<AbilityKey, number>
}

/**
 * 计算背景 +2/+1 的有效落点：未显式选择时回退到背景列出的前两项，
 * 保证永远是有效属性（无需空占位项），且下拉显示值与实际加值一致。
 */
export function effectiveBgChoice(
  c: CharacterChoices,
  bg: BackgroundData | null
): { plus2: AbilityKey | null; plus1: AbilityKey | null } {
  if (!bg || bg.abilities.length === 0) return { plus2: null, plus1: null }
  const plus2 =
    c.bgPlus2 && bg.abilities.includes(c.bgPlus2) ? c.bgPlus2 : bg.abilities[0]
  const plus1 =
    c.bgPlus1 && bg.abilities.includes(c.bgPlus1) && c.bgPlus1 !== plus2
      ? c.bgPlus1
      : bg.abilities.find(k => k !== plus2) ?? null
  return { plus2, plus1 }
}

/**
 * 种族的实际生效特质 = 共通特质 + 所选亚种的特质。
 */
export function speciesTraits(
  species: SpeciesData | null | undefined,
  subraceChoice: string
): TraitEntry[] {
  if (!species) return []
  const name = effectiveSubrace(species, subraceChoice)
  const sub = (species.subraces ?? []).find(s => s.name === name)
  return sub ? [...species.traits, ...sub.traits] : species.traits
}

/** 亚种未选或已失效时回退到第一个（保证有亚种的种族总有确定结果） */
export function effectiveSubrace(species: SpeciesData | null | undefined, choice: string): string {
  const subs = species?.subraces ?? []
  if (subs.length === 0) return ''
  return subs.some(s => s.name === choice) ? choice : subs[0].name
}

/** 2024 规则：使用 2024 背景（自带属性加值）时，忽略 2014/第三方旧种族的属性加值（除非用户主动勾选房规兼容） */
export function isSpeciesBonusSuppressed(
  c: CharacterChoices,
  bg: BackgroundData | null | undefined,
  species: SpeciesData | null | undefined
): boolean {
  if (!species || c.useLegacySpeciesBonus) return false
  if (!bg || bg.abilities.length === 0) return false
  const sp = speciesAbilityBonus(species, c.subraceChoice)
  return Object.keys(sp.fixed).length > 0 || sp.schemes.length > 0
}

/**
 * 某职业实例对应每一级升级（不含起始职业 1 级）的投骰列表。
 * 优先读按职业 url 分存的 hpRollsByClass（升级主职业不会导致兼职骰值错位）；
 * 旧存档没有 hpRollsByClass 时按旧版扁平 hpRolls 切片兜底。
 */
export function hpRollEntries(
  c: CharacterChoices,
  loaded: LoadedEntities
): { classUrl: string; className: string; classLevel: number; totalLevel: number; hitDie: number; indexInClass: number; roll: number }[] {
  const instances = classInstances(c, loaded)
  const out: { classUrl: string; className: string; classLevel: number; totalLevel: number; hitDie: number; indexInClass: number; roll: number }[] = []
  let flatIdx = 0
  let totalLv = 1
  for (const inst of instances) {
    const startLv = inst.primary ? 2 : 1
    const byClass = c.hpRollsByClass?.[inst.cls.id]
    for (let lv = startLv; lv <= inst.level; lv++) {
      totalLv++
      const idx = lv - startLv
      const raw = byClass?.[idx] ?? (byClass ? undefined : c.hpRolls[flatIdx])
      const clamped = raw != null ? Math.max(1, Math.min(inst.cls.hitDie, raw)) : hpPerLevelAverage(inst.cls.hitDie)
      out.push({
        classUrl: inst.cls.id,
        className: inst.cls.nameCn,
        classLevel: lv,
        totalLevel: totalLv,
        hitDie: inst.cls.hitDie,
        indexInClass: idx,
        roll: clamped,
      })
      flatIdx++
    }
  }
  return out
}

/**
 * 生命值上限的唯一计算入口。
 * 规则：
 * - 起始职业 1 级取生命骰最大值 + 体质调整值（至少 1）
 * - 之后每一级（含兼职首级）按该级职业生命骰取平均值或逐级投骰 + 体质调整值，每级至少 +1（2024 PHB）
 * - 矮人刚毅（+1/级）、强健身心 Tough（+2/级）、龙族体魄等子职加成叠加其上
 * - 手动模式直接采用用户填写的数值
 */
export function deriveHp(
  c: CharacterChoices,
  loaded: LoadedEntities,
  spTraits: TraitEntry[],
  conMod: number
): { max: number; hitDie: number; dice: number[]; bonusPerLevel: number; featureNotes: string[]; source: string } {
  const instances = classInstances(c, loaded)
  const seq = hitDieSequence(instances)
  const hitDie = seq[0] ?? 8
  const dice = seq.length ? seq : Array.from({ length: c.level }, () => 8)

  // 每级额外生命值：矮人刚毅（+1/级）、健壮 Tough（+2/级；注意《5E不全书》中「强健身心」是 Resilient 而非 Tough！）
  let bonusPerLevel = 0
  if (spTraits.some(t => /生命值(?:上限|最大值)(?:加|提升|增加)\s*1/.test(t.desc))) bonusPerLevel += 1
  if (Object.values(activeFeats(c, loaded)).some(f => /(?:^|\s)健壮|\bTough\b/i.test(f.name))) bonusPerLevel += 2

  // 子职的生命值上限加成（如龙族体魄）
  let featureBonus = 0
  const featureNotes: string[] = []
  for (const i of instances) {
    for (const f of i.subclass?.features ?? []) {
      const lv = subclassFeatureLevel(f.name)
      const m = f.desc.match(/生命值(?:上限|最大值)(?:提升|增加)\s*(\d+)[^。]*?。?[^。]{0,4}?(?:此后|之后|每当)[^。]{0,14}?等级[^。]{0,12}?(?:提升|增加)\s*1/)
      if (!m || lv > i.level) continue
      const n = +m[1] + (i.level - lv)
      featureBonus += n
      featureNotes.push(`${f.name.replace(/^\d+\s*级\s*[：:]/, '').replace(/\s*[A-Za-z].*$/, '')} +${n}`)
    }
  }

  if (c.hpMethod === 'manual' && c.hpManual != null) {
    return { max: Math.max(1, c.hpManual), hitDie, dice, bonusPerLevel, featureNotes: [], source: '手动指定' }
  }

  // 每级独立下限 1 HP
  let base = Math.max(1, dice[0] + conMod)
  if (instances.length > 0) {
    const entries = hpRollEntries(c, loaded)
    for (const e of entries) {
      const r = c.hpMethod === 'roll' ? e.roll : hpPerLevelAverage(e.hitDie)
      base += Math.max(1, r + conMod)
    }
  } else {
    for (let i = 1; i < dice.length; i++) {
      const r = c.hpMethod === 'roll'
        ? Math.max(1, Math.min(dice[i], c.hpRolls[i - 1] ?? hpPerLevelAverage(dice[i])))
        : hpPerLevelAverage(dice[i])
      base += Math.max(1, r + conMod)
    }
  }
  return {
    max: base + bonusPerLevel * dice.length + featureBonus,
    hitDie,
    dice,
    bonusPerLevel,
    featureNotes,
    source: c.hpMethod === 'roll' ? '逐级投骰' : '固定平均值',
  }
}

// ---------- 专长槽位（按 5R 升级规则从职业等级表推导） ----------

export interface FeatSlot {
  key: string
  label: string
  kind: 'general' | 'style' | 'epic' | 'origin'
  level: number
}

/** 判断某专长是否属于传奇恩惠（总等级 19+ 可在任意通用槽或传奇槽选择，属性上限 30） */
export function isEpicBoonFeat(feat: TraitEntry | undefined): boolean {
  if (!feat) return false
  return /传奇恩惠|Epic Boon/i.test(feat.name + '\n' + feat.desc.slice(0, 100))
}

/** 判断某专长是否允许重复选取（2024 规则：仅带「复选」词条或「属性值提升」可复选） */
export function isFeatRepeatable(feat: TraitEntry): boolean {
  return /属性值提升|Ability Score Improvement/i.test(feat.name) ||
    /复选|可重复|Repeatable/i.test(feat.desc)
}

export function featSlots(
  cls: ClassData | null,
  level: number,
  prefix = '',
  classTag = '',
  subclass?: SubclassData | null
): FeatSlot[] {
  if (!cls) return []
  const out: FeatSlot[] = []
  let styleCount = 0
  for (const row of cls.levels) {
    if (row.level > level) break
    const fs = row.features.join(' ')
    if (/战斗风格/.test(fs)) {
      styleCount++
      const suffix = styleCount === 1 ? 'style' : `style${styleCount}`
      out.push({ key: `${prefix}${suffix}`, label: `${classTag}战斗风格（${row.level}级职业特性）`, kind: 'style', level: row.level })
    }
    if (/属性值提升/.test(fs)) {
      out.push({ key: `${prefix}lv${row.level}`, label: `${classTag}${row.level}级 · 属性值提升或专长`, kind: 'general', level: row.level })
    }
    if (/传奇恩惠/.test(fs)) {
      out.push({ key: `${prefix}lv${row.level}epic`, label: `${classTag}${row.level}级 · 传奇恩惠`, kind: 'epic', level: row.level })
    }
  }
  // 子职额外战斗风格（如 2024 勇士战士 7 级「追加战斗风格」）
  if (subclass) {
    for (const f of subclass.features) {
      const lv = subclassFeatureLevel(f.name)
      if (lv <= level && /(?:追加|额外)战斗风格|Additional Fighting Style/i.test(f.name)) {
        styleCount++
        out.push({
          key: `${prefix}style_sub_${lv}`,
          label: `${classTag}额外战斗风格（${subclass.nameCn} ${lv}级）`,
          kind: 'style',
          level: lv,
        })
      }
    }
  }
  if (!out.some(s => s.kind === 'general')) {
    for (const lv of [4, 8, 12, 16]) {
      if (lv <= level) out.push({ key: `${prefix}lv${lv}`, label: `${classTag}${lv}级 · 属性值提升或专长`, kind: 'general', level: lv })
    }
  }
  if (level >= 19 && !out.some(s => s.kind === 'epic')) {
    out.push({ key: `${prefix}lv19epic`, label: `${classTag}19级 · 传奇恩惠`, kind: 'epic', level: 19 })
  }
  return out
}

export function allFeatSlots(c: CharacterChoices, loaded: LoadedEntities): FeatSlot[] {
  const inst = classInstances(c, loaded)
  const tag = inst.length > 1
  const out = inst.flatMap(i => featSlots(i.cls, i.level, i.keyPrefix, tag ? `${i.cls.nameCn}` : '', i.subclass))
  // 人类「多才多艺」额外起源专长
  const versatile = speciesTraits(loaded.species ?? undefined, c.subraceChoice)
    .find(t => /获得一[项个](?:自选的?)?起源专长/.test(t.desc))
  if (versatile) {
    out.unshift({ key: 'species-origin', label: `种族·${versatile.name.replace(/[A-Za-z\s]+$/, '')} · 起源专长`, kind: 'origin', level: 1 })
  }
  return out
}

export function activeFeats(c: CharacterChoices, loaded: LoadedEntities): Record<string, TraitEntry> {
  const live = new Set(allFeatSlots(c, loaded).map(s => s.key))
  const out: Record<string, TraitEntry> = {}
  for (const [k, v] of Object.entries(c.feats)) {
    if (k === 'origin' ? !!loaded.background?.feat : live.has(k)) out[k] = v
  }
  return out
}

export interface PendingBonus {
  key: string
  /** 所属来源键（用于校验同来源多选不得重复，如 ASI +1/+1 必须选两项不同属性） */
  sourceKey: string
  source: string
  amount: number
  options: AbilityKey[]
  /** 同来源是否要求选不同属性（两项或以上时默认 true） */
  distinct?: boolean
}

export interface BonusSource {
  key: string
  source: string
  spec: AbilityBonusSpec
}

export function speciesAbilityBonus(
  species: SpeciesData | null | undefined,
  subraceChoice: string
): AbilityBonusSpec {
  if (!species) return { fixed: {}, schemes: [] }
  const name = effectiveSubrace(species, subraceChoice)
  const sub = (species.subraces ?? []).find(s => s.name === name)
  const texts = [
    ...speciesTraits(species, subraceChoice).map(t => t.desc),
    species.abilityBonusText ?? '',
    sub?.abilityBonusText ?? '',
  ]
  return mergeAbilityBonus(texts.map(parseAbilityBonus))
}

export function bonusSources(
  c: CharacterChoices,
  loaded: LoadedEntities
): BonusSource[] {
  const out: BonusSource[] = []
  if (!isSpeciesBonusSuppressed(c, loaded.background, loaded.species)) {
    const sp = speciesAbilityBonus(loaded.species, c.subraceChoice)
    if (Object.keys(sp.fixed).length || sp.schemes.length) {
      out.push({ key: 'species', source: `种族·${loaded.species?.nameCn ?? ''}`, spec: sp })
    }
  }
  const labels = new Map(allFeatSlots(c, loaded).map(sl => [sl.key, sl.label.replace(/ · .*$/, '')]))
  const slotLabel = (k: string) =>
    k === 'origin' ? '起源专长' : labels.get(k) ?? '专长'
  for (const [slotKey, feat] of Object.entries(activeFeats(c, loaded))) {
    const spec = parseAbilityBonus(feat.desc)
    if (!Object.keys(spec.fixed).length && !spec.schemes.length) continue
    out.push({ key: `feat:${slotKey}`, source: `${slotLabel(slotKey)}·${feat.name}`, spec })
  }
  return out
}

export function effectiveScheme(src: BonusSource, chosen: number | undefined): number {
  return chosen != null && chosen >= 0 && chosen < src.spec.schemes.length ? chosen : 0
}

export function pendingBonuses(c: CharacterChoices, loaded: LoadedEntities): PendingBonus[] {
  const out: PendingBonus[] = []
  for (const src of bonusSources(c, loaded)) {
    const scheme = src.spec.schemes[effectiveScheme(src, c.bonusSchemes[src.key])] ?? []
    scheme.forEach((ch, i) => {
      out.push({
        key: `${src.key}:${i}`,
        sourceKey: src.key,
        source: src.source,
        amount: ch.amount,
        options: ch.options,
        distinct: scheme.length > 1,
      })
    })
  }
  return out
}

/** 校验某条待分配属性加值是否有效（在 options 内，且未与同来源前序槽位撞车） */
export function resolvePendingPicks(
  pbs: PendingBonus[],
  picks: Record<string, AbilityKey | null>
): { valid: Record<string, AbilityKey>; invalid: PendingBonus[]; duplicates: PendingBonus[] } {
  const valid: Record<string, AbilityKey> = {}
  const invalid: PendingBonus[] = []
  const duplicates: PendingBonus[] = []
  const usedBySource = new Map<string, Set<AbilityKey>>()

  for (const pb of pbs) {
    const k = picks[pb.key]
    if (!k) continue
    if (pb.options.length > 0 && !pb.options.includes(k)) {
      invalid.push(pb)
      continue
    }
    if (pb.distinct) {
      const used = usedBySource.get(pb.sourceKey) ?? new Set<AbilityKey>()
      if (used.has(k)) {
        duplicates.push(pb)
        continue
      }
      used.add(k)
      usedBySource.set(pb.sourceKey, used)
    }
    valid[pb.key] = k
  }
  return { valid, invalid, duplicates }
}

export function deriveAbilities(
  c: CharacterChoices,
  bg: BackgroundData | null,
  species?: SpeciesData | null,
  loaded?: LoadedEntities
): DerivedAbilities {
  const base = Object.fromEntries(
    ABILITY_KEYS.map(k => [k, c.baseScores[k] ?? 10])
  ) as Record<AbilityKey, number>

  const bonus = Object.fromEntries(ABILITY_KEYS.map(k => [k, 0])) as Record<AbilityKey, number>
  const growth = Object.fromEntries(ABILITY_KEYS.map(k => [k, 0])) as Record<AbilityKey, number>

  // 2024 规则：当使用自带属性加值的 2024 背景时，忽略旧版/第三方种族的固定加值（除非显式启用房规兼容）
  if (species && !isSpeciesBonusSuppressed(c, bg, species)) {
    for (const [k, v] of Object.entries(speciesAbilityBonus(species, c.subraceChoice).fixed) as [AbilityKey, number][]) {
      bonus[k] += v
    }
  }

  // 背景加值（2024 规则主要来源）
  if (bg && bg.abilities.length > 0) {
    if (c.bgBonusMode === '1+1+1') {
      for (const k of bg.abilities) bonus[k] += 1
    } else {
      const { plus2, plus1 } = effectiveBgChoice(c, bg)
      if (plus2) bonus[plus2] += 2
      if (plus1 && plus1 !== plus2) bonus[plus1] += 1
    }
  }

  // 专长固定加值 + 校验通过的待分配槽位；传奇恩惠单独累计（上限 30）；20 级野蛮人/武僧顶点单独累计（上限 25）
  const epic = Object.fromEntries(ABILITY_KEYS.map(k => [k, 0])) as Record<AbilityKey, number>
  const capstone25 = Object.fromEntries(ABILITY_KEYS.map(k => [k, 0])) as Record<AbilityKey, number>

  if (loaded) {
    const liveFeats = activeFeats(c, loaded)
    const epicSlotKeys = new Set(
      allFeatSlots(c, loaded)
        .filter(sl => sl.kind === 'epic' || isEpicBoonFeat(liveFeats[sl.key]))
        .map(sl => sl.key)
    )
    for (const [slotKey, feat] of Object.entries(liveFeats)) {
      const into = epicSlotKeys.has(slotKey) ? epic : growth
      for (const [k, v] of Object.entries(parseAbilityBonus(feat.desc).fixed) as [AbilityKey, number][]) {
        into[k] += v
      }
    }
    const pbs = pendingBonuses(c, loaded)
    const { valid } = resolvePendingPicks(pbs, c.abilityPicks)
    for (const pb of pbs) {
      const k = valid[pb.key]
      if (!k) continue
      if (pb.key.startsWith('species')) bonus[k] += pb.amount
      else if (epicSlotKeys.has(pb.key.replace(/^feat:/, '').replace(/:\d+$/, ''))) epic[k] += pb.amount
      else growth[k] += pb.amount
    }

    // 2024 PHB 20 级职业顶点属性突破（上限 25）
    for (const inst of classInstances(c, loaded)) {
      if (inst.level < 20) continue
      const feats20 = gainedFeatures(inst.cls, inst.level).map(f => f.name)
      if (/野蛮人/.test(inst.cls.nameCn) || feats20.some(n => /原初勇士|Primal Champion/i.test(n))) {
        capstone25.STR += 4
        capstone25.CON += 4
      }
      if (/武僧/.test(inst.cls.nameCn) || feats20.some(n => /身心合一|Body and Mind/i.test(n))) {
        capstone25.DEX += 4
        capstone25.WIS += 4
      }
    }
  }

  // 上限链路：普通加值 ≤20 → 20 级顶点 ≤25 → 传奇恩惠 ≤30（自定义基础值高于上限时保留原基础值）
  const total = Object.fromEntries(
    ABILITY_KEYS.map(k => {
      let val = Math.max(base[k], Math.min(20, base[k] + bonus[k] + growth[k]))
      if (capstone25[k] > 0) val = Math.max(val, Math.min(25, val + capstone25[k]))
      if (epic[k] > 0) val = Math.max(val, Math.min(30, val + epic[k]))
      return [k, val]
    })
  ) as Record<AbilityKey, number>

  for (const k of ABILITY_KEYS) growth[k] += capstone25[k] + epic[k]
  const mods = Object.fromEntries(
    ABILITY_KEYS.map(k => [k, abilityMod(total[k])])
  ) as Record<AbilityKey, number>
  return { base, bonus, growth, total, mods }
}

export function gainedFeatures(cls: ClassData | undefined, level: number): { level: number; name: string }[] {
  if (!cls) return []
  const out: { level: number; name: string }[] = []
  for (const row of cls.levels) {
    if (row.level > level) break
    for (const f of row.features) out.push({ level: row.level, name: f })
  }
  return out
}
