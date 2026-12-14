// 把统一推导模型序列化为 E5StatblockIn 角色卡。规则计算全部在 character.ts。

import type {
  Action, CharacterChoices, E5Statblock, LoadedEntities, RepoMeta, Skills, SpellSlots,
} from '../types'
import { ABILITY_CN, ABILITY_FULL_EN, SIZE_CN_TO_EN, SKILL_CN, SKILL_KEYS, creatureTypeToEn } from '../data/mappings'
import { deriveCharacter } from './character'
import { classSummary, hitDiceLabel } from './multiclass'
import { fmtMod } from './rules'

export function buildStatblock(
  c: CharacterChoices,
  meta: RepoMeta | null,
  loaded: LoadedEntities
): E5Statblock {
  const d = deriveCharacter(c, loaded)
  const { abilities: ab, instances: inst } = d
  const species = loaded.species
  const bg = loaded.background

  const savingThrows: E5Statblock['saving_throws'] = {}
  for (const k of d.saves) {
    savingThrows[`${ABILITY_FULL_EN[k]}_save` as keyof typeof savingThrows] = d.saveTotals[k]
  }

  // 熟练/专精技能；有万事通时非熟练技能也列出（加一半熟练加值）
  const skills: Skills = {}
  for (const s of SKILL_KEYS) {
    if (d.profSkills.has(s) || d.jack) skills[s] = d.skillBonus[s]
  }

  // 感官：黑暗视觉 + 被动察觉/调查/洞悉
  const senses: string[] = []
  if (d.darkvision > 0) senses.push(`黑暗视觉 ${d.darkvision}尺`)
  senses.push(`被动察觉 ${d.passivePerception}`)
  senses.push(`被动调查 ${d.passiveInvestigation}`)
  senses.push(`被动洞悉 ${d.passiveInsight}`)

  // 特殊能力：种族特质 + 专长 + 职业特性 + 子职特性
  const specials: Action[] = d.spTraits.map(t => ({ name: `【种族】${t.name}`, desc: t.desc }))
  for (const f of d.feats) {
    const tag = f.kind === 'origin' ? '起源专长' : f.kind === 'general' ? `${f.tag}专长` : f.tag
    specials.push({ name: `【${tag}】${f.name}`, desc: f.desc })
  }
  if (d.initiative !== ab.mods.DEX || d.expertise.length) {
    specials.push({
      name: '【先攻与专精】',
      desc: [
        `先攻 ${fmtMod(d.initiative)}`,
        d.expertise.length ? `专精：${d.expertise.map(s => SKILL_CN[s]).join('、')}` : '',
      ].filter(Boolean).join('；'),
    })
  }
  if (d.resources.values.length) {
    specials.push({
      name: '【职业数值】',
      desc: d.resources.values
        .map(v => `${v.name}：${v.value}${d.multiclassed ? `（${v.className}）` : ''}`).join('\n'),
    })
  }
  for (const g of d.classFeatures) {
    if (g.byLevel.length) {
      specials.push({
        name: `【职业特性】${g.inst.cls.nameCn}${d.multiclassed ? ` ${g.inst.level}级` : ''}`,
        desc: g.byLevel.map(([lv, names]) => `${lv}级：${names.join('、')}`).join('\n'),
      })
    }
    for (const { feature } of g.subclassFeatures) {
      specials.push({ name: `【子职·${g.inst.subclass!.nameCn}】${feature.name}`, desc: feature.desc })
    }
  }
  for (const list of Object.values(c.featurePicks ?? {})) {
    for (const item of list) {
      specials.push({ name: `【特性选项】${item.name}`, desc: item.desc })
    }
  }

  const actions: Action[] = d.weapons.map(({ def: w, dice, ability, damageBonus, attackBonus, mastery, notes }) => {
    const parts = [w.ranged ? `远程攻击：射程${w.range}` : `近战攻击：触及${w.reach ? 10 : 5}尺`]
    if (w.thrown && !w.ranged) parts.push(`可投掷(${w.range})`)
    if (w.versatile) parts.push(`双手持用时伤害为${w.versatile}`)
    parts.push(`${w.damageType}伤害`)
    if (mastery) parts.push(`精通：${mastery}`)
    parts.push(...notes)
    return {
      name: `${w.nameCn} ${w.nameEn}`,
      desc: parts.join('，') + '。',
      attack_bonus: attackBonus,
      stat_bonus: [ability],
      damage_dice: `${dice}${damageBonus !== 0 ? fmtMod(damageBonus) : ''}`,
    }
  })

  const spellSlots: SpellSlots[] = Object.entries(d.slots.slots).map(([lv, count]) => ({
    level: parseInt(lv, 10),
    limit: { name: `${lv}环法术位`, uses: count as number, resets: ['长休'] },
  }))
  if (d.slots.pact) {
    spellSlots.push({
      level: d.slots.pact.level,
      limit: { name: '魔契法术位', uses: d.slots.pact.count, resets: ['短休', '长休'] },
    })
  }
  // 法术 DC / 攻击：每个施法来源（含职业施法与魔法学徒等专长施法）
  const uniq = (xs: string[]) => xs.filter((v, i, a) => a.indexOf(v) === i)
  const hasMagic = d.casterSummaries.length > 0 && (spellSlots.length > 0 || d.spells.length > 0)
  const spellDc = hasMagic
    ? uniq(d.casterSummaries.map(s =>
        `${s.dc}（${ABILITY_CN[s.ability]}${d.casterSummaries.length > 1 ? '·' + s.label : ''}）`)).join(' / ')
    : null
  const spellAttack = hasMagic
    ? uniq(d.casterSummaries.map(s => fmtMod(s.attack))).join(' / ')
    : null

  const items = [...d.equipment]
  if (d.tools) items.push(`工具熟练：${d.tools}`)
  for (const w of d.weapons) items.push(`${w.def.nameCn} ${w.def.nameEn}`)
  if (d.armor.id !== 'none') items.push(`${d.armor.nameCn} ${d.armor.nameEn}`)
  if (c.shield) items.push('盾牌 Shield')

  const aboutParts: string[] = []
  if (species) aboutParts.push(`种族：${species.nameCn} ${species.nameEn}`)
  if (inst.length) {
    aboutParts.push(`职业：${inst.map(i => `${i.cls.nameCn} ${i.level}级${i.subclass ? `（${i.subclass.nameCn}）` : ''}`).join(' / ')}`)
  }
  if (bg) aboutParts.push(`背景：${bg.nameCn} ${bg.nameEn}`)
  if (c.about.trim()) aboutParts.push(c.about.trim())

  const acSpecial = [
    d.armor.id === 'none' ? null : `${d.armor.nameCn} ${d.armor.nameEn}`,
    c.shield ? '盾牌' : null,
    ...d.armorNotes,
  ].filter(Boolean).join('，') || null

  return {
    name: c.name || '未命名冒险者',
    about: aboutParts.join('；') || null,
    size: SIZE_CN_TO_EN[d.sizeCn] ?? 'Medium',
    type: species ? creatureTypeToEn(species.creatureType) : 'humanoid',
    subtype: species ? `${species.nameCn} ${species.nameEn}`.trim() : null,
    group: inst.length ? classSummary(inst) : null,
    alignment: c.alignment,
    armor_class: { value: d.ac, special: acSpecial },
    hp: { value: d.hp.max, hit_dice: inst.length ? hitDiceLabel(inst) : null },
    speed: { walk: d.speed, ...d.otherSpeeds },
    stats: {
      strength: ab.total.STR,
      dexterity: ab.total.DEX,
      constitution: ab.total.CON,
      intelligence: ab.total.INT,
      wisdom: ab.total.WIS,
      charisma: ab.total.CHA,
    },
    saving_throws: savingThrows,
    perception: d.passivePerception,
    skills: Object.keys(skills).length ? skills : null,
    damage_resistances: d.resistances.length ? d.resistances.join('、') : null,
    senses,
    languages: d.languages,
    items,
    actions,
    special_abilities: specials,
    spell_slots: spellSlots,
    // 特性/专长给的法术同样是角色会的法术（以前被漏掉了）
    spells: d.spells.map(s => s.name),
    spell_dc: spellDc,
    limits: d.resources.limits,
    spell_attack: spellAttack,
    challenge_rating: null,
    cr: null,
    source: meta ? `5E不全书 ${meta.branch}@${meta.shortSha}（DND5eChm/DND5e_chm）` : null,
  }
}
