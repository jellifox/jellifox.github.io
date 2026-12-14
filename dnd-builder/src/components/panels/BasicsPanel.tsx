import { useMemo } from 'react'
import { ALIGNMENTS } from '../../data/mappings'
import { deriveCharacter } from '../../rules/character'
import { classSummary } from '../../rules/multiclass'
import { ClassCrest, IconStar } from '../icons'
import { Section, type PanelProps } from '../ui'

export function BasicsPanel({
  choices,
  update,
  loaded,
  activeFlash,
}: Pick<PanelProps, 'choices' | 'update' | 'loaded' | 'activeFlash'>) {
  const d = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])
  const inspOn = choices.heroicInspiration || d.hasHumanResourceful

  const summaryParts = [
    loaded.species?.nameCn || '未定种族',
    d.instances.length ? classSummary(d.instances) : '未定职业',
    loaded.background?.nameCn || '未定背景',
  ]

  return (
    <Section
      id="basics"
      title="英雄铭牌与背景故事"
      hint={d.instances.length ? `${classSummary(d.instances)}（总等级 ${d.level}）` : `总等级 ${d.level}`}
      status={choices.name.trim() ? { kind: 'ok', label: '已立传' } : { kind: 'todo', label: '待命名' }}
      flash={activeFlash === 'basics'}
    >
      <div className="hero-nameplate">
        <ClassCrest classNameCn={loaded.cls?.nameCn} size={30} />
        <div className="hero-name-col">
          <input
            className="hero-name-input"
            value={choices.name}
            placeholder="铭刻你的英雄之名…"
            aria-label="角色名"
            onChange={e => update({ name: e.target.value })}
          />
          <div className="hero-meta-row">
            {summaryParts.map((part, idx) => (
              <span key={idx} className="hero-meta-seg">{part}</span>
            ))}
          </div>
        </div>
        <button
          type="button"
          className={`insp-toggle-btn ${inspOn ? 'active' : ''}`}
          onClick={() => update({ heroicInspiration: !choices.heroicInspiration })}
          title={d.hasHumanResourceful ? '人类「足智多谋」长休后自动获得英雄激励' : '点击切换英雄激励状态'}
        >
          <IconStar size={14} filled={inspOn} />
          <span>英雄激励</span>
        </button>
      </div>

      <div className="grid2">
        <label className="field-tight">
          阵营倾向
          <select value={choices.alignment} onChange={e => update({ alignment: e.target.value })}>
            {ALIGNMENTS.map(a => (
              <option key={a}>{a}</option>
            ))}
          </select>
        </label>
        <label className="field-tight">
          外貌、性格与羁绊
          <input
            value={choices.about}
            placeholder="伤疤、信念、誓言或缺陷（导出时写入角色卡）"
            onChange={e => update({ about: e.target.value })}
          />
        </label>
      </div>
    </Section>
  )
}
