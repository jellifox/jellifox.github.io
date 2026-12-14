import { useEffect, useMemo } from 'react'
import type { AbilityKey, CharacterChoices } from '../../types'
import { ABILITY_CN, ABILITY_KEYS, cnToAbilities } from '../../data/mappings'
import {
  POINT_BUY_BUDGET, STANDARD_ARRAY, abilityMod, fmtMod, pointBuyCost, proficiencyBonus,
  roll4d6DropLowest, rollDie,
} from '../../rules/rules'
import {
  bonusSources, deriveHp, effectiveScheme, effectiveSubrace, hpRollEntries, pendingBonuses,
  resolvePendingPicks, speciesTraits,
} from '../../rules/build'
import { deriveCharacter } from '../../rules/character'
import { D20Icon, IconBolt, IconHeart, IconStar } from '../icons'
import { NumberField, Section, type PanelProps } from '../ui'

export function AbilityPanel({
  choices,
  update,
  loaded,
  activeFlash,
}: Pick<PanelProps, 'choices' | 'update' | 'loaded' | 'activeFlash'>) {
  const d = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])
  const ab = d.abilities
  const pending = useMemo(() => pendingBonuses(choices, loaded), [choices, loaded])
  const { valid: validPicks, invalid: invalidPicks, duplicates: dupPicks } = useMemo(
    () => resolvePendingPicks(pending, choices.abilityPicks),
    [pending, choices.abilityPicks]
  )
  const sources = useMemo(() => bonusSources(choices, loaded), [choices, loaded])
  const cls = loaded.cls
  const bg = loaded.background

  const selectedRoll =
    choices.rollSetIndex >= 0 ? choices.rolledSets[choices.rollSetIndex] ?? [] : []
  const pool =
    choices.abilityMethod === 'array'
      ? STANDARD_ARRAY
      : choices.abilityMethod === 'roll'
        ? selectedRoll
        : []

  const pointsUsed = ABILITY_KEYS.reduce(
    (sum, k) => sum + pointBuyCost(choices.baseScores[k] ?? 8),
    0
  )

  function setScore(k: AbilityKey, v: number | null) {
    update({ baseScores: { ...choices.baseScores, [k]: v } })
  }

  function assignOrSwap(k: AbilityKey, nextVal: number | null) {
    if (nextVal == null) return setScore(k, null)
    const prevVal = choices.baseScores[k]
    const totalAvail = pool.filter(x => x === nextVal).length
    const usedByOthers = ABILITY_KEYS.filter(other => other !== k && choices.baseScores[other] === nextVal)
    if (usedByOthers.length >= totalAvail && usedByOthers.length > 0) {
      const swapKey = usedByOthers[0]
      update({
        baseScores: {
          ...choices.baseScores,
          [k]: nextVal,
          [swapKey]: prevVal,
        },
      })
      return
    }
    setScore(k, nextVal)
  }

  function switchMethod(m: CharacterChoices['abilityMethod']) {
    if (m === 'custom') return update({ abilityMethod: m })
    update({
      abilityMethod: m,
      baseScores:
        m === 'pointbuy'
          ? { STR: 8, DEX: 8, CON: 8, INT: 8, WIS: 8, CHA: 8 }
          : { STR: null, DEX: null, CON: null, INT: null, WIS: null, CHA: null },
    })
  }

  function rollSets() {
    const sets = Array.from({ length: 5 }, () =>
      Array.from({ length: 6 }, roll4d6DropLowest).sort((a, b) => b - a)
    )
    update({
      rolledSets: sets,
      rollSetIndex: -1,
      baseScores: { STR: null, DEX: null, CON: null, INT: null, WIS: null, CHA: null },
    })
  }

  function autoAssign() {
    if (choices.abilityMethod === 'roll' && selectedRoll.length !== 6) return
    const primary = cls ? cnToAbilities(cls.primaryAbility) : []
    const priority: AbilityKey[] = []
    for (const k of primary) if (!priority.includes(k)) priority.push(k)
    for (const k of ['CON', 'DEX', 'WIS', 'CHA', 'INT', 'STR'] as AbilityKey[]) {
      if (!priority.includes(k)) priority.push(k)
    }
    const source =
      choices.abilityMethod === 'roll' && selectedRoll.length === 6
        ? [...selectedRoll]
        : [...STANDARD_ARRAY]
    source.sort((a, b) => b - a)
    const scores = { ...choices.baseScores }
    priority.forEach((k, i) => {
      scores[k] = source[i]
    })
    const patch: Partial<CharacterChoices> = { baseScores: scores }
    if (bg && bg.abilities.length > 0) {
      const p2 = priority.find(k => bg.abilities.includes(k)) ?? bg.abilities[0]
      const p1 =
        priority.find(k => k !== p2 && bg.abilities.includes(k)) ??
        bg.abilities.find(k => k !== p2) ??
        null
      patch.bgBonusMode = '2+1'
      patch.bgPlus2 = p2
      patch.bgPlus1 = p1
    }
    update(patch)
  }

  const allAssigned = !Object.values(choices.baseScores).some(v => v == null)
  const pbUnspent = choices.abilityMethod === 'pointbuy' && pointsUsed < POINT_BUY_BUDGET
  const pbOver = choices.abilityMethod === 'pointbuy' && pointsUsed > POINT_BUY_BUDGET
  const unassignedBonus = pending.filter(p => !validPicks[p.key]).length

  const status = pbOver || invalidPicks.length > 0 || dupPicks.length > 0
    ? { kind: 'warn' as const, label: '属性配置异常' }
    : !allAssigned || pbUnspent || unassignedBonus > 0
      ? { kind: 'todo' as const, label: !allAssigned ? '待分配基础值' : pbUnspent ? `余 ${POINT_BUY_BUDGET - pointsUsed} 点` : `加值待配 ${unassignedBonus}` }
      : { kind: 'ok' as const, label: `HP ${d.hp.max} / PB ${fmtMod(d.pb)}` }

  return (
    <Section
      id="abilities"
      title="六维属性锻造与生命值"
      hint="每张属性卡实时汇总基础值、起源加成、成长与豁免"
      status={status}
      flash={activeFlash === 'abilities'}
    >
      <div className="bonus-row first-row">
        {(
          [
            ['array', '标准数组'],
            ['pointbuy', '27 购点'],
            ['roll', '投骰 4d6 取 3'],
            ['custom', '自定义'],
          ] as const
        ).map(([m, label]) => (
          <button
            key={m}
            type="button"
            className={`chip small ${choices.abilityMethod === m ? 'active' : ''}`}
            onClick={() => switchMethod(m)}
          >
            {label}
          </button>
        ))}
        <button
          type="button"
          className="btn small primary"
          onClick={autoAssign}
          disabled={
            choices.abilityMethod === 'custom' ||
            (choices.abilityMethod === 'roll' && selectedRoll.length !== 6)
          }
          title="主属性最高、体质次之，背景加值同步指向主属性"
        >
          <IconBolt size={13} />
          <span>按职业自动分配</span>
        </button>
      </div>

      {choices.abilityMethod === 'roll' && (
        <div className="roll-area">
          <div className="bonus-row first-row">
            <button type="button" className="btn small wax" onClick={rollSets}>
              <D20Icon size={14} />
              <span>投出 5 组候选</span>
            </button>
            <span className="meta">
              {choices.rolledSets.length === 0
                ? '点击生成 5 组 4d6 取高 3 数组，选定一组后可一键分配'
                : choices.rollSetIndex >= 0
                  ? `已选用第 ${choices.rollSetIndex + 1} 组`
                  : '请在下方选择要使用的一组'}
            </span>
          </div>
          {choices.rolledSets.map((set, i) => {
            const total = set.reduce((a, b) => a + b, 0)
            return (
              <label key={i} className={`roll-set ${choices.rollSetIndex === i ? 'active' : ''}`}>
                <input
                  type="radio"
                  name="roll-set"
                  checked={choices.rollSetIndex === i}
                  onChange={() =>
                    update({
                      rollSetIndex: i,
                      baseScores: { STR: null, DEX: null, CON: null, INT: null, WIS: null, CHA: null },
                    })
                  }
                />
                <span className="roll-values mono">
                  {set.map((v, j) => <b key={j}>{v}</b>)}
                </span>
                <span className="meta mono">合计 {total}</span>
              </label>
            )
          })}
        </div>
      )}

      {choices.abilityMethod === 'pointbuy' && (
        <div className={pbOver ? 'warn-banner' : 'info-banner'}>
          <span>
            购点预算：已用 <b className="mono">{pointsUsed} / {POINT_BUY_BUDGET}</b> 点
            {pbUnspent && `（剩余 ${POINT_BUY_BUDGET - pointsUsed} 点）`}
            {pbOver && '（超出 27 点上限）'}
          </span>
          <span className="meta">8 至 13 每点 1 分，14 需 7 分，15 需 9 分</span>
        </div>
      )}

      {(sources.some(x => x.spec.schemes.length > 1) || pending.length > 0) && (
        <div className="sub-well">
          <div className="field-label first-row">专长与种族待分配属性加值</div>
          {sources.filter(x => x.spec.schemes.length > 1).map(src => (
            <div className="feat-slot" key={src.key}>
              <span className="feat-slot-label">{src.source}方案</span>
              <select
                value={effectiveScheme(src, choices.bonusSchemes[src.key])}
                onChange={e =>
                  update(prev => ({
                    bonusSchemes: { ...prev.bonusSchemes, [src.key]: parseInt(e.target.value, 10) },
                  }))
                }
              >
                {src.spec.schemes.map((sc, i) => (
                  <option key={i} value={i}>
                    {sc.map(x => `+${x.amount}`).join(' 与 ')}（{sc.length} 项）
                  </option>
                ))}
              </select>
            </div>
          ))}
          {pending.map(pb => {
            const cur = choices.abilityPicks[pb.key] ?? ''
            const siblingTaken = new Set(
              pb.distinct
                ? pending
                    .filter(other => other.sourceKey === pb.sourceKey && other.key !== pb.key)
                    .map(other => choices.abilityPicks[other.key])
                    .filter((x): x is AbilityKey => !!x)
                : []
            )
            const allowed = pb.options.length ? pb.options : ABILITY_KEYS
            const isBad = !!cur && (!allowed.includes(cur) || siblingTaken.has(cur))
            return (
              <div className="feat-slot" key={pb.key}>
                <span className="feat-slot-label">{pb.source}（+{pb.amount}）</span>
                <select
                  value={allowed.includes(cur as AbilityKey) ? cur : ''}
                  onChange={e =>
                    update(prev => ({
                      abilityPicks: {
                        ...prev.abilityPicks,
                        [pb.key]: (e.target.value || null) as AbilityKey | null,
                      },
                    }))
                  }
                >
                  <option value="">请选择属性</option>
                  {allowed.map(k => (
                    <option key={k} value={k} disabled={siblingTaken.has(k) && cur !== k}>
                      {ABILITY_CN[k]}{siblingTaken.has(k) && cur !== k ? '（同方案已选）' : ''}
                    </option>
                  ))}
                </select>
                {isBad && <span className="meta warn">请重新选择有效且不重复的属性</span>}
              </div>
            )
          })}
        </div>
      )}

      <div className="ability-cards-grid">
        {ABILITY_KEYS.map(k => {
          const saveProf = d.saves.includes(k)
          const total = ab.total[k]
          const mod = abilityMod(total)
          return (
            <div key={k} className="ab-forge-card">
              <div className="ab-card-top">
                <span className="ab-card-name">
                  <b>{ABILITY_CN[k]}</b>
                  <span className="ab-code">{k}</span>
                </span>
                <span className={`ab-save-pill ${saveProf ? 'prof' : ''}`} title={saveProf ? '豁免熟练' : '非熟练豁免'}>
                  <span>{saveProf ? '●' : '○'} 豁</span>
                  <span className="mono">{fmtMod(d.saveTotals[k])}</span>
                </span>
              </div>

              <div className="ab-card-hero">
                <span className="ab-mod-big mono">{fmtMod(mod)}</span>
                <span className="ab-total-badge">
                  <span>总值</span>
                  <b className="mono">{total}</b>
                </span>
              </div>

              <div className="ab-card-control">
                {choices.abilityMethod === 'custom' ? (
                  <NumberField
                    className="score-input"
                    value={choices.baseScores[k]}
                    min={1}
                    max={30}
                    placeholder="10"
                    emptyMeans="null"
                    onCommit={v => setScore(k, v)}
                  />
                ) : choices.abilityMethod === 'pointbuy' ? (
                  <span className="stepper full-stepper">
                    <button
                      type="button"
                      disabled={(choices.baseScores[k] ?? 8) <= 8}
                      onClick={() => setScore(k, Math.max(8, (choices.baseScores[k] ?? 8) - 1))}
                    >-</button>
                    <b className="mono">{choices.baseScores[k] ?? 8}</b>
                    <button
                      type="button"
                      disabled={
                        (choices.baseScores[k] ?? 8) >= 15 ||
                        pointsUsed +
                          (pointBuyCost((choices.baseScores[k] ?? 8) + 1) -
                            pointBuyCost(choices.baseScores[k] ?? 8)) >
                          POINT_BUY_BUDGET
                      }
                      onClick={() => setScore(k, Math.min(15, (choices.baseScores[k] ?? 8) + 1))}
                    >+</button>
                  </span>
                ) : (
                  <select
                    aria-label={`${ABILITY_CN[k]}基础值`}
                    value={choices.baseScores[k] ?? ''}
                    onChange={e =>
                      assignOrSwap(k, e.target.value ? parseInt(e.target.value, 10) : null)
                    }
                  >
                    <option value="">待选基础值</option>
                    {[...new Set(pool)].sort((a, b) => b - a).map(v => {
                      const holder = ABILITY_KEYS.find(other => other !== k && choices.baseScores[other] === v)
                      const avail = pool.filter(x => x === v).length
                      const used = ABILITY_KEYS.filter(other => other !== k && choices.baseScores[other] === v).length
                      const willSwap = used >= avail && !!holder
                      return (
                        <option key={v} value={v}>
                          基础 {v}{willSwap ? `（换${ABILITY_CN[holder!]}）` : ''}
                        </option>
                      )
                    })}
                  </select>
                )}
              </div>

              <div className="ab-card-foot">
                {ab.bonus[k] > 0 && <span className="ab-delta">起源 +{ab.bonus[k]}</span>}
                {ab.growth[k] > 0 && <span className="ab-delta">成长 +{ab.growth[k]}</span>}
                {ab.bonus[k] === 0 && ab.growth[k] === 0 && (
                  <span className="ab-delta muted">无额外加值</span>
                )}
              </div>
            </div>
          )
        })}
      </div>

      <div className="meta status-inline">
        <span>熟练加值</span>
        <b className="mono gold-text">{fmtMod(proficiencyBonus(choices.level))}</b>
        <span>（总等级 {choices.level}）</span>
        {d.saveBonusNote && (
          <span className="ok-text status-inline">
            <IconStar size={12} filled />
            <span>{d.saveBonusNote}</span>
          </span>
        )}
      </div>

      <HpBlock choices={choices} update={update} loaded={loaded} conMod={ab.mods.CON} />
    </Section>
  )
}

