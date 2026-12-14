import { useEffect, useMemo, useRef, useState } from 'react'
import type { CharacterChoices, LoadedEntities } from './types'
import {
  loadBackgroundEntity, loadCachedIndex, loadClassEntity, loadIndex,
  loadSpeciesEntity, loadSpellListEntity, loadSubclassEntity, type BookData,
} from './data/loader'
import { deriveCharacter } from './rules/character'
import { checklist, type SectionId } from './rules/checklist'
import { classSummary } from './rules/multiclass'
import { buildStatblock } from './rules/statblock'
import { DEFAULT_CHOICES } from './state/draft'
import { exportSave, loadRoster, newCharId, saveRoster, type Roster } from './state/roster'
import { importCharacter } from './state/importer'
import {
  AbilityPanel, BasicsPanel, ChecklistPanel, ClassPanel, FeatPanel, GearPanel, OriginPanel, SkillPanel, SpellPanel,
} from './components/panels'
import { SheetPane } from './components/sheet'
import {
  D20Icon, IconAlert, IconBook, IconCheck, IconChevron, IconClock, IconClose, IconCompass,
  IconHammer, IconRefresh, IconShield, IconSparkle, IconSword, IconUsers,
} from './components/icons'

const EMPTY_LOADED: LoadedEntities = {
  cls: null,
  subclass: null,
  species: null,
  background: null,
  spellList: null,
  multiclasses: {},
}

export type EntityFlags = Partial<Record<keyof LoadedEntities, 'loading' | string>>

type StageId = 'class' | 'origin' | 'abilities' | 'progression' | 'gear' | 'spells'

interface StageDef {
  id: StageId
  label: string
  sections: SectionId[]
}

const STAGES: StageDef[] = [
  { id: 'class', label: '职业', sections: ['class'] },
  { id: 'origin', label: '起源', sections: ['basics', 'origin'] },
  { id: 'abilities', label: '属性', sections: ['abilities'] },
  { id: 'progression', label: '天赋', sections: ['feats', 'skills'] },
  { id: 'gear', label: '武备', sections: ['gear'] },
  { id: 'spells', label: '法典', sections: ['spells'] },
]

function stageForSection(sec: SectionId): StageId {
  return STAGES.find(s => s.sections.includes(sec))?.id ?? 'class'
}

function StageGlyph({ id }: { id: StageId }) {
  switch (id) {
    case 'class': return <IconSword size={18} />
    case 'origin': return <IconCompass size={18} />
    case 'abilities': return <IconHammer size={18} />
    case 'progression': return <IconBook size={18} />
    case 'gear': return <IconShield size={18} />
    case 'spells': return <IconSparkle size={18} />
  }
}

