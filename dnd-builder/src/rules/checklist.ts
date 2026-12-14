// 完成度清单：把「还没选的」(todo) 与「选了但不合规」(warn) 汇总到一处，
// 每条携带 section 锚点供前端点击跳转至对应面板。

import { ABILITY_KEYS, SKILL_CN } from '../data/mappings'
import { allFeatSlots, isFeatRepeatable, pendingBonuses, resolvePendingPicks } from './build'
import { featPrereqUnmet, type DerivedCharacter } from './character'
import {
  multiclassProfs, onClassList, prereqLabel, prereqOf, spellPreparable, subclassLevel, unmetPrereq,
} from './multiclass'
import { POINT_BUY_BUDGET, pointBuyCost } from './rules'
import { toolOptions, validPicks } from './skills'

export type SectionId = 'basics' | 'class' | 'origin' | 'abilities' | 'feats' | 'skills' | 'gear' | 'spells'

export interface CheckItem {
  level: 'todo' | 'warn'
  section: SectionId
  text: string
}

export function checklist(d: DerivedCharacter): CheckItem[] {
  const { c, loaded } = d
  const out: CheckItem[] = []
  const todo = (section: SectionId, text: string) => out.push({ level: 'todo', section, text })
  const warn = (section: SectionId, text: string) => out.push({ level: 'warn', section, text })

  // ---- 基础 ----
  if (!c.name.trim()) todo('basics', '填写角色名')
  if (!c.classUrl) todo('class', '选择职业')
  if (!c.speciesUrl) todo('origin', '选择种族')
  if (!c.backgroundUrl) todo('origin', '选择背景')
  if (Object.values(c.baseScores).some(v => v == null)) todo('abilities', '分配全部六项属性值')

  // ---- 购点预算校验 ----
  if (c.abilityMethod === 'pointbuy') {
    const used = ABILITY_KEYS.reduce((n, k) => n + pointBuyCost(c.baseScores[k] ?? 8), 0)
    if (used < POINT_BUY_BUDGET) todo('abilities', `购点还剩 ${POINT_BUY_BUDGET - used} 点未分配`)
    else if (used > POINT_BUY_BUDGET) warn('abilities', `购点超出预算（已用 ${used}/${POINT_BUY_BUDGET}）`)
  }

  // ---- 职业 ----
  for (const inst of d.instances) {
    if (!inst.subclass && inst.level >= subclassLevel(inst.cls)) {
      todo('class', `选择${inst.cls.nameCn}子职`)
    }
  }
  if (d.hasDivineOrder && !c.classOrders?.divineOrder) todo('class', '选择牧师神圣职阶（守护者 / 奇术师）')
  if (d.hasPrimalOrder && !c.classOrders?.primalOrder) todo('class', '选择德鲁伊原初职阶（守卫者 / 魔术师）')

  const cls = loaded.cls
  if (cls && c.classSkills.length < cls.skillChoiceCount) {
    todo('class', `职业技能熟练还差 ${cls.skillChoiceCount - c.classSkills.length} 项`)
  }
  if (d.duplicateSkills.length) {
    warn('skills', `技能熟练重复（${d.duplicateSkills.map(s => SKILL_CN[s]).join('、')}）：按 2024 规则可改选其他技能`)
  }
  if (d.multiclassed) {
    for (const inst of d.instances) {
      const unmet = unmetPrereq(prereqOf(inst.cls), d.abilities.total)
      if (unmet.length) warn('class', `${inst.cls.nameCn}兼职先决不满足（${prereqLabel(prereqOf(inst.cls))}）`)
    }
    for (const m of c.multiclasses ?? []) {
      const mcCls = loaded.multiclasses[m.classUrl]?.cls
      if (mcCls && !m.skill && multiclassProfs(mcCls).skillChoices) todo('class', `${mcCls.nameCn}兼职的技能熟练未选`)
    }
  }

  // ---- 属性加值与专长 ----
  const pbs = pendingBonuses(c, loaded)
  const { valid: validPicks, invalid: invalidPicks, duplicates: dupPicks } = resolvePendingPicks(pbs, c.abilityPicks)
  const unassigned = pbs.filter(p => !validPicks[p.key])
  if (unassigned.length) {
    todo('abilities', `属性加值还有 ${unassigned.length} 处未分配（${[...new Set(unassigned.map(p => p.source))].join('、')}）`)
  }
  if (invalidPicks.length) {
    warn('abilities', `部分属性加值分配超出允许范围（${[...new Set(invalidPicks.map(p => p.source))].join('、')}），请重新指定`)
  }
  if (dupPicks.length) {
    warn('abilities', `同一来源的多项属性加值不能选同一属性（${[...new Set(dupPicks.map(p => p.source))].join('、')}）`)
  }

  const seenNonRepeatable = new Set<string>()
  for (const f of d.feats) {
    if (!isFeatRepeatable({ name: f.name, desc: f.desc })) {
      if (seenNonRepeatable.has(f.name)) warn('feats', `专长「${f.name}」不可重复选取`)
      seenNonRepeatable.add(f.name)
    }
  }
  for (const slot of allFeatSlots(c, loaded)) {
    const f = c.feats[slot.key]
    if (!f) todo('feats', `专长槽位「${slot.label}」未选`)
    else {
      const unmet = featPrereqUnmet(f.desc, d)
      if (unmet.length) warn('feats', `专长「${f.name}」先决不满足：${unmet.join('，')}`)
    }
  }

  // ---- 技能、语言、工具 ----
  for (const ch of d.skillChoices) {
    const n = validPicksFn(ch, c.skillPicks).length
    if (n < ch.count) todo('skills', `${ch.source}：自选技能还差 ${ch.count - n} 项`)
  }
  for (const src of d.expertiseSources) {
    const ok = d.expertiseBySource[src.key] ?? []
    if (ok.length < src.count) todo('skills', `${src.source}：专精还差 ${src.count - ok.length} 项`)
    const lost = (c.expertisePicks?.[src.key] ?? []).filter(s => !ok.includes(s))
    if (lost.length) warn('skills', `${src.source}：专精选择已失效（${lost.map(s => SKILL_CN[s]).join('、')}）`)
  }
  if (d.masteryIds.length < d.masteryCount) todo('gear', `武器精通还差 ${d.masteryCount - d.masteryIds.length} 项`)
  const freeLangs = d.languages.filter(l => l !== '通用语' && !d.grantedLanguages.includes(l)).length
  if (freeLangs < d.languagePicks) todo('origin', `自选语言还差 ${d.languagePicks - freeLangs} 种`)
  const toolOpts = loaded.background ? toolOptions(loaded.background.tool) : null
  if (toolOpts && !toolOpts.includes(c.toolChoice)) todo('origin', `背景工具：${loaded.background!.tool}`)

  // ---- 装备 ----
  for (const note of d.armorNotes) if (/^未受训|^力量低于/.test(note)) warn('gear', note)
  for (const w of d.weapons) {
    if (!w.proficient) warn('gear', `未熟练武器：${w.def.nameCn}`)
    if (w.heavyUnmet) warn('gear', `重型武器属性不足：${w.def.nameCn}（需${w.def.ranged ? '敏捷' : '力量'} ≥13）`)
  }

  // ---- 法术（按职业分别校验，符合 5E 兼职规则） ----
  const all = loaded.spellList?.all ?? loaded.spellList?.spells ?? []
  const byName = new Map(all.map(s => [s.name, s]))
  for (const q of d.classSpellQuotas) {
    const picked = d.spellsByClass[q.inst.cls.id] ?? []
    const tag = d.classSpellQuotas.length > 1 ? `${q.inst.cls.nameCn}` : ''
    const cantrips = picked.filter(n => byName.get(n)?.ring === 0).length
    const leveled = picked.length - cantrips
    if (q.cantrips != null && cantrips < q.cantrips) todo('spells', `${tag}戏法还差 ${q.cantrips - cantrips} 个`)
    if (q.cantrips != null && cantrips > q.cantrips) warn('spells', `${tag}戏法超出名额（${cantrips}/${q.cantrips}）`)
    if (q.prepared != null && leveled < q.prepared) todo('spells', `${tag}准备法术还差 ${q.prepared - leveled} 个`)
    if (q.prepared != null && leveled > q.prepared) warn('spells', `${tag}准备法术超出名额（${leveled}/${q.prepared}）`)
    const bad = picked.filter(n => {
      const sp = byName.get(n)
      return sp && (sp.ring > q.maxRing || !onClassList(sp, q.inst))
    })
    if (bad.length) warn('spells', `${tag}超出可准备环阶或列表的法术：${bad.join('、')}`)
    for (const r of q.arcanumRings) {
      if (!c.mysticArcanum?.[r]) todo('spells', `${q.inst.cls.nameCn}玄奥秘法（${r}环）未选`)
    }
  }
  if (d.classSpellQuotas.length === 0) {
    const over = c.spells.filter(n => {
      const sp = byName.get(n)
      return sp && !spellPreparable(sp, d.instances)
    })
    if (over.length) warn('spells', `超出可准备环阶的法术：${over.join('、')}`)
  }
  for (const ch of d.featSpellChoices) {
    const need = ch.groups.reduce((n, g) => n + g.count, 0)
    const got = d.featSpellPicks[ch.key]?.length ?? 0
    if (got < need) todo('spells', `${ch.source}：自选法术还差 ${need - got} 个`)
    if (ch.chooseAbility && !c.featSpells?.[ch.key]?.ability) {
      todo('spells', `${ch.source}：未指定施法属性（智力/感知/魅力）`)
    }
  }

  return out
}

const validPicksFn = validPicks
