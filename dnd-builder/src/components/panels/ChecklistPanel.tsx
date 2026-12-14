import { useMemo } from 'react'
import { deriveCharacter } from '../../rules/character'
import { checklist, type SectionId } from '../../rules/checklist'
import { IconAlert, IconCheck, IconChevron, IconClose } from '../icons'
import type { PanelProps } from '../ui'

const SECTION_LABEL: Record<SectionId, string> = {
  basics: '起源与档案',
  class: '职业',
  origin: '起源与档案',
  abilities: '属性与生命',
  feats: '天赋与技能',
  skills: '天赋与技能',
  gear: '武备',
  spells: '法典',
}

export function ChecklistPanel({
  choices,
  loaded,
  open,
  onClose,
  onJump,
}: Pick<PanelProps, 'choices' | 'loaded'> & {
  open: boolean
  onClose: () => void
  onJump: (sec: SectionId) => void
}) {
  const items = useMemo(() => checklist(deriveCharacter(choices, loaded)), [choices, loaded])
  if (!open) return null

  const todos = items.filter(i => i.level === 'todo').length
  const warns = items.length - todos

  return (
    <div className="drawer-backdrop" onClick={onClose}>
      <aside
        className="slide-drawer"
        role="dialog"
        aria-modal="true"
        aria-label="5R 规则校验抽屉"
        onClick={e => e.stopPropagation()}
      >
        <div className="drawer-head">
          <div>
            <h2 className="drawer-title">5R 规则校验</h2>
            <p className="drawer-sub">
              {items.length === 0
                ? '角色完全符合 2024 规则，可直接出卡'
                : [warns > 0 && `警告 ${warns} 项`, todos > 0 && `待完善 ${todos} 项`].filter(Boolean).join('，')}
            </p>
          </div>
          <button type="button" className="icon-close-btn" onClick={onClose} aria-label="关闭规则校验">
            <IconClose size={16} />
          </button>
        </div>

        <div className="drawer-body">
          {items.length === 0 ? (
            <div className="drawer-empty-ok">
              <IconCheck size={20} />
              <span>所有 2024 规则项均已校验通过，可以随时在面团角色卡中打开。</span>
            </div>
          ) : (
            <div className="drawer-check-list">
              {items.map((it, i) => (
                <button
                  key={i}
                  type="button"
                  className={`drawer-check-item ${it.level === 'warn' ? 'warn' : ''}`}
                  onClick={() => onJump(it.section)}
                >
                  <span className="drawer-check-icon" aria-hidden="true">
                    {it.level === 'warn' ? <IconAlert size={14} /> : <IconChevron size={13} dir="right" />}
                  </span>
                  <span className="drawer-check-copy">
                    <span className="drawer-check-text">{it.text}</span>
                    <span className="drawer-check-go">前往{SECTION_LABEL[it.section]}</span>
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>
      </aside>
    </div>
  )
}
