// 2024 / 5R 规则重构回归测试：
// 覆盖旧种族+2024背景防双倍叠加、每级最低1HP、矮人刚毅、分职业法术准备、玄奥秘法、
// 子职常备法术表、神圣/原初职阶、重型武器13+、箭术飞镖、防御风格、武僧武艺、
// 强韧/圣武士守护灵光、20级顶点上限25、不可复选专长、以及面团导入长矛/矛冲突修复。

import { describe, expect, it } from 'vitest'
import { deriveCharacter } from './character'
import { deriveAbilities, deriveHp, resolvePendingPicks, pendingBonuses } from './build'
import { checklist } from './checklist'
import { spellListNames } from './multiclass'
import { featSpellChoices } from './spells'
import { buildStatblock } from './statblock'
import { parseBackgroundTable, parseSpecies, parseSubclass } from '../data/parsers'
import { importCharacter } from '../state/importer'
import { choices, corvum, elf, fighter, generalFeats, loaded, mc, paladin, sorcerer, spells } from '../test/fixtures'
import type { BackgroundData, ClassData } from '../types'
import type { BookIndex } from '../data/toc'

const custom = (s: Record<string, number>) => ({
  abilityMethod: 'custom' as const,
  baseScores: { STR: 10, DEX: 10, CON: 10, INT: 10, WIS: 10, CHA: 10, ...s },
})

const bg2024: BackgroundData = {
  id: 'aco', nameCn: '侍僧', nameEn: 'Acolyte',
  abilities: ['INT', 'WIS', 'CHA'], feat: '魔法学徒',
  skills: ['insight', 'religion'], skillsRaw: '洞悉、宗教',
  tool: '书法工具', equipmentOptions: [], desc: '',
}

describe('2024 属性与防双倍叠加规则', () => {
  it('使用 2024 背景时默认忽略旧版/第三方种族的属性加值，勾选房规兼容后才叠加', () => {
    const base = choices({ ...custom({ INT: 10, DEX: 10, WIS: 10, CHA: 10 }), backgroundUrl: 'aco', bgPlus2: 'CHA', bgPlus1: 'WIS' })
    const raw = deriveAbilities(base, bg2024, corvum, loaded({ species: corvum, background: bg2024 }))
    // 鸦族（昏鸦族）自带 智力+2 敏捷+1，但 2024 规则下被忽略，仅计背景 +2 魅力 / +1 感知
    expect(raw.bonus.INT).toBe(0)
    expect(raw.bonus.DEX).toBe(0)
    expect(raw.bonus.CHA).toBe(2)
    expect(raw.bonus.WIS).toBe(1)

    const houseRule = deriveAbilities({ ...base, useLegacySpeciesBonus: true }, bg2024, corvum, loaded({ species: corvum, background: bg2024 }))
    expect(houseRule.bonus.INT).toBe(2)
    expect(houseRule.bonus.DEX).toBe(1)
    expect(houseRule.bonus.CHA).toBe(2)
  })

  it('失效或重复的 abilityPicks 不生效并触发检查清单提醒', () => {
    const asi = generalFeats.find(f => f.name.startsWith('属性值提升'))!
    // 方案 1 为两项各 +1；故意选两项都是 INT
    const c = choices({
      ...custom({ INT: 10 }), level: 4, classUrl: 's',
      feats: { lv4: asi },
      bonusSchemes: { 'feat:lv4': 1 },
      abilityPicks: { 'feat:lv4:0': 'INT', 'feat:lv4:1': 'INT' },
    })
    const L = loaded({ cls: sorcerer })
    const pbs = pendingBonuses(c, L)
    const resolved = resolvePendingPicks(pbs, c.abilityPicks)
    expect(resolved.duplicates).toHaveLength(1)
    expect(deriveAbilities(c, null, null, L).total.INT).toBe(11)
    expect(checklist(deriveCharacter(c, L)).some(i => i.level === 'warn' && /同一属性/.test(i.text))).toBe(true)
  })

  it('20 级野蛮人原初勇士突破至上限 25', () => {
    const barb: ClassData = {
      ...fighter, id: 'barb', nameCn: '野蛮人',
      levels: Array.from({ length: 20 }, (_, i) => ({
        level: i + 1, pb: 2 + Math.floor(i / 4),
        features: i === 19 ? ['原初勇士'] : [],
        extras: {},
      })),
    }
    const c = choices({ ...custom({ STR: 20, CON: 20 }), level: 20, classUrl: 'barb' })
    const ab = deriveAbilities(c, null, null, loaded({ cls: barb }))
    expect(ab.total.STR).toBe(24)
    expect(ab.total.CON).toBe(24)
  })
})

