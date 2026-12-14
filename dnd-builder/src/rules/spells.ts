// 特性赋予的法术：种族特质、子职特性、已选专长里写明的法术。
// 这些法术不占职业的戏法/准备法术名额，按角色等级逐步解锁。
//
// 数据有两种形态：
//   1) 选项表格（精灵血系、邪魔遗赠）——每行一个选项，列头为「1级/3级/5级」，
//      只有所选行的法术生效，因此需要用户选定行（存在 choices.traitOptions）。
//   2) 直接写在正文里（光辉掌者→光亮术、岩石侏儒→修复术/魔法伎俩），无需选择。
//
// 法术名一律以「已加载的法术速查列表」为词典做匹配，不维护硬编码表——
// 规则书更新时自动跟随。

import type {
  CharacterChoices, LoadedEntities, SpellEntry, TraitEntry,
} from '../types'
import { activeFeats, speciesTraits } from './build'
import { classInstances } from './multiclass'
import { SPELL_CLASSES, subclassFeatureLevel } from '../data/parsers'

export interface GrantedSpell {
  name: string
  source: string // 来源说明，如「种族·精灵血系（卓尔Drow）」
  level: number // 获得该法术所需的角色等级
}

/** 特质里的选项表格 */
export interface TraitTable {
  traitName: string
  /** 各列对应的角色等级，索引与 rows[].cells 对齐；无「N级」列头则为 0 */
  levels: number[]
  rows: { name: string; cells: string[] }[]
}

const CELL = ' ｜ '

/**
 * 从特质描述里解析选项表格。要求：至少两列、至少两个数据行，
 * 且列头含「N级」——否则视为普通表格（如属性对照表），不作为选项。
 */
export function parseTraitTable(trait: TraitEntry): TraitTable | null {
  const lines = trait.desc.split('\n').filter(l => l.includes(CELL))
  if (lines.length < 3) return null // 表头 + 至少两个可选行
  const header = lines[0].split(CELL).map(s => s.trim())
  if (header.length < 2) return null
  const levels = header.map(h => {
    const m = h.match(/(\d+)\s*级/)
    return m ? parseInt(m[1], 10) : 0
  })
  if (!levels.some(l => l > 0)) return null // 没有等级列，不是「按等级解锁」的选项表

  const rows = lines.slice(1).map(l => {
    const cells = l.split(CELL).map(s => s.trim())
    return { name: cells[0], cells }
  }).filter(r => r.name && r.cells.length >= 2)
  if (rows.length < 2) return null
  return { traitName: trait.name, levels, rows }
}

/** 收集一组特质里所有的选项表格 */
export function traitTables(traits: TraitEntry[]): TraitTable[] {
  return traits.map(parseTraitTable).filter((t): t is TraitTable => t !== null)
}

/** 选项未指定时回退到第一行，保证显示值与生效值一致 */
export function effectiveTraitOption(table: TraitTable, chosen: string | undefined): string {
  return table.rows.some(r => r.name === chosen) ? chosen! : table.rows[0].name
}

/** 取法术名里的中文部分：「舞光术Dancing Lights」-> 「舞光术」 */
function cnPart(name: string): string {
  return name.replace(/[A-Za-z].*$/, '').replace(/\s+/g, '').trim()
}

/**
 * 在文本中查找法术速查里出现过的法术。
 * 只比中文名——规则书正文里的英文名常与速查不一致（如正文「舞光术Dancing light」
 * 对速查「舞光术Dancing Lights」），按全名匹配会漏掉。
 * 长名优先，避免「光亮术」把「光亮」类短名重复计入。
 */
// 按中文名长度降序的词典；每张法术表只算一次（以前每段文字都整表复制+排序，单次推导 6ms）
const sortedDicts = new WeakMap<SpellEntry[], { name: string; cn: string }[]>()
function sortedDict(dict: SpellEntry[]) {
  let v = sortedDicts.get(dict)
  if (!v) {
    v = dict
      .map(s => ({ name: s.name, cn: cnPart(s.name) }))
      .filter(x => x.cn.length >= 2)
      .sort((a, b) => b.cn.length - a.cn.length)
    sortedDicts.set(dict, v)
  }
  return v
}

function spellsIn(text: string, dict: SpellEntry[]): string[] {
  const flat = text.replace(/\s+/g, '')
  const hits: string[] = []
  const hitCns: string[] = []
  for (const { name, cn } of sortedDict(dict)) {
    if (flat.includes(cn) && !hitCns.some(h => h.includes(cn))) {
      hits.push(name)
      hitCns.push(cn)
    }
  }
  return hits
}

/**
 * 正文里出现法术名不等于「获得该法术」：种族特质「黑暗视觉」与同名法术撞名，
 * 精灵血系表格里「你的黑暗视觉提升至120尺」也只是描述而非授予。
 * 判据（按句子）：该句含授予类动词，或该句去掉法术名后几乎为空（表格里的裸法术名）。
 */
const GRANT_VERB = /习得|知晓|学会|获得|始终准备|可以施展|施展该|准备着/

