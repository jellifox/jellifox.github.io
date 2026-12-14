import { useMemo, useState } from 'react'
import type { AbilityKey } from '../../types'
import { ABILITY_CN, SKILL_CN, RARE_LANGUAGES, STANDARD_LANGUAGES } from '../../data/mappings'
import { effectiveBgChoice, effectiveSubrace, speciesAbilityBonus, speciesTraits } from '../../rules/build'
import { effectiveTraitOption, traitTables } from '../../rules/spells'
import { deriveCharacter } from '../../rules/character'
import { toolOptions } from '../../rules/skills'
import { IconCompass, IconScroll } from '../icons'
import { EntityStatus, Section, type PanelProps } from '../ui'

function dropByPrefix<T>(rec: Record<string, T> | undefined, prefixes: string[]): Record<string, T> {
  return Object.fromEntries(
    Object.entries(rec ?? {}).filter(([k]) => !prefixes.some(p => k.startsWith(p)))
  )
}

export function OriginPanel({ book, choices, update, loaded, flags, activeFlash }: PanelProps) {
  const [search, setSearch] = useState('')
  const [phbOnly, setPhbOnly] = useState(false)
  const [allowRareLang, setAllowRareLang] = useState(false)

  const species = loaded.species
  const bg = loaded.background
  const d = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])
  const toolOpts = bg ? toolOptions(bg.tool) : null
  const freeLangs = choices.languages.filter(l => l !== '通用语' && !d.grantedLanguages.includes(l))

  const q = search.trim().toLowerCase()
  const filteredSpeciesGroups = useMemo(() =>
    book.index.speciesGroups
      .map(g => ({
        group: g.group,
        entries: g.entries.filter(s =>
          s.url === choices.speciesUrl ||
          ((!phbOnly || s.url.startsWith('玩家手册2024') || g.group.includes('2024') || g.group.includes('核心')) &&
           (!q || s.title.toLowerCase().includes(q) || g.group.toLowerCase().includes(q)))
        ),
      }))
      .filter(g => g.entries.length > 0),
    [book.index.speciesGroups, phbOnly, q, choices.speciesUrl]
  )
  const filteredBgGroups = useMemo(() =>
    book.index.backgroundGroups
      .map(g => ({
        group: g.group,
        entries: g.entries.filter(b =>
          b.url === choices.backgroundUrl ||
          ((!phbOnly || b.url.startsWith('玩家手册2024') || g.group === 'PHB24' || g.group.includes('2024') || g.group.includes('核心')) &&
           (!q || b.title.toLowerCase().includes(q) || g.group.toLowerCase().includes(q)))
        ),
      }))
      .filter(g => g.entries.length > 0),
    [book.index.backgroundGroups, phbOnly, q, choices.backgroundUrl]
  )

  const legacySpeciesHasBonus = useMemo(() => {
    if (!species) return false
    const sp = speciesAbilityBonus(species, choices.subraceChoice)
    return Object.keys(sp.fixed).length > 0 || sp.schemes.length > 0
  }, [species, choices.subraceChoice])

  function changeSpecies(url: string) {
    update(prev => ({
      speciesUrl: url,
      subraceChoice: '',
      sizeChoice: '',
      traitOptions: {},
      abilityPicks: dropByPrefix(prev.abilityPicks, ['species']),
      bonusSchemes: dropByPrefix(prev.bonusSchemes, ['species']),
      skillPicks: dropByPrefix(prev.skillPicks, ['sp:', 'feat:species-origin']),
      featSpells: dropByPrefix(prev.featSpells, ['sp:', 'feat:species-origin']),
      feats: dropByPrefix(prev.feats, ['species-origin']),
    }))
  }

  function changeBackground(url: string) {
    update(prev => {
      const nextFeats = { ...prev.feats }
      delete nextFeats.origin
      return {
        backgroundUrl: url,
        bgEquipChoice: 0,
        bgPlus2: null,
        bgPlus1: null,
        toolChoice: '',
        feats: nextFeats,
        abilityPicks: dropByPrefix(prev.abilityPicks, ['feat:origin']),
        bonusSchemes: dropByPrefix(prev.bonusSchemes, ['feat:origin']),
        skillPicks: dropByPrefix(prev.skillPicks, ['feat:origin']),
        expertisePicks: dropByPrefix(prev.expertisePicks, ['feat:origin']),
        featSpells: dropByPrefix(prev.featSpells, ['feat:origin']),
      }
    })
  }

  function toggleLanguage(lang: string) {
    update(prev => ({
      languages: prev.languages.includes(lang)
        ? prev.languages.filter(l => l !== lang)
        : [...prev.languages, lang],
    }))
  }

  const originStatus = !species || !bg
    ? { kind: 'todo' as const, label: !species && !bg ? '待选种族与背景' : !species ? '待选种族' : '待选背景' }
    : (freeLangs.length < d.languagePicks || (toolOpts && !toolOpts.includes(choices.toolChoice)))
      ? { kind: 'todo' as const, label: '语言或工具待选' }
      : { kind: 'ok' as const, label: `${species.nameCn} / ${bg.nameCn}` }

  return (
    <Section
      id="origin"
      title="血脉种族、出身背景与语言"
      hint="2024 规则：种族给特质，背景给属性加值与起源专长"
      status={originStatus}
      flash={activeFlash === 'origin'}
    >
      <div className="bonus-row first-row">
        <input
          className="search-grow"
          value={search}
          placeholder="搜索种族或背景（支持书名过滤）…"
          onChange={e => setSearch(e.target.value)}
        />
        <label className="checkbox-label compact">
          <input type="checkbox" checked={phbOnly} onChange={e => setPhbOnly(e.target.checked)} />
          <span>仅看 PHB 2024</span>
        </label>
      </div>

      <div className="grid2">
        <label>
          种族（{filteredSpeciesGroups.reduce((n, g) => n + g.entries.length, 0)} 项可选）
          <select value={choices.speciesUrl} onChange={e => changeSpecies(e.target.value)}>
            <option value="">请选择种族</option>
            {filteredSpeciesGroups.map(g => (
              <optgroup key={g.group} label={g.group}>
                {g.entries.map(s => (
                  <option key={s.url} value={s.url}>{s.title}</option>
                ))}
              </optgroup>
            ))}
          </select>
        </label>
        <label>
          背景（{filteredBgGroups.reduce((n, g) => n + g.entries.length, 0)} 项可选）
          <select value={choices.backgroundUrl} onChange={e => changeBackground(e.target.value)}>
            <option value="">请选择背景</option>
            {filteredBgGroups.map(g => (
              <optgroup key={g.group} label={g.group}>
                {g.entries.map(b => (
                  <option key={b.url} value={b.url}>{b.title}</option>
                ))}
              </optgroup>
            ))}
          </select>
        </label>
      </div>

      <EntityStatus flag={flags.species} />

      {species && (
        <div className="chronicle-card">
          <div className="chronicle-head">
            <span className="chronicle-title">
              <IconCompass size={15} />
              <span>{species.nameCn}</span>
              {species.nameEn && <span className="meta-inline">{species.nameEn}</span>}
            </span>
            <div className="chronicle-tags">
              <span className="rune-tag">{species.creatureType}</span>
              <span className="rune-tag gold mono">速度 {d.speed} 尺</span>
              {d.darkvision > 0 && <span className="rune-tag arcane mono">黑暗视觉 {d.darkvision} 尺</span>}
              {species.sizeOptions.length === 1 && <span className="rune-tag">{species.sizeOptions[0]}</span>}
            </div>
          </div>

          {species.sizeOptions.length > 1 && (
            <div className="bonus-row">
              <span className="meta">选择体型：</span>
              {species.sizeOptions.map(s => (
                <button
                  key={s}
                  type="button"
                  className={`chip small ${(choices.sizeChoice || species.sizeOptions[0]) === s ? 'active' : ''}`}
                  onClick={() => update({ sizeChoice: s })}
                >
                  {s}
                </button>
              ))}
            </div>
          )}

          {legacySpeciesHasBonus && bg && bg.abilities.length > 0 && (
            <div className="info-banner">
              <span>
                {d.speciesBonusSuppressed
                  ? '2024 规则兼容：已忽略旧版或第三方种族属性加值（由 2024 背景提供）。'
                  : '已启用房规：同时叠加旧版种族属性加值与 2024 背景加值。'}
              </span>
              <label className="checkbox-label compact">
                <input
                  type="checkbox"
                  checked={choices.useLegacySpeciesBonus}
                  onChange={e => update({ useLegacySpeciesBonus: e.target.checked })}
                />
                <span>允许叠加旧种族加值</span>
              </label>
            </div>
          )}

          {(species.subraces ?? []).length > 0 && (
            <label className="field-spaced">
              亚种分支（{(species.subraces ?? []).length} 个可选）
              <select
                value={effectiveSubrace(species, choices.subraceChoice)}
                onChange={e => update({ subraceChoice: e.target.value })}
              >
                {(species.subraces ?? []).map(s => (
                  <option key={s.name} value={s.name}>
                    {s.name}（{s.traits.length} 项特质）
                  </option>
                ))}
              </select>
            </label>
          )}

          {traitTables(speciesTraits(species, effectiveSubrace(species, choices.subraceChoice))).map(tb => (
            <label key={tb.traitName} className="field-spaced">
              {tb.traitName}（选定后按等级自动解锁法术、速度与视觉）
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

          <details className="traits compact-traits">
            <summary>
              查看种族特质（{speciesTraits(species, effectiveSubrace(species, choices.subraceChoice)).length} 项）
            </summary>
            {speciesTraits(species, effectiveSubrace(species, choices.subraceChoice)).map((t, i) => (
              <p key={`${t.name}-${i}`}>
                <b>{t.name}。</b>{t.desc}
              </p>
            ))}
          </details>
        </div>
      )}

      <EntityStatus flag={flags.background} />
      {bg && (
        <div className="chronicle-card">
          <div className="chronicle-head">
            <span className="chronicle-title">
              <IconScroll size={15} />
              <span>{bg.nameCn}</span>
              {bg.nameEn && <span className="meta-inline">{bg.nameEn}</span>}
            </span>
            <div className="chronicle-tags">
              {bg.feat && <span className="rune-tag crimson">起源专长：{bg.feat}</span>}
              {bg.skills.map(s => <span key={s} className="rune-tag gold">{SKILL_CN[s]}</span>)}
            </div>
          </div>

          <div className="stat-ribbon">
            <div className="stat-badge">
              <span className="stat-badge-k">可分配属性</span>
              <span className="stat-badge-v">{bg.abilities.map(k => ABILITY_CN[k]).join('、') || '无'}</span>
            </div>
            <div className="stat-badge">
              <span className="stat-badge-k">工具熟练</span>
              {toolOpts ? (
                <select
                  className="inline-select"
                  value={toolOpts.includes(choices.toolChoice) ? choices.toolChoice : ''}
                  onChange={e => update({ toolChoice: e.target.value })}
                >
                  <option value="">{bg.tool}</option>
                  {toolOpts.map(t => <option key={t} value={t}>{t}</option>)}
                </select>
              ) : (
                <span className="stat-badge-v">{bg.tool || '无'}</span>
              )}
            </div>
          </div>

          {bg.abilities.length > 0 && (
            <>
              <div className="field-label">背景属性加成</div>
              <div className="bonus-row">
                <button
                  type="button"
                  className={`chip small ${choices.bgBonusMode === '2+1' ? 'active' : ''}`}
                  onClick={() => update({ bgBonusMode: '2+1' })}
                >
                  +2 与 +1
                </button>
                <button
                  type="button"
                  className={`chip small ${choices.bgBonusMode === '1+1+1' ? 'active' : ''}`}
                  onClick={() => update({ bgBonusMode: '1+1+1' })}
                >
                  三项各 +1
                </button>
                {choices.bgBonusMode === '2+1' && (() => {
                  const { plus2, plus1 } = effectiveBgChoice(choices, bg)
                  return (
                    <>
                      <select
                        value={plus2 ?? ''}
                        onChange={e => {
                          const v = e.target.value as AbilityKey
                          const p1 = plus1 === v ? bg.abilities.find(k => k !== v) ?? null : plus1
                          update({ bgPlus2: v, bgPlus1: p1 })
                        }}
                      >
                        {bg.abilities.map(k => (
                          <option key={k} value={k}>+2 {ABILITY_CN[k]}</option>
                        ))}
                      </select>
                      <select
                        value={plus1 ?? ''}
                        onChange={e => update({ bgPlus1: e.target.value as AbilityKey })}
                      >
                        {bg.abilities
                          .filter(k => k !== plus2)
                          .map(k => (
                            <option key={k} value={k}>+1 {ABILITY_CN[k]}</option>
                          ))}
                      </select>
                    </>
                  )
                })()}
              </div>
            </>
          )}

          {bg.equipmentOptions.length > 0 && (
            <>
              <div className="field-label">背景起始装备</div>
              <div className="radio-list">
                {bg.equipmentOptions.map((opt, i) => (
                  <label key={i} className="radio-item">
                    <input
                      type="radio"
                      name="bg-equip"
                      checked={choices.bgEquipChoice === i}
                      onChange={() => update({ bgEquipChoice: i })}
                    />
                    <span>{opt}</span>
                  </label>
                ))}
              </div>
            </>
          )}
        </div>
      )}

      <div className="field-label">
        <span>
          语言：通用语
          {d.grantedLanguages.length > 0 && `，特性赋予（${d.grantedLanguages.join('、')}）`}
          {`，自选 ${d.languagePicks} 种（已选 ${freeLangs.length}/${d.languagePicks}）`}
        </span>
        <label className="checkbox-label compact">
          <input type="checkbox" checked={allowRareLang} onChange={e => setAllowRareLang(e.target.checked)} />
          <span>允许自选稀有语言（DM 批准）</span>
        </label>
      </div>
      <div className="chip-row">
        {STANDARD_LANGUAGES.map(name => {
          const granted = name === '通用语' || d.grantedLanguages.includes(name)
          const on = granted || choices.languages.includes(name)
          return (
            <button
              key={name}
              type="button"
              className={`chip small ${granted ? 'granted' : on ? 'active' : ''}`}
              disabled={granted || (!on && freeLangs.length >= d.languagePicks)}
              title={granted ? '已自动获得' : undefined}
              onClick={() => toggleLanguage(name)}
            >
              {name}
            </button>
          )
        })}
      </div>
      <div className="meta">稀有语言（通常来自职业或种族特性）：</div>
      <div className="chip-row">
        {RARE_LANGUAGES.map(({ name, origin }) => {
          const granted = d.grantedLanguages.includes(name)
          const on = granted || choices.languages.includes(name)
          const secret = /德鲁伊语|盗贼黑话/.test(name)
          const blocked = granted || (!on && (!allowRareLang || secret || freeLangs.length >= d.languagePicks))
          return (
            <button
              key={name}
              type="button"
              className={`chip small ${granted ? 'granted' : on ? 'active' : 'muted'}`}
              disabled={blocked}
              title={
                granted
                  ? '已由特性自动获得'
                  : secret
                    ? `${origin}专属密语，仅可通过职业特性获得`
                    : `起源：${origin}${allowRareLang ? '' : '（2024 默认初始语言限标准语言）'}`
              }
              onClick={() => toggleLanguage(name)}
            >
              {name}
            </button>
          )
        })}
      </div>
    </Section>
  )
}
