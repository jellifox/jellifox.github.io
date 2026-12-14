import { useState, type ReactNode } from 'react'
import type { CharacterChoices, LoadedEntities } from '../types'
import { type BookData } from '../data/loader'
import type { EntityFlags } from '../App'
import type { SectionId } from '../rules/checklist'
import { IconClock } from './icons'

export interface PanelProps {
  book: BookData
  choices: CharacterChoices
  update: (
    patch: Partial<CharacterChoices> | ((prev: CharacterChoices) => Partial<CharacterChoices>)
  ) => void
  loaded: LoadedEntities
  flags: EntityFlags
  activeFlash?: SectionId | null
}

/**
 * 舞台章节容器：干净的杂志排版标题 + 状态标签，无多余折叠壳层与嵌套卡片
 */
export function Section(props: {
  id: SectionId
  kicker?: string
  title: string
  hint?: string
  status?: { kind: 'ok' | 'todo' | 'warn'; label: string }
  flash?: boolean
  defaultOpen?: boolean
  children: ReactNode
}) {
  return (
    <section
      id={`sec-${props.id}`}
      className={`studio-section ${props.flash ? 'flash' : ''}`}
    >
      <header className="studio-section-head">
        <div className="studio-section-titles">
          <h2 className="studio-section-title">{props.title}</h2>
          {props.hint && <p className="studio-section-hint">{props.hint}</p>}
        </div>
        {props.status && (
          <span className={`stage-status-pill ${props.status.kind}`}>{props.status.label}</span>
        )}
      </header>
      <div className="studio-section-body">{props.children}</div>
    </section>
  )
}

export function EntityStatus({ flag }: { flag: 'loading' | string | undefined }) {
  if (!flag) return null
  if (flag === 'loading') {
    return (
      <p className="meta status-inline">
        <IconClock size={14} />
        <span>正在从《5E不全书》拉取规则页面…</span>
      </p>
    )
  }
  return <div className="warn-banner">{flag}（可更换选项，或点击左侧刷新索引）</div>
}

/**
 * 数字输入框：输入过程中允许临时为空或越界，失焦（或按回车）时才夹取范围并提交。
 */
export function NumberField({
  value, min, max, onCommit, emptyMeans = 'revert', className, placeholder,
}: {
  value: number | null
  min: number
  max: number
  onCommit: (v: number | null) => void
  emptyMeans?: 'revert' | 'null'
  className?: string
  placeholder?: string
}) {
  const [draft, setDraft] = useState<string | null>(null)

  function commit() {
    if (draft === null) return
    const t = draft.trim()
    if (!t) {
      if (emptyMeans === 'null') onCommit(null)
    } else {
      const n = parseInt(t, 10)
      onCommit(Number.isNaN(n) ? (emptyMeans === 'null' ? null : value) : Math.max(min, Math.min(max, n)))
    }
    setDraft(null)
  }

  return (
    <input
      type="number"
      min={min}
      max={max}
      className={className}
      placeholder={placeholder}
      value={draft ?? (value ?? '').toString()}
      onChange={e => setDraft(e.target.value)}
      onBlur={commit}
      onKeyDown={e => {
        if (e.key === 'Enter') (e.target as HTMLInputElement).blur()
        if (e.key === 'Escape') setDraft(null)
      }}
    />
  )
}
