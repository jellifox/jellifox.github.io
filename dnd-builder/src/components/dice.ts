// 跑团交互掷骰引擎：支持 d20 检定/豁免/攻击（识别 Nat 20 大成功与 Nat 1 大失败）
// 以及武器/法术伤害骰（如 2d6+4、1d8-1、1+2），供实时角色卡一键投掷。

export interface RollResult {
  id: number
  label: string
  category: 'check' | 'save' | 'attack' | 'damage' | 'init'
  formula: string
  rolls: number[]
  sides: number
  mod: number
  total: number
  nat: 20 | 1 | null
  damageType?: string
  at: string
}

let _rollSeq = 1

function die(sides: number): number {
  return 1 + Math.floor(Math.random() * sides)
}

function nowTime(): string {
  return new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}

export function rollD20(
  label: string,
  mod: number,
  category: 'check' | 'save' | 'attack' | 'init' = 'check'
): RollResult {
  const raw = die(20)
  const sign = mod >= 0 ? `+${mod}` : `${mod}`
  return {
    id: _rollSeq++,
    label,
    category,
    formula: mod === 0 ? '1d20' : `1d20 ${sign}`,
    rolls: [raw],
    sides: 20,
    mod,
    total: raw + mod,
    nat: raw === 20 ? 20 : raw === 1 ? 1 : null,
    at: nowTime(),
  }
}

export function rollDamage(
  label: string,
  diceExpr: string,
  mod: number,
  damageType = ''
): RollResult {
  const m = diceExpr.trim().match(/^(\d+)d(\d+)$/i)
  let rolls: number[] = []
  let sides = 1
  if (m) {
    const count = Math.max(1, Math.min(20, parseInt(m[1], 10)))
    sides = Math.max(2, parseInt(m[2], 10))
    rolls = Array.from({ length: count }, () => die(sides))
  } else {
    const flat = parseInt(diceExpr, 10) || 1
    rolls = [flat]
    sides = flat
  }
  const sum = rolls.reduce((a, b) => a + b, 0)
  const total = Math.max(0, sum + mod)
  const sign = mod > 0 ? ` + ${mod}` : mod < 0 ? ` - ${Math.abs(mod)}` : ''
  return {
    id: _rollSeq++,
    label,
    category: 'damage',
    formula: `${diceExpr}${sign}`,
    rolls,
    sides,
    mod,
    total,
    nat: null,
    damageType,
    at: nowTime(),
  }
}