function HpBlock({
  choices, update, loaded, conMod,
}: Pick<PanelProps, 'choices' | 'update' | 'loaded'> & { conMod: number }) {
  const cls = loaded.cls
  const spTraits = speciesTraits(loaded.species, effectiveSubrace(loaded.species, choices.subraceChoice))
  const hp = deriveHp(choices, loaded, spTraits, conMod)
  const entries = useMemo(() => hpRollEntries(choices, loaded), [choices, loaded])
  const multiDie = new Set(hp.dice).size > 1

  const missingKey = entries
    .filter(e => choices.hpRollsByClass?.[e.classUrl]?.[e.indexInClass] == null)
    .map(e => `${e.classUrl}:${e.indexInClass}`)
    .join(',')

  useEffect(() => {
    if (choices.hpMethod !== 'roll' || !missingKey) return
    update(prev => {
      const next: Record<string, number[]> = { ...(prev.hpRollsByClass ?? {}) }
      for (const e of entries) {
        const arr = [...(next[e.classUrl] ?? [])]
        if (arr[e.indexInClass] == null) {
          arr[e.indexInClass] = rollDie(e.hitDie)
          next[e.classUrl] = arr
        }
      }
      return { hpRollsByClass: next }
    })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [choices.hpMethod, missingKey])

  function rollAll() {
    const next: Record<string, number[]> = {}
    for (const e of entries) {
      const arr = next[e.classUrl] ?? []
      arr[e.indexInClass] = rollDie(e.hitDie)
      next[e.classUrl] = arr
    }
    update({ hpMethod: 'roll', hpRollsByClass: next })
  }

  function rerollOne(classUrl: string, idx: number, hitDie: number) {
    update(prev => {
      const arr = [...(prev.hpRollsByClass?.[classUrl] ?? [])]
      arr[idx] = rollDie(hitDie)
      return { hpRollsByClass: { ...(prev.hpRollsByClass ?? {}), [classUrl]: arr } }
    })
  }

  if (!cls) {
    return (
      <div className="hp-hearth meta status-inline">
        <IconHeart size={14} />
        <span>生命值：选择职业后按生命骰与体质调整值自动计算。</span>
      </div>
    )
  }

  return (
    <div className="hp-hearth">
      <div className="bonus-row first-row">
        <span className="hp-total">
          <IconHeart size={15} />
          <span>生命值上限</span>
          <b className="mono">{hp.max}</b>
        </span>
        {(
          [
            ['average', '固定平均值'],
            ['roll', '逐级投骰'],
            ['manual', '手动指定'],
          ] as const
        ).map(([m, label]) => (
          <button
            key={m}
            type="button"
            className={`chip small ${choices.hpMethod === m ? 'active' : ''}`}
            onClick={() => {
              if (m === 'roll' && !Object.keys(choices.hpRollsByClass ?? {}).length) rollAll()
              else if (m === 'manual') update({ hpMethod: 'manual', hpManual: choices.hpManual ?? hp.max })
              else update({ hpMethod: m })
            }}
          >
            {label}
          </button>
        ))}
      </div>

      <div className="meta">
        1 级取起始职业满骰 D{hp.hitDie} = {hp.hitDie}，之后每级按所属职业骰
        {choices.hpMethod === 'roll' ? '投骰' : '取平均值'} + 体质 {fmtMod(conMod)}（每级保底 +1 HP）
        {hp.bonusPerLevel > 0 && `，每级额外 +${hp.bonusPerLevel}`}
        {hp.featureNotes.length > 0 && `，子职加成：${hp.featureNotes.join('、')}`}
      </div>

      {choices.hpMethod === 'roll' && (
        <>
          <div className="bonus-row">
            <button type="button" className="btn small wax" onClick={rollAll}>
              <D20Icon size={14} />
              <span>全部重投</span>
            </button>
            <span className="meta">点击任一等级骰芯片可单独重投</span>
          </div>
          {entries.length > 0 && (
            <div className="chip-row">
              {entries.map(e => (
                <button
                  key={`${e.classUrl}:${e.indexInClass}`}
                  type="button"
                  className="chip small mono"
                  title={`${e.className} 第 ${e.classLevel} 级（d${e.hitDie}），点击重投`}
                  onClick={() => rerollOne(e.classUrl, e.indexInClass, e.hitDie)}
                >
                  {multiDie ? `${e.className}${e.classLevel}级 d${e.hitDie}` : `${e.totalLevel}级`} = {e.roll}
                </button>
              ))}
            </div>
          )}
        </>
      )}

      {choices.hpMethod === 'manual' && (
        <label className="field-tight">
          手动生命值上限
          <NumberField
            className="score-input"
            value={choices.hpManual}
            min={1}
            max={999}
            emptyMeans="null"
            onCommit={v => update({ hpManual: v })}
          />
        </label>
      )}
    </div>
  )
}
