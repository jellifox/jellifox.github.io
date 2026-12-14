import { useMemo } from 'react'
import { deriveCharacter } from '../../rules/character'
import { ARMORS, WEAPONS, armorTrained, fmtMod, weaponProficient } from '../../rules/rules'
import { IconBolt, IconShield } from '../icons'
import { Section, type PanelProps } from '../ui'

export function GearPanel({
  choices,
  update,
  loaded,
  activeFlash,
}: Pick<PanelProps, 'choices' | 'update' | 'loaded' | 'activeFlash'>) {
  const d = useMemo(() => deriveCharacter(choices, loaded), [choices, loaded])
  const liveMastery = d.masteryIds

  function toggle(key: 'weaponIds' | 'masteryIds', id: string) {
    update(prev => {
      const cur = prev[key] ?? []
      return { [key]: cur.includes(id) ? cur.filter(x => x !== id) : [...cur, id] }
    })
  }

  function syncFromStartingEquipment() {
    const text = d.equipment.join(' ')
    if (!text) return
    const armorsByLen = [...ARMORS].filter(a => a.id !== 'none').sort((a, b) => b.nameCn.length - a.nameCn.length)
    const foundArmor = armorsByLen.find(a => text.includes(a.nameCn))
    const foundShield = text.includes('盾牌')
    const weaponsByLen = [...WEAPONS].sort((a, b) => b.nameCn.length - a.nameCn.length)
    let rest = text
    const foundWeapons: string[] = []
    for (const w of weaponsByLen) {
      if (rest.includes(w.nameCn)) {
        foundWeapons.push(w.id)
        rest = rest.split(w.nameCn).join(' ')
      }
    }
    update({
      armorId: foundArmor?.id ?? choices.armorId,
      shield: foundShield || choices.shield,
      weaponIds: foundWeapons.length ? [...new Set(foundWeapons)] : choices.weaponIds,
    })
  }

  const hasWarn = d.armorNotes.some(n => /^未受训|^力量低于/.test(n)) ||
    d.weapons.some(w => !w.proficient || w.heavyUnmet)
  const masteryMissing = d.masteryIds.length < d.masteryCount
  const status = hasWarn
    ? { kind: 'warn' as const, label: '装备受训或属性警告' }
    : masteryMissing
      ? { kind: 'todo' as const, label: `精通待选 ${d.masteryCount - d.masteryIds.length}` }
      : { kind: 'ok' as const, label: `AC ${d.ac} / 速度 ${d.speed} 尺` }

  return (
    <Section
      id="gear"
      title="护甲、武器与武器精通"
      hint="自动校验护甲受训、力量需求、重型 13+、战斗风格与武僧武艺"
      status={status}
      flash={activeFlash === 'gear'}
    >
      {d.equipment.length > 0 && (
        <div className="info-banner first-row">
          <span>已选起始装备方案，可自动识别其中的护甲、盾牌与武器：</span>
          <button type="button" className="btn small primary" onClick={syncFromStartingEquipment}>
            <IconBolt size={13} />
            <span>从起始装备同步</span>
          </button>
        </div>
      )}

      <div className="armory-defense-bar">
        <label className="field-tight">
          着装护甲
          <select value={choices.armorId} onChange={e => update({ armorId: e.target.value })}>
            {(['无甲', '轻甲', '中甲', '重甲'] as const).map(cat => (
              <optgroup key={cat} label={cat}>
                {ARMORS.filter(a => a.category === cat).map(a => (
                  <option key={a.id} value={a.id}>
                    {a.nameCn}（AC {a.base}
                    {a.addDex ? (a.maxDex != null ? `+敏捷上限${a.maxDex}` : '+敏捷') : ''}
                    {a.strReq ? `，力量${a.strReq}` : ''}）
                    {armorTrained(a, d.profs) ? '' : '（未受训）'}
                  </option>
                ))}
              </optgroup>
            ))}
          </select>
        </label>
        <button
          type="button"
          className={`insp-toggle-btn ${choices.shield ? 'active' : ''}`}
          onClick={() => update({ shield: !choices.shield })}
          title={d.profs.shield ? '持盾 AC +2' : '未受训盾牌，无法获得 AC 加值'}
        >
          <IconShield size={14} />
          <span>盾牌 +2</span>
          {!d.profs.shield && <span className="meta-inline">未受训</span>}
        </button>
        <div className="armory-ac-preview" title={d.acFormulaLabel}>
          <span className="armory-ac-k">护甲 AC</span>
          <b className="mono">{d.ac}</b>
        </div>
      </div>

      {d.hasMageArmor && choices.armorId === 'none' && (
        <label className="checkbox-label">
          <input
            type="checkbox"
            checked={choices.mageArmorActive}
            onChange={e => update({ mageArmorActive: e.target.checked })}
          />
          <span>启用「法师护甲」（基础 AC 变为 13 + 敏捷调整值）</span>
        </label>
      )}

      {d.armorNotes.length > 0 && (
        <div className={d.armorNotes.some(n => /^未受训|^力量低于/.test(n)) ? 'warn-banner' : 'meta'}>
          {d.armorNotes.join('；')}
        </div>
      )}

      <div className="field-label">
        <span>武器（可多选；虚线为未熟练，含 2024 精通与重型属性校验）</span>
      </div>
      <div className="chip-row">
        {WEAPONS.map(w => {
          const prof = weaponProficient(w, d.profs.weapons)
          const active = choices.weaponIds.includes(w.id)
          return (
            <button
              key={w.id}
              type="button"
              className={`chip small ${active ? 'active' : ''} ${prof ? '' : 'muted'}`}
              onClick={() => toggle('weaponIds', w.id)}
              title={`${w.martial ? '军用' : '简易'}，${w.dice} ${w.damageType}，精通 ${w.mastery}${w.finesse ? '，灵巧' : ''}${w.heavy ? '，重型(13+)' : ''}${w.ranged ? `，射程${w.range}` : ''}${prof ? '' : '，未熟练'}`}
            >
              <span>{w.nameCn}</span>
              <span className="mono">{w.dice}</span>
              {w.heavy && <span className="tag">重</span>}
            </button>
          )
        })}
      </div>

      {d.weapons.length > 0 && (
        <div className="sub-well">
          {d.weapons.map(w => (
            <div key={w.def.id} className="weapon-summary-line">
              <b>{w.def.nameCn}</b>：命中 <b className="mono">{fmtMod(w.attackBonus)}</b>，
              伤害 <b className="mono">{w.dice}{w.damageBonus ? fmtMod(w.damageBonus) : ''}</b> {w.def.damageType}
              {w.mastery && <span className="ok-text">，精通「{w.mastery}」</span>}
              {w.notes.length > 0 && (
                <span className={w.heavyUnmet || !w.proficient ? 'warn' : ''}>（{w.notes.join('；')}）</span>
              )}
            </div>
          ))}
        </div>
      )}

      {d.masteryCount > 0 && (
        <>
          <div className="field-label">
            <span>武器精通（已选 {liveMastery.length}/{d.masteryCount}，长休后可替换）</span>
          </div>
          <div className="chip-row">
            {WEAPONS.filter(w => weaponProficient(w, d.profs.weapons)).map(w => {
              const on = liveMastery.includes(w.id)
              return (
                <button
                  key={w.id}
                  type="button"
                  className={`chip small ${on ? 'active' : ''}`}
                  disabled={!on && liveMastery.length >= d.masteryCount}
                  onClick={() => toggle('masteryIds', w.id)}
                >
                  {w.nameCn}（{w.mastery}）
                </button>
              )
            })}
          </div>
        </>
      )}
    </Section>
  )
}
