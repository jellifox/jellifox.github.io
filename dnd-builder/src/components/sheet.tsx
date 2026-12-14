import { useEffect, useMemo, useRef, useState, type CSSProperties } from 'react'
import type { CharacterChoices, E5Statblock, LoadedEntities } from '../types'
import { ABILITY_CN, ABILITY_KEYS, SKILL_CN, SKILL_KEYS } from '../data/mappings'
import { deriveCharacter } from '../rules/character'
import { classSummary, hitDiceLabel } from '../rules/multiclass'
import { fmtMod } from '../rules/rules'
import { mianbuanFileName, toMianbuan } from '../rules/mianbuan'
import { rollD20, rollDamage, type RollResult } from './dice'
import {
  ClassCrest, D20Icon, FlourishDivider, FolioCorners, IconBook, IconCard, IconChevron, IconClose,
  IconFlame, IconMoon, IconPack, IconScroll, IconSparkle, IconStar, IconSword, ManaCrystal,
  ShieldAcBadge,
} from './icons'

const RING_LABEL = ['戏法', '一环', '二环', '三环', '四环', '五环', '六环', '七环', '八环', '九环']

function download(text: string, filename: string) {
  const blob = new Blob([text], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

export function SheetPane({
  statblock,
  choices,
  loaded,
  open,
  compact,
  onOpen,
  onClose,
  onToggleInspiration,
  onNotify,
}: {
  statblock: E5Statblock
  choices: CharacterChoices
  loaded: LoadedEntities
  open: boolean
  compact: boolean
  onOpen: () => void
  onClose: () => void
  onToggleInspiration?: () => void
  onNotify?: (msg: string) => void
}) {
  const [tab, setTab] = useState<'sheet' | 'mianbuan' | 'json'>('sheet')
  const [folioTab, setFolioTab] = useState<'combat' | 'magic' | 'traits'>('combat')
  const [copied, setCopied] = useState(false)
  const [spentPips, setSpentPips] = useState<Record<string, number>>({})
  const [hpDamage, setHpDamage] = useState(0)
  const [restPulse, setRestPulse] = useState(false)
  const [rolls, setRolls] = useState<RollResult[]>([])
  const [trayExpanded, setTrayExpanded] = useState(false)
  const [trayPaused, setTrayPaused] = useState(false)
  const touchStartY = useRef<number | null>(null)

  const d = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])
  const currentHp = Math.max(0, Math.min(d.hp.max, d.hp.max - hpDamage))
  const hpScale = d.hp.max > 0 ? Math.max(0, Math.min(1, currentHp / d.hp.max)) : 1

  useEffect(() => {
    setHpDamage(0)
    setSpentPips({})
  }, [choices.name, choices.classUrl])

  const latestRollId = rolls[0]?.id ?? 0
  useEffect(() => {
    if (!trayExpanded || trayPaused || !latestRollId) return
    const t = setTimeout(() => setTrayExpanded(false), 4500)
    return () => clearTimeout(t)
  }, [trayExpanded, trayPaused, latestRollId])

  function pushRoll(r: RollResult) {
    setRolls(prev => [r, ...prev].slice(0, 8))
    setTrayExpanded(true)
  }

  const json = useMemo(
    () => (tab === 'json' ? JSON.stringify(statblock, null, 2) : ''),
    [tab, statblock]
  )
  const mianbuanJson = useMemo(
    () => (tab === 'mianbuan' ? JSON.stringify(toMianbuan(choices, loaded), null, 2) : ''),
    [tab, choices, loaded]
  )

  function getActiveJson(): string {
    if (tab === 'mianbuan') return mianbuanJson || JSON.stringify(toMianbuan(choices, loaded), null, 2)
    return json || JSON.stringify(statblock, null, 2)
  }

  async function copyJson() {
    try {
      await navigator.clipboard.writeText(getActiveJson())
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    } catch {
      onNotify?.('剪贴板不可用，请改用下载按钮。')
    }
  }

  function downloadJson() {
    if (tab === 'mianbuan') {
      download(getActiveJson(), mianbuanFileName(choices))
    } else {
      download(getActiveJson(), `${statblock.name || 'character'}.json`)
    }
  }

  function openInMianbuan() {
    const payload = JSON.stringify(toMianbuan(choices, loaded), null, 2)
    try {
      localStorage.setItem('dnd5r-builder:handoff', payload)
    } catch {
      onNotify?.('浏览器存储空间不足，无法自动交接，请改用下载后手动导入。')
      return
    }
    if (!window.open('./sheet.html', '_blank')) window.location.href = './sheet.html'
  }

  function togglePip(key: string, idx: number) {
    setSpentPips(prev => {
      const cur = prev[key] ?? 0
      return { ...prev, [key]: idx < cur ? idx : idx + 1 }
    })
  }

  function triggerRestFlash() {
    setRestPulse(false)
    requestAnimationFrame(() => setRestPulse(true))
    setTimeout(() => setRestPulse(false), 900)
  }

  function rest(kind: 'short' | 'long') {
    triggerRestFlash()
    if (kind === 'long') {
      setSpentPips({})
      setHpDamage(0)
      onNotify?.('长休完成：生命值、法术位与全部职业资源已恢复至上限。')
      return
    }
    setSpentPips(prev => {
      const next = { ...prev }
      delete next['slot:pact']
      for (const l of d.resources.limits) {
        if ((l.resets ?? []).includes('短休')) delete next[`res:${l.name}`]
        else if (l.description?.includes('短休恢复 1 次') && (next[`res:${l.name}`] ?? 0) > 0) {
          next[`res:${l.name}`] = Math.max(0, next[`res:${l.name}`] - 1)
        }
      }
      return next
    })
    onNotify?.('短休完成：魔契法术位与短休职业资源已恢复。')
  }

  const spellsByRing = useMemo(() => {
    const map = new Map<number, typeof d.spells>()
    for (const sp of d.spells) {
      const r = sp.entry?.ring ?? 0
      map.set(r, [...(map.get(r) ?? []), sp])
    }
    return [...map.entries()].sort((a, b) => a[0] - b[0])
  }, [d.spells])

  const extraSpeedText = [
    d.otherSpeeds.fly && `飞 ${d.otherSpeeds.fly}`,
    d.otherSpeeds.swim && `游 ${d.otherSpeeds.swim}`,
    d.otherSpeeds.climb && `攀 ${d.otherSpeeds.climb}`,
  ].filter(Boolean).join(' / ')

  const identityParts = [
    loaded.species ? `${loaded.species.nameCn}${d.subraceName ? `（${d.subraceName}）` : ''}` : '未选种族',
    d.instances.length ? classSummary(d.instances) : '未选职业',
    loaded.background ? loaded.background.nameCn : null,
    d.sizeCn,
    choices.alignment,
  ].filter((x): x is string => Boolean(x))

  const inspActive = choices.heroicInspiration || d.hasHumanResourceful
  const hasMagicOrRes =
    Object.keys(d.slots.slots).length > 0 ||
    !!d.slots.pact ||
    d.spells.length > 0 ||
    d.resources.limits.length > 0 ||
    d.resources.values.length > 0

  function onSheetTouchStart(e: React.TouchEvent) {
    touchStartY.current = e.touches[0]?.clientY ?? null
  }

  function onSheetTouchEnd(e: React.TouchEvent) {
    if (touchStartY.current == null) return
    const endY = e.changedTouches[0]?.clientY ?? touchStartY.current
    if (endY - touchStartY.current > 64) onClose()
    touchStartY.current = null
  }

  return (
    <>
      {/* 桌面端收起时的右侧象牙书签拉手 */}
      {!open && !compact && (
        <button
          type="button"
          className="folio-bookmark-tab"
          onClick={onOpen}
          title="点击弹开象牙白实体角色卡"
          aria-label="展开实体角色卡"
        >
          <span className="bookmark-chevron" aria-hidden="true">
            <IconChevron size={14} dir="left" />
          </span>
          <span className="bookmark-title">实体角色卡</span>
          <span className="bookmark-stat mono">AC {d.ac}</span>
          <span className="bookmark-stat mono">HP {currentHp}</span>
        </button>
      )}

      {/* 移动端收起时的底部拇指悬浮栏（一触弹起角色卡，无需翻到底部） */}
      {!open && compact && (
        <div className="mobile-folio-dock">
          <button
            type="button"
            className="mobile-dock-trigger"
            onClick={onOpen}
            aria-label="展开实体角色卡"
          >
            <span className="mobile-dock-id">
              <ClassCrest classNameCn={loaded.cls?.nameCn} size={22} />
              <span className="mobile-dock-names">
                <b>{statblock.name}</b>
                <span className="mobile-dock-sub">
                  <span>{d.level} 级</span>
                  <span className="mono">AC {d.ac}</span>
                  <span className="mono">HP {currentHp}/{d.hp.max}</span>
                </span>
              </span>
            </span>
            <span className="mobile-dock-cta">
              <span>展开角色卡</span>
              <IconChevron size={14} dir="up" />
            </span>
          </button>
        </div>
      )}

      {/* 移动端弹起抽屉遮罩层 */}
      {open && compact && (
        <div className="folio-scrim" onClick={onClose} aria-hidden="true" />
      )}

      {open && (
        <aside
          id="sheet-preview"
          className={`sheet-pane ${compact ? 'as-bottom-sheet' : 'as-side-desk'}`}
          role={compact ? 'dialog' : undefined}
          aria-modal={compact ? true : undefined}
          aria-label="实体角色卡预览"
        >
          {compact && (
            <div
              className="bottom-sheet-handle-bar"
              onTouchStart={onSheetTouchStart}
              onTouchEnd={onSheetTouchEnd}
            >
              <span className="bottom-sheet-pill" aria-hidden="true" />
              <div className="bottom-sheet-top-meta">
                <span className="bottom-sheet-caption">向下轻滑或点击收起返回构筑</span>
                <button type="button" className="btn small" onClick={onClose}>
                  <IconChevron size={13} dir="down" />
                  <span>收起</span>
                </button>
              </div>
            </div>
          )}

          <div className="sheet-toolbar">
            <div className="tabs">
              <button type="button" className={tab === 'sheet' ? 'active' : ''} onClick={() => setTab('sheet')}>
                实体角色卡
              </button>
              <button type="button" className={tab === 'mianbuan' ? 'active' : ''} onClick={() => setTab('mianbuan')}>
                面团 JSON
              </button>
              <button type="button" className={tab === 'json' ? 'active' : ''} onClick={() => setTab('json')}>
                E5 JSON
              </button>
            </div>
            <div className="toolbar-actions">
              <button
                type="button"
                className="btn small wax"
                onClick={openInMianbuan}
                title="在本站内嵌的面团角色卡中打开，数据自动填入"
              >
                <IconCard size={14} />
                <span>在面团中打开</span>
              </button>
              <button type="button" className="btn small" onClick={copyJson}>
                {copied ? '已复制' : '复制'}
              </button>
              <button type="button" className="btn small" onClick={downloadJson}>
                下载
              </button>
              {!compact && (
                <button
                  type="button"
                  className="icon-close-btn"
                  onClick={onClose}
                  title="收起角色卡，释放全宽构筑空间"
                  aria-label="收起实体角色卡"
                >
                  <IconClose size={14} />
                </button>
              )}
            </div>
          </div>

        {tab === 'mianbuan' ? (
          <>
            <p className="meta">
              点击上方「在面团中打开」即可一键出卡，也可下载后导入任意面团角色卡。
            </p>
            <pre className="json-view">{mianbuanJson}</pre>
          </>
        ) : tab === 'json' ? (
          <pre className="json-view">{json}</pre>
        ) : (
          <div className={`pc-sheet ${restPulse ? 'rest-flash' : ''}`}>
            <FolioCorners />
            <div className="pc-header">
              <div className="pc-identity">
                <ClassCrest classNameCn={loaded.cls?.nameCn} />
                <div className="pc-identity-copy">
                  <h2 className="pc-name">{statblock.name}</h2>
                  <div className="pc-sub-list">
                    {identityParts.map((part, idx) => (
                      <span key={idx} className="pc-sub-item">{part}</span>
                    ))}
                  </div>
                </div>
              </div>
              <div className="pc-level-seal" title={`总等级 ${d.level}，熟练加值 ${fmtMod(d.pb)}`}>
                <span className="pc-level-k">等级</span>
                <b className="mono">{d.level}</b>
              </div>
            </div>

            <FlourishDivider />

            <div className="ddb-combat-strip">
              <ShieldAcBadge
                ac={d.ac}
                formula={d.acFormulaLabel}
                arcane={d.hasMageArmor && choices.mageArmorActive && choices.armorId === 'none'}
              />

              <div className="ddb-hp-box" title={`生命值计算：${d.hp.source}`}>
                <div className="hp-top-row">
                  <span className="hp-label">生命值 HP</span>
                  <span className="hp-numbers mono">
                    {currentHp} <small>/ {d.hp.max}</small>
                  </span>
                </div>
                <div className="hp-bar-track" role="progressbar" aria-valuenow={currentHp} aria-valuemin={0} aria-valuemax={d.hp.max}>
                  <div
                    className={`hp-bar-fill ${hpScale > 0.5 ? 'healthy' : ''}`}
                    style={{ '--hp-scale': hpScale } as CSSProperties}
                  />
                </div>
                <div className="hp-controls">
                  <span className="hp-hitdice mono">
                    {d.instances.length ? hitDiceLabel(d.instances) : '未选职业'}
                  </span>
                  <span className="hp-btn-group">
                    <button type="button" className="hp-mini-btn dmg" onClick={() => setHpDamage(v => Math.min(d.hp.max, v + 5))} title="受到 5 点伤害">-5</button>
                    <button type="button" className="hp-mini-btn dmg" onClick={() => setHpDamage(v => Math.min(d.hp.max, v + 1))} title="受到 1 点伤害">-1</button>
                    <button type="button" className="hp-mini-btn heal" onClick={() => setHpDamage(v => Math.max(0, v - 1))} title="回复 1 点生命">+1</button>
                    {hpDamage > 0 && (
                      <button type="button" className="hp-mini-btn heal" onClick={() => setHpDamage(0)} title="恢复至满血">满血</button>
                    )}
                  </span>
                </div>
              </div>

              <div className="ddb-mini-grid">
                <button
                  type="button"
                  className="mini-stat rollable"
                  onClick={() => pushRoll(rollD20('先攻检定', d.initiative, 'init'))}
                  title="点击投掷先攻（1d20 + 先攻加值）"
                >
                  <span className="mini-stat-k">
                    <D20Icon size={12} />
                    <span>先攻</span>
                  </span>
                  <b className="mono">{fmtMod(d.initiative)}</b>
                </button>
                <div className="mini-stat" title={extraSpeedText || '步行速度'}>
                  <span className="mini-stat-k">速度</span>
                  <b className="mono">{d.speed}<small>尺</small></b>
                </div>
                <div className="mini-stat">
                  <span className="mini-stat-k">熟练</span>
                  <b className="mono gold-text">{fmtMod(d.pb)}</b>
                </div>
                <button
                  type="button"
                  className={`mini-stat rollable ${inspActive ? 'insp-on' : ''}`}
                  onClick={onToggleInspiration}
                  title="英雄激励（2024 规则：重投任一 d20）"
                >
                  <span className="mini-stat-k">激励</span>
                  <span className="insp-icon">
                    <IconStar size={16} filled={inspActive} />
                  </span>
                </button>
              </div>
            </div>

            <div className="ability-medallions">
              {ABILITY_KEYS.map(k => {
                const prof = d.saves.includes(k)
                return (
                  <div key={k} className="medallion">
                    <button
                      type="button"
                      className="medallion-roll"
                      onClick={() => pushRoll(rollD20(`${ABILITY_CN[k]}检定`, d.abilities.mods[k], 'check'))}
                      title={`点击投掷 ${ABILITY_CN[k]} 检定（1d20 ${fmtMod(d.abilities.mods[k])}）`}
                    >
                      <span className="medallion-name">{ABILITY_CN[k]}</span>
                      <span className="medallion-mod mono">{fmtMod(d.abilities.mods[k])}</span>
                      <span className="medallion-score mono">{d.abilities.total[k]}</span>
                    </button>
                    <button
                      type="button"
                      className={`medallion-save ${prof ? 'prof' : ''}`}
                      onClick={() => pushRoll(rollD20(`${ABILITY_CN[k]}豁免`, d.saveTotals[k], 'save'))}
                      title={`点击投掷 ${ABILITY_CN[k]} 豁免（1d20 ${fmtMod(d.saveTotals[k])}）`}
                    >
                      <span className="prof-mark" aria-hidden="true">{prof ? '●' : '○'}</span>
                      <span className="mono">{fmtMod(d.saveTotals[k])}</span>
                    </button>
                  </div>
                )
              })}
            </div>
            {d.saveBonusNote && (
              <p className="meta ok-text save-bonus-note">
                <IconStar size={13} filled />
                <span>{d.saveBonusNote}（已计入全部豁免）</span>
              </p>
            )}

            {/* 羊皮实体卡内部三页签：一屏容纳、清晰翻页 */}
            <div className="folio-subtabs" role="tablist" aria-label="角色卡分页">
              <button
                type="button"
                role="tab"
                aria-selected={folioTab === 'combat'}
                className={folioTab === 'combat' ? 'active' : ''}
                onClick={() => setFolioTab('combat')}
              >
                <IconSword size={13} />
                <span>战斗与技能</span>
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={folioTab === 'magic'}
                className={folioTab === 'magic' ? 'active' : ''}
                onClick={() => setFolioTab('magic')}
              >
                <IconSparkle size={13} />
                <span>法术与资源</span>
                {d.spells.length > 0 && <span className="folio-tab-count mono">{d.spells.length}</span>}
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={folioTab === 'traits'}
                className={folioTab === 'traits' ? 'active' : ''}
                onClick={() => setFolioTab('traits')}
              >
                <IconScroll size={13} />
                <span>特性与行囊</span>
              </button>
            </div>

            {folioTab === 'combat' && (
              <div className="folio-panel">
                <div className="passives-row">
                  <span className="passive-chip">被动察觉<b className="mono">{d.passivePerception}</b></span>
                  <span className="passive-chip">被动调查<b className="mono">{d.passiveInvestigation}</b></span>
                  <span className="passive-chip">被动洞悉<b className="mono">{d.passiveInsight}</b></span>
                  {d.darkvision > 0 && <span className="passive-chip">黑暗视觉<b className="mono">{d.darkvision}尺</b></span>}
                  {extraSpeedText && <span className="passive-chip">特殊移动<b>{extraSpeedText}尺</b></span>}
                  {d.resistances.length > 0 && <span className="passive-chip">抗性<b>{d.resistances.join('、')}</b></span>}
                </div>

                {d.weapons.length > 0 && (
                  <div className="sheet-block">
                    <h3 className="sheet-heading">
                      <span className="sheet-heading-title">
                        <IconSword size={14} />
                        <span>武器与攻击动作</span>
                      </span>
                      <span className="sheet-heading-hint">点击命中或伤害掷骰</span>
                    </h3>
                    <div className="weapon-action-list">
                      {d.weapons.map(w => (
                        <div key={w.def.id} className="weapon-action-card">
                          <div className="weapon-action-meta">
                            <div className="weapon-action-title">
                              <b>{w.def.nameCn}</b>
                              <span className="weapon-dmg-type">{w.def.damageType}</span>
                              {w.mastery && <span className="mastery-tag">精通 {w.mastery}</span>}
                            </div>
                            <span className={`weapon-action-sub ${w.heavyUnmet || !w.proficient ? 'warn' : ''}`}>
                              {[
                                w.def.ranged ? `远程 ${w.def.range}` : w.def.reach ? '近战 触及 10 尺' : '近战 5 尺',
                                ...w.notes,
                              ].join('，')}
                            </span>
                          </div>
                          <div className="weapon-action-strikes">
                            <button
                              type="button"
                              className="roll-pill"
                              onClick={() => pushRoll(rollD20(`${w.def.nameCn} 攻击命中`, w.attackBonus, 'attack'))}
                              title={`投掷 ${w.def.nameCn} 攻击检定`}
                            >
                              命中 <span className="mono">{fmtMod(w.attackBonus)}</span>
                            </button>
                            <button
                              type="button"
                              className="roll-pill dmg"
                              onClick={() => pushRoll(rollDamage(`${w.def.nameCn} 伤害`, w.dice, w.damageBonus, w.def.damageType))}
                              title={`投掷 ${w.def.nameCn} 伤害骰`}
                            >
                              <span className="mono">{w.dice}{w.damageBonus ? fmtMod(w.damageBonus) : ''}</span>
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <div className="sheet-block">
                  <h3 className="sheet-heading">
                    <span className="sheet-heading-title">
                      <IconBook size={14} />
                      <span>技能熟练与受训</span>
                    </span>
                    <span className="sheet-heading-hint">点击技能掷检定</span>
                  </h3>
                  <div className="skill-roll-row">
                    {SKILL_KEYS.filter(s => d.profSkills.has(s)).map(s => {
                      const isExp = d.expertise.includes(s)
                      return (
                        <button
                          key={s}
                          type="button"
                          className={`skill-roll-chip ${isExp ? 'exp' : ''}`}
                          onClick={() => pushRoll(rollD20(`${SKILL_CN[s]}检定`, d.skillBonus[s], 'check'))}
                          title={`点击投掷 ${SKILL_CN[s]}（1d20 ${fmtMod(d.skillBonus[s])}）`}
                        >
                          <span>{isExp ? '◆' : '●'} {SKILL_CN[s]}</span>
                          <b className="mono">{fmtMod(d.skillBonus[s])}</b>
                        </button>
                      )
                    })}
                    {d.profSkills.size === 0 && <span className="meta">暂未选择熟练技能</span>}
                  </div>
                  <p className="sheet-prose-line">
                    <b className="gold-label">护甲：</b>
                    {[d.profs.light && '轻甲', d.profs.medium && '中甲', d.profs.heavy && '重甲', d.profs.shield && '盾牌'].filter(Boolean).join('、') || '无'}
                    <span className="prose-sep" aria-hidden="true" />
                    <b className="gold-label">武器：</b>{d.profs.weapons || '无'}
                  </p>
                  {d.tools && (
                    <p className="sheet-prose-line">
                      <b className="gold-label">工具：</b>{d.tools}
                    </p>
                  )}
                  <p className="sheet-prose-line">
                    <b className="gold-label">语言：</b>{d.languages.join('、')}
                  </p>
                </div>
              </div>
            )}

            {folioTab === 'magic' && (
              <div className="folio-panel">
                <div className="sheet-block first-block">
                  <h3 className="sheet-heading">
                    <span className="sheet-heading-title">
                      <IconSparkle size={14} />
                      <span>休整与职业资源</span>
                    </span>
                    <span className="inline-actions">
                      <button type="button" className="btn small" onClick={() => rest('short')}>
                        <IconFlame size={13} />
                        <span>短休</span>
                      </button>
                      <button type="button" className="btn small primary" onClick={() => rest('long')}>
                        <IconMoon size={13} />
                        <span>长休</span>
                      </button>
                    </span>
                  </h3>
                  {d.resources.limits.length > 0 || d.resources.values.length > 0 ? (
                    <div className="resource-list">
                      {d.resources.limits.map(l => {
                        const key = `res:${l.name}`
                        const spent = spentPips[key] ?? 0
                        const showPips = l.uses <= 12
                        return (
                          <div key={l.name} className="resource-row" title={l.description ?? undefined}>
                            <div className="resource-name-wrap">
                              <b>{l.name}</b>
                              <span className="meta-inline">{(l.resets ?? ['长休']).join('/')}</span>
                            </div>
                            {showPips ? (
                              <div className="pip-group">
                                {Array.from({ length: l.uses }, (_, idx) => (
                                  <button
                                    key={idx}
                                    type="button"
                                    className={`pip ${idx < spent ? 'spent' : ''}`}
                                    onClick={() => togglePip(key, idx)}
                                    aria-label={`${l.name} 第 ${idx + 1} 次`}
                                  />
                                ))}
                              </div>
                            ) : (
                              <span className="mono gold-text"><b>{l.uses}</b> 点</span>
                            )}
                          </div>
                        )
                      })}
                      {d.resources.values.length > 0 && (
                        <div className="passives-row">
                          {d.resources.values.map((v, i) => (
                            <span key={i} className="passive-chip">
                              {v.name}{d.multiclassed ? `（${v.className}）` : ''}<b className="mono">{v.value}</b>
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  ) : (
                    <p className="meta">当前职业暂无独立计数资源。</p>
                  )}
                </div>

                {(Object.keys(d.slots.slots).length > 0 || d.slots.pact || d.spells.length > 0) ? (
                  <div className="sheet-block">
                    <h3 className="sheet-heading">
                      <span className="sheet-heading-title">
                        <IconSparkle size={14} />
                        <span>施法与魔法晶石</span>
                      </span>
                      {d.casterSummaries.length > 0 && (
                        <span className="inline-actions wrap">
                          {d.casterSummaries.map(s => (
                            <button
                              key={s.label}
                              type="button"
                              className="roll-pill arcane"
                              onClick={() => pushRoll(rollD20(`${s.label} 法术攻击`, s.attack, 'attack'))}
                              title={`点击投掷 ${s.label} 法术攻击（DC ${s.dc}）`}
                            >
                              {d.casterSummaries.length > 1 ? `${s.label} ` : ''}
                              <span className="mono">DC {s.dc} / {fmtMod(s.attack)}</span>
                            </button>
                          ))}
                        </span>
                      )}
                    </h3>
                    {(Object.keys(d.slots.slots).length > 0 || d.slots.pact) && (
                      <div className="slot-grid">
                        {Object.entries(d.slots.slots).map(([lv, count]) => {
                          const key = `slot:${lv}`
                          const spent = spentPips[key] ?? 0
                          return (
                            <div key={lv} className="slot-pill">
                              <b className="slot-ring-label">{lv} 环</b>
                              <div className="pip-group">
                                {Array.from({ length: count as number }, (_, idx) => (
                                  <ManaCrystal
                                    key={idx}
                                    spent={idx < spent}
                                    onClick={() => togglePip(key, idx)}
                                    label={`${lv}环法术位 ${idx + 1}`}
                                  />
                                ))}
                              </div>
                            </div>
                          )
                        })}
                        {d.slots.pact && (
                          <div className="slot-pill pact-pill" title="短休与长休后全部恢复">
                            <b className="slot-pact-label">魔契 {d.slots.pact.level} 环</b>
                            <div className="pip-group">
                              {Array.from({ length: d.slots.pact.count }, (_, idx) => (
                                <ManaCrystal
                                  key={idx}
                                  pact
                                  spent={idx < (spentPips['slot:pact'] ?? 0)}
                                  onClick={() => togglePip('slot:pact', idx)}
                                  label={`魔契法术位 ${idx + 1}`}
                                />
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                    {spellsByRing.map(([ring, list]) => (
                      <p key={ring} className="sheet-prose-line">
                        <b className="gold-label">{RING_LABEL[ring] ?? `${ring}环`}：</b>
                        {list.map(sp => `${sp.name}${sp.source ? `（${sp.source.split('·')[0]}）` : ''}`).join('、')}
                      </p>
                    ))}
                  </div>
                ) : !hasMagicOrRes && (
                  <p className="meta">当前角色尚未解锁法术位或施法能力。</p>
                )}
              </div>
            )}

            {folioTab === 'traits' && (
              <div className="folio-panel">
                {(statblock.special_abilities ?? []).length > 0 ? (
                  <div className="sheet-block first-block">
                    <h3 className="sheet-heading">
                      <span className="sheet-heading-title">
                        <IconScroll size={14} />
                        <span>特质、专长与职业特性</span>
                      </span>
                    </h3>
                    {(statblock.special_abilities ?? []).map((a, i) => (
                      <details key={i} className="action-entry" open={a.desc.length < 90}>
                        <summary>{a.name}</summary>
                        <p>{a.desc}</p>
                      </details>
                    ))}
                  </div>
                ) : (
                  <div className="sheet-block first-block">
                    <p className="meta">选择职业、种族与专长后，完整特性描述将汇总于此。</p>
                  </div>
                )}

                {(statblock.items ?? []).length > 0 && (
                  <div className="sheet-block">
                    <h3 className="sheet-heading">
                      <span className="sheet-heading-title">
                        <IconPack size={14} />
                        <span>行囊与装备</span>
                      </span>
                    </h3>
                    <ul className="item-list">
                      {(statblock.items ?? []).map((it, i) => <li key={i}>{it}</li>)}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {statblock.source && <p className="sheet-source">{statblock.source}</p>}
          </div>
        )}
        </aside>
      )}

      {rolls.length > 0 && (
        <div
          className={`dice-tray ${trayExpanded ? 'expanded' : 'collapsed'}`}
          aria-live="polite"
          onMouseEnter={() => setTrayPaused(true)}
          onMouseLeave={() => setTrayPaused(false)}
          onFocus={() => setTrayPaused(true)}
          onBlur={() => setTrayPaused(false)}
        >
          {trayExpanded ? (
            <>
              <div className="dice-tray-bar">
                <button type="button" className="btn small" onClick={() => setTrayExpanded(false)}>
                  <IconChevron size={12} dir="down" />
                  <span>收起</span>
                </button>
                <button
                  type="button"
                  className="btn small"
                  onClick={() => { setRolls([]); setTrayExpanded(false) }}
                >
                  清空记录
                </button>
              </div>
              {rolls.slice(0, 4).map((r, idx) => (
                <div
                  key={r.id}
                  className={`dice-card ${r.nat === 20 ? 'nat20' : r.nat === 1 ? 'nat1' : ''}`}
                >
                  <div className="dice-card-info">
                    <span className="dice-card-label">{r.label}</span>
                    <span className="dice-card-detail mono">
                      {r.formula} = [{r.rolls.join(', ')}]
                      {r.mod !== 0 ? (r.mod > 0 ? ` + ${r.mod}` : ` - ${Math.abs(r.mod)}`) : ''}
                      {r.damageType ? ` ${r.damageType}` : ''}
                    </span>
                    {r.nat === 20 && (
                      <span className="dice-nat-badge">
                        <IconStar size={11} filled />
                        <span>自然 20 大成功</span>
                      </span>
                    )}
                    {r.nat === 1 && (
                      <span className="dice-nat-badge">自然 1 大失败</span>
                    )}
                  </div>
                  <div className="dice-total-orb mono">{r.total}</div>
                  {idx === 0 && (
                    <span
                      key={r.id}
                      className={`dice-countdown ${trayPaused ? 'paused' : ''}`}
                      aria-hidden="true"
                    />
                  )}
                </div>
              ))}
            </>
          ) : (
            <button
              type="button"
              className={`dice-dock-pill ${rolls[0].nat === 20 ? 'nat20' : rolls[0].nat === 1 ? 'nat1' : ''}`}
              onClick={() => setTrayExpanded(true)}
              title="点击展开最近掷骰记录"
            >
              <D20Icon size={16} />
              <span className="dice-dock-label">{rolls[0].label}</span>
              <b className="mono dice-dock-total">{rolls[0].total}</b>
              <span className="dice-dock-count">（{rolls.length}）</span>
            </button>
          )}
        </div>
      )}
    </>
  )
}