function grantedIn(text: string, dict: SpellEntry[]): string[] {
  const sentences = text.split(/[。；;\n]/).filter(Boolean)
  const out: string[] = []
  for (const name of spellsIn(text, dict)) {
    const cn = cnPart(name)
    // 扫描所有提到该法术的句子，避免第一句仅做风味提及导致漏掉后续授予句
    const matched = sentences.some(sen => {
      if (!sen.replace(/\s/g, '').includes(cn)) return false
      const rest = sen.replace(/\s/g, '').replace(cn, '').replace(/[A-Za-z''\-.,()（）]/g, '')
      return GRANT_VERB.test(sen) || rest.length <= 4
    })
    if (matched) out.push(name)
  }
  return out
}

/**
 * 解析子职常备法术表（如牧师领域法术、圣武士誓言法术、德鲁伊结社法术、术士子职法术、魔契师宗主法术）：
 * 表头含「等级」与「法术」，每行第 0 列为数字等级（如 3 / 3级 / 5），后续列为常备法术名。
 */
export function parseSubclassSpellTable(trait: TraitEntry, dict: SpellEntry[]): { level: number; spells: string[] }[] {
  const lines = trait.desc.split('\n').filter(l => l.includes(CELL))
  if (lines.length < 2) return []
  const header = lines[0].split(CELL).map(s => s.trim())
  if (header.length < 2) return []
  const lvCol = header.findIndex(h => /等级|Level/i.test(h))
  const spCol = header.findIndex(h => /法术|Spell/i.test(h))
  if (lvCol < 0 || spCol < 0 || lvCol === spCol) return []

  const out: { level: number; spells: string[] }[] = []
  for (const line of lines.slice(1)) {
    const cells = line.split(CELL).map(s => s.trim())
    const lvM = (cells[lvCol] ?? '').match(/^(\d+)\s*级?$/)
    if (!lvM) continue
    const level = parseInt(lvM[1], 10)
    const spellText = cells.slice(spCol).join(' ')
    const found = spellsIn(spellText, dict)
    if (found.length) out.push({ level, spells: found })
  }
  return out
}

export function grantedSpells(c: CharacterChoices, loaded: LoadedEntities): GrantedSpell[] {
  // 种族/专长赋予的法术不受职业法术列表限制，故用未过滤的全表作词典
  const dict = loaded.spellList?.all ?? loaded.spellList?.spells ?? []
  if (dict.length === 0) return []
  const out: GrantedSpell[] = []
  const push = (name: string, source: string, level: number) => {
    const dup = out.find(g => g.name === name)
    if (dup) dup.level = Math.min(dup.level, level)
    else out.push({ name, source, level })
  }

  const collect = (traits: TraitEntry[], prefix: string, baseLevel = 1, maxLevel = c.level) => {
    for (const t of traits) {
      // 1) 子职按等级常备法术表（无需用户选择，按该职业等级自动解锁）
      const subTable = parseSubclassSpellTable(t, dict)
      if (subTable.length > 0) {
        for (const row of subTable) {
          if (row.level <= maxLevel) {
            for (const n of row.spells) push(n, `${prefix}·${t.name.replace(/^\d+\s*级\s*[：:]/, '')}`, row.level)
          }
        }
        continue
      }
      // 2) 选项表格（如精灵血系、邪魔遗赠）
      const table = parseTraitTable(t)
      if (table) {
        const chosen = effectiveTraitOption(table, c.traitOptions[t.name])
        const row = table.rows.find(r => r.name === chosen)
        if (!row) continue
        row.cells.forEach((cell, i) => {
          const lv = table.levels[i] || baseLevel
          for (const n of grantedIn(cell, dict)) {
            push(n, `${prefix}·${t.name}（${chosen}）`, lv)
          }
        })
      } else {
        for (const n of grantedIn(t.desc, dict)) {
          if (cnPart(n) === cnPart(t.name)) continue
          push(n, `${prefix}·${t.name}`, baseLevel)
        }
      }
    }
  }

  collect(speciesTraits(loaded.species, c.subraceChoice), '种族')
  // 子职特性按该职业自己的等级解锁（兼职时与总等级不同）
  for (const inst of classInstances(c, loaded)) {
    if (!inst.subclass) continue
    for (const f of inst.subclass.features) {
      const lv = subclassFeatureLevel(f.name)
      if (lv > inst.level) continue
      collect([f], `子职·${inst.subclass.nameCn}`, lv, inst.level)
    }
  }
  for (const f of Object.values(activeFeats(c, loaded))) collect([f], '专长')

  return out.filter(g => g.level <= c.level).sort((a, b) => a.level - b.level)
}


// ---------- 专长/种族里「自选法术」 ----------
// 魔法学徒：「从牧师、德鲁伊、法师法术列表中选择一个列表…选择两道戏法…再选择一道一环法术」
// 妖精之触：「选择一道预言或惑控学派的一环法术」；仪式施法者：「数道具有仪式标签的一环法术，数量等于熟练加值」

