import { useEffect, useMemo, useState } from 'react'
import type { AbilityKey, ClassData, FeatPage, MulticlassPick, SkillKey, TraitEntry } from '../../types'
import { loadClassEntity, loadFeatPageEntity } from '../../data/loader'
import { ABILITY_CN, SKILL_ABILITY, SKILL_CN, SKILL_KEYS } from '../../data/mappings'
import { subclassFeatureLevel } from '../../data/parsers'
import { deriveCharacter } from '../../rules/character'
import {
  multiclassBlockers, multiclassKeyPrefix, multiclassLevelSum, multiclassProfs, prereqLabel,
  prereqOf, primaryClassLevel, subclassLevel, unmetPrereq,
} from '../../rules/multiclass'
import { effectiveTraitOption, traitTables } from '../../rules/spells'
import {
  ClassCrest, IconAlert, IconClock, IconHammer, IconHeart, IconShield, IconSparkle, IconStar,
  IconSword,
} from '../icons'
import { EntityStatus, NumberField, Section, type PanelProps } from '../ui'

const CLASS_BLURB: Record<string, string> = {
  野蛮人: 'd12 · 力量 · 狂暴重击',
  吟游诗人: 'd8 · 魅力 · 激励与奥秘',
  牧师: 'd8 · 感知 · 神圣职阶与神术',
  德鲁伊: 'd8 · 感知 · 原初职阶与荒野形态',
  战士: 'd10 · 力量或敏捷 · 武器精通',
  武僧: 'd8 · 敏捷与感知 · 武艺与专注',
  圣武士: 'd10 · 力量与魅力 · 至圣斩与灵光',
  游侠: 'd10 · 敏捷与感知 · 猎手与自然法术',
  游荡者: 'd8 · 敏捷 · 偷袭与灵巧专精',
  术士: 'd6 · 魅力 · 先天术法与超魔',
  魔契师: 'd8 · 魅力 · 魔契法术与祈唤',
  法师: 'd6 · 智力 · 法术书与奥术学派',
  奇械师: 'd8 · 智力 · 奇械注法与炼金',
  魔战士: 'd8 · 智力与敏捷 · 剑咒双修',
  血猎手: 'd10 · 力量或敏捷 · 血咒与猩红仪式',
}

const CLASS_BLURB_ENTRIES = Object.entries(CLASS_BLURB).sort((a, b) => b[0].length - a[0].length)

function blurbFor(title: string, source: string): string {
  for (const [k, v] of CLASS_BLURB_ENTRIES) {
    if (title.includes(k)) return v
  }
  return source || '扩展职业'
}

function dropByPrefix<T>(rec: Record<string, T> | undefined, prefixes: string[]): Record<string, T> {
  return Object.fromEntries(
    Object.entries(rec ?? {}).filter(([k]) => !prefixes.some(p => k.startsWith(p)))
  )
}

