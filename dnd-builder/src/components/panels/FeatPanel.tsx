import { useEffect, useMemo, useState } from 'react'
import type { AbilityKey, FeatPage } from '../../types'
import { loadFeatPageEntity } from '../../data/loader'
import { ABILITY_CN, ABILITY_KEYS, SKILL_CN, SKILL_KEYS } from '../../data/mappings'
import {
  allFeatSlots, bonusSources, effectiveScheme, isFeatRepeatable, pendingBonuses, type FeatSlot,
} from '../../rules/build'
import { deriveCharacter, featPrereqUnmet } from '../../rules/character'
import { effectiveSpellList, spellGroupOptions } from '../../rules/spells'
import { validPicks } from '../../rules/skills'
import { IconClock } from '../icons'
import { Section, type PanelProps } from '../ui'

type PageState = FeatPage | 'loading' | `err:${string}`
const RING_NAMES = ['戏法', '一环', '二环', '三环', '四环', '五环', '六环', '七环', '八环', '九环']

function dropByPrefix<T>(rec: Record<string, T> | undefined, prefixes: string[]): Record<string, T> {
  return Object.fromEntries(
    Object.entries(rec ?? {}).filter(([k]) => !prefixes.some(p => k.startsWith(p)))
  )
}

export function FeatPanel({ book, choices, update, loaded, activeFlash }: PanelProps) {
  const cls = loaded.cls
  const bg = loaded.background
  const slots = useMemo(() => allFeatSlots(choices, loaded), [choices, loaded])
  const d = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])

  const core = book.index.featPages.find(g => g.group === '核心专长')?.entries ?? []
  const originPages = useMemo(
    () => book.index.featPages.flatMap(g => g.entries).filter(e => /起源专长/.test(e.title)),
    [book.index.featPages]
  )
  const originDefault = core.find(e => /起源/.test(e.title))?.url ?? originPages[0]?.url ?? ''
  const styleDefault = core.find(e => /战斗风格/.test(e.title))?.url ?? ''
  const generalDefault = core.find(e => /通用/.test(e.title))?.url ?? ''
  const epicDefault = core.find(e => /传奇/.test(e.title))?.url ?? ''

  const hasFightingStyleFeature = slots.some(s => s.kind === 'style')
  const generalGroups = useMemo(() =>
    book.index.featPages
      .map(g => ({
        group: g.group,
        entries: g.entries.filter(e => {
          if (/战斗风格/.test(e.title) && !hasFightingStyleFeature) return false
          if (/传奇恩惠/.test(e.title) && d.level < 19) return false
          return true
        }),
      }))
      .filter(g => g.entries.length > 0),
    [book.index.featPages, hasFightingStyleFeature, d.level]
  )
  const epicPages = useMemo(
    () => book.index.featPages.flatMap(g => g.entries).filter(e => /传奇恩惠/.test(e.title)),
    [book.index.featPages]
  )

  const [pages, setPages] = useState<Record<string, PageState>>({})
  const [slotPage, setSlotPage] = useState<Record<string, string>>({})

  useEffect(() => {
    setPages({})
  }, [book.meta.sha])

  const urlFor = (s: FeatSlot) =>
    s.kind === 'style'
      ? styleDefault
      : s.kind === 'origin'
        ? (slotPage[s.key] ?? originDefault)
        : (slotPage[s.key] ?? (s.kind === 'epic' ? epicDefault : generalDefault))

  const needed = [
    ...(bg?.feat ? originPages.map(p => p.url) : []),
    ...slots.map(urlFor),
  ].filter(u => u && !pages[u])

  useEffect(() => {
    for (const url of needed) {
      setPages(p => ({ ...p, [url]: 'loading' }))
      loadFeatPageEntity(book.meta, url, url)
        .then(fp => setPages(p => ({ ...p, [url]: fp })))
        .catch(e => setPages(p => ({ ...p, [url]: `err:${(e as Error).message}` })))
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [needed.join('|'), book.meta.sha])

  const loadedOriginPages = originPages
    .map(p => pages[p.url])
    .filter((p): p is FeatPage => typeof p === 'object')
  useEffect(() => {
    if (!bg?.feat || loadedOriginPages.length === 0) return
    const cn = bg.feat.match(/^[^\sA-Za-z（(]+/)?.[0] ?? bg.feat
    const hit = loadedOriginPages.flatMap(p => p.feats).find(f => f.name.replace(/\s/g, '').startsWith(cn))
    if (!hit) return
    update(prev =>
      prev.feats.origin?.name === hit.name ? {} : { feats: { ...prev.feats, origin: hit } }
    )
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [bg?.feat, loadedOriginPages.length])

  function pickFeat(slotKey: string, page: PageState, name: string) {
    update(prev => {
      const feats = { ...prev.feats }
      const hit = typeof page === 'object' ? page.feats.find(f => f.name === name) : null
      if (hit) feats[slotKey] = hit
      else delete feats[slotKey]
      const prefix = [`feat:${slotKey}`]
      return {
        feats,
        abilityPicks: dropByPrefix(prev.abilityPicks, prefix),
        bonusSchemes: dropByPrefix(prev.bonusSchemes, prefix),
        skillPicks: dropByPrefix(prev.skillPicks, prefix),
        expertisePicks: dropByPrefix(prev.expertisePicks, prefix),
        featSpells: dropByPrefix(prev.featSpells, prefix),
      }
    })
  }

  const chosenNamesBySlot = new Map<string, string>()
  for (const f of d.feats) chosenNamesBySlot.set(f.slotKey, f.name)

  const allSources = useMemo(() => bonusSources(choices, loaded), [choices, loaded])
  const allPending = useMemo(() => pendingBonuses(choices, loaded), [choices, loaded])

  function renderSubChoices(slotKey: string) {
    const srcKey = `feat:${slotKey}`
    const src = allSources.find(x => x.key === srcKey)
    const pbs = allPending.filter(p => p.sourceKey === srcKey)
    const skChoices = d.skillChoices.filter(ch => ch.key.startsWith(`${srcKey}:`))
    const expSrc = d.expertiseSources.find(s => s.key === srcKey)
    const fsChoice = d.featSpellChoices.find(ch => ch.key === srcKey)
    if (!src && !pbs.length && !skChoices.length && !expSrc && !fsChoice) return null

    return (
      <div className="feat-subchoices">
        {src && src.spec.schemes.length > 1 && (
          <div className="feat-slot">
            <span className="feat-slot-label">属性提升方案</span>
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
        )}
        {pbs.map(pb => {
          const cur = choices.abilityPicks[pb.key] ?? ''
          const siblingTaken = new Set(
            pb.distinct
              ? pbs.filter(o => o.key !== pb.key).map(o => choices.abilityPicks[o.key]).filter((x): x is AbilityKey => !!x)
              : []
          )
          const allowed = pb.options.length ? pb.options : ABILITY_KEYS
          return (
            <div className="feat-slot" key={pb.key}>
              <span className="feat-slot-label">属性加值 +{pb.amount}</span>
              <select
                value={allowed.includes(cur as AbilityKey) ? cur : ''}
                onChange={e =>
                  update(prev => ({
                    abilityPicks: { ...prev.abilityPicks, [pb.key]: (e.target.value || null) as AbilityKey | null },
                  }))
                }
              >
                <option value="">请选择属性</option>
                {allowed.map(k => (
                  <option key={k} value={k} disabled={siblingTaken.has(k) && cur !== k}>
                    {ABILITY_CN[k]}
                  </option>
                ))}
              </select>
            </div>
          )
        })}

        {skChoices.map(ch => {
          const picked = validPicks(ch, choices.skillPicks)
          return (
            <div key={ch.key}>
              <div className="meta">自选技能熟练（{picked.length}/{ch.count}）：</div>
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
                      onClick={() => update(prev => {
                        const cur = prev.skillPicks?.[ch.key] ?? []
                        return { skillPicks: { ...prev.skillPicks, [ch.key]: cur.includes(s) ? cur.filter(x => x !== s) : [...cur, s] } }
                      })}
                    >
                      {SKILL_CN[s]}
                    </button>
                  )
                })}
              </div>
            </div>
          )
        })}

        {expSrc && (() => {
          const ok = d.expertiseBySource[expSrc.key] ?? []
          return (
            <div>
              <div className="meta">专长专精（{ok.length}/{expSrc.count}，须已熟练）：</div>
              <div className="chip-row">
                {SKILL_KEYS.filter(s => d.profSkills.has(s)).map(s => {
                  const on = ok.includes(s)
                  const taken = !on && d.expertise.includes(s)
                  return (
                    <button
                      key={s}
                      type="button"
                      className={`chip small ${on ? 'active' : ''}`}
                      disabled={taken || (!on && ok.length >= expSrc.count)}
                      onClick={() => update(prev => {
                        const cur = prev.expertisePicks?.[expSrc.key] ?? []
                        return { expertisePicks: { ...prev.expertisePicks, [expSrc.key]: cur.includes(s) ? cur.filter(x => x !== s) : [...cur, s] } }
                      })}
                    >
                      {SKILL_CN[s]}
                    </button>
                  )
                })}
              </div>
            </div>
          )
        })()}

        {fsChoice && (() => {
          const sel = choices.featSpells?.[fsChoice.key]
          const list = effectiveSpellList(fsChoice, sel?.list)
          const live = d.featSpellPicks[fsChoice.key] ?? []
          const total = fsChoice.groups.reduce((n, g) => n + g.count, 0)
          const setFS = (patch: Partial<{ list: string; spells: string[]; ability?: AbilityKey }>) =>
            update(prev => {
              const cur = prev.featSpells?.[fsChoice.key] ?? { list: '', spells: [] }
              return { featSpells: { ...prev.featSpells, [fsChoice.key]: { ...cur, ...patch } } }
            })
          return (
            <div>
              <div className="meta">
                专长自选法术（{live.length}/{total}，不占职业准备名额）
              </div>
              {fsChoice.chooseAbility && (
                <div className="bonus-row">
                  <span className="meta">施法属性：</span>
                  {(['INT', 'WIS', 'CHA'] as AbilityKey[]).map(abKey => (
                    <button
                      key={abKey}
                      type="button"
                      className={`chip small ${sel?.ability === abKey ? 'active' : ''}`}
                      onClick={() => setFS({ ability: abKey })}
                    >
                      {ABILITY_CN[abKey]}
                    </button>
                  ))}
                </div>
              )}
              {fsChoice.chooseList && (
                <div className="chip-row">
                  {fsChoice.lists.map(l => (
                    <button
                      key={l}
                      type="button"
                      className={`chip small ${list === l ? 'active' : ''}`}
                      onClick={() => setFS({ list: l, spells: list === l ? sel?.spells ?? [] : [] })}
                    >
                      {l}法术列表
                    </button>
                  ))}
                </div>
              )}
              {list != null && loaded.spellList && fsChoice.groups.map((g, gi) => {
                const opts = spellGroupOptions(g, list, loaded.spellList!.all)
                const chosen = opts.filter(s => live.includes(s.name)).length
                return (
                  <details key={gi} className="traits" open={chosen < g.count}>
                    <summary>
                      {RING_NAMES[g.ring]}（已选 {chosen}/{g.count}
                      {g.schools.length > 0 && `，${g.schools.join('/')}学派`}
                      {g.ritual && '，仪式'}）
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
                            title={`${s.school}，${s.castingTime}，${s.source}`}
                            onClick={() => setFS({
                              list,
                              spells: on ? live.filter(n => n !== s.name) : [...live, s.name],
                            })}
                          >
                            {s.name}
                          </button>
                        )
                      })}
                    </div>
                  </details>
                )
              })}
            </div>
          )
        })()}
      </div>
    )
  }

  const missingSlots = slots.filter(s => !choices.feats[s.key]).length
  const status = !cls && !bg
    ? undefined
    : missingSlots > 0
      ? { kind: 'todo' as const, label: `${missingSlots} 个槽位待选` }
      : { kind: 'ok' as const, label: `已选 ${d.feats.length} 项` }

  return (
    <Section
      id="feats"
      title="专长与等级成长"
      hint="起源专长来自背景；升级槽位按各职业等级推导，子选项内联配置"
      status={status}
      flash={activeFlash === 'feats'}
    >
      {!cls && !bg && (
        <p className="meta">请先选择职业与背景：起源专长自动随背景加载，升级专长槽位按职业等级表自动生成。</p>
      )}

      {bg && (
        <div className="feat-card">
          <div className="feat-slot">
            <span className="feat-slot-label">起源专长（背景「{bg.nameCn}」）</span>
            <b className="status-inline">
              <span>{choices.feats.origin?.name ?? bg.feat ?? '未指定'}</span>
              {originPages.some(p => pages[p.url] === 'loading') && !choices.feats.origin && <IconClock size={13} />}
            </b>
          </div>
          {choices.feats.origin && (
            <details className="traits compact-traits">
              <summary>查看专长描述</summary>
              <p>{choices.feats.origin.desc}</p>
            </details>
          )}
          {renderSubChoices('origin')}
        </div>
      )}

      {slots.map(s => {
        const url = urlFor(s)
        const page = pages[url]
        const sel = choices.feats[s.key]
        const selUnmet = sel ? featPrereqUnmet(sel.desc, d) : []
        const isDup = sel && !isFeatRepeatable(sel) &&
          [...chosenNamesBySlot.entries()].some(([k, name]) => k !== s.key && name === sel.name)
        return (
          <div className={`feat-card ${selUnmet.length || isDup ? 'has-warn' : ''}`} key={s.key}>
            <div className="feat-slot">
              <span className="feat-slot-label">{s.label}</span>
              {s.kind === 'general' && (
                <select
                  value={url}
                  title="切换专长分类或扩展书"
                  onChange={e => setSlotPage(p => ({ ...p, [s.key]: e.target.value }))}
                >
                  {generalGroups.map(g => (
                    <optgroup key={g.group} label={g.group}>
                      {g.entries.map(e => (
                        <option key={e.url} value={e.url}>{e.title}</option>
                      ))}
                    </optgroup>
                  ))}
                </select>
              )}
              {s.kind === 'origin' && originPages.length > 1 && (
                <select
                  value={url}
                  title="切换起源专长书目"
                  onChange={e => setSlotPage(p => ({ ...p, [s.key]: e.target.value }))}
                >
                  {originPages.map(e => (
                    <option key={e.url} value={e.url}>{e.title}</option>
                  ))}
                </select>
              )}
              {s.kind === 'epic' && epicPages.length > 1 && (
                <select
                  value={url}
                  title="切换传奇恩惠书目"
                  onChange={e => setSlotPage(p => ({ ...p, [s.key]: e.target.value }))}
                >
                  {epicPages.map(e => (
                    <option key={e.url} value={e.url}>{e.title}</option>
                  ))}
                </select>
              )}
              <select
                value={sel?.name ?? ''}
                onChange={e => pickFeat(s.key, page, e.target.value)}
              >
                <option value="">请选择专长</option>
                {typeof page === 'object' &&
                  page.feats.map(f => {
                    const unmet = featPrereqUnmet(f.desc, d)
                    const takenElsewhere = !isFeatRepeatable(f) &&
                      [...chosenNamesBySlot.entries()].some(([k, name]) => k !== s.key && name === f.name)
                    const disabled = (unmet.length > 0 || takenElsewhere) && f.name !== sel?.name
                    return (
                      <option key={f.name} value={f.name} disabled={disabled}>
                        {f.name}
                        {takenElsewhere ? '（已选且不可复选）' : unmet.length ? `（先决未满：${unmet.join('，')}）` : ''}
                      </option>
                    )
                  })}
              </select>
              {page === 'loading' && (
                <span className="meta status-inline">
                  <IconClock size={13} />
                  <span>载入中</span>
                </span>
              )}
              {typeof page === 'string' && page.startsWith('err:') && (
                <span className="meta warn">{page.slice(4)}</span>
              )}
            </div>
            {selUnmet.length > 0 && (
              <div className="warn-banner compact-banner">
                先决不满足：{selUnmet.join('，')}
              </div>
            )}
            {isDup && (
              <div className="warn-banner compact-banner">
                该专长不可重复选取，请更换其他专长。
              </div>
            )}
            {sel && (
              <details className="traits compact-traits">
                <summary>查看「{sel.name}」规则全文</summary>
                <p>{sel.desc}</p>
              </details>
            )}
            {renderSubChoices(s.key)}
          </div>
        )
      })}

      {cls && slots.length === 0 && (
        <p className="meta">当前职业等级尚无升级专长槽位（各职业首个属性值提升或专长通常在该职业 4 级）。</p>
      )}
    </Section>
  )
}