export interface SpellPickGroup {
  ring: number
  count: number
  /** 限定学派（空 = 不限） */
  schools: string[]
  ritual: boolean
}

export interface FeatSpellChoice {
  /** choices.featSpells 的键 */
  key: string
  source: string
  /** 可选的职业法术列表（空 = 任意列表） */
  lists: string[]
  /** 需要先从 lists 中选定一个列表 */
  chooseList: boolean
  /** 2024 规则：是否需要从智力/感知/魅力中指定施法属性（如魔法学徒、妖精之触） */
  chooseAbility?: boolean
  groups: SpellPickGroup[]
}

const SCHOOLS = ['防护', '咒法', '预言', '惑控', '塑能', '幻术', '死灵', '变化']
const CN_COUNT: Record<string, number> = { 一: 1, 两: 2, 二: 2, 三: 3, 四: 4, 五: 5 }
const CN_RING: Record<string, number> = { 一: 1, 二: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9 }

export function featSpellChoiceIn(desc: string, pb: number): Omit<FeatSpellChoice, 'key' | 'source'> | null {
  const sentences = desc.split(/[。\n]/)
  const listsIn = (sen: string) => SPELL_CLASSES.filter(n => sen.includes(`${n}法术列表`) || sen.includes(`${n}列表`))
  const listSentence = sentences.find(s => /选择一个(?:法术)?列表/.test(s))
  let lists = listSentence ? listsIn(listSentence) : []
  const groups: SpellPickGroup[] = []
  for (const sen of sentences) {
    const m = sen.match(/选择([一两二三四五数])道([^，。]*?)(戏法|([一二三四五六七八九])环法术)/)
    if (!m) continue
    if (!listSentence && !lists.length) lists = listsIn(sen)
    groups.push({
      ring: m[3] === '戏法' ? 0 : CN_RING[m[4]],
      count: m[1] === '数' ? (/熟练加值/.test(sen) ? pb : 1) : CN_COUNT[m[1]],
      schools: SCHOOLS.filter(x => m[2].includes(x)),
      ritual: /仪式/.test(m[2]),
    })
  }
  const chooseAbility = /从智力[、，,]感知[、，,和或]*魅力中选择一?项属性|智力[、，,]感知或魅力作为.*施法属性/.test(desc)
  return groups.length ? { lists, chooseList: !!listSentence && lists.length > 1, ...(chooseAbility ? { chooseAbility: true } : {}), groups } : null
}

export function featSpellChoices(c: CharacterChoices, loaded: LoadedEntities, pb: number): FeatSpellChoice[] {
  const out: FeatSpellChoice[] = []
  const push = (key: string, source: string, desc: string) => {
    const ch = featSpellChoiceIn(desc, pb)
    if (ch) out.push({ key, source, ...ch })
  }
  for (const t of speciesTraits(loaded.species, c.subraceChoice)) {
    if (!parseTraitTable(t)) push(`sp:${t.name}`, `种族·${t.name}`, t.desc)
  }
  for (const inst of classInstances(c, loaded)) {
    if (!inst.subclass) continue
    for (const f of inst.subclass.features) {
      if (subclassFeatureLevel(f.name) > inst.level) continue
      if (!parseTraitTable(f)) {
        push(`sub:${inst.cls.id}:${f.name}`, `子职·${inst.subclass.nameCn}·${f.name}`, f.desc)
      }
    }
  }
  for (const [k, f] of Object.entries(activeFeats(c, loaded))) push(`feat:${k}`, `专长·${f.name}`, f.desc)
  return out
}

/** 该自选项当前生效的列表（未选定时为 null；不限列表时为 ''） */
export function effectiveSpellList(ch: FeatSpellChoice, chosen: string | undefined): string | null {
  if (!ch.chooseList) return ch.lists[0] ?? ''
  return chosen && ch.lists.includes(chosen) ? chosen : null
}

/** 某组可选的法术 */
export function spellGroupOptions(g: SpellPickGroup, list: string, dict: SpellEntry[]): SpellEntry[] {
  return dict.filter(s =>
    s.ring === g.ring &&
    (!list || s.classes.some(c => c.includes(list) || list.includes(c))) &&
    (!g.schools.length || g.schools.includes(s.school)) &&
    (!g.ritual || s.ritual)
  )
}

/** 各自选项里生效的法术：须在所选列表、符合环阶/学派/仪式且不超额 */
export function featSpellPicks(
  choices: FeatSpellChoice[],
  picks: CharacterChoices['featSpells'] | undefined,
  dict: SpellEntry[]
): Record<string, string[]> {
  const out: Record<string, string[]> = {}
  for (const ch of choices) {
    const sel = picks?.[ch.key]
    const list = effectiveSpellList(ch, sel?.list)
    if (list == null) { out[ch.key] = []; continue }
    out[ch.key] = ch.groups.flatMap(g => {
      const ok = new Set(spellGroupOptions(g, list, dict).map(s => s.name))
      return (sel?.spells ?? []).filter(n => ok.has(n)).slice(0, g.count)
    })
  }
  return out
}