export function ClassPanel({ book, choices, update, loaded, flags, activeFlash }: PanelProps) {
  const [phbOnly, setPhbOnly] = useState(false)
  const [resourcePages, setResourcePages] = useState<Record<string, FeatPage | 'loading' | string>>({})
  const [openResUrl, setOpenResUrl] = useState<string | null>(null)
  const [resFilter, setResFilter] = useState('')

  const d = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])
  const entry = book.index.classes.find(c => c.url === choices.classUrl)
  const cls = loaded.cls
  const primaryLv = primaryClassLevel(choices)
  const mcSum = multiclassLevelSum(choices)
  const subLv = cls ? subclassLevel(cls) : 3
  const skillOptions: SkillKey[] =
    cls?.skillChoices === 'any' ? SKILL_KEYS : (cls?.skillChoices ?? [])
  const bgSkills = new Set(loaded.background?.skills ?? [])

  const visibleClasses = useMemo(
    () => book.index.classes.filter(c => c.title !== '兼职规则' && (!phbOnly || c.url.startsWith('玩家手册2024') || c.url === choices.classUrl)),
    [book.index.classes, phbOnly, choices.classUrl]
  )

  const unlockedSubFeatures = useMemo(
    () => (loaded.subclass?.features ?? []).filter(f => subclassFeatureLevel(f.name) <= primaryLv),
    [loaded.subclass, primaryLv]
  )
  const subclassOptionTables = useMemo(
    () => traitTables(unlockedSubFeatures),
    [unlockedSubFeatures]
  )

  function openResourcePool(url: string, title: string) {
    if (openResUrl === url) {
      setOpenResUrl(null)
      return
    }
    setOpenResUrl(url)
    setResFilter('')
    if (!resourcePages[url]) {
      setResourcePages(p => ({ ...p, [url]: 'loading' }))
      loadFeatPageEntity(book.meta, url, title)
        .then(fp => setResourcePages(p => ({ ...p, [url]: fp })))
        .catch(e => setResourcePages(p => ({ ...p, [url]: `err:${(e as Error).message}` })))
    }
  }

  function toggleFeaturePick(resUrl: string, item: TraitEntry) {
    update(prev => {
      const cur = prev.featurePicks?.[resUrl] ?? []
      const exists = cur.some(x => x.name === item.name)
      const next = exists ? cur.filter(x => x.name !== item.name) : [...cur, item]
      return { featurePicks: { ...(prev.featurePicks ?? {}), [resUrl]: next } }
    })
  }

  function setPrimaryLevel(nextPrimaryLv: number) {
    const clamped = Math.max(1, Math.min(20 - mcSum, nextPrimaryLv))
    update({ level: clamped + mcSum })
  }

  function switchPrimaryClass(url: string) {
    setOpenResUrl(null)
    update(prev => {
      const dup = (prev.multiclasses ?? []).find(m => m.classUrl === url)
      const nextMcs = dup ? (prev.multiclasses ?? []).filter(m => m !== dup) : (prev.multiclasses ?? [])
      const dropMcPrefixes = dup ? [multiclassKeyPrefix(dup.classUrl), `feat:${multiclassKeyPrefix(dup.classUrl)}`] : []
      const dropPrimary = <T,>(rec: Record<string, T> | undefined) =>
        Object.fromEntries(
          Object.entries(rec ?? {}).filter(([k]) => {
            if (dropMcPrefixes.some(p => k.startsWith(p))) return false
            if (k === 'origin' || k === 'species-origin' || k.startsWith('species') || k.startsWith('sp:')) return true
            if (k.startsWith('mc:') || k.startsWith('feat:mc:') || k === 'feat:origin' || k.startsWith('feat:origin:') || k.startsWith('feat:species-origin')) return true
            return false
          })
        )
      const nextSpellsByClass = { ...(prev.spellsByClass ?? {}) }
      if (prev.classUrl) delete nextSpellsByClass[prev.classUrl]
      const nextHpByClass = { ...(prev.hpRollsByClass ?? {}) }
      if (prev.classUrl) delete nextHpByClass[prev.classUrl]
      return {
        classUrl: url,
        subclassUrl: dup?.subclassUrl ?? '',
        classSkills: [],
        classEquipChoice: 0,
        spells: [],
        spellsByClass: nextSpellsByClass,
        hpRollsByClass: nextHpByClass,
        mysticArcanum: {},
        classOrders: {},
        featurePicks: {},
        feats: dropPrimary(prev.feats),
        abilityPicks: dropPrimary(prev.abilityPicks),
        bonusSchemes: dropPrimary(prev.bonusSchemes),
        skillPicks: dropPrimary(prev.skillPicks),
        expertisePicks: dropPrimary(prev.expertisePicks),
        featSpells: dropPrimary(prev.featSpells),
        multiclasses: nextMcs,
      }
    })
  }

  function toggleSkill(s: SkillKey) {
    update(prev => {
      const has = prev.classSkills.includes(s)
      if (has) return { classSkills: prev.classSkills.filter(x => x !== s) }
      if (cls && prev.classSkills.length < cls.skillChoiceCount) {
        return { classSkills: [...prev.classSkills, s] }
      }
      return {}
    })
  }

  const classStatus = !cls
    ? { kind: 'todo' as const, label: '待选职业' }
    : (d.multiclassed && d.instances.some(i => unmetPrereq(prereqOf(i.cls), d.abilities.total).length > 0))
      ? { kind: 'warn' as const, label: '兼职先决未满' }
      : (choices.classSkills.length < cls.skillChoiceCount || (!loaded.subclass && primaryLv >= subLv) || (d.hasDivineOrder && !choices.classOrders?.divineOrder) || (d.hasPrimalOrder && !choices.classOrders?.primalOrder))
        ? { kind: 'todo' as const, label: '有待选项' }
        : { kind: 'ok' as const, label: `${cls.nameCn} ${primaryLv}级${d.multiclassed ? ` +${d.instances.length - 1}兼职` : ''}` }

  return (
    <Section
      id="class"
      title="选择你的冒险职业"
      hint="起始职业决定 1 级满生命骰、豁免熟练、基础受训以及专属可选特性菜单"
      status={classStatus}
      flash={activeFlash === 'class'}
    >
      <div className="field-label first-row">
        <span>起始职业（共 {visibleClasses.length} 项）</span>
        <label className="checkbox-label compact">
          <input type="checkbox" checked={phbOnly} onChange={e => setPhbOnly(e.target.checked)} />
          <span>仅看 PHB 2024 核心职业</span>
        </label>
      </div>

      {/* 方案三风格的雕塑感职业卡片矩阵 */}
      <div className="class-gallery-grid">
        {visibleClasses.map(c => {
          const active = choices.classUrl === c.url
          const ext = c.source && !c.url.startsWith('玩家手册2024')
          return (
            <button
              key={c.url}
              type="button"
              className={`class-select-card ${active ? 'active' : ''}`}
              title={c.source}
              onClick={() => switchPrimaryClass(c.url)}
            >
              <span className="class-select-icon" aria-hidden="true">
                <ClassCrest classNameCn={c.title} size={22} />
              </span>
              <span className="class-select-copy">
                <span className="class-select-name">
                  <b>{c.title}</b>
                  {ext && <span className="class-source-tag">{c.source}</span>}
                </span>
                <span className="class-select-blurb">{blurbFor(c.title, c.source)}</span>
              </span>
            </button>
          )
        })}
      </div>
      <EntityStatus flag={flags.cls} />

      {cls && (
        <>
          <div className="class-active-bar">
            <div className="class-active-id">
              <ClassCrest classNameCn={cls.nameCn} size={28} />
              <div>
                <div className="class-title-line">
                  <span className="class-active-name">{cls.nameCn}</span>
                  {cls.nameEn && <span className="meta-inline">{cls.nameEn}</span>}
                </div>
                <div className="rune-tags-row">
                  <span className="rune-tag crimson">
                    <IconHeart size={12} />
                    <span className="mono">D{cls.hitDie} 生命骰</span>
                  </span>
                  {cls.primaryAbility && (
                    <span className="rune-tag gold">
                      <IconStar size={12} filled />
                      <span>{cls.primaryAbility}</span>
                    </span>
                  )}
                </div>
              </div>
            </div>
            <div className="stepper">
              <span className="stepper-label">职业等级</span>
              <button type="button" disabled={primaryLv <= 1} onClick={() => setPrimaryLevel(primaryLv - 1)}>-</button>
              <NumberField
                className="score-input"
                value={primaryLv}
                min={1}
                max={20 - mcSum}
                onCommit={v => setPrimaryLevel(v ?? primaryLv)}
              />
              <button type="button" disabled={choices.level >= 20} onClick={() => setPrimaryLevel(primaryLv + 1)}>+</button>
            </div>
          </div>

          {cls.flavor && <p className="flavor">{cls.flavor}</p>}

          <div className="stat-ribbon">
            <div className="stat-badge">
              <span className="stat-badge-k"><IconSparkle size={12} /><span>豁免熟练</span></span>
              <span className="stat-badge-v">{cls.saves.map(k => ABILITY_CN[k]).join('、') || '无'}</span>
            </div>
            <div className="stat-badge">
              <span className="stat-badge-k"><IconSword size={12} /><span>武器熟练</span></span>
              <span className="stat-badge-v">{cls.weaponProf || '无'}</span>
            </div>
            <div className="stat-badge">
              <span className="stat-badge-k"><IconShield size={12} /><span>护甲受训</span></span>
              <span className="stat-badge-v">{cls.armorTraining || '无'}</span>
            </div>
            {cls.toolProf && (
              <div className="stat-badge">
                <span className="stat-badge-k"><IconHammer size={12} /><span>工具熟练</span></span>
                <span className="stat-badge-v">{cls.toolProf}</span>
              </div>
            )}
          </div>

          {d.hasDivineOrder && (
            <>
              <div className="field-label">神圣职阶（2024 牧师 1 级抉择）</div>
              <div className="order-cards">
                <button
                  type="button"
                  className={`order-card ${choices.classOrders?.divineOrder === 'protector' ? 'active' : ''}`}
                  onClick={() => update(prev => ({ classOrders: { ...prev.classOrders, divineOrder: 'protector' } }))}
                >
                  <b className="order-card-title"><IconShield size={14} /><span>守护者 Protector</span></b>
                  <span className="order-card-desc">获得重甲受训与军用武器熟练</span>
                </button>
                <button
                  type="button"
                  className={`order-card ${choices.classOrders?.divineOrder === 'thaumaturge' ? 'active' : ''}`}
                  onClick={() => update(prev => ({ classOrders: { ...prev.classOrders, divineOrder: 'thaumaturge' } }))}
                >
                  <b className="order-card-title"><IconSparkle size={14} /><span>奇术师 Thaumaturge</span></b>
                  <span className="order-card-desc">额外习得 1 道牧师戏法；奥秘与宗教检定加感知调整值（至少 +1）</span>
                </button>
              </div>
            </>
          )}
          {d.hasPrimalOrder && (
            <>
              <div className="field-label">原初职阶（2024 德鲁伊 1 级抉择）</div>
              <div className="order-cards">
                <button
                  type="button"
                  className={`order-card ${choices.classOrders?.primalOrder === 'warden' ? 'active' : ''}`}
                  onClick={() => update(prev => ({ classOrders: { ...prev.classOrders, primalOrder: 'warden' } }))}
                >
                  <b className="order-card-title"><IconShield size={14} /><span>守卫者 Warden</span></b>
                  <span className="order-card-desc">获得中甲受训与军用武器熟练</span>
                </button>
                <button
                  type="button"
                  className={`order-card ${choices.classOrders?.primalOrder === 'magician' ? 'active' : ''}`}
                  onClick={() => update(prev => ({ classOrders: { ...prev.classOrders, primalOrder: 'magician' } }))}
                >
                  <b className="order-card-title"><IconSparkle size={14} /><span>魔术师 Magician</span></b>
                  <span className="order-card-desc">额外习得 1 道德鲁伊戏法；奥秘与自然检定加感知调整值（至少 +1）</span>
                </button>
              </div>
            </>
          )}

          {entry && entry.subclasses.length > 0 && (
            <label>
              子职{primaryLv < subLv ? `（${cls.nameCn} ${subLv} 级解锁，当前 ${primaryLv} 级）` : `（${cls.nameCn} ${subLv} 级已解锁）`}
              <select
                value={choices.subclassUrl}
                onChange={e => update({ subclassUrl: e.target.value })}
              >
                <option value="">暂未选择</option>
                {entry.subclasses.map(s => (
                  <option key={s.url} value={s.url}>
                    {s.title}
                    {s.source && !s.url.startsWith('玩家手册2024') ? `（${s.source}）` : ''}
                  </option>
                ))}
              </select>
            </label>
          )}
          <EntityStatus flag={flags.subclass} />

          {/* 子职特性中的选项表（如大地结社地形、龙脉血统等） */}
          {subclassOptionTables.map(tb => (
            <label key={tb.traitName}>
              子职特性选项：{tb.traitName}
              <select
                value={effectiveTraitOption(tb, choices.traitOptions[tb.traitName])}
                onChange={e =>
                  update(prev => ({
                    traitOptions: { ...prev.traitOptions, [tb.traitName]: e.target.value },
                  }))
                }
              >
                {tb.rows.map(r => (
                  <option key={r.name} value={r.name}>{r.name}</option>
                ))}
              </select>
            </label>
          ))}

          {loaded.subclass && (
            <details className="traits">
              <summary>
                子职「{loaded.subclass.nameCn}」特性预览（已解锁 {unlockedSubFeatures.length}/{loaded.subclass.features.length} 项）
              </summary>
              {loaded.subclass.features.map((f, idx) => {
                const lv = subclassFeatureLevel(f.name)
                return (
                  <p key={idx} className={lv <= primaryLv ? '' : 'locked-feature'}>
                    <b>{f.name}</b>{lv > primaryLv ? `（${lv}级解锁）` : ''}：{f.desc}
                  </p>
                )
              })}
            </details>
          )}

          {/* 职业可选特性菜单（超魔法选项 / 魔能祈唤 / 战技 / 血咒 / 禁令恩惠等实时加载与勾选！） */}
          {entry && entry.optionalResources.length > 0 && (
            <div className="sub-well">
              <div className="field-label first-row">
                <span>职业特性选项池（超魔、祈唤、战技、血咒等）</span>
                <span className="meta">点击展开并勾选，自动写入角色卡特性栏</span>
              </div>
              <div className="chip-row">
                {entry.optionalResources.map(r => {
                  const pickedCount = (choices.featurePicks?.[r.url] ?? []).length
                  const isOpen = openResUrl === r.url
                  return (
                    <button
                      key={r.url}
                      type="button"
                      className={`chip small ${isOpen || pickedCount > 0 ? 'active' : ''}`}
                      onClick={() => openResourcePool(r.url, r.title)}
                    >
                      <span>{r.title}</span>
                      {pickedCount > 0 && <span className="tag">已选 {pickedCount}</span>}
                    </button>
                  )
                })}
              </div>

              {openResUrl && (() => {
                const page = resourcePages[openResUrl]
                const chosenList = choices.featurePicks?.[openResUrl] ?? []
                if (page === 'loading') {
                  return (
                    <p className="meta status-inline">
                      <IconClock size={14} />
                      <span>正在从《5E不全书》载入选项列表…</span>
                    </p>
                  )
                }
                if (typeof page === 'string' && page.startsWith('err:')) {
                  return <div className="warn-banner">{page.slice(4)}</div>
                }
                if (typeof page === 'object') {
                  const q = resFilter.trim().toLowerCase()
                  const list = page.feats.filter(f => !q || f.name.toLowerCase().includes(q) || f.desc.toLowerCase().includes(q))
                  return (
                    <div className="resource-picker-body">
                      <input
                        value={resFilter}
                        placeholder={`搜索 ${page.title}（共 ${page.feats.length} 项）…`}
                        onChange={e => setResFilter(e.target.value)}
                      />
                      <div className="chip-row">
                        {list.map(item => {
                          const on = chosenList.some(x => x.name === item.name)
                          return (
                            <button
                              key={item.name}
                              type="button"
                              className={`chip small ${on ? 'active' : ''}`}
                              title={item.desc}
                              onClick={() => toggleFeaturePick(openResUrl, item)}
                            >
                              {item.name}
                            </button>
                          )
                        })}
                      </div>
                      {chosenList.length > 0 && (
                        <div className="picked-feature-notes">
                          {chosenList.map(item => (
                            <details key={item.name} className="traits compact-traits">
                              <summary>已选：{item.name}</summary>
                              <p>{item.desc}</p>
                            </details>
                          ))}
                        </div>
                      )}
                    </div>
                  )
                }
                return null
              })()}
            </div>
          )}

          <div className="field-label">
            <span>
              职业技能熟练（选 {cls.skillChoiceCount} 项，已选 {choices.classSkills.length}
              {cls.skillChoices === 'any' ? '，任意技能' : ''}）
            </span>
          </div>
          {choices.classSkills.some(s => bgSkills.has(s)) && (
            <div className="amber-banner">
              部分职业技能与背景熟练重复：按 2024 规则可改选其他未熟练技能避免浪费。
            </div>
          )}
          <div className="chip-row">
            {skillOptions.map(s => {
              const checked = choices.classSkills.includes(s)
              const dupBg = bgSkills.has(s)
              const full = !checked && choices.classSkills.length >= cls.skillChoiceCount
              return (
                <button
                  key={s}
                  type="button"
                  className={`chip small ${checked ? 'active' : ''} ${dupBg && !checked ? 'muted' : ''}`}
                  disabled={full}
                  onClick={() => toggleSkill(s)}
                  title={`关联属性：${ABILITY_CN[SKILL_ABILITY[s]]}${dupBg ? '（背景已赋予熟练）' : ''}`}
                >
                  {SKILL_CN[s]}
                  {dupBg && <span className="tag">背景已有</span>}
                </button>
              )
            })}
          </div>

          {cls.equipmentOptions.length > 0 && (
            <>
              <div className="field-label">起始装备方案（可在武备章节一键同步）</div>
              <div className="radio-list">
                {cls.equipmentOptions.map((opt, i) => (
                  <label key={i} className="radio-item">
                    <input
                      type="radio"
                      name="cls-equip"
                      checked={choices.classEquipChoice === i}
                      onChange={() => update({ classEquipChoice: i })}
                    />
                    <span>{opt}</span>
                  </label>
                ))}
              </div>
            </>
          )}

          <MulticlassSection book={book} choices={choices} update={update} loaded={loaded} flags={flags} />
        </>
      )}
    </Section>
  )
}