export default function App() {
  const [book, setBook] = useState<BookData | null>(null)
  const [progressMsg, setProgressMsg] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [roster, setRoster] = useState<Roster>(loadRoster)
  const [loaded, setLoaded] = useState<LoadedEntities>(EMPTY_LOADED)
  const [flags, setFlags] = useState<EntityFlags>({})
  const [savedAt, setSavedAt] = useState<string | null>(null)
  const [rosterOpen, setRosterOpen] = useState(false)
  const [checklistOpen, setChecklistOpen] = useState(false)
  const [confirmDelete, setConfirmDelete] = useState(false)
  const [toast, setToast] = useState<string | null>(null)
  const [activeFlash, setActiveFlash] = useState<SectionId | null>(null)
  // 默认聚焦单舞台，告别传统垂直大表单堆砌；同时保留全览切换
  const [viewMode, setViewMode] = useState<'focus' | 'all'>('focus')
  const [activeStage, setActiveStage] = useState<StageId>('class')
  const [isCompactViewport, setIsCompactViewport] = useState(() =>
    typeof window !== 'undefined' ? window.matchMedia('(max-width: 1024px)').matches : false
  )
  // 桌面端默认并排展开（可一键收起释放全宽画布）；移动端默认收起为底部拇指栏，点击弹起抽屉
  const [sheetOpen, setSheetOpen] = useState(() =>
    typeof window !== 'undefined' ? !window.matchMedia('(max-width: 1024px)').matches : true
  )
  const fileInput = useRef<HTMLInputElement>(null)
  const stageScrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return
    const mq = window.matchMedia('(max-width: 1024px)')
    const onChange = (e: MediaQueryListEvent) => {
      setIsCompactViewport(e.matches)
      setSheetOpen(!e.matches)
    }
    mq.addEventListener('change', onChange)
    return () => mq.removeEventListener('change', onChange)
  }, [])

  const choices = roster.chars[roster.current]
  const setChoices = (fn: (prev: CharacterChoices) => CharacterChoices) =>
    setRoster(r => ({ ...r, chars: { ...r.chars, [r.current]: fn(r.chars[r.current]) } }))

  function notify(msg: string) {
    setToast(msg)
  }

  useEffect(() => {
    if (!toast) return
    const t = setTimeout(() => setToast(null), 5000)
    return () => clearTimeout(t)
  }, [toast])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setRosterOpen(false)
        setChecklistOpen(false)
        setConfirmDelete(false)
        if (isCompactViewport) setSheetOpen(false)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [isCompactViewport])

  useEffect(() => {
    const t = setTimeout(() => {
      try {
        saveRoster(roster)
        setSavedAt(new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }))
      } catch {
        setSavedAt('存储已满')
      }
    }, 600)
    return () => clearTimeout(t)
  }, [roster])

  function switchTo(id: string, chars = roster.chars) {
    setRoster({ current: id, chars })
    setConfirmDelete(false)
  }

  function addChar(c: CharacterChoices) {
    const id = newCharId()
    switchTo(id, { ...roster.chars, [id]: c })
  }

  function duplicateChar() {
    const copy = typeof structuredClone === 'function'
      ? structuredClone(choices)
      : (JSON.parse(JSON.stringify(choices)) as CharacterChoices)
    copy.name = `${copy.name || '未命名'}（副本）`
    addChar(copy)
    notify(`已复制角色「${copy.name}」`)
  }

  function executeDeleteChar() {
    const goneName = choices.name || '未命名冒险者'
    const { [roster.current]: _gone, ...rest } = roster.chars
    const ids = Object.keys(rest)
    if (ids.length) {
      setRoster({ current: ids[0], chars: rest })
    } else {
      const freshId = newCharId()
      setRoster({ current: freshId, chars: { [freshId]: DEFAULT_CHOICES } })
    }
    setConfirmDelete(false)
    setRosterOpen(false)
    notify(`已删除本地角色「${goneName}」`)
  }

  function download(text: string, fileName: string) {
    const a = document.createElement('a')
    a.href = URL.createObjectURL(new Blob([text], { type: 'application/json' }))
    a.download = fileName
    a.click()
    URL.revokeObjectURL(a.href)
  }

  async function importFile(file: File) {
    if (!book) return
    try {
      const { choices: c, notes } = importCharacter(await file.text(), book.index)
      addChar(c)
      setRosterOpen(false)
      notify(notes.length ? `已导入「${c.name || '新角色'}」：${notes.join('；')}` : `已导入角色「${c.name || '新角色'}」`)
    } catch (e) {
      notify(`导入失败：${(e as Error).message}`)
    }
  }

  const update = (
    patch: Partial<CharacterChoices> | ((prev: CharacterChoices) => Partial<CharacterChoices>)
  ) =>
    setChoices(prev => ({ ...prev, ...(typeof patch === 'function' ? patch(prev) : patch) }))

  async function refresh(force: boolean) {
    setError(null)
    setProgressMsg('连接 GitHub…')
    try {
      const data = await loadIndex(force, setProgressMsg)
      setBook(data)
      setProgressMsg(null)
    } catch (e) {
      const cached = loadCachedIndex()
      if (cached) {
        setBook(cached)
        setError(`实时拉取失败，已退回本地缓存索引：${(e as Error).message}`)
      } else {
        setError((e as Error).message)
      }
      setProgressMsg(null)
    }
  }

  useEffect(() => {
    refresh(false)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  function trackEntity<K extends keyof LoadedEntities>(
    kind: K,
    url: string,
    promise: Promise<LoadedEntities[K]> | null,
    after?: (value: NonNullable<LoadedEntities[K]>) => void
  ): () => void {
    if (!promise) {
      setLoaded(l => ({ ...l, [kind]: null }))
      setFlags(f => ({ ...f, [kind]: undefined }))
      return () => {}
    }
    let alive = true
    setFlags(f => ({ ...f, [kind]: 'loading' }))
    promise
      .then(value => {
        if (!alive) return
        setLoaded(l => ({ ...l, [kind]: value }))
        setFlags(f => ({ ...f, [kind]: undefined }))
        if (value) after?.(value as NonNullable<LoadedEntities[K]>)
      })
      .catch(e => {
        if (!alive) return
        setLoaded(l => ({ ...l, [kind]: null }))
        setFlags(f => ({ ...f, [kind]: `加载失败：${(e as Error).message}` }))
        console.warn(`加载 ${kind} 失败`, url, e)
      })
    return () => { alive = false }
  }

  useEffect(() => {
    if (!book || !choices.classUrl) return trackEntity('cls', '', null)
    return trackEntity('cls', choices.classUrl, loadClassEntity(book.meta, choices.classUrl))
  }, [book, choices.classUrl])

  useEffect(() => {
    if (!book || !choices.subclassUrl) return trackEntity('subclass', '', null)
    return trackEntity('subclass', choices.subclassUrl, loadSubclassEntity(book.meta, choices.subclassUrl))
  }, [book, choices.subclassUrl])

  useEffect(() => {
    if (!book || !choices.speciesUrl) return trackEntity('species', '', null)
    return trackEntity(
      'species',
      choices.speciesUrl,
      loadSpeciesEntity(book.meta, choices.speciesUrl),
      sp => update(prev => (sp.sizeOptions.includes(prev.sizeChoice) ? {} : { sizeChoice: sp.sizeOptions[0] }))
    )
  }, [book, choices.speciesUrl])

  useEffect(() => {
    if (!book || !choices.backgroundUrl) return trackEntity('background', '', null)
    return trackEntity('background', choices.backgroundUrl, loadBackgroundEntity(book.meta, choices.backgroundUrl))
  }, [book, choices.backgroundUrl])

  const mcKey = (choices.multiclasses ?? []).map(m => `${m.classUrl}|${m.subclassUrl}`).join(';')
  useEffect(() => {
    if (!book) return
    const picks = choices.multiclasses ?? []
    if (picks.length === 0) {
      setLoaded(l => (Object.keys(l.multiclasses).length ? { ...l, multiclasses: {} } : l))
      setFlags(f => (f.multiclasses ? { ...f, multiclasses: undefined } : f))
      return
    }
    let alive = true
    const errors: string[] = []
    setFlags(f => ({ ...f, multiclasses: 'loading' }))
    Promise.all(
      picks.map(async m => {
        const cls = await loadClassEntity(book.meta, m.classUrl).catch(e => {
          errors.push((e as Error).message)
          return null
        })
        const subclass = m.subclassUrl
          ? await loadSubclassEntity(book.meta, m.subclassUrl).catch(e => {
              errors.push((e as Error).message)
              return null
            })
          : null
        return [m.classUrl, { cls, subclass }] as const
      })
    ).then(entries => {
      if (!alive) return
      setLoaded(l => ({ ...l, multiclasses: Object.fromEntries(entries) }))
      setFlags(f => ({ ...f, multiclasses: errors.length ? `部分兼职页面加载失败：${errors[0]}` : undefined }))
    })
    return () => { alive = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [book, mcKey])

  const classTitlesKey = [choices.classUrl, ...(choices.multiclasses ?? []).map(m => m.classUrl)]
    .filter(Boolean).join(';')
  useEffect(() => {
    if (!book || !choices.classUrl) return trackEntity('spellList', '', null)
    const titles = classTitlesKey.split(';')
      .map(u => book.index.classes.find(c => c.url === u)?.title)
      .filter((t): t is string => !!t)
    const urls = book.index.spellLists.map(s => s.url)
    if (titles.length === 0 || urls.length === 0) return trackEntity('spellList', '', null)
    return trackEntity('spellList', urls.join(',') + '#' + classTitlesKey, loadSpellListEntity(book.meta, urls, titles))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [book, classTitlesKey])

  const derived = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])
  const checkItems = useMemo(() => checklist(derived), [derived])
  const statblock = useMemo(
    () => buildStatblock(choices, book?.meta ?? null, loaded),
    [choices, book, loaded]
  )

  function selectStage(stage: StageId) {
    setActiveStage(stage)
    stageScrollRef.current?.scrollTo({ top: 0, behavior: 'smooth' })
  }

  function jumpToSection(sec: SectionId) {
    const targetStage = stageForSection(sec)
    setActiveStage(targetStage)
    setChecklistOpen(false)
    requestAnimationFrame(() => {
      const el = document.getElementById(`sec-${sec}`)
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'start' })
        setActiveFlash(sec)
        setTimeout(() => setActiveFlash(cur => (cur === sec ? null : cur)), 1400)
      }
    })
  }

  const showStage = (stage: StageId) => viewMode === 'all' || activeStage === stage
  const stageIdx = STAGES.findIndex(s => s.id === activeStage)
  const prevStage = stageIdx > 0 ? STAGES[stageIdx - 1] : null
  const nextStage = stageIdx < STAGES.length - 1 ? STAGES[stageIdx + 1] : null

  const loadingIndex = progressMsg != null
  const charCount = Object.keys(roster.chars).length
  const checkWarns = checkItems.filter(c => c.level === 'warn').length

  return (
    <div className={`studio-shell ${sheetOpen ? 'sheet-open' : 'sheet-collapsed'}`}>
      {/* 区域一：极简竖向工坊脊柱栏（彻底摆脱传统后台顶栏堆叠） */}
      <aside className="studio-spine" aria-label="工坊导航">
        <button
          type="button"
          className="spine-brand"
          onClick={() => setRosterOpen(true)}
          title="打开角色名册与索引管理"
          aria-label="打开角色名册"
        >
          <D20Icon size={20} />
        </button>

        <nav className="spine-stages" aria-label="角色构筑阶段">
          {STAGES.map(st => {
            const stItems = checkItems.filter(c => st.sections.includes(c.section))
            const hasWarn = stItems.some(c => c.level === 'warn')
            const isDone = !!book && stItems.length === 0
            const isActive = viewMode === 'focus' && activeStage === st.id
            return (
              <button
                key={st.id}
                type="button"
                className={`spine-btn ${isActive ? 'active' : ''}`}
                onClick={() => selectStage(st.id)}
                title={`${st.label}${stItems.length > 0 ? `（${stItems.length} 项待处理）` : '（已完成）'}`}
              >
                <span className="spine-icon">
                  <StageGlyph id={st.id} />
                  {stItems.length > 0 ? (
                    <span className={`spine-count ${hasWarn ? 'warn' : 'todo'}`}>{stItems.length}</span>
                  ) : isDone ? (
                    <span className="spine-count ok" aria-hidden="true">
                      <IconCheck size={9} />
                    </span>
                  ) : null}
                </span>
                <span className="spine-label">{st.label}</span>
              </button>
            )
          })}
        </nav>

        <div className="spine-footer">
          <button
            type="button"
            className={`spine-util-btn ${checkItems.length === 0 ? 'ok' : checkWarns > 0 ? 'warn' : 'todo'}`}
            onClick={() => setChecklistOpen(true)}
            title="打开 5R 规则校验清单"
          >
            {checkItems.length === 0 ? <IconCheck size={16} /> : <IconAlert size={16} />}
            <span>{checkItems.length === 0 ? '合规' : `校验 ${checkItems.length}`}</span>
          </button>
          <button
            type="button"
            className="spine-util-btn"
            disabled={loadingIndex}
            onClick={() => refresh(true)}
            title={book ? `当前索引 ${book.meta.shortSha}，点击强制刷新《5E不全书》` : '刷新《5E不全书》索引'}
          >
            <IconRefresh size={15} />
            <span>{loadingIndex ? '同步中' : '同步'}</span>
          </button>
        </div>
      </aside>

      {/* 区域二：中央专注构筑舞台（暗蓝灰桌面工作室） */}
      <main className="studio-canvas" ref={stageScrollRef}>
        <header className="studio-context-bar">
          <div className="studio-title-block">
            <h1 className="studio-app-name">DND 5R 英雄铸造台</h1>
            <div className="studio-context-meta">
              <span>{choices.name || '未命名冒险者'}</span>
              {derived.instances.length > 0 && <span>{classSummary(derived.instances)}</span>}
              {book && <span className="mono">{book.meta.shortSha}</span>}
            </div>
          </div>

          <div className="studio-context-actions">
            <button
              type="button"
              className="btn small"
              onClick={() => setRosterOpen(true)}
              title="切换、新建或导入导出本地角色"
            >
              <IconUsers size={14} />
              <span>名册（{charCount}）</span>
            </button>
            <div className="mode-toggle" title="切换单阶段聚焦或全览模式">
              <button type="button" className={viewMode === 'focus' ? 'active' : ''} onClick={() => setViewMode('focus')}>
                聚焦
              </button>
              <button type="button" className={viewMode === 'all' ? 'active' : ''} onClick={() => setViewMode('all')}>
                全览
              </button>
            </div>
            <button
              type="button"
              className={`btn small sheet-toggle-pill ${sheetOpen ? 'active' : ''}`}
              onClick={() => setSheetOpen(o => !o)}
              aria-expanded={sheetOpen}
              title={sheetOpen ? '收起实体角色卡预览' : '展开实体角色卡预览'}
            >
              <span>{sheetOpen ? '收起角色卡' : '展开角色卡'}</span>
              {!sheetOpen && <span className="sheet-toggle-badge mono">AC {derived.ac}</span>}
            </button>
          </div>
        </header>

        {error && (
          <div className="error-banner">
            <span>{error}</span>
            <button type="button" className="btn small" onClick={() => refresh(true)}>重试</button>
          </div>
        )}

        <div className="stage-content">
          {!book && !error && (
            <div className="placeholder">
              <IconClock size={16} />
              <span>正在从《5E不全书》拉取全书速查索引，请稍候…</span>
            </div>
          )}

          {book && (
            <>
              {showStage('class') && (
                <ClassPanel book={book} choices={choices} update={update} loaded={loaded} flags={flags} activeFlash={activeFlash} />
              )}
              {showStage('origin') && (
                <>
                  <BasicsPanel choices={choices} update={update} loaded={loaded} activeFlash={activeFlash} />
                  <OriginPanel book={book} choices={choices} update={update} loaded={loaded} flags={flags} activeFlash={activeFlash} />
                </>
              )}
              {showStage('abilities') && (
                <AbilityPanel choices={choices} update={update} loaded={loaded} activeFlash={activeFlash} />
              )}
              {showStage('progression') && (
                <>
                  <FeatPanel book={book} choices={choices} update={update} loaded={loaded} flags={flags} activeFlash={activeFlash} />
                  <SkillPanel choices={choices} update={update} loaded={loaded} activeFlash={activeFlash} />
                </>
              )}
              {showStage('gear') && (
                <GearPanel choices={choices} update={update} loaded={loaded} activeFlash={activeFlash} />
              )}
              {showStage('spells') && (
                <SpellPanel choices={choices} update={update} loaded={loaded} flags={flags} activeFlash={activeFlash} />
              )}

              {viewMode === 'focus' && (
                <footer className="stage-pager">
                  {prevStage ? (
                    <button type="button" className="btn" onClick={() => selectStage(prevStage.id)}>
                      <IconChevron size={14} dir="left" />
                      <span>上一步：{prevStage.label}</span>
                    </button>
                  ) : (
                    <span />
                  )}
                  {nextStage ? (
                    <button type="button" className="btn primary" onClick={() => selectStage(nextStage.id)}>
                      <span>下一步：{nextStage.label}</span>
                      <IconChevron size={14} dir="right" />
                    </button>
                  ) : (
                    <button type="button" className="btn primary" onClick={() => setChecklistOpen(true)}>
                      <IconCheck size={14} />
                      <span>检查 5R 规则合规</span>
                    </button>
                  )}
                </footer>
              )}
            </>
          )}
        </div>
      </main>

      {/* 区域三：可弹开收起的象牙白实体角色卡（桌面侧栏/书签收起 + 移动端底部拇指栏/上滑抽屉） */}
      <SheetPane
        statblock={statblock}
        choices={choices}
        loaded={loaded}
        open={sheetOpen}
        compact={isCompactViewport}
        onOpen={() => setSheetOpen(true)}
        onClose={() => setSheetOpen(false)}
        onToggleInspiration={() => update(prev => ({ heroicInspiration: !prev.heroicInspiration }))}
        onNotify={notify}
      />

      {/* 侧滑抽屉 1：角色名册与索引管理 */}
      {rosterOpen && (
        <div className="drawer-backdrop" onClick={() => { setRosterOpen(false); setConfirmDelete(false) }}>
          <aside
            className="slide-drawer"
            role="dialog"
            aria-modal="true"
            aria-label="角色名册"
            onClick={e => e.stopPropagation()}
          >
            <div className="drawer-head">
              <div>
                <h2 className="drawer-title">冒险者名册</h2>
                <p className="drawer-sub">
                  纯浏览器本地保存{savedAt ? `（已存 ${savedAt}）` : ''}
                </p>
              </div>
              <button
                type="button"
                className="icon-close-btn"
                onClick={() => { setRosterOpen(false); setConfirmDelete(false) }}
                aria-label="关闭角色名册"
              >
                <IconClose size={16} />
              </button>
            </div>

            <div className="drawer-body">
              <div className="roster-list">
                {Object.entries(roster.chars).map(([id, c]) => (
                  <button
                    key={id}
                    type="button"
                    className={`roster-item ${id === roster.current ? 'active' : ''}`}
                    onClick={() => { switchTo(id); setRosterOpen(false) }}
                  >
                    <span>{c.name || '未命名冒险者'}</span>
                    <span className="meta mono">{c.level} 级</span>
                  </button>
                ))}
              </div>

              <div className="roster-actions">
                <button type="button" className="btn small wax" onClick={() => { addChar(DEFAULT_CHOICES); setRosterOpen(false) }}>
                  新建角色
                </button>
                <button type="button" className="btn small" onClick={duplicateChar}>
                  复制当前
                </button>
                <button type="button" className="btn small" disabled={!book} onClick={() => fileInput.current?.click()}>
                  导入 JSON
                </button>
                <button
                  type="button"
                  className="btn small"
                  onClick={() => download(exportSave(choices), `${choices.name || '未命名角色'}_车卡存档.json`)}
                >
                  导出存档
                </button>
              </div>

              {!confirmDelete ? (
                <button type="button" className="btn small danger" onClick={() => setConfirmDelete(true)}>
                  删除当前角色
                </button>
              ) : (
                <div className="roster-confirm">
                  <span>确认删除「{choices.name || '未命名冒险者'}」？此操作不可撤销。</span>
                  <div className="inline-actions">
                    <button type="button" className="btn small danger" onClick={executeDeleteChar}>确认删除</button>
                    <button type="button" className="btn small" onClick={() => setConfirmDelete(false)}>取消</button>
                  </div>
                </div>
              )}

              {book && (
                <div className="drawer-index-info">
                  <div className="meta">
                    《5E不全书》实时索引：{book.meta.branch}@{book.meta.shortSha}（收录 {book.index.classes.length} 职业）
                  </div>
                  <button type="button" className="btn small" disabled={loadingIndex} onClick={() => refresh(true)}>
                    <IconRefresh size={13} />
                    <span>{loadingIndex ? '同步中…' : '强制刷新索引'}</span>
                  </button>
                </div>
              )}
            </div>
          </aside>
        </div>
      )}

      {/* 侧滑抽屉 2：5R 规则校验 */}
      <ChecklistPanel
        choices={choices}
        loaded={loaded}
        open={checklistOpen}
        onClose={() => setChecklistOpen(false)}
        onJump={jumpToSection}
      />

      <input
        ref={fileInput}
        type="file"
        accept=".json,application/json"
        hidden
        onChange={e => {
          const f = e.target.files?.[0]
          if (f) importFile(f)
          e.target.value = ''
        }}
      />

      {toast && (
        <div className="toast-banner" role="status">
          <span>{toast}</span>
          <button type="button" onClick={() => setToast(null)} aria-label="关闭通知">关闭</button>
        </div>
      )}
    </div>
  )
}