describe('生命值 5R 规则', () => {
  it('每级独立下限 1 HP（负体质时第 2 级掷出 2、体质 -3 仍 +1 而非 -1）', () => {
    // 术士 d6，体质 -3：1级 = max(1, 6-3)=3；2级掷出 2 = max(1, 2-3)=1 → 共 4
    const c = choices({ level: 2, classUrl: 's', hpMethod: 'roll', hpRollsByClass: { [sorcerer.id]: [2] } })
    expect(deriveHp(c, loaded({ cls: sorcerer }), [], -3).max).toBe(4)
  })

  it('矮人刚毅兼容 2024「生命值上限提升1」措辞', () => {
    const dwarfTraits = [{ name: '矮人刚毅', desc: '你的生命值上限提升1，每当你升一级时，你的生命值上限再次提升1。' }]
    const c = choices({ level: 4, classUrl: 's' })
    const base = deriveHp(c, loaded({ cls: sorcerer }), [], 0).max
    const withDwarf = deriveHp(c, loaded({ cls: sorcerer }), dwarfTraits, 0).max
    expect(withDwarf - base).toBe(4)
  })
})

describe('解析器：子职常备法术表与英尺速度', () => {
  it('parseSpecies 识别「35英尺」速度', () => {
    const html = '<html><body><h1>巨人裔 Goliath</h1><b>速度：</b> 35英尺<br><b>体型：</b> 中型</body></html>'
    expect(parseSpecies(html, 'goliath.htm')?.speed).toBe(35)
  })

  it('parseBackgroundTable 解析新版《5E背景大全.htm》并置顶 PHB24', () => {
    const html = `<html><body><table>
      <tr><td><b>背景名</b></td><td><b>属性值</b></td><td><b>专长</b></td><td><b>技能</b></td><td><b>工具</b></td><td><b>来源</b></td></tr>
      <tr><td><a href="艾伯伦/异种后裔.htm#X">异种后裔</a></td><td>力量</td><td>异种龙纹</td><td>历史</td><td>易容</td><td>EFA</td></tr>
      <tr><td><a href="玩家手册2024/角色起源/背景/侍僧.htm#Acolyte">侍僧Acolyte</a></td><td>感知、智力、魅力</td><td>魔法学徒</td><td>洞悉、宗教</td><td>书法工具</td><td>PHB24</td></tr>
    </table></body></html>`
    const groups = parseBackgroundTable(html)
    expect(groups.map(g => g.group)).toEqual(['PHB24', 'EFA'])
    expect(groups[0].entries[0]).toEqual({
      title: '侍僧Acolyte',
      url: '玩家手册2024/角色起源/背景/侍僧.htm',
      source: 'PHB24',
    })
  })

  it('parseSubclass 保留法术表格，且 grantedSpells 按职业等级自动赋予', () => {
    const html = `<html><body><h1>光明领域 Light Domain</h1>
      <p><strong style="color:#800000">3级：光明领域法术</strong></p>
      <table><tr><th>牧师等级</th><th>法术</th></tr>
      <tr><td>3</td><td>燃烧之手、妖火</td></tr>
      <tr><td>5</td><td>火球术</td></tr></table></body></html>`
    const sub = parseSubclass(html, 'light.htm')!
    expect(sub.features[0].desc).toContain('3 ｜ 燃烧之手')
    const at3 = deriveCharacter(
      choices({ level: 3, classUrl: 's', subclassUrl: 'light' }),
      loaded({ cls: sorcerer, subclass: sub, spellList: { classTitle: '', spells, all: spells } })
    )
    expect(at3.granted.map(g => g.name).some(n => n.startsWith('妖火'))).toBe(true)
    expect(at3.granted.map(g => g.name).some(n => n.startsWith('火球术'))).toBe(false)
  })

  it('精灵选木精灵血系速度升至 35 尺，选卓尔黑暗视觉升至 120 尺', () => {
    const wood = deriveCharacter(
      choices({ speciesUrl: 'elf', traitOptions: { '精灵血系Elven Lineage': '木精灵Wood Elf' } }),
      loaded({ species: elf })
    )
    expect(wood.speed).toBe(35)
    const drow = deriveCharacter(
      choices({ speciesUrl: 'elf', traitOptions: { '精灵血系Elven Lineage': '卓尔Drow' } }),
      loaded({ species: elf })
    )
    expect(drow.darkvision).toBe(120)
  })
})

