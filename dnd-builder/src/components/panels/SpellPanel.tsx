import { useMemo, useState } from 'react'
import type { AbilityKey } from '../../types'
import { ABILITY_CN } from '../../data/mappings'
import { SPELL_CLASSES } from '../../data/parsers'
import { onClassList, spellAbilityOf, spellListNames } from '../../rules/multiclass'
import { effectiveSpellList, spellGroupOptions } from '../../rules/spells'
import { deriveCharacter } from '../../rules/character'
import { fmtMod } from '../../rules/rules'
import { IconSparkle } from '../icons'
import { EntityStatus, Section, type PanelProps } from '../ui'

const RING_NAMES = ['戏法', '一环', '二环', '三环', '四环', '五环', '六环', '七环', '八环', '九环']

export function SpellPanel({
  choices,
  update,
  loaded,
  flags,
  activeFlash,
}: Pick<PanelProps, 'choices' | 'update' | 'loaded' | 'flags' | 'activeFlash'>) {
  const [filter, setFilter] = useState('')
  const [activeClassTab, setActiveClassTab] = useState<string>('')
  const [showCrossClass, setShowCrossClass] = useState(false)

  const d = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])
  const spellList = loaded.spellList
  const allSpells = useMemo(() => spellList?.all ?? [], [spellList])
  const byName = useMemo(() => new Map(allSpells.map(sp => [sp.name, sp])), [allSpells])
  const extraLists = choices.extraSpellLists ?? []

  const quotas = d.classSpellQuotas
  const activeQuota = quotas.find(q => q.inst.cls.id === activeClassTab) ?? quotas[0] ?? null
  const grantedNames = useMemo(() => new Set(d.granted.map(g => g.name)), [d.granted])

  const autoLists = useMemo(
    () => (activeQuota ? spellListNames(activeQuota.inst, []) : []),
    [activeQuota]
  )
  const effectiveLists = useMemo(
    () => (activeQuota ? spellListNames(activeQuota.inst, extraLists) : []),
    [activeQuota, extraLists]
  )

  const activeClassSpells = useMemo(() => {
    if (!activeQuota) return []
    return allSpells.filter(s => onClassList(s, activeQuota.inst, extraLists))
  }, [allSpells, activeQuota, extraLists])

  const activePicked = useMemo(
    () => (activeQuota ? d.spellsByClass[activeQuota.inst.cls.id] ?? [] : []),
    [d.spellsByClass, activeQuota]
  )

  const byRing = useMemo(() => {
    if (!activeQuota || !spellList) return []
    const q = filter.trim().toLowerCase()
    const groups: { ring: number; spells: typeof activeClassSpells }[] = []
    for (let r = 0; r <= Math.max(0, activeQuota.maxRing); r++) {
      const list = activeClassSpells.filter(
        s => s.ring === r && (!q || s.name.toLowerCase().includes(q) || s.school.includes(q))
      )
      if (list.length) groups.push({ ring: r, spells: list })
    }
    return groups
  }, [spellList, activeQuota, activeClassSpells, filter])

  const hasSlots = Object.keys(d.slots.slots).length > 0 || !!d.slots.pact
  const featChoices = d.featSpellChoices
  const noSpellcastingYet = !hasSlots && quotas.length === 0 && d.granted.length === 0 && !featChoices.length

  function toggleExtraList(clsName: string) {
    update(prev => {
      const cur = prev.extraSpellLists ?? []
      return {
        extraSpellLists: cur.includes(clsName) ? cur.filter(x => x !== clsName) : [...cur, clsName],
      }
    })
  }

  function setFeatSpells(key: string, patch: Partial<{ list: string; spells: string[]; ability?: AbilityKey }>) {
    update(prev => {
      const cur = prev.featSpells?.[key] ?? { list: '', spells: [] }
      return { featSpells: { ...prev.featSpells, [key]: { ...cur, ...patch } } }
    })
  }

  function toggleClassSpell(classUrl: string, name: string) {
    if (!activeQuota) return
    const sp = byName.get(name)
    const isCantrip = sp?.ring === 0
    const curList = d.spellsByClass[classUrl] ?? []
    const exists = curList.includes(name)
    if (!exists) {
      if (sp && (sp.ring > activeQuota.maxRing || !onClassList(sp, activeQuota.inst, extraLists))) return
      const curCantrips = curList.filter(n => byName.get(n)?.ring === 0).length
      const curLeveled = curList.length - curCantrips
      if (isCantrip && activeQuota.cantrips != null && curCantrips >= activeQuota.cantrips) return
      if (!isCantrip && activeQuota.prepared != null && curLeveled >= activeQuota.prepared) return
    }
    const nextList = exists ? curList.filter(s => s !== name) : [...curList, name]
    update(() => {
      const nextMap: Record<string, string[]> = { ...d.spellsByClass, [classUrl]: nextList }
      return { spellsByClass: nextMap, spells: [] }
    })
  }

  const slotChips: string[] = []
  for (const [lv, n] of Object.entries(d.slots.slots)) slotChips.push(`${lv}环 ×${n}`)
  if (d.slots.pact) {
    slotChips.push(`魔契 ${d.slots.pact.level}环 ×${d.slots.pact.count}（短休）`)
  }

  const chosenCantrips = activePicked.filter(n => byName.get(n)?.ring === 0).length
  const chosenLeveled = activePicked.length - chosenCantrips
  const overRing = activeQuota
    ? activePicked.filter(n => {
        const sp = byName.get(n)
        return sp && (sp.ring > activeQuota.maxRing || !onClassList(sp, activeQuota.inst, extraLists))
      })
    : []

  const totalSpellsSelected = d.spells.length

  return (
    <Section
      id="spells"
      title="奥术法典与法术准备"
      hint="2024 兼职合算法术位、分职业准备；支持特性自动解锁与跨职法术列表扩展"
      status={{ kind: 'ok', label: `共 ${totalSpellsSelected} 道法术` }}
      flash={activeFlash === 'spells'}
    >
      {noSpellcastingYet && (
        <div className="info-banner first-row">
          <span>当前职业与专长暂无施法能力。选择施法职业、三分之一施法子职或「魔法学徒」等专长后，法术位与法术书将自动展开。</span>
        </div>
      )}

      {(slotChips.length > 0 || d.casterSummaries.length > 0) && (
        <div className="stat-ribbon first-row">
          {slotChips.length > 0 && (
            <div className="stat-badge">
              <span className="stat-badge-k">
                <IconSparkle size={12} />
                <span>法术位{d.slots.mode === 'multi' ? `（兼职施法者 ${d.slots.casterLevel} 级）` : ''}</span>
              </span>
              <span className="stat-badge-v mono">{slotChips.join(' / ')}</span>
            </div>
          )}
          {d.casterSummaries.length > 0 && (
            <div className="stat-badge">
              <span className="stat-badge-k">
                <IconSparkle size={12} />
                <span>施法豁免 DC 与法术攻击</span>
              </span>
              <span className="stat-badge-v mono">
                {d.casterSummaries
                  .map(s => `${d.casterSummaries.length > 1 ? `${s.label} ` : ''}DC ${s.dc} / ${fmtMod(s.attack)}（${ABILITY_CN[s.ability]}）`)
                  .join('；')}
              </span>
            </div>
          )}
        </div>
      )}

      <EntityStatus flag={flags.spellList} />

      {d.granted.length > 0 && (
        <>
          <div className="field-label">
            <span>常备与特性赋予法术（{d.granted.length} 道，自动获得，不占职业准备名额）</span>
          </div>
          <div className="chip-row">
            {d.granted.map(g => (
              <span key={g.name} className="chip small granted" title={`${g.source}（${g.level}级获得）`}>
                {g.name}
                <span className="tag">{g.source.split('·')[0]} {g.level}级</span>
              </span>
            ))}
          </div>
        </>
      )}

      {/* 专长、种族、子职特性自带的跨职自选法术（如魔法学徒、逸闻学院魔法发现等） */}
      {featChoices.map(ch => {
        const sel = choices.featSpells?.[ch.key]
        const list = effectiveSpellList(ch, sel?.list)
        const live = d.featSpellPicks[ch.key] ?? []
        const total = ch.groups.reduce((n, g) => n + g.count, 0)
        return (
          <div key={ch.key} className="sub-well">
            <div className="field-label first-row">
              <span>
                {ch.source}：自选法术（已选 {live.length}/{total}，不占职业名额）
                {!ch.chooseList && ch.lists.length > 0 && `（${ch.lists.join('、')}列表）`}
              </span>
            </div>
            {ch.chooseAbility && (
              <div className="bonus-row">
                <span className="meta">施法属性（2024 规则三选一）：</span>
                {(['INT', 'WIS', 'CHA'] as AbilityKey[]).map(abKey => (
                  <button
                    key={abKey}
                    type="button"
                    className={`chip small ${sel?.ability === abKey ? 'active' : ''}`}
                    onClick={() => setFeatSpells(ch.key, { ability: abKey })}
                  >
                    {ABILITY_CN[abKey]}
                  </button>
                ))}
              </div>
            )}
            {ch.chooseList && (
              <div className="chip-row">
                {ch.lists.map(l => (
                  <button
                    key={l}
                    type="button"
                    className={`chip small ${list === l ? 'active' : ''}`}
                    onClick={() => setFeatSpells(ch.key, { list: l, spells: list === l ? sel?.spells ?? [] : [] })}
                  >
                    {l}法术列表
                  </button>
                ))}
              </div>
            )}
            {list == null ? (
              <p className="meta">请先选择一个职业法术列表。</p>
            ) : ch.groups.map((g, gi) => {
              const opts = spellGroupOptions(g, list, allSpells)
              const chosen = opts.filter(s => live.includes(s.name)).length
              return (
                <details key={gi} className="traits" open={chosen < g.count}>
                  <summary>
                    {RING_NAMES[g.ring]}（已选 {chosen}/{g.count}
                    {g.schools.length > 0 && `，限 ${g.schools.join('或')}学派`}
                    {g.ritual && '，限仪式'}）
                  </summary>
                  <div className="chip-row">
                    {opts.map(s => {
                      const on = live.includes(s.name)
                      return (
                        <button
                          key={s.name}
                          type="button"
                          className={`chip small ${on ? 'active' : ''}`}
                          disabled={!on && chosen >= g.count}
                          title={`${s.school}，${s.castingTime}${s.concentration ? '，专注' : ''}${s.ritual ? '，仪式' : ''}，${s.source}`}
                          onClick={() => setFeatSpells(ch.key, {
                            list,
                            spells: on ? live.filter(n => n !== s.name) : [...live, s.name],
                          })}
                        >
                          {s.name}
                          {s.concentration && <span className="spell-badge">专</span>}
                          {s.ritual && <span className="spell-badge">仪</span>}
                        </button>
                      )
                    })}
                  </div>
                </details>
              )
            })}
          </div>
        )
      })}

      {/* 职业分表法术准备 + 跨职法术列表特性解锁 */}
      {quotas.length > 0 && activeQuota && spellList && (
        <>
          {quotas.length > 1 && (
            <div className="spell-tabs">
              {quotas.map(q => {
                const list = d.spellsByClass[q.inst.cls.id] ?? []
                const cCnt = list.filter(n => byName.get(n)?.ring === 0).length
                const lCnt = list.length - cCnt
                return (
                  <button
                    key={q.inst.cls.id}
                    type="button"
                    className={`spell-tab ${activeQuota.inst.cls.id === q.inst.cls.id ? 'active' : ''}`}
                    onClick={() => setActiveClassTab(q.inst.cls.id)}
                  >
                    {q.inst.cls.nameCn} {q.inst.level}级（戏法 {cCnt}/{q.cantrips ?? 0}，准备 {lCnt}/{q.prepared ?? 0}）
                  </button>
                )
              })}
            </div>
          )}

          <div className="info-banner">
            <span>
              <b>{activeQuota.inst.cls.nameCn} {activeQuota.inst.level}级</b>
              {spellAbilityOf(activeQuota.inst) && `，${ABILITY_CN[spellAbilityOf(activeQuota.inst)!]}施法`}
              {`，可选列表：${effectiveLists.join('、')}`}
            </span>
            <span className="inline-actions">
              <span className="mono">
                {activeQuota.cantrips != null && `戏法 ${chosenCantrips}/${activeQuota.cantrips}`}
                {activeQuota.cantrips != null && activeQuota.prepared != null && ' / '}
                {activeQuota.prepared != null && `准备 ${chosenLeveled}/${activeQuota.prepared}`}
              </span>
              <button
                type="button"
                className={`btn small ${showCrossClass || extraLists.length > 0 ? 'primary' : ''}`}
                onClick={() => setShowCrossClass(o => !o)}
              >
                跨职法术列表{extraLists.length > 0 ? `（+${extraLists.length}）` : ''}
              </button>
            </span>
          </div>

          {(showCrossClass || extraLists.length > 0) && (
            <div className="sub-well">
              <div className="field-label first-row">
                <span>跨职法术列表解锁（当特性如魔法奥秘、神圣之魂、魔契秘典或 DM 允许选他职法术时开启）</span>
              </div>
              <div className="chip-row">
                {SPELL_CLASSES.map(clsName => {
                  const isAuto = autoLists.some(n => n.includes(clsName) || clsName.includes(n))
                  const isExtra = extraLists.includes(clsName)
                  return (
                    <button
                      key={clsName}
                      type="button"
                      className={`chip small ${isAuto ? 'granted' : isExtra ? 'active' : ''}`}
                      disabled={isAuto}
                      title={isAuto ? '当前职业或子职特性已自动解锁此列表' : `点击解锁或关闭 ${clsName} 法术列表`}
                      onClick={() => toggleExtraList(clsName)}
                    >
                      {clsName}
                      {isAuto && <span className="tag">已内置</span>}
                    </button>
                  )
                })}
              </div>
            </div>
          )}

          {overRing.length > 0 && (
            <div className="warn-banner">
              <div>以下已选法术超出 {activeQuota.inst.cls.nameCn} 当前可准备范围，点击移除：</div>
              <div className="chip-row compact-chips">
                {overRing.map(n => (
                  <button
                    key={n}
                    type="button"
                    className="chip small warn-chip"
                    onClick={() => toggleClassSpell(activeQuota.inst.cls.id, n)}
                  >
                    {n} ×
                  </button>
                ))}
              </div>
            </div>
          )}

          {activeQuota.arcanumRings.length > 0 && (
            <div className="sub-well">
              <div className="field-label first-row">
                <span>玄奥秘法 Mystic Arcanum（每长休各可施展 1 次，不消耗魔契法术位）</span>
              </div>
              <div className="grid2">
                {activeQuota.arcanumRings.map(ring => {
                  const opts = activeClassSpells.filter(s => s.ring === ring)
                  return (
                    <label key={ring}>
                      {RING_NAMES[ring]}玄奥秘法
                      <select
                        value={choices.mysticArcanum?.[ring] ?? ''}
                        onChange={e =>
                          update(prev => ({
                            mysticArcanum: { ...prev.mysticArcanum, [ring]: e.target.value },
                          }))
                        }
                      >
                        <option value="">请选择一道 {RING_NAMES[ring]} 法术</option>
                        {opts.map(s => (
                          <option key={s.name} value={s.name}>{s.name}（{s.school}）</option>
                        ))}
                      </select>
                    </label>
                  )
                })}
              </div>
            </div>
          )}

          <label>
            搜索法术（当前可选共 {activeClassSpells.length} 道，最高 {RING_NAMES[Math.max(0, activeQuota.maxRing)]}）
            <input
              value={filter}
              placeholder="输入法术中文、英文名或学派（如防护、塑能）…"
              onChange={e => setFilter(e.target.value)}
            />
          </label>
          <div className="spell-groups">
            {byRing.map(g => (
              <details key={g.ring} className="traits" open={!!filter || g.ring <= 1}>
                <summary>
                  {RING_NAMES[g.ring]}（{g.spells.length} 道
                  {g.spells.filter(s => activePicked.includes(s.name)).length > 0 &&
                    `，已选 ${g.spells.filter(s => activePicked.includes(s.name)).length}`}
                  ）
                </summary>
                <div className="chip-row">
                  {g.spells.map(s => {
                    const isPicked = activePicked.includes(s.name)
                    const isGranted = grantedNames.has(s.name)
                    const quotaFull = s.ring === 0
                      ? (activeQuota.cantrips != null && chosenCantrips >= activeQuota.cantrips)
                      : (activeQuota.prepared != null && chosenLeveled >= activeQuota.prepared)
                    return (
                      <button
                        key={s.name + s.source}
                        type="button"
                        className={`chip small ${isPicked ? 'active' : ''} ${isGranted && !isPicked ? 'granted' : ''}`}
                        disabled={!isPicked && (isGranted || quotaFull)}
                        title={
                          isGranted
                            ? `${s.school}，已由特性常备，无需占用名额`
                            : `${s.school}，施法时间：${s.castingTime}，成分：${s.components || '无'}${s.concentration ? '，专注' : ''}${s.ritual ? '，仪式' : ''}${s.source ? `，${s.source}` : ''}`
                        }
                        onClick={() => toggleClassSpell(activeQuota.inst.cls.id, s.name)}
                      >
                        {s.name}
                        <span className="spell-meta-badges">
                          {s.concentration && <span className="spell-badge">专</span>}
                          {s.ritual && <span className="spell-badge">仪</span>}
                        </span>
                      </button>
                    )
                  })}
                </div>
              </details>
            ))}
          </div>
        </>
      )}

      <label className="field-tight">
        额外自由补充法术（每行一个，若存在于法术表会自动匹配元数据）
        <textarea
          rows={2}
          value={choices.spellsText}
          placeholder="法术速查之外的房规或特殊法术可在此补充…"
          onChange={e => update({ spellsText: e.target.value })}
        />
      </label>
    </Section>
  )
}
