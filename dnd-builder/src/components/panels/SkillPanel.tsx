import { useMemo } from 'react'
import { ABILITY_CN, SKILL_ABILITY, SKILL_CN, SKILL_KEYS } from '../../data/mappings'
import { deriveCharacter } from '../../rules/character'
import { validPicks } from '../../rules/skills'
import { fmtMod } from '../../rules/rules'
import type { SkillKey } from '../../types'
import { Section, type PanelProps } from '../ui'

export function SkillPanel({
  choices,
  update,
  loaded,
  activeFlash,
}: Pick<PanelProps, 'choices' | 'update' | 'loaded' | 'activeFlash'>) {
  const d = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])

  function togglePick(key: string, s: SkillKey) {
    update(prev => {
      const cur = prev.skillPicks?.[key] ?? []
      return { skillPicks: { ...prev.skillPicks, [key]: cur.includes(s) ? cur.filter(x => x !== s) : [...cur, s] } }
    })
  }

  function toggleExpertise(key: string, s: SkillKey) {
    update(prev => {
      const cur = prev.expertisePicks?.[key] ?? []
      return { expertisePicks: { ...prev.expertisePicks, [key]: cur.includes(s) ? cur.filter(x => x !== s) : [...cur, s] } }
    })
  }

  const missingSkill = d.skillChoices.some(ch => validPicks(ch, choices.skillPicks).length < ch.count)
  const missingExp = d.expertiseSources.some(src => (d.expertiseBySource[src.key] ?? []).length < src.count)
  const status = d.duplicateSkills.length > 0
    ? { kind: 'warn' as const, label: `重复 ${d.duplicateSkills.length} 项` }
    : missingSkill || missingExp
      ? { kind: 'todo' as const, label: '有待选项' }
      : { kind: 'ok' as const, label: `熟练 ${d.profSkills.size}${d.expertise.length ? `，专精 ${d.expertise.length}` : ''}` }

  return (
    <Section
      id="skills"
      title="技能熟练、专精与被动检定"
      hint="◆ 专精（2×PB），● 熟练（+PB），½ 万事通"
      status={status}
      flash={activeFlash === 'skills'}
    >
      {d.duplicateSkills.length > 0 && (
        <div className="amber-banner">
          技能熟练重复：{d.duplicateSkills.map(s => SKILL_CN[s]).join('、')}（背景与职业同时赋予）。
          按 2024 规则，请回到职业章节改选其他不重复的技能熟练。
        </div>
      )}

      {d.skillChoices.map(ch => {
        const picked = validPicks(ch, choices.skillPicks)
        return (
          <div key={ch.key}>
            <div className="field-label">
              <span>
                {ch.source}：自选 {ch.count} 项技能熟练（已选 {picked.length}/{ch.count}）
                {ch.upgrade && '；若选已熟练技能则升级为专精'}
              </span>
            </div>
            <div className="chip-row">
              {(ch.options ?? SKILL_KEYS).map(s => {
                const on = picked.includes(s)
                const dup = !on && d.profSkills.has(s) && !ch.upgrade
                return (
                  <button
                    key={s}
                    type="button"
                    className={`chip small ${on ? 'active' : ''}`}
                    disabled={dup || (!on && picked.length >= ch.count)}
                    onClick={() => togglePick(ch.key, s)}
                    title={dup ? '已从其他来源获得熟练' : `关联属性：${ABILITY_CN[SKILL_ABILITY[s]]}`}
                  >
                    {SKILL_CN[s]}
                  </button>
                )
              })}
            </div>
          </div>
        )
      })}

      {d.expertiseSources.map(src => {
        const ok = d.expertiseBySource[src.key] ?? []
        return (
          <div key={src.key}>
            <div className="field-label">
              <span>
                {src.source}：选择 {src.count} 项专精（已选 {ok.length}/{src.count}，须为已熟练技能
                {src.options ? `；限 ${src.options.map(s => SKILL_CN[s]).join('、')}` : ''}）
              </span>
            </div>
            <div className="chip-row">
              {SKILL_KEYS.filter(s => d.profSkills.has(s) && (!src.options || src.options.includes(s))).map(s => {
                const on = ok.includes(s)
                const taken = !on && d.expertise.includes(s)
                return (
                  <button
                    key={s}
                    type="button"
                    className={`chip small ${on ? 'active' : ''}`}
                    disabled={taken || (!on && ok.length >= src.count)}
                    title={taken ? '已从其他来源获得专精' : undefined}
                    onClick={() => toggleExpertise(src.key, s)}
                  >
                    {SKILL_CN[s]}
                  </button>
                )
              })}
            </div>
          </div>
        )
      })}

      <div className="skill-ledger">
        {SKILL_KEYS.map(s => {
          const isExp = d.expertise.includes(s)
          const isProf = d.profSkills.has(s)
          const abKey = SKILL_ABILITY[s]
          return (
            <div key={s} className={`skill-row-card ${isExp ? 'exp' : isProf ? 'prof' : ''}`}>
              <span className="skill-row-left">
                <span className="skill-pip-mark" aria-hidden="true">
                  {isExp ? '◆' : isProf ? '●' : d.jack ? '½' : '○'}
                </span>
                <b>{SKILL_CN[s]}</b>
                <span className="skill-ab-tag">{ABILITY_CN[abKey]}</span>
              </span>
              <span className="skill-orb mono">{fmtMod(d.skillBonus[s])}</span>
            </div>
          )
        })}
      </div>

      <div className="passives-row">
        <span className="passive-chip">先攻<b className="mono">{fmtMod(d.initiative)}</b></span>
        <span className="passive-chip">被动察觉<b className="mono">{d.passivePerception}</b></span>
        <span className="passive-chip">被动调查<b className="mono">{d.passiveInvestigation}</b></span>
        <span className="passive-chip">被动洞悉<b className="mono">{d.passiveInsight}</b></span>
        {d.tools && <span className="passive-chip">工具熟练<b>{d.tools}</b></span>}
      </div>
    </Section>
  )
}