function MulticlassSection({ book, choices, update, loaded, flags }: PanelProps) {
  const [picking, setPicking] = useState(false)
  const [candidates, setCandidates] = useState<Record<string, ClassData | 'loading' | 'error'>>({})
  const mcs = choices.multiclasses ?? []
  const d = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])
  const totals = d.abilities.total
  const primary = loaded.cls!
  const currentClasses = [primary, ...mcs.map(m => loaded.multiclasses[m.classUrl]?.cls).filter((c): c is ClassData => !!c)]
  const primaryUnmet = unmetPrereq(prereqOf(primary), totals)
  const takenUrls = new Set([choices.classUrl, ...mcs.map(m => m.classUrl)])
  const pool = book.index.classes.filter(c => c.title !== '兼职规则' && !takenUrls.has(c.url))

  useEffect(() => {
    setCandidates({})
  }, [book.meta.sha])

  useEffect(() => {
    if (!picking) return
    for (const c of pool) {
      if (candidates[c.url]) continue
      setCandidates(p => ({ ...p, [c.url]: 'loading' }))
      loadClassEntity(book.meta, c.url)
        .then(cd => setCandidates(p => ({ ...p, [c.url]: cd })))
        .catch(() => setCandidates(p => ({ ...p, [c.url]: 'error' })))
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [picking, book.meta.sha])

  const fmtUnmet = (u: AbilityKey[][]) =>
    u.map(g => g.map(k => `${ABILITY_CN[k]} ${totals[k]}`).join('或')).join('、')

  function addClass(url: string) {
    if (choices.level >= 20) return
    update(prev => ({
      multiclasses: [...(prev.multiclasses ?? []), { classUrl: url, subclassUrl: '', level: 1, skill: null }],
      level: prev.level + 1,
    }))
    setPicking(false)
  }

  function setMc(i: number, patch: Partial<MulticlassPick>) {
    update(prev => {
      const list = [...(prev.multiclasses ?? [])]
      const oldLv = list[i].level
      list[i] = { ...list[i], ...patch }
      const dLv = (patch.level ?? oldLv) - oldLv
      return { multiclasses: list, level: Math.min(20, Math.max(1, prev.level + dLv)) }
    })
  }

  function removeMc(i: number) {
    update(prev => {
      const list = [...(prev.multiclasses ?? [])]
      const [gone] = list.splice(i, 1)
      const pre = multiclassKeyPrefix(gone.classUrl)
      const prefixes = [pre, `feat:${pre}`]
      const nextSpellsByClass = { ...(prev.spellsByClass ?? {}) }
      delete nextSpellsByClass[gone.classUrl]
      const nextHpByClass = { ...(prev.hpRollsByClass ?? {}) }
      delete nextHpByClass[gone.classUrl]
      return {
        multiclasses: list,
        level: Math.max(1, prev.level - gone.level),
        feats: dropByPrefix(prev.feats, prefixes),
        abilityPicks: dropByPrefix(prev.abilityPicks, prefixes),
        bonusSchemes: dropByPrefix(prev.bonusSchemes, prefixes),
        skillPicks: dropByPrefix(prev.skillPicks, prefixes),
        expertisePicks: dropByPrefix(prev.expertisePicks, prefixes),
        featSpells: dropByPrefix(prev.featSpells, prefixes),
        spellsByClass: nextSpellsByClass,
        hpRollsByClass: nextHpByClass,
      }
    })
  }

  return (
    <div className="multiclass">
      <div className="field-label">
        <span>
          兼职（总等级 {choices.level}/20）
          {mcs.length > 0 && (
            <span className="meta-inline">
              {primary.nameCn} {primaryClassLevel(choices)}
              {mcs.map(m => ` / ${loaded.multiclasses[m.classUrl]?.cls?.nameCn ?? '…'} ${m.level}`).join('')}
            </span>
          )}
        </span>
      </div>

      <EntityStatus flag={flags.multiclasses} />

      <p className={`meta ${primaryUnmet.length ? 'warn' : 'ok-text'}`}>
        起始职业 {primary.nameCn} 兼职先决：{prereqLabel(prereqOf(primary))}
        {primaryUnmet.length
          ? `（当前 ${fmtUnmet(primaryUnmet)}，未满足；仍可先加入构筑规划）`
          : '（已满足）'}
      </p>

      {mcs.map((m, i) => {
        const lc = loaded.multiclasses[m.classUrl]?.cls
        const lSub = loaded.multiclasses[m.classUrl]?.subclass
        const entry = book.index.classes.find(c => c.url === m.classUrl)
        const unmet = lc ? unmetPrereq(prereqOf(lc), totals) : []
        const profs = lc ? multiclassProfs(lc) : null
        const profText = profs && [
          profs.weapons, profs.light && '轻甲', profs.medium && '中甲', profs.heavy && '重甲',
          profs.shield && '盾牌', profs.tools,
        ].filter(Boolean).join('、')
        const skillOpts = profs?.skillChoices === 'any' ? SKILL_KEYS : (profs?.skillChoices ?? null)
        const mcSubLv = lc ? subclassLevel(lc) : 3
        return (
          <div key={m.classUrl} className="mc-row">
            <div className="feat-slot">
              <b>{entry?.title ?? '加载中…'}</b>
              <span className="stepper">
                <button type="button" disabled={m.level <= 1} onClick={() => setMc(i, { level: m.level - 1 })}>-</button>
                <b className="mono">{m.level} 级</b>
                <button type="button" disabled={choices.level >= 20} onClick={() => setMc(i, { level: m.level + 1 })}>+</button>
              </span>
              {entry && entry.subclasses.length > 0 && (
                <select
                  value={m.subclassUrl}
                  onChange={e => setMc(i, { subclassUrl: e.target.value })}
                >
                  <option value="">子职{m.level < mcSubLv ? `（${mcSubLv}级解锁）` : ''}</option>
                  {entry.subclasses.map(sc => (
                    <option key={sc.url} value={sc.url}>{sc.title}</option>
                  ))}
                </select>
              )}
              {skillOpts && (
                <select
                  value={m.skill ?? ''}
                  onChange={e => setMc(i, { skill: (e.target.value || null) as SkillKey | null })}
                >
                  <option value="">兼职自选技能</option>
                  {skillOpts.map(k => (
                    <option key={k} value={k}>
                      {SKILL_CN[k]}{d.profSkills.has(k) && m.skill !== k ? '（已有熟练）' : ''}
                    </option>
                  ))}
                </select>
              )}
              <button type="button" className="btn small danger" onClick={() => removeMc(i)}>移除</button>
            </div>
            <p className="meta status-inline">
              {lc ? (
                <span>兼职获得：生命骰 d{lc.hitDie}{profText ? `、${profText}` : ''}（不获得豁免熟练与 1 级满骰）</span>
              ) : (
                <>
                  <IconClock size={13} />
                  <span>正在载入兼职职业数据…</span>
                </>
              )}
            </p>
            {lSub && (
              <details className="traits compact-traits">
                <summary>{lSub.nameCn}（已解锁 {lSub.features.filter(f => subclassFeatureLevel(f.name) <= m.level).length} 项）</summary>
                {lSub.features.map((f, idx) => (
                  <p key={idx} className={subclassFeatureLevel(f.name) <= m.level ? '' : 'locked-feature'}>
                    <b>{f.name}</b>：{f.desc}
                  </p>
                ))}
              </details>
            )}
            {lc && unmet.length > 0 && (
              <div className="warn-banner compact-banner">
                不满足 {lc.nameCn} 兼职先决（{prereqLabel(prereqOf(lc))}；当前 {fmtUnmet(unmet)}）
              </div>
            )}
          </div>
        )
      })}

      {!picking ? (
        <button
          type="button"
          className="btn small"
          disabled={choices.level >= 20}
          onClick={() => setPicking(true)}
        >
          添加兼职
        </button>
      ) : (
        <div className="sub-well">
          <div className="meta">
            选择兼职职业（2024 规则要求新旧职业主要属性均 ≥13，标红项可在属性区补足）：
          </div>
          <div className="chip-row">
            {pool.map(c => {
              const cd = candidates[c.url]
              if (cd === 'loading' || cd === undefined) {
                return (
                  <span key={c.url} className="chip small muted">
                    <IconClock size={12} />
                    <span>{c.title}</span>
                  </span>
                )
              }
              if (cd === 'error') {
                return (
                  <button
                    key={c.url}
                    type="button"
                    className="chip small warn-chip"
                    onClick={() => {
                      setCandidates(p => ({ ...p, [c.url]: 'loading' }))
                      loadClassEntity(book.meta, c.url)
                        .then(cd2 => setCandidates(p => ({ ...p, [c.url]: cd2 })))
                        .catch(() => setCandidates(p => ({ ...p, [c.url]: 'error' })))
                    }}
                  >
                    <IconAlert size={12} />
                    <span>{c.title} 重试</span>
                  </button>
                )
              }
              const blockers = multiclassBlockers(currentClasses, cd, totals)
              const reason = blockers
                .map(b => `${b.cls.nameCn}需${prereqLabel(prereqOf(b.cls))}（当前${fmtUnmet(b.unmet)}）`)
                .join('；')
              return (
                <button
                  key={c.url}
                  type="button"
                  className={`chip small ${blockers.length ? 'warn-chip' : ''}`}
                  title={blockers.length ? `${reason}（点击仍可先加入规划）` : `先决：${prereqLabel(prereqOf(cd))}`}
                  onClick={() => addClass(c.url)}
                >
                  {c.title}
                  <span className="tag">{prereqLabel(prereqOf(cd))}</span>
                </button>
              )
            })}
          </div>
          <button type="button" className="btn small" onClick={() => setPicking(false)}>收起</button>
        </div>
      )}
    </div>
  )
}