describe('战斗、职阶、豁免与法术 2024 规则', () => {
  it('重型武器需力量/敏捷 ≥13；防御风格「防御Defense」生效；箭术适用于飞镖', () => {
    const d = deriveCharacter(
      choices({
        ...custom({ STR: 10, DEX: 14 }), level: 4, classUrl: 'f',
        armorId: 'leather', weaponIds: ['greatsword', 'dart'],
        feats: {
          style: { name: '防御Defense', desc: '着装护甲时 AC +1' },
          lv4: { name: '箭术Archery', desc: '远程武器攻击检定 +2' },
        },
      }),
      loaded({ cls: fighter })
    )
    // 皮甲 11 + 敏捷 2 + 防御 1 = 14
    expect(d.ac).toBe(14)
    const gs = d.weapons.find(w => w.def.id === 'greatsword')!
    expect(gs.heavyUnmet).toBe(true)
    const dart = d.weapons.find(w => w.def.id === 'dart')!
    // DEX +2 + PB +2 + Archery +2 = +6
    expect(dart.attackBonus).toBe(6)
  })

  it('牧师神圣职阶：守护者给重甲与军用武器，奇术师给奥秘/宗教 +感知调整值', () => {
    const cleric: ClassData = { ...sorcerer, id: 'cleric', nameCn: '牧师', armorTraining: '轻甲、中甲、盾牌', weaponProf: '简易武器' }
    const prot = deriveCharacter(
      choices({ classUrl: 'cleric', classOrders: { divineOrder: 'protector' } }),
      loaded({ cls: cleric })
    )
    expect(prot.profs.heavy).toBe(true)
    expect(prot.profs.weapons).toContain('军用武器')

    const thau = deriveCharacter(
      choices({ ...custom({ INT: 10, WIS: 16 }), classUrl: 'cleric', classOrders: { divineOrder: 'thaumaturge' } }),
      loaded({ cls: cleric })
    )
    expect(thau.skillBonus.religion).toBe(3)
    expect(thau.skillBonus.arcana).toBe(3)
  })

  it('圣武士 6 级守护灵光加魅力调整值到全部六项豁免；强健身心 Resilient 追加所选属性豁免熟练（且不误加健壮 HP）', () => {
    const resilient = generalFeats.find(f => /Resilient/i.test(f.name))!
    const d = deriveCharacter(
      choices({
        ...custom({ CON: 14, CHA: 16 }), level: 6, classUrl: 'p',
        feats: { lv4: resilient },
        abilityPicks: { 'feat:lv4:0': 'CON' },
      }),
      loaded({ cls: paladin })
    )
    expect(d.saves).toContain('CON')
    expect(d.saveBonus).toBe(3)
    expect(d.hp.bonusPerLevel).toBe(0)
    // CON = 15 (+2), PB = +3, Aura = +3 → +8
    expect(d.saveTotals.CON).toBe(8)
  })

  it('法师护甲启用开关生效（匹配带英文后缀的法术名）', () => {
    const c = choices({
      ...custom({ DEX: 14 }), level: 1, classUrl: 's',
      spellsByClass: { [sorcerer.id]: ['法师护甲Mage Armor'] },
      mageArmorActive: true,
    })
    const d = deriveCharacter(c, loaded({ cls: sorcerer, spellList: { classTitle: '', spells, all: spells } }))
    expect(d.hasMageArmor).toBe(true)
    expect(d.ac).toBe(15) // 13 + 2
  })

  it('兼职分职业法术准备：术士4/圣武士1 各自独立校验名额与列表', () => {
    const c = choices({
      level: 5, classUrl: 's',
      multiclasses: [{ classUrl: 'p', subclassUrl: '', level: 1, skill: null }],
      spellsByClass: { [sorcerer.id]: ['火焰箭Fire Bolt', '护盾术Shield'], [paladin.id]: [] },
    })
    const d = deriveCharacter(c, loaded({
      cls: sorcerer, multiclasses: mc('p', paladin),
      spellList: { classTitle: '', spells, all: spells },
    }))
    expect(d.classSpellQuotas).toHaveLength(2)
    const items = checklist(d).map(i => i.text)
    expect(items.some(t => /圣武士准备法术还差/.test(t))).toBe(true)
    expect(items.some(t => /术士准备法术还差/.test(t))).toBe(true)
  })

  it('面团导入：长矛 Pike 不会被更短的 矛 Spear 抢先误匹配', () => {
    const idx: BookIndex = { classes: [], speciesGroups: [], backgroundGroups: [], spellLists: [], featPages: [] }
    const fakeMianbuan = JSON.stringify({
      meta: { version: '4.1' },
      page1: { charName: '枪兵', weapons: [{ name: '长矛 Pike' }] },
      page2: { equipment: '板甲 Plate' },
    })
    const res = importCharacter(fakeMianbuan, idx)
    expect(res.choices.weaponIds).toEqual(['pike'])
    expect(res.choices.armorId).toBe('plate')
  })

  it('跨职法术列表：子职特性引用他职列表与手动扩展列表均生效，且子职自选法术可被识别', () => {
    const bardCls: ClassData = {
      ...sorcerer,
      id: 'cls:bard',
      nameCn: '吟游诗人',
      nameEn: 'Bard',
      hitDie: 8,
      levels: [
        { level: 1, pb: 2, features: ['施法'], cantrips: 2, preparedSpells: 4, slots: { 1: 2 }, extras: {} },
        { level: 6, pb: 3, features: ['反魅惑'], cantrips: 3, preparedSpells: 9, slots: { 1: 4, 2: 3, 3: 3 }, extras: {} },
      ],
    }
    const loreSub = {
      id: 'sub:lore',
      nameCn: '逸闻学院',
      nameEn: 'College of Lore',
      desc: '',
      features: [
        {
          name: '6级：魔法发现 Magical Discoveries',
          desc: '从牧师、德鲁伊、法师法术列表中选择一个列表，选择两道一环法术。',
        },
      ],
    }
    const inst = { keyPrefix: '', index: -1, cls: bardCls, subclass: loreSub, level: 6, primary: true }
    const lists = spellListNames(inst, ['圣武士'])
    expect(lists).toEqual(expect.arrayContaining(['吟游诗人', '牧师', '德鲁伊', '法师', '圣武士']))

    const c = choices({ level: 6, classUrl: bardCls.id, subclassUrl: loreSub.id })
    const l = loaded({ cls: bardCls, subclass: loreSub })
    const picks = featSpellChoices(c, l, 3)
    expect(picks.some(p => p.source.includes('逸闻学院') && p.groups.some(g => g.ring === 1 && g.count === 2))).toBe(true)
  })

  it('职业特性选项池（超魔/祈唤/战技等）会导出至角色卡特殊能力', () => {
    const c = choices({
      level: 3,
      classUrl: sorcerer.id,
      featurePicks: {
        'opt:metamagic': [{ name: '瞬发法术 Quickened Spell', desc: '消耗 2 点术法点，将施法时间为动作的法术改为附赠动作。' }],
      },
    })
    const sb = buildStatblock(c, null, loaded({ cls: sorcerer }))
    expect(sb.special_abilities?.some(a => a.name.includes('瞬发法术'))).toBe(true)
  })
})
